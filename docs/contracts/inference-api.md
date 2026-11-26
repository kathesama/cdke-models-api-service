# DEI-4: local internal inference transport v1

Status: local HTTP transport selected after the DEI-4 stub spike on
2026-11-26. The host proof and transport observations are recorded in
`../sdd/changes/DEI-2/DEI-4-host-probe.json` and
`../sdd/changes/DEI-2/DEI-4-transport-spike.json`. This is a disposable
stub result; the real API, gateway and vLLM serving remain later train work.

## Transport decision

| Concern | HTTP JSON / OpenAI-compatible | gRPC |
|---|---|---|
| vLLM serving | Native HTTP-compatible generation interface, small adapter | Custom protobuf service and vLLM adapter |
| Streaming and errors | HTTP status with chunked/SSE generation; contract must define timeouts | Native streaming and status codes; extra generated clients |
| WSL2 boundary | Proxy and loopback forwarding can be probed with standard HTTP tools | Needs separate channel/TLS inspection across forwarding |
| Security | Private bridge, explicit bearer identity and host firewall checks | mTLS possible, but still needs certificate lifecycle and reachability tests |
| Initial cost | Reuse the selected vLLM runtime without an extra protocol layer | Additional interface, deployment and compatibility surface |

Use versioned HTTP/1.1 JSON with the minimal OpenAI-compatible generation
shape for the local API-to-gateway boundary. The stub proved this route
across Windows loopback and Docker Desktop's WSL2 engine, with bearer
identity at the gateway and no host-published gateway or runtime port.
gRPC adds a protobuf service and vLLM adapter without a measured benefit for
this local boundary. It is not a second serving route. The real service
must preserve the same exposure and failure contract before it is accepted.

## Observed stub topology and required service topology

- The disposable API bound Windows loopback `127.0.0.1:18184` only. That
  port is a test value, not the production assignment. DEI-10 adds the
  local reverse-proxy entrypoint and verifies its effective binding.
- The API and gateway used a dedicated `api_private` Docker bridge; the
  gateway and runtime stub used `runtime_private`. Both bridges were
  internal. The gateway and runtime had zero published host ports; Docker
  inspection showed only the API bound to `127.0.0.1`. Service DNS carried
  the internal calls. These are required properties of the later stack.
- The stub used an ephemeral per-run bearer identity supplied to its API
  and gateway processes. Missing and invalid identities both returned 401
  before runtime forwarding. The real stack must use a local secret mount
  with narrow permissions; do not log headers, copy secrets into images or
  pass the model credential to the API. Rotate the internal secret on
  compromise.
- TLS is not required inside the proved same-host, private WSL2 bridges.
  If a measured path crosses a
  network interface or another trust domain, do not use cleartext:
  reconsider TLS/mTLS, exposure and the approved contract before runtime
  use. No cloud-to-local transport is authorized by this decision.

## Versioned HTTP shape

The gateway receives JSON over HTTP/1.1 with a bounded request size,
explicit `Content-Type: application/json`, `Authorization: Bearer` and
`X-Request-ID`. The API propagates the request ID for tracing. Candidate
paths are `POST /v1/chat/completions`, `POST /v1/embeddings` and
`GET /healthz`; embedding and generation profile selection is explicit,
not an implicit fallback. The gateway response includes request ID,
profile/model identifier and actual token usage for generation. The
internal schema and the public FastAPI OpenAPI contract are separate
deliverables: DEI-4 tested the internal stub path; DEI-5 fixes
generation/embedding DTOs; DEI-6 publishes the user-facing `/predict`
OpenAPI schema. Do not label this proposal as their observed contract.

| Observation | Planned API/gateway behavior |
|---|---|
| Missing or incorrect bearer identity | `401`; no runtime request, no sensitive error detail |
| Malformed body or unknown profile | `400`/`422`; typed validation error |
| Gateway queue full | `429` with bounded retry guidance; never auto-switch model |
| Connection loss or timeout | API returns typed `503`/`504`, opens the configured circuit breaker and records infrastructure failure, not a knowledge gap |
| Process restarts | Subsequent authenticated requests can recover after health check; record latency and effective route |

The DEI-4 stub spike observed a valid Windows-to-WSL2 request in 15 ms,
missing/invalid identity at 401, no published runtime port, a configured
gateway response timeout at 407 ms yielding 504, and container-stop
unavailability at 503 after about 4 seconds. A restart restored the path.
The longer stop interval came from Docker service-name resolution and must
be treated as an observed limit, not the configured 400 ms HTTP timeout.
The later API implementation needs an explicit end-to-end deadline and
repeatable failure test before it can claim the target timeout behavior.
The host probe also established direct Ubuntu WSL2 access to the RTX 5090
and Docker daemon through `docker.exe` interop; it did not prove GPU
passthrough into a container.
