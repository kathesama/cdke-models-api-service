# Local generation gateway runbook

## Prerequisites and verification

Use Docker Desktop with WSL2 and the Windows NVIDIA driver recorded in
[the runtime lock](../../ops/runtime-lock.yaml). The verified device is one
RTX 5090 with roughly 32 GiB of VRAM. The engine reserves 80% of the device.
The host needs free RAM to prefetch the selected checkpoint and storage for
the pinned image and external weights. The pinned Qwen shards occupy about
9.29 GiB. Verify the actual free RAM and storage against the selected
checkpoint before starting, alongside the needs of other host processes.
The local performance receipts describe the tested machine.

1. Inspect `wsl --list --verbose`, `docker compose version` and
   `nvidia-smi -L`. Use the UUID of the RTX 5090 and the verified CUDA
   ordinal from the lock. The runtime checks both device count and name,
   then verifies every pinned file in the mounted model profile before
   it starts vLLM.
2. Run `python -B scripts/fetch_models.py --verify-only --model <model-id> --root <external-model-root>`.
   Use the exact model ID, alias and folder from [the manifest](../../models/manifest.yaml).
   The gateway image and the mounted runtime profile must match the same
   manifest SHA-256 in the Compose and runtime locks.
   Check the pinned runtime image ID with `docker image inspect`.
3. Keep the bearer in a file readable by the gateway process only as needed.
   Configure a copy of [gateway.env.example](../../ops/compose/gateway.env.example)
   outside the repository. The file stores the secret path. Keep download
   credentials in the separate artifact-download environment.
4. Build the gateway from this checkout with
   `docker build --pull=false -f ops/gateway/Dockerfile --build-arg CDKE_PACKAGE_REVISION=local -t cdke-generation-gateway:local .`.
   Record the gateway image ID, runtime image ID and manifest identity.

When using the candidate named in the handoff, select that image ID in the
external settings and verify it before startup. A local rebuild under a tag
has its own image identity. For the currently tested candidate:

```powershell
$expectedGatewayImage = 'sha256:f5924855697f2232231c9cbe62db00d8c4762c1594b7d9847ccdc12529c8bffd'
$configuredGatewayImage = $expectedGatewayImage
$inspectedGatewayImage = docker image inspect --format '{{.Id}}' $configuredGatewayImage
if ($LASTEXITCODE -ne 0 -or $inspectedGatewayImage -ne $expectedGatewayImage) { throw 'Gateway image differs from the handoff' }
```

On the Windows host, check the bearer file's ACL with `Get-Acl -LiteralPath`.
Grant access explicitly to the operator and the Docker Desktop account when
needed. Remove inherited access for unrelated principals. The offline smoke
checks a temporary bearer file with explicit grants to the operator and
LocalSystem before mounting it read-only and exercising authentication.
See the [Windows ACL and stub receipt](../sdd/changes/DEI-56/evidence/DEI-61/complete-profile/local-smoke.json).

## Start, inspect and switch

Use the measured [capacity file](../../ops/compose/capacity.env) as the first
environment file, then supply the external settings copy. Use a dedicated
Compose project name. For a local operator test, add the explicit loopback
overlay.

```powershell
$settings = 'X:/gateway-settings/gateway.env'
$composeArgs = @(
    'compose', '-p', 'cdke-generation',
    '--env-file', 'ops/compose/capacity.env', '--env-file', $settings,
    '-f', 'ops/compose/compose.yaml', '-f', 'ops/compose/compose.loopback.yaml'
)
& docker @composeArgs up -d --wait --wait-timeout 420
```

The base file starts exactly gateway and vLLM with internal networking and
zero published ports. The optional overlay publishes the gateway on
`127.0.0.1` for the local consumer. The runtime keeps its internal port.
vLLM and Triton use a bounded executable tmpfs for generated CUDA modules.
The root filesystem, weights and runtime launcher stay read-only.
The CUDA Graphs profile compiles and captures graphs during startup.
Use the readiness check before measuring warmed response latency.
To revert the runtime mode, use the previous Compose revision with
`--enforce-eager` and confirm readiness and generation after recreating
the runtime. Use `GET /healthz` for process health
and `GET /healthz?ready=true` for runtime readiness. Check model discovery with
the configured bearer. Use the [contract](../contracts/inference-api.md) to
probe generation and [the capacity notes](gateway-capacity.md) to interpret
counters and responses.

