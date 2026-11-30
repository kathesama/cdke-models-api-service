# DEI-59: Calibrate admission and recovery

Status: proposed for review. Implementation approval is pending.
Source: [DEI-59](https://kathesama.atlassian.net/browse/DEI-59), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Choose defensible limits on the real GPU and return observable, bounded failures. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Enforce configured active, queue, per-consumer and total limits. Return typed 429 with bounded retry guidance at saturation. Bound the queue and runtime under a total gateway deadline and release or terminate cancelled work. Prohibit automatic retries or model substitution. | automated_test | DEI-59 and reconciled boundary proposal |
| AC-02 | Expose health and a distinct runtime readiness signal, plus requests in progress, queued, rejected, timed out, runtime failures/recovery, latency and token metrics. Correlate request IDs without recording prompt bodies or credentials. Return typed timeout or unavailable errors and recover after the runtime restarts. | automated_test | DEI-59 and reconciled boundary proposal |
| AC-03 | Locally calibrate both models sequentially on RTX 5090 with representative development prompts, one and two active slots and offered concurrency through ten. Vary queue depth and wait limits. Measure queue latency, p50/p95, valid throughput, 429, timeouts, VRAM and cancellation. Choose and version slots, queue capacity, queue wait, upstream timeout and the total gateway deadline from these results. The local calibration can complete independently of DEI-63. | runtime_check | DEI-59, reconciled boundary proposal and reviewed local calibration scope |

## Edge cases and boundaries

Calibrated numeric caps and timeout sub-budgets remain measured outputs. Use the consumer's initial 60 s total timeout as a design input. The cloud consumer validates the actual end-to-end headroom after DEI-63. That validation belongs to the cloud follow-up and does not gate DEI-59 or DEI-60 through DEI-62.

## Related work and decisions

DEI-57 and DEI-58 precede DEI-59. DEI-11, DEI-26 and DEI-46 are historical. DEI-14 owns the GKE 3×4 matrix. Jira shows zero subtasks under DEI-59. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
