# DEI-56: Reconcile the hybrid ADR and extraction

Status: proposed for review. Implementation approval is pending.
Source: [DEI-56](https://kathesama.atlassian.net/browse/DEI-56), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Record the generation-only repository boundary and make extraction from the historical prototype reviewable. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Publish a repository ADR and boundary diff identifying the gateway, GKE consumer, E5 in GKE and the four approved external method/path pairs. Record the final Qwen3 14B-AWQ and Gemma 3 12B decision and Katherine Aguirre's acceptance of academic size risk. | review_check | DEI-56 and reconciled boundary proposal |
| AC-02 | Produce a path-level inventory of files to keep in the gateway, transfer to the future GKE app or preserve as history. Record source revisions, intended destination, precedence for conflicting local files and redaction/isolation conditions. | review_check | DEI-56 and reconciled boundary proposal |
| AC-03 | Review the seven-story plan, approve the canonical gateway contract scope and record the stub and real-gateway handoff as distinct gates. Preserve the historical branch and the local PostgreSQL volume. | review_check | DEI-56 and reconciled boundary proposal |

## Edge cases and boundaries

Use DEI-56 as train anchor. Preserve the approved rejection of a full local CDKE stack.

## Related work and decisions

DEI-3, DEI-16 and DEI-17 are historical. DEI-21 is earlier planning evidence. DEI-2 is the parent. DEI-63 is the separate stub connectivity experiment. Jira shows zero subtasks under DEI-56. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
