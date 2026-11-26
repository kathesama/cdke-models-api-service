param()

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$evidence = Join-Path $repo 'docs\sdd\changes\DEI-2'
$network = 'cdke-dei13-runtime'
$runtime = 'cdke-dei13-runtime'
$gateway = 'cdke-dei13-gateway'
$api = 'cdke-dei13-api'

function Get-ConfigValue([string]$key) {
    $line = Get-Content -LiteralPath (Join-Path $repo '.env') | Where-Object { $_ -match "^$key=" } | Select-Object -Last 1
    if (-not $line) { throw "Missing $key in ignored local .env" }
    return ($line.Substring($key.Length + 1).Trim().Trim('"'))
}

function Check-Docker([string[]]$arguments) {
    & docker @arguments
    if ($LASTEXITCODE -ne 0) { throw "Docker command failed: $($arguments[0])" }
}

function Wait-Ready([string]$name, [int]$port) {
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        & docker exec $name python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$port/healthz',timeout=2)" 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { return }
        Start-Sleep -Seconds 2
    }
    throw "$name did not become healthy"
}

function Stop-Pair {
    foreach ($name in @($api, $gateway)) {
        $present = @(& docker ps -a --format '{{.Names}}') -contains $name
        if ($present) { Check-Docker @('rm', '-f', $name) | Out-Null }
    }
}

function Start-Pair([string]$apiImage, [string]$gatewayImage) {
    Check-Docker @('run', '-d', '--name', $gateway, '--network', $network,
        '-e', 'MODEL_ID=Qwen/Qwen3-14B-AWQ', '-e', 'EMBEDDING_DEVICE=cpu',
        '-e', 'RUNTIME_URL=http://runtime:8000',
        '-e', 'GATEWAY_TOKEN_FILE=/run/secrets/gateway_token',
        '-e', 'INFERENCE_MAX_RUNNING=1', '-e', 'INFERENCE_MAX_WAITING=1',
        '-v', "${repo}\models:/app/models:ro",
        '-v', "${embedding}:/models/embeddings:ro",
        '-v', "${gatewayToken}:/run/secrets/gateway_token:ro", $gatewayImage) | Out-Null
    Check-Docker @('network', 'connect', '--alias', 'gateway', 'cdke-local_front', $gateway)
    Check-Docker @('run', '-d', '--name', $api, '--network', 'cdke-local_front',
        '-e', 'GATEWAY_URL=http://gateway:8080',
        '-e', 'GATEWAY_TOKEN_FILE=/run/secrets/gateway_token',
        '-e', 'POSTGRES_HOST=db', '-e', 'POSTGRES_PASSWORD_FILE=/run/secrets/postgres_password',
        '-e', 'API_MAX_INFLIGHT=8',
        '-v', "${embedding}:/models/embeddings:ro",
        '-v', "${gatewayToken}:/run/secrets/gateway_token:ro",
        '-v', "${postgresPassword}:/run/secrets/postgres_password:ro", $apiImage) | Out-Null
    Check-Docker @('network', 'connect', 'cdke-local_db_private', $api)
    Wait-Ready $gateway 8080
    Wait-Ready $api 8081
}

function Invoke-Smoke([string]$phase) {
    $target = Join-Path $evidence "DEI-13-$phase-smoke.json"
    & docker run --rm --network cdke-local_front -v "${repo}:/repo:ro" `
        python:3.12-alpine python /repo/scripts/local-checks/dei-13-package-smoke.py `
        $phase "http://${api}:8081" | Set-Content -LiteralPath $target -Encoding utf8
    if ($LASTEXITCODE -ne 0) { throw "$phase package smoke failed" }
    $result = Get-Content -LiteralPath $target -Raw | ConvertFrom-Json
    if ($result.answer_outcome -ne 'answered' -or $result.absent_outcome -ne 'abstained') {
        throw "$phase package smoke result differs"
    }
}

