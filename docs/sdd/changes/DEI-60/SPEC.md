# DEI-60: Package and isolate the on-premise service

Status: proposed for review. Implementation approval is pending.
Source: [DEI-60](https://kathesama.atlassian.net/browse/DEI-60), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Package gateway and runtime for repeatable local operation with narrow host access. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Provide pinned local Compose with gateway and vLLM only. Verify Windows/WSL2, real RTX 5090 selection, start, restart and health. Document CPU/RAM/storage prerequisites and reject unintended GPU selection. | runtime_check | DEI-60 and reconciled boundary proposal |
| AC-02 | Keep both gateway and vLLM unpublished to external interfaces by default. The gateway can reach vLLM through a private internal network. Serve a loopback consumer only when needed. Run with narrowly scoped mounts and minimum container permissions, and keep vLLM offline during inference. | runtime_check | DEI-60 and reconciled boundary proposal |
| AC-03 | Use external policy-controlled gateway secret files and read-only model mounts. Keep download credentials separate and absent in runtime logs, argv, Git and image layers. Demonstrate a local bearer rotation and preserve local PostgreSQL state. | runtime_check | DEI-60 and reconciled boundary proposal |

## Edge cases and boundaries

Use an isolated Compose project and a local-only network mode. The approved outside link is a cloud story.

## Related work and decisions

DEI-57 through DEI-59 precede this member. DEI-10, DEI-41/43/44 are historical. DEI-42 and the cloud database are outside this member. Jira shows zero subtasks under DEI-60. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