```powershell
$base = 'http://127.0.0.1:18080'
$secretFile = 'X:/gateway-secrets/bearer.token'
$headers = @{ Authorization = 'Bearer ' + (Get-Content -LiteralPath $secretFile -Raw).Trim() }
$live = Invoke-RestMethod "$base/healthz"
$ready = Invoke-RestMethod "$base/healthz?ready=true"
$active = (Invoke-RestMethod "$base/v1/models" -Headers $headers).data[0]
function New-GatewayProbeBody([string]$modelAlias) {
    @{
        model = $modelAlias
        messages = @(@{ role = 'user'; content = '/no_think Respond with exactly OK.' })
        max_tokens = 128
        temperature = 0
    } | ConvertTo-Json -Depth 4
}
$body = New-GatewayProbeBody $active.id
$reply = Invoke-RestMethod "$base/v1/chat/completions" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
```

Expect `$live.status` to be `ok` and `$ready.runtime_ready` to be true.
Compare `$active.id`, `$reply.model`, `cdke.model_revision` and
`cdke.artifact_sha256` against the selected manifest and verification
receipt. The completion must contain text and token usage. Set the sample
port and secret path to the values in the external settings.

To switch between Qwen and Gemma, stop the dedicated project and update
the approved model ID, alias and folder together. The gateway checks that
the selected alias belongs to the pinned model. Verify the new files and
bring up one runtime. Perform a fresh readiness and generation check before
handing the endpoint to evaluation. Use the project name from the start
command for restart, stop or cleanup.

## Rotate or restore

Rotate by creating the new external bearer file and updating the external
settings path. Recreate only the gateway, keeping vLLM loaded. Verify the
old bearer returns 401 and the new one authenticates before handing back to
the consumer. Revoke the previous Cloudflare Access identity separately in
the cloud stage if that identity was compromised. Treat connector identity
and gateway bearer as distinct credentials.

After setting the new path in the external settings, use the same Compose
arguments from the start command and check both identities.

```powershell
$previousHeaders = $headers
$newSecretFile = 'X:/gateway-secrets/bearer-next.token'
& docker @composeArgs up -d --no-deps --force-recreate --wait --wait-timeout 60 gateway
try {
    Invoke-WebRequest "$base/v1/models" -UseBasicParsing -Headers $previousHeaders -ErrorAction Stop
    throw 'Previous bearer was accepted'
} catch {
    if ($null -eq $_.Exception.Response -or [int]$_.Exception.Response.StatusCode -ne 401) { throw }
}
$headers = @{ Authorization = 'Bearer ' + (Get-Content -LiteralPath $newSecretFile -Raw).Trim() }
$active = (Invoke-RestMethod "$base/v1/models" -Headers $headers).data[0]
```

For a failed gateway upgrade, set `CDKE_GATEWAY_IMAGE` to the recorded
previous package and restore the associated valid settings. Recreate only
the gateway using `up -d --no-deps --force-recreate gateway` and repeat
readiness, identity and generation. Preserve the weights and the runtime
container throughout a gateway-only rollback. For a whole-project stop,
use `down` with the same project and settings.

With the recorded previous image ID and a valid bearer file selected in
the external settings file, run the full gateway-only operation below.
Rebuild `$headers` from the selected valid bearer if its path changed.

```powershell
& docker @composeArgs up -d --no-deps --force-recreate --wait --wait-timeout 60 gateway
Invoke-RestMethod "$base/healthz?ready=true"
$active = (Invoke-RestMethod "$base/v1/models" -Headers $headers).data[0]
$body = New-GatewayProbeBody $active.id
$reply = Invoke-RestMethod "$base/v1/chat/completions" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
```

The [Compose smoke and rotation receipt](../sdd/changes/DEI-56/evidence/DEI-60/complete-profile/compose-smoke.json)
and [rollback receipt](../sdd/changes/DEI-56/evidence/DEI-61/complete-profile/rollback.json)
record local checks. Rotation was tested on the baseline gateway. The
upgrade receipt records the candidate, prior image restoration and
candidate redeployment. The [consumer handoff](gke-handoff.md) records the
private link and acceptance checks owned by UNLu.
