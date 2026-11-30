# Local gateway capacity

Use [the measured profile](../../ops/compose/capacity.env) on the RTX 5090.
One gateway process owns two active slots and four wait slots. The single
configured bearer has a six-request cap across both. Waiters get six seconds,
tokenization and generation share a 32-second upstream budget, and the total
admission and inference deadline is 45 seconds. An expired waiter returns the
typed `queue_timeout`; saturation returns 429 with bounded retry guidance.
Clients should treat the code and the returned request ID as authoritative.

We calibrated both models in an isolated, warmed vLLM fixture in eager mode.
The workload used six representative development cases across v0 and v1,
citation-bearing evidence, and an output cap of 192 tokens. For each model we
ran a wave at 1, 2, 5 and 10 simultaneous requests under each of four
policies. The 0.5-second wait policies produced 504s at bursts.
One active slot with the four-place queue produced more Gemma timeouts.
Two active slots and a four-place queue gave the outcomes below.

| Model | Offered | HTTP 200 | HTTP 429 | HTTP 502 | HTTP 504 | Valid p95 seconds |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3 14B-AWQ | 1 | 1 | 0 | 0 | 0 | 0.81 |
| Qwen3 14B-AWQ | 2 | 2 | 0 | 0 | 0 | 1.14 |
| Qwen3 14B-AWQ | 5 | 5 | 0 | 0 | 0 | 3.08 |
| Qwen3 14B-AWQ | 10 | 6 | 4 | 0 | 0 | 3.32 |
| Gemma 3 12B GPTQ | 1 | 1 | 0 | 0 | 0 | 1.81 |
| Gemma 3 12B GPTQ | 2 | 2 | 0 | 0 | 0 | 2.19 |
| Gemma 3 12B GPTQ | 5 | 5 | 0 | 0 | 0 | 5.84 |
| Gemma 3 12B GPTQ | 10 | 6 | 4 | 0 | 0 | 5.76 |

Each p95 describes the successful generations in its local wave. The
[DEI-59 receipts](../sdd/changes/DEI-56/evidence/DEI-59/rechecked/) contain
the request outcomes, queue latencies, valid throughput, between-wave VRAM,
cancellation and the source digests recorded for the run.
Allow time for model load and development warmup before routing evaluation
traffic. The first cold calibration request timed out before warmup was added.
GKE's initial 60-second timeout is a design input. The consumer measures its
actual transport margin against DEI-63 and DEI-64 with the real path.
