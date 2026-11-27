param(
    [ValidateSet('all', '1-1', '1-2', '1-5', '1-10', '2-1', '2-2', '2-5', '2-10',
                 '3-1', '3-2', '3-5', '3-10')][string]$Cell = 'all'
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location -LiteralPath $repo
$results = Join-Path $repo 'loadtest\results'
New-Item -ItemType Directory -Force -Path $results | Out-Null
$matrix = Get-Content -Raw -LiteralPath 'loadtest\matrix.json' | ConvertFrom-Json
$manifest = Get-Content -Raw -LiteralPath 'models\manifest.yaml' | ConvertFrom-Json
$lock = Get-Content -Raw -LiteralPath 'ops\runtime-lock.yaml' | ConvertFrom-Json
$model = @($manifest.models | Where-Object { $_.id -eq 'Qwen/Qwen3-14B-AWQ' })
if ($model.Count -ne 1 -or $matrix.request.model -ne $model[0].served_model_name) {
    throw 'Load model does not match the pinned manifest'
}
if ($lock.image.local_image_id -ne 'sha256:4823596c11e8077ec69bd5ecf6520909610a76d7002a2aca7dc63efa5f6b6dc3') {
    throw 'Runtime image differs from approved lock'
}
if ((Get-FileHash -Algorithm SHA256 'docs\sdd\changes\DEI-14\SPEC.md').Hash.ToLowerInvariant() -ne
    '2ee4416681b3f351ae015eda6f1e11a4987b48295339432e0e5eec391ff64f51' -or
    (Get-FileHash -Algorithm SHA256 'docs\sdd\changes\DEI-2\PLAN.md').Hash.ToLowerInvariant() -ne
    '991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97') {
    throw 'Approved DEI-14 SPEC or common PLAN changed'
}
$branch = (& git branch --show-current).Trim()
$head = (& git rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $branch -ne 'feat/DEI-2-local-cdke' -or -not $head) {
    throw 'Unexpected repository revision or branch'
}
$gpu = @(& nvidia-smi --query-gpu=index,name --format=csv,noheader)
if ($LASTEXITCODE -ne 0 -or -not (@($gpu | Where-Object { $_.Trim() -eq '1, NVIDIA GeForce RTX 5090' }).Count -eq 1)) {
    throw 'RTX 5090 is not host GPU 1'
}
$compose = @('compose', '--env-file', '.env', '-f', 'loadtest/compose.yaml')
& docker @compose config -q
if ($LASTEXITCODE -ne 0) { throw 'Compose configuration is invalid' }
$existing = @(& docker ps -aq --filter 'label=com.docker.compose.project=cdke-dei14')
if ($LASTEXITCODE -ne 0 -or $existing.Count -gt 0) {
    throw 'Reserved DEI-14 Compose project is already present'
}
& docker network inspect cdke-local_db_private *> $null
if ($LASTEXITCODE -ne 0) { throw 'Local PostgreSQL network is unavailable' }
& docker image inspect cdke-api:0.1.0 cdke-gateway:0.1.0 cdke-vllm:0.32.0-torchao0.18.0 *> $null
if ($LASTEXITCODE -ne 0) { throw 'A pinned CDKE image is unavailable' }

$k6Image = 'grafana/k6:0.55.0@sha256:b24f418fc99a26dd57904c952c03bfaf79462be18508acc45aafa07ff68e7df2'
$localK6 = @(& docker image ls -q $k6Image)
if ($LASTEXITCODE -ne 0) { throw 'Could not inspect local k6 image inventory' }
if ($localK6.Count -eq 0) {
    & docker pull $k6Image
    if ($LASTEXITCODE -ne 0) { throw 'Pinned official k6 image pull failed' }
}
$runtimeImage = @(& docker image inspect cdke-vllm:0.32.0-torchao0.18.0 --format '{{.Id}}')
if ($LASTEXITCODE -ne 0 -or $runtimeImage[0].Trim() -ne $lock.image.local_image_id) {
    throw 'Local runtime image ID differs from lock'
}

$runId = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss')
$inputPaths = @('loadtest/compose.yaml', 'loadtest/nginx.conf', 'loadtest/matrix.json',
                'loadtest/local-k6.js', 'loadtest/sample_metrics.py',
                'scripts/local-checks/dei-14-ac-02.ps1', 'scripts/local-checks/dei-14-ac-02.sh',
                'evaluation/datasets/development.json', 'models/manifest.yaml',
                'ops/runtime-lock.yaml')
$inputHashes = [ordered]@{}
foreach ($path in $inputPaths) {
    $inputHashes[$path] = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant()
}
$record = [ordered]@{
    observer = 'Codex'
    utc_start = [DateTime]::UtcNow.ToString('o')
    branch = $branch
    head = $head
    approved_bundle_sha256 = '93491f8156a963268a128cdd818341af7137a5a202aac8416ccc0d5b505cba54'
    execution = 'Ubuntu WSL2 wrapper, Windows Docker client, RTX 5090'
    k6_image = $k6Image
    runtime_image_id = $lock.image.local_image_id
    selected_model_id = $model[0].id
    selected_model_revision = $model[0].revision
    input_sha256 = $inputHashes
    requested_cells = $Cell
    cells = @()
}

$mountedRepo = "type=bind,source=$repo,target=/repo,readonly"
$mountedResults = "type=bind,source=$results,target=/results"
$mountedSampler = "type=bind,source=$(Join-Path $repo 'loadtest\sample_metrics.py'),target=/sampler.py,readonly"
$allPassed = $false
try {
    foreach ($replicas in @($matrix.api_replicas)) {
        $concurrencyCells = @($matrix.concurrent_requests | Where-Object {
            $Cell -eq 'all' -or $Cell -eq "$replicas-$_"
        })
        if ($concurrencyCells.Count -eq 0) { continue }
        & docker @compose up -d --wait --wait-timeout 900 --scale "api=$replicas"
        if ($LASTEXITCODE -ne 0) { throw "Compose failed at $replicas replicas" }
        $apiIds = @(& docker @compose ps -q api | Where-Object { $_ })
        if ($LASTEXITCODE -ne 0 -or $apiIds.Count -ne $replicas) {
            throw "Expected $replicas healthy API replicas"
        }
        $selectedDevice = @(& docker @compose exec -T runtime python3 -c 'import torch; print(torch.cuda.get_device_name(0))')
        if ($LASTEXITCODE -ne 0 -or $selectedDevice[-1] -notmatch 'RTX 5090') {
            throw 'Runtime is not serving on the RTX 5090'
        }
        foreach ($concurrency in $concurrencyCells) {
            $slug = "$runId-r$replicas-c$concurrency"
            foreach ($phase in @('warmup', 'measure')) {
                $samplerName = "cdke-dei14-sampler-$slug-$phase"
                $metricsName = "$slug-$phase-metrics.jsonl"
                $summaryName = "$slug-$phase-summary.json"
                $logName = "$slug-$phase-k6.log"
                $requestsName = "$slug-$phase-requests.jsonl"
                & docker run -d --name $samplerName --network cdke-dei14_runtime_private `
                    --mount $mountedSampler --mount $mountedResults `
                    python:3.12-alpine python /sampler.py "/results/$metricsName" | Out-Null
                if ($LASTEXITCODE -ne 0) { throw 'Metric sampler failed to start' }
                try {
                    $args = @('run', '--rm', '--network', 'cdke-dei14_api_private',
                              '--mount', $mountedRepo, '--mount', $mountedResults,
                              '-e', "CDKE_REPLICAS=$replicas", '-e', "CDKE_CONCURRENCY=$concurrency",
                              '-e', "CDKE_PHASE=$phase", '-e', "CDKE_RUN_ID=$runId",
                              '-e', "CDKE_PROXY_URL=$($matrix.proxy_url)",
                              $k6Image, 'run', '--no-color', '--log-format', 'raw',
                              '--log-output', 'stdout', '--console-output', "/results/$requestsName",
                              '--summary-export', "/results/$summaryName",
                              '/repo/loadtest/local-k6.js')
                    $oldPreference = $ErrorActionPreference
                    $ErrorActionPreference = 'Continue'
                    try {
                        & docker @args 2>&1 | Tee-Object -FilePath (Join-Path $results $logName)
                        $exitCode = $LASTEXITCODE
                    } finally {
                        $ErrorActionPreference = $oldPreference
                    }
                } finally {
                    & docker rm -f $samplerName *> $null
                }
                $phaseRecord = [ordered]@{
                    replicas = $replicas
                    concurrency = $concurrency
                    phase = $phase
                    k6_exit_code = $exitCode
                    summary = $summaryName
                    request_log = $requestsName
                    k6_log = $logName
                    gateway_runtime_samples = $metricsName
                    api_container_ids = $apiIds
                }
                $record.cells += $phaseRecord
                $record | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $results "$runId-execution.json") -Encoding utf8
                if ($exitCode -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $results $summaryName))) {
                    throw "k6 $phase failed for $replicas replicas and $concurrency concurrent requests"
                }
            }
        }
    }
    $allPassed = $true
} finally {
    $record['utc_end'] = [DateTime]::UtcNow.ToString('o')
    $record['all_cells_executed'] = $allPassed
    $record | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $results "$runId-execution.json") -Encoding utf8
    & docker @compose down --remove-orphans
}
if (-not $allPassed) { exit 1 }
Write-Output "DEI-14 load phases completed; evidence ID $runId"
