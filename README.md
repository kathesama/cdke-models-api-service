# cdke-models-api-service

On-premise GPU generation gateway for CDKE. It serves Qwen3 14B-AWQ and Gemma 3
12B sequentially through vLLM on the RTX 5090. The versioned OpenAI-compatible
chat contract uses HTTP/JSON without streaming.

The CDKE application, CPU E5 embeddings, retrieval, PostgreSQL and evaluation
belong to [infra-cloud-unlu-aguirre](https://github.com/kathesama/infra-cloud-unlu-aguirre).
See the [architecture decision](docs/adr/hybrid-generation-boundary.md) and
[extraction inventory](docs/architecture/gateway-extraction-inventory.md).

## Call the API

Start the gateway using the [local operations guide](docs/operations/gateway-local.md).
The local base URL is `http://127.0.0.1:18080`. For remote calls, use the HTTPS
hostname provisioned for the gateway through Cloudflare Tunnel and Access.
DEI-63 verified that path with a temporary synthetic origin and removed the
hostname after the spike. [DEI-64](https://kathesama.atlassian.net/browse/DEI-64)
covers the real gateway connection from GKE.

| Request | Gateway credential | Cloudflare Access identity for remote calls | Result |
| --- | --- | --- | --- |
| `GET /v1/models` | Gateway bearer | Inference service token | JSON with the active model alias and identity |
| `POST /v1/chat/completions` | Gateway bearer | Inference service token | One JSON completion |
| `GET /healthz` | None | Monitoring service token | Gateway process health |
| `GET /healthz?ready=true` | None | Monitoring service token | Gateway and vLLM readiness |
| `GET /metrics` | None | Monitoring service token | Prometheus metrics as plain text |

### Headers and payload

| Header | Direction | What it carries |
| --- | --- | --- |
| `CF-Access-Client-Id` and `CF-Access-Client-Secret` | Client to Cloudflare Access | Service token pair for the route's Access identity. |
| `Authorization: Bearer <token>` | Client to gateway | Separate credential for model discovery and generation. Both this bearer and the inference Access token pair are required over Cloudflare. |
| `Content-Type: application/json` | Client to gateway | JSON encoding for the completion request. |
| `X-Request-ID` | Client to gateway on completions, gateway to client on responses with a request ID | Optional trace ID. Use a UUID or up to 128 visible ASCII characters. The gateway assigns an ID when omitted and echoes it on success. |
| `CF-Ray` | Cloudflare to client | Edge request ID for correlating calls that reached Cloudflare. |

Cloudflare adds `Cf-Access-Jwt-Assertion` on the origin leg for connector
validation. The caller supplies the service token pair. The prompt travels in
the JSON body as text in `messages`. Keep credentials in the deployment secret
store or process environment. Keep credential headers out of logs and reports.
The examples disable redirects to keep credentials on the configured endpoint.

### Discover the model and send a prompt

Set `CDKE_GATEWAY_TOKEN` in your process environment. For remote calls, also
set `CDKE_BASE_URL` to the provisioned HTTPS base URL and inject the inference
service token as `CDKE_ACCESS_CLIENT_ID` and `CDKE_ACCESS_CLIENT_SECRET`. Leave
`CDKE_BASE_URL` unset for a local call.

```powershell
$base = 'http://127.0.0.1:18080'
$inferenceHeaders = @{ Authorization = "Bearer $env:CDKE_GATEWAY_TOKEN" }

if ($env:CDKE_BASE_URL) {
    $base = $env:CDKE_BASE_URL.TrimEnd('/')
    if (([uri]$base).Scheme -ne 'https') { throw 'Use HTTPS for the remote gateway' }
    $inferenceHeaders['CF-Access-Client-Id'] = $env:CDKE_ACCESS_CLIENT_ID
    $inferenceHeaders['CF-Access-Client-Secret'] = $env:CDKE_ACCESS_CLIENT_SECRET
}

$models = Invoke-RestMethod -Uri "$base/v1/models" -Headers $inferenceHeaders -MaximumRedirection 0
$inferenceHeaders['X-Request-ID'] = [guid]::NewGuid().ToString()
$body = @{
    model = $models.data[0].id
    messages = @(@{ role = 'user'; content = '/no_think Respond with exactly OK.' })
    max_tokens = 128
    temperature = 0
    stream = $false
} | ConvertTo-Json -Depth 5

$reply = Invoke-RestMethod -Method Post -Uri "$base/v1/chat/completions" `
    -Headers $inferenceHeaders -MaximumRedirection 0 `
    -ContentType 'application/json; charset=utf-8' -Body $body
$reply.choices[0].message.content
$reply.cdke
$reply.usage
```

Use the returned `cdke.request_id`, model revision, `cdke.artifact_sha256`,
runtime and `usage` to trace the generation. Omitting `stream` also requests a
single JSON result. `stream: true` returns HTTP 400 with
`error.code = unsupported_streaming` before vLLM is called.

### Check health and metrics

For remote calls, inject the separate monitoring service token as
`CDKE_MONITOR_CLIENT_ID` and `CDKE_MONITOR_CLIENT_SECRET`. The same hostname
serves monitoring and generation with different Access identities.

```powershell
$base = 'http://127.0.0.1:18080'
$monitorHeaders = @{}

if ($env:CDKE_BASE_URL) {
    $base = $env:CDKE_BASE_URL.TrimEnd('/')
    if (([uri]$base).Scheme -ne 'https') { throw 'Use HTTPS for the remote gateway' }
    $monitorHeaders['CF-Access-Client-Id'] = $env:CDKE_MONITOR_CLIENT_ID
    $monitorHeaders['CF-Access-Client-Secret'] = $env:CDKE_MONITOR_CLIENT_SECRET
}

Invoke-RestMethod -Uri "$base/healthz" -Headers $monitorHeaders -MaximumRedirection 0
Invoke-RestMethod -Uri "$base/healthz?ready=true" -Headers $monitorHeaders -MaximumRedirection 0
Invoke-RestMethod -Uri "$base/metrics" -Headers $monitorHeaders -MaximumRedirection 0
```

Read the gateway's JSON `error.code` to distinguish an invalid bearer (401),
capacity rejection (429), runtime unavailability (503) and queue or runtime
timeout (504). Cloudflare Access denials are separate from gateway errors.
A tunnel outage or an edge 524 is an infrastructure failure for the consumer.

See the [OpenAPI contract](docs/contracts/openapi.yaml), [HTTP error reference](docs/contracts/inference-api.md),
[GKE handoff](docs/operations/gke-handoff.md) and the [Bruno spike instructions](docs/spikes/dei-63/README.md).
