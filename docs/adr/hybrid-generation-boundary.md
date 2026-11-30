# ADR: CDKE generation gateway boundary

Status: accepted for implementation by Katherine Aguirre. This decision uses
the approved DEI-56 plan and the reconciled CDKE boundary proposal.

## Responsibilities

The on-premise package runs the gateway and vLLM on the RTX 5090. Store the
weights outside Git and container images and mount them read-only. Use one
active model at a time. The fixed candidates are Qwen3 14B-AWQ and Gemma 3 12B
GPTQ, both with 4-bit weights. Record the effective checkpoint, revision,
digest and runtime. The quantization methods differ. Katherine Aguirre accepted
the academic risk of the selected model sizes on 2026-11-29.

UNLu owns FastAPI, the CDKE loop, CKAN, PostgreSQL with pgvector on a StatefulSet
with a PVC, RRF retrieval, evaluation, KEDA, and application observability in
GKE. Its CPU Deployment for multilingual-e5-small pins revision
`614241f622f53c4eeff9890bdc4f31cfecc418b3` and rebuilds the index in GKE.
Measure E5 latency and RAM in the cloud train.

## Gateway surface

| Method and path | Purpose | Access |
|---|---|---|
| `POST /v1/chat/completions` | OpenAI-compatible text chat with one JSON response | Inference identity and gateway bearer |
| `GET /v1/models` | Effective active model and artifact identity | Inference identity and gateway bearer |
| `GET /healthz` | Health probe | Monitoring identity over the connector |
| `GET /metrics` | Prometheus scrape | Monitoring identity over the connector |

Reject `stream: true` with HTTP 400 and `unsupported_streaming` before
forwarding. Keep vLLM on the private runtime network. The gateway is the
inference trust boundary and enforces body, context, admission and time
budgets. The consumer applies its own timeout and circuit breaker. Treat
infrastructure failures as unavailability. The evaluation disables fallback
and invalidates a run affected by an outage.

## Connectivity and handoff

DEI-63 exercises a synthetic stub with Tunnel and Access on the authenticated
Cloudflare hostname. Keep the origin without an Internet-published IP or
port. Use separate Access identities for inference and monitoring. The spike
requires its own provisioning and cost authorization. TLS terminates at
Cloudflare for the public CKAN use case. DEI-62 delivers the versioned
contract and runbook before DEI-64 connects to the real gateway. UNLu then
checks the margin against its initial 60 s deadline. DEI-57 context measurement
and DEI-59 capacity calibration use local evidence.

## Provenance

Use DEI-3 and DEI-4 as historical sources, and
the [immutable prototype tree](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19)
as the extraction source. The historical branch and local PostgreSQL volume
remain available for evidence. Use the companion
[path inventory](../architecture/gateway-extraction-inventory.md) for disposition.
