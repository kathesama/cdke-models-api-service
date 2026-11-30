# DEI-62: Hand off the gateway contract and operator runbook

Status: proposed for review. Implementation approval is pending.
Source: [DEI-62](https://kathesama.atlassian.net/browse/DEI-62), [DEI-2](https://kathesama.atlassian.net/browse/DEI-2) and the reconciled CDKE boundary proposal at SHA-256 `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da`.
Repository: `cdke-models-api-service`. Common [DEI-56 PLAN](../DEI-56/PLAN.md).

## Purpose and scope

Give UNLu a usable generation contract and a local operating procedure. Consumers are the local operator and the generation client in GKE. The local service boundary is the gateway and vLLM. CDKE orchestration, E5, CKAN, PostgreSQL, RRF, evaluation and application scaling remain in GKE. Gateway failures are typed and cannot represent a knowledge gap.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Deliver OpenAPI and an executable consumer fixture or contract suite with valid/invalid auth, timeout, 429, outage and recovery. Carry stable model/runtime identity, typed failure modes and request IDs. Explain that GKE owns its own circuit breaker and failure classification. | automated_test | DEI-62 and reconciled boundary proposal |
| AC-02 | Deliver an operational runbook for startup, switching models, health/readiness, capacity, credentials, revocation, weight verification and rollback. Describe Access identity separation and the real GKE integration prerequisites while keeping published evidence free of secrets and private paths. | review_check | DEI-62 and reconciled boundary proposal |
| AC-03 | Handoff identifies the exact gateway build and supported profile, distinguishes prior local results, fresh candidate proof and pending GKE/E5/PostgreSQL/KEDA/load/evaluation evidence. Record the status of the DEI-63 stub and hand off verification of the 60 s consumer deadline headroom with the real gateway to cloud integration. The handoff can complete while the spike or the cloud check is pending. | review_check | DEI-62, reconciled boundary proposal and reviewed cloud follow-up |

## Edge cases and boundaries

Treat DEI-63 stub verification and later real GKE integration as different stages. The runbook records separate proof for each.

## Related work and decisions

DEI-57 through DEI-61 precede this member. DEI-15, DEI-54 and DEI-55 are historical. DEI-63 may test its stub earlier and the real connection uses this handoff. Jira shows zero subtasks under DEI-62. Linked historical work is context and evidence only. [Historical source revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19) is an immutable reference.

## Approval and change control

The approval covers this SPEC and the common DEI-56 PLAN at the reviewed digests. Coverage starts pending. Live Git, Jira, deployment and publication actions use their separately recorded authorization.
