# DEI-61: Verify, version and roll back the gateway package

Status: proposed for review. Implementation approval is pending.
Source: [DEI-61](https://kathesama.atlassian.net/browse/DEI-61), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Deliver a reproducible local quality gate without assuming paid hosted CI. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Version verification selections for contract, authentication, error mapping, queue and model selection. Build identifiable gateway/runtime images and execute local stub smoke. Record commands, code and images. Treat a hosted job that did not run as unexecuted. | automated_test | DEI-61 and reconciled boundary proposal |
| AC-02 | Smoke on RTX 5090, exercise a candidate upgrade and rollback to the previously pinned version, and verify subsequent health and generation. Include a controlled candidate failure and restore path. Keep weights and secrets outside delivered images. | runtime_check | DEI-61 and reconciled boundary proposal |
| AC-03 | Map observed evidence by member and collect independent QA and code review of the candidate and the consolidated train at their gates. Resolve material findings before handoff. | review_check | DEI-61 and reconciled boundary proposal |

## Edge cases and boundaries

Local fixture and real-hardware evidence are the planned gate. A runner that executed zero steps does not satisfy it.

## Related work and decisions

DEI-57 through DEI-60 precede this member. DEI-13, DEI-49 and DEI-51 are historical sources. The consolidated formal reviewers cover the train before handoff. Jira shows zero subtasks under DEI-61. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
