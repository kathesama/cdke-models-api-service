# DEI-6: local CDKE API contract

`cdke.api.main.create_app` publishes OpenAPI at `/openapi.json`. The local
Docker image starts `cdke.api.server` and serves port 8081 on a private
container network. The reverse proxy and later deployment wiring belong to
DEI-10/DEI-13. This contract describes the implemented application routes.

| Route | Request | Successful response | Error |
|---|---|---|---|
| `GET /healthz` | none | `{"status":"ok"}` | none |
| `GET /metrics` | none | Prometheus text with request, inflight, admission, queue and unavailable series | none |
| `POST /predict` | JSON `question`, `corpus_version` (`v0` or `v1`), selected `model`, optional `evaluation_mode`; optional `X-Request-ID` | JSON with `request_id`, `outcome`, `answer`, `citations`, `gap_id`, `corpus_version`, `model`, `degraded:false` | 422 validation; 429 `api_capacity_full` or `inference_queue_full`/`overload`; 504 `inference_queue_timeout`/`overload`; 503 `backend_unavailable`/`infrastructure`; 502 `invalid_model_output`/`model_output` |

The selected model aliases are `qwen3-14b-awq` and
`gemma-3-12b-gptq-4b-128g`. There is no CPU fallback or model substitution.
The answer citation marker `[1]` binds an exact retrieved row, source ID,
source URL, source hash, corpus version and quoted evidence. An invalid model
response is not emitted as a supported answer.

Normal requests may record a gap, read only the frozen public CKAN catalog,
index a single delta record and retrieve once more. A second insufficient
result returns `unresolved_gap`. An absent source returns `abstained`.
`evaluation_mode:true` uses only the selected frozen v0/v1 corpus; it does
not fetch CKAN, write a gap or reuse a development delta. A backend outage
returns 503 and records `infrastructure_failure` when PostgreSQL is usable.
The gateway has a fixed timeout and circuit breaker; failure never opens a
knowledge gap.

The local API admits at most `API_MAX_INFLIGHT` active requests per process.
One Uvicorn worker runs per local API container; the number of containers is
configured separately from `INFERENCE_MAX_RUNNING`, `INFERENCE_MAX_WAITING`
and `INFERENCE_WAIT_TIMEOUT_S` on the gateway. Saturation is reported as
overload and does not increment the backend outage counter or create a gap.

The prompt is versioned at `prompts/answer-v1.txt`. The local client removes
only an empty leading Qwen `<think></think>` wrapper. A nonempty reasoning
trace is rejected as invalid model output. The same prompt and response
handling apply to both selected generation models.
