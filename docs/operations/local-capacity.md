# DEI-11 local admission and inference capacity

The local FastAPI image runs one Uvicorn worker per container. `API_MAX_INFLIGHT`
is a positive per-container admission limit, default 8. Additional API
instances are independent containers behind Nginx; changing their count does
not change inference capacity. The gateway independently defaults to one
running generation, one waiting generation and a 30-second wait timeout.
`INFERENCE_MAX_RUNNING`, `INFERENCE_MAX_WAITING` and
`INFERENCE_WAIT_TIMEOUT_S` configure those gateway limits. The local
deployment must set them explicitly in its environment.

`cdke_api_inflight` counts admitted requests at each API process. A full API
returns 429 `api_capacity_full`. A full gateway wait queue returns 429
`inference_queue_full`; an expired gateway wait returns 504
`inference_queue_timeout`. These are overload outcomes, not backend outages
or CDKE gaps. Runtime or gateway unavailability remains a 503 and follows
the circuit breaker. Gateway `/metrics` exposes running, queued, rejected
and timeout counts separately. The per-process API counter is not a global
replica total; Prometheus must scrape every real API replica or aggregate
their counters before using it for cluster decisions.

The fixed DEI-11 check used one real API process with capacity 3, one real
gateway with capacity 1 plus one waiting slot, and a delayed private runtime
fixture. It observed admitted 200, queue-wait 504, queue-full 429 and recovered
200. A separate real API process with capacity 1 observed 200, API admission
429 and recovered 200. `DEI-11-admission-probe.json` and
`DEI-11-api-admission.json` retain the metrics and statuses; open gaps stayed
at one and backend-unavailable stayed at zero. The delayed fixture does not
claim GPU inference or model throughput. DEI-14 owns the twelve-cell load
matrix and runs after packaging the real stack.
