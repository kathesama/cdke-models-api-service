param(
    [Parameter(Mandatory = $true)][string]$ModelId,
    [Parameter(Mandatory = $true)][string]$RuntimeContainer,
    [Parameter(Mandatory = $true)][string]$GatewayContainer,
    [Parameter(Mandatory = $true)][string]$Slug
)

$ErrorActionPreference = 'Stop'
if ($Slug -notmatch '^[a-z0-9-]+$') { throw 'Invalid evidence slug' }
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$evidence = Join-Path $repo 'docs\sdd\changes\DEI-2'
$manifest = Get-Content -Raw -LiteralPath (Join-Path $repo 'models\manifest.yaml') | ConvertFrom-Json
$model = @($manifest.models | Where-Object { $_.id -eq $ModelId })
if ($model.Count -ne 1) { throw 'Model is not uniquely pinned' }
$directFile = Join-Path $evidence "DEI-5-$Slug-direct-benchmark.json"
if (-not (Test-Path -LiteralPath $directFile)) { throw 'Direct benchmark must pass first' }
$direct = Get-Content -Raw -LiteralPath $directFile | ConvertFrom-Json
$runtime = @(docker inspect $RuntimeContainer | ConvertFrom-Json)[0]
$gateway = @(docker inspect $GatewayContainer | ConvertFrom-Json)[0]
if ($LASTEXITCODE -ne 0 -or $runtime.State.Status -ne 'running' -or $gateway.State.Status -ne 'running') {
    throw 'Runtime and gateway must be running'
}
if ($gateway.HostConfig.PortBindings.PSObject.Properties.Count -gt 0) { throw 'Gateway port must remain private' }
if (-not $runtime.NetworkSettings.Networks.'cdke-dei5-runtime' -or
    -not $gateway.NetworkSettings.Networks.'cdke-dei5-runtime') { throw 'Containers do not share isolated runtime network' }
if ($gateway.Config.Env -notcontains "MODEL_ID=$ModelId") { throw 'Gateway selected another model' }
if ($direct.model_id -ne $ModelId -or $direct.revision -ne $model[0].revision) {
    throw 'Direct benchmark identity differs from pinned model'
}
$manifestHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $repo 'models\manifest.yaml')).Hash.ToLowerInvariant()
$workloadHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $repo 'benchmarks\workload-v1.json')).Hash.ToLowerInvariant()
if ($direct.manifest_sha256 -ne $manifestHash -or $direct.workload_sha256 -ne $workloadHash) {
    throw 'Direct benchmark used a different manifest or workload'
}
$stateLine = Get-Content -LiteralPath (Join-Path $repo '.env') |
    Where-Object { $_ -match '^PERSISTENCE_ROOT=' } | Select-Object -Last 1
if (-not $stateLine) { throw 'PERSISTENCE_ROOT missing from ignored .env' }
$stateRoot = $stateLine.Substring('PERSISTENCE_ROOT='.Length).Trim().Trim('"')
$tokenFile = Join-Path $stateRoot 'cdke\secrets\gateway_token'
if (-not (Test-Path -LiteralPath $tokenFile)) { throw 'Gateway identity file unavailable' }
$gatewayFile = Join-Path $evidence "DEI-5-$Slug-gateway-benchmark.json"
$mountRepo = "type=bind,source=$repo,target=/repo,readonly"
$mountEvidence = "type=bind,source=$evidence,target=/evidence"
$mountToken = "type=bind,source=$tokenFile,target=/run/token,readonly"
$dockerArgs = @(
    'run', '--rm', '--network', 'cdke-dei5-runtime',
    '--mount', $mountRepo, '--mount', $mountEvidence, '--mount', $mountToken,
    'python:3.12-slim-bookworm', 'python', '/repo/scripts/benchmark_vllm.py',
    '--model-id', $ModelId, '--served-model-name', $model[0].served_model_name,
    '--url', "http://${GatewayContainer}:8080", '--gateway', '--token-file', '/run/token',
    '--output', "/evidence/$(Split-Path -Leaf $gatewayFile)"
)
& docker @dockerArgs
if ($LASTEXITCODE -ne 0) { throw 'Gateway benchmark failed' }
$via = Get-Content -Raw -LiteralPath $gatewayFile | ConvertFrom-Json
if ($via.endpoint -ne 'gateway' -or $via.model_id -ne $direct.model_id -or
    $via.manifest_sha256 -ne $direct.manifest_sha256 -or
    $via.workload_sha256 -ne $direct.workload_sha256) { throw 'Benchmark pair is not comparable' }
$pair = [ordered]@{
    observer = 'Codex'
    utc = [DateTime]::UtcNow.ToString('o')
    model_id = $ModelId
    revision = $model[0].revision
    manifest_sha256 = $manifestHash
    workload_sha256 = $workloadHash
    direct = $direct.summary
    gateway = $via.summary
    gateway_image_id = $gateway.Image
    runtime_image_id = $runtime.Image
    isolated_network = 'cdke-dei5-runtime'
    gateway_port_published = $false
}
$pair | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $evidence "DEI-5-$Slug-direct-vs-gateway.json") -Encoding utf8
Write-Output "Comparable direct and gateway measurements recorded for $ModelId"
