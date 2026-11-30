# DEI-57: Extract the versioned generation API

Status: proposed for review. Implementation approval is pending.
Source: [DEI-57](https://kathesama.atlassian.net/browse/DEI-57), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Expose the generation contract for the cloud consumer and retain the smallest local application surface. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Version OpenAPI for POST /v1/chat/completions and GET /v1/models, GET /healthz and GET /metrics. The model list reports the active model. The chat completions operation returns JSON for successful and error responses. Successful generation returns request ID, effective model identity, revision, digest, runtime and token counts. | automated_test | DEI-57 and reviewed JSON-only contract |
| AC-02 | Authenticate both inference operations with the gateway bearer. Missing or invalid credentials return 401 before a runtime call. Keep the two monitoring GETs behind the internal connector boundary and independent Access identity in GKE. Reject other public methods and paths before the runtime. Forward only allowed fields and safe headers. | automated_test | DEI-57 and reconciled boundary proposal |
| AC-03 | Accept text chat JSON with a known active model and a bounded body. Accept an omitted `stream` field or `stream: false`. Reject `stream: true` with HTTP 400 and JSON error code `unsupported_streaming` before any vLLM call. Validate supported options and the effective input plus reserved output budget before inference. Use the 64 KiB initial body cap. Distinguish malformed input, invalid models, budget rejection, capacity, timeout and runtime unavailability in typed responses. Forbid automatic model changes. | automated_test | DEI-57, reconciled boundary proposal and reviewed JSON-only contract |
| AC-04 | Demonstrate contract behavior against a local stub and an isolated real pinned vLLM fixture. Measure fully rendered development prompts for both model tokenizers and chat templates, including citations and output reserve for available v0/v1 development cases. Document one deterministic evidence-selection rule for both models using the local results and deliver it to the cloud consumer. Treat 4096 as the historical starting context. | runtime_check | DEI-57 and reconciled boundary proposal |

## Edge cases and boundaries

Real-fixture coverage and context calibration use development inputs only. GKE verifies the shared evidence-selection rule during consumer integration.

## Related work and decisions

DEI-56 precedes this story. DEI-4 and DEI-18/19/20/22 are historical sources. DEI-58 owns the packaged model proof. DEI-63 uses the agreed stub contract. Jira shows zero subtasks under DEI-57. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
