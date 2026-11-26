# DEI-15: Local CDKE documentation and cloud handoff

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-15 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Hand the observed local service and its consumption contract to the future UNLu cloud stage.

- In scope: Local architecture, API, operation, evaluation, load evidence and handoff requirements.
- Out of scope: Final academic PDF or Moodle submission before cloud work.
- Dependencies: Observed outputs from all prior local train members.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Document actual local architecture, ADR, endpoints, deployment, corpus, models and reproducible operation with observed limits. | review_check | explicit: DEI-15, DEI-54 |
| AC-02 | Prepare an evidence-linked handoff containing the API contract, local evaluation/load results, resource needs and Codex-executed RTX 5090 check scripts with observed output references. List separate future UNLu stories for private authenticated GKE-to-local connectivity, HPA/KEDA, PostgreSQL StatefulSet/PVC and weights persistence. State that local checks do not satisfy cloud obligations. | review_check | explicit: DEI-15, DEI-55; inferred: PM review; user 2026-11-26 executor amendment |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| A planned experiment was not run | Label it a limitation, not a result | AC-02 |
| Cloud connection not yet tested | List as future validation, not current success | AC-02 |
| Contract and README disagree | Reconcile before handoff | AC-01, AC-02 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-54 | In scope | AC-01 |
| DEI-55 | In scope | AC-02 |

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
