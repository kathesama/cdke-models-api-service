# DEI-3: Local CDKE architecture and future cloud consumer boundary

Status: proposed; approval pending.
Source: Jira DEI-3 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Close the local CDKE ADR and align diagrams with the future UNLu consumer contract.

- In scope: Local modules, persistent state, failure taxonomy, model matrix, evaluation and cloud handoff boundary.
- Out of scope: GKE deployment, private GKE connection and the final course PDF.
- Dependencies: Current Jira scope and the adopted model matrix; DEI-4 will refine internal transport.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | The ADR records local API, Windows/WSL2 RTX 5090 inference gateway, corpus, retrieval, persistence, security, failures and evaluation for Qwen3 14B-AWQ and Gemma 3 12B with 4-bit weights against corpus v0/v1; distinguish planned hardware from verified measurements. | review_check | explicit: DEI-3, DEI-17; inferred: PM hardware/precision review |
| AC-02 | Diagrams and proposal describe UNLu as a later cloud consumer and do not claim local results as cloud validation. | review_check | explicit: DEI-3, DEI-17 |
| AC-03 | Keep 14B-AWQ/12B as the local baseline while the teacher reply is pending; if the teacher rejects those sizes, name Qwen3 4B and Gemma 3 4B as the academic contingency and require revised approved SPEC/PLAN and fresh comparable runs before switching. | review_check | inferred: PM review of DEI-16 risk and teacher's suggested models |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Teacher response arrives later | Record academic impact; an explicit size rejection triggers AC-03 change control | DEI-16, AC-03 |
| Internal transport changes after spike | Revise ADR and affected SPEC/PLAN before implementation | AC-01 |
| Diagram shows GKE as current deployment | Correct stage labeling | AC-02 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-16 | No implementation impact | Teacher follow-up is recorded if received; not an AC or train-start gate |
| DEI-17 | In scope | AC-01, AC-02 |

## Approval and change control

- Canonical repository: cdke-models-api-service.
- Common implementation PLAN: ../DEI-2/PLAN.md.
- Implementation approval: pending review of this SPEC and the common PLAN.
- No branch, commit, push, PR, cloud provisioning or tracker transition is authorized by this draft.
- Material changes to scope, ACs, checks or dependencies require renewed review.
- Retired AC IDs: none.

## Risks and open decisions

- Actual transport and runtime choices must be resolved at their named train gates; changes to this proposed contract return to planning.
- No implementation, QA, CI or runtime outcome is claimed by this SPEC.
