# DEI-58: Pin and serve the two vLLM model profiles

Status: proposed for review. Implementation approval is pending.
Source: [DEI-58](https://kathesama.atlassian.net/browse/DEI-58), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Serve both accepted 4-bit checkpoints on the verified RTX 5090, one at a time. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Pin Qwen/Qwen3-14B-AWQ and the previously validated Gemma 3 12B GPTQ checkpoint by revision, manifest digests and quantization method. Verify stored weights without downloading when present. Mount external weights read-only and keep credentials out of Git, images and logs. | automated_test | DEI-58 and reconciled boundary proposal |
| AC-02 | Pin and record vLLM, PyTorch, CUDA, Windows driver, WSL2, image digests and runtime parameters. Verify that the device used is RTX 5090 and demonstrate valid text and model identity for both profiles, loaded sequentially. | runtime_check | DEI-58 and reconciled boundary proposal |
| AC-03 | Retain attributed historical measurements and rerun the cases affected by extraction with a fixed versioned workload. Record direct and gateway metrics for visible output tokens, TTFT, decode tokens/s, p50/p95, VRAM and effective kernel. Use no final evaluation questions. | runtime_check | DEI-58 and reconciled boundary proposal |

## Edge cases and boundaries

Start from the historical validated Gemma GPTQ profile and pinned manifests. Any artifact or runtime change is recorded and requires an applicable reviewed repeat of the benchmark.

## Related work and decisions

DEI-57 precedes DEI-58. DEI-5, DEI-23, DEI-24 and DEI-40 are historical model and benchmark sources. Jira shows zero subtasks under DEI-58. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
