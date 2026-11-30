# Generation gateway contract v1

The gateway exposes the four operations in [OpenAPI](openapi.yaml). Chat
completions use JSON text messages and a single JSON response. Inference
operations require the gateway bearer. Access applies a separate monitoring
identity to health and metrics at the cloud connector. The local package keeps
both monitoring endpoints on the intended private route.

For a text completion, send the active model alias and a list of text
messages. Supported options are `max_tokens`, `temperature` and `stream: false`.
The initial default output reserve is 192 tokens, matching the historical
consumer workload. An omitted stream field also selects a single response.
The default initial context limit is 4096. The gateway counts rendered input
with the private vLLM tokenizer and checks it against the configured limit
and the runtime limit together with the requested output reserve. DEI-57
measures the development prompt fit and DEI-59 calibrates capacity and deadlines.

| Status | Example error code | Meaning |
|---|---|---|
| 400 | `unsupported_streaming` | A true stream option is rejected before contacting vLLM. |
| 400 | `unknown_model`, `token_budget_exceeded`, `invalid_prompt` | The active model rejected the request options or the input does not fit its budget. |
| 401 | `unauthorized` | Missing or invalid gateway bearer. |
| 413 | `request_too_large` | The body exceeds 64 KiB. |
| 415 | `unsupported_media_type` | JSON is required. |
| 422 | `invalid_request` | Input does not satisfy the schema. |
| 429 | `queue_full`, `runtime_capacity` | Admission or runtime capacity is exhausted. |
| 502 | `invalid_runtime_response` | The runtime response failed validation. |
| 502 | `incomplete_runtime_response` | The runtime returned no text or a generation that did not finish normally. |
| 503 | `runtime_unavailable` | The runtime was unreachable or returned an availability failure. |
| 504 | `queue_timeout` | An admitted waiter did not acquire a generation slot in time. |
| 504 | `runtime_timeout` | The gateway deadline or an upstream timeout expired. |

Errors use an `error` object with `code` and `type`. Success records
`X-Request-ID` and includes the effective model, artifact digest, runtime and
token usage. The `cdke.artifact_sha256` identifies the complete pinned model
profile, including all weights and loader inputs such as the tokenizer and
chat template. The `cdke.weight_sha256` field identifies the first weight
shard for compatibility. The GKE client handles its own timeout and circuit
breaker.
Infrastructure failures produce unavailability for the consumer.

`GET /healthz` checks the gateway process. `GET /healthz?ready=true`
checks the private runtime and returns `runtime_ready: true` on success or
the typed 503 on failure. Both use the monitoring route and identity.
The gateway's metrics include active and queued requests, saturation,
timeouts, cancellations, measured latency and successful generation tokens.
Generation logs correlate the SHA-256 of the supplied request ID with status.