$modelRoot = Get-ConfigValue 'MODEL_STORE_DIR'
$stateRoot = Get-ConfigValue 'PERSISTENCE_ROOT'
$embedding = Join-Path $modelRoot 'multilingual-e5-small'
$gatewayToken = Join-Path $stateRoot 'cdke\secrets\gateway_token'
$postgresPassword = Join-Path $stateRoot 'cdke\secrets\postgres_password'
foreach ($path in @($embedding, $gatewayToken, $postgresPassword)) {
    if (-not (Test-Path -LiteralPath $path)) { throw 'Required external local mount is missing' }
}
foreach ($name in @($runtime, $gateway, $api)) {
    if (@(& docker ps -a --format '{{.Names}}') -contains $name) { throw "Reserved check container already exists: $name" }
}
if (@(& docker network ls --format '{{.Name}}') -contains $network) { throw 'Reserved check network already exists' }

$candidateApi = 'cdke-api:0.1.0'
$candidateGateway = 'cdke-gateway:0.1.0'
$baselineApi = 'cdke-api:dei12-baseline'
$baselineGateway = 'cdke-gateway:dei12-baseline'
$ids = @{}
foreach ($image in @($candidateApi, $candidateGateway, $baselineApi, $baselineGateway)) {
    $ids[$image] = (& docker image inspect $image --format '{{.Id}}')
    if ($LASTEXITCODE -ne 0 -or -not $ids[$image]) { throw "Required versioned image missing: $image" }
}

$createdNetwork = $false
try {
    Check-Docker @('network', 'create', '--internal', $network) | Out-Null
    $createdNetwork = $true
    Check-Docker @('run', '-d', '--name', $runtime, '--network', $network,
        '--network-alias', 'runtime',
        '-v', "${repo}\scripts\local-checks\dei-11-runtime-stub.py:/stub.py:ro",
        'python:3.12-alpine', 'python', '/stub.py') | Out-Null
    Start-Pair $candidateApi $candidateGateway
    Invoke-Smoke 'candidate'
    Stop-Pair
    Start-Pair $baselineApi $baselineGateway
    Invoke-Smoke 'rollback'
    $sourcePaths = @('src/cdke', 'ops/api/Dockerfile', 'ops/gateway/Dockerfile',
        'models/manifest.yaml', 'models/embedding-manifest.yaml',
        'evaluation/datasets/catalog.json', 'evaluation/sufficiency-policy.json',
        'prompts/answer-v1.txt')
    $files = foreach ($relative in $sourcePaths) {
        $path = Join-Path $repo $relative
        if ((Get-Item -LiteralPath $path).PSIsContainer) {
            Get-ChildItem -LiteralPath $path -Recurse -File | Where-Object {
                $_.FullName -notmatch '__pycache__|\.pyc$'
            }
        } else { Get-Item -LiteralPath $path }
    }
    $lines = $files | Sort-Object FullName | ForEach-Object {
        $relative = $_.FullName.Substring($repo.Length + 1).Replace('\', '/')
        "$relative $((Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLowerInvariant())"
    }
    $sha = [System.Security.Cryptography.SHA256]::HashData(
        [System.Text.Encoding]::UTF8.GetBytes(($lines -join "`n") + "`n"))
    $sourceDigest = [Convert]::ToHexString($sha).ToLowerInvariant()
    $record = [ordered]@{
        observer = 'Codex'
        utc = [DateTime]::UtcNow.ToString('o')
        branch = (& git -C $repo branch --show-current)
        base_head = (& git -C $repo rev-parse HEAD)
        approved_bundle_sha256 = 'c75457cae027371e8547c23fd78252f308199913b457fc77f530d4ae4d78aedb'
        candidate_source_sha256 = $sourceDigest
        candidate_api_image = $ids[$candidateApi]
        candidate_gateway_image = $ids[$candidateGateway]
        rollback_api_image = $ids[$baselineApi]
        rollback_gateway_image = $ids[$baselineGateway]
        rollback_source = 'observed running DEI-12 API source snapshot retained outside Git'
        runtime = 'delayed private fixture, not a GPU inference result'
        candidate_smoke = 'DEI-13-candidate-smoke.json'
        rollback_smoke = 'DEI-13-rollback-smoke.json'
    }
    $record | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (
        Join-Path $evidence 'DEI-13-package-rollback.json') -Encoding utf8
    Write-Output "Candidate and rollback package smokes passed. Source SHA-256: $sourceDigest"
} finally {
    Stop-Pair
    if (@(& docker ps -a --format '{{.Names}}') -contains $runtime) {
        Check-Docker @('rm', '-f', $runtime) | Out-Null
    }
    if ($createdNetwork) { Check-Docker @('network', 'rm', $network) | Out-Null }
}
