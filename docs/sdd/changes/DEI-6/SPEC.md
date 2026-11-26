# DEI-6: FastAPI CDKE application and bounded orchestration

Status: proposed; approval pending.
Source: Jira DEI-6 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Integrate retrieval, inference and controlled enrichment in the academic application.

- In scope: Local FastAPI API, one-pass CDKE flow, response evidence and backend failure handling.
- Out of scope: UNLu cloud integration or fallback during final evaluation.
- Dependencies: DEI-5 gateway, DEI-7 corpus/enrichment and DEI-8 retrieval.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Expose /predict, /healthz and /metrics from a modular local FastAPI application with request IDs and typed API errors. | automated_test | explicit: DEI-6, DEI-28 |
| AC-02 | For insufficient evidence, record a gap, run bounded enrichment and reevaluate at most once before answering or abstaining. | automated_test | explicit: DEI-6, DEI-29 |
| AC-03 | Only cite retrieved sources and distinguish correct abstention, unresolved gap and infrastructure failure. | automated_test | explicit: DEI-6, DEI-30 |
| AC-04 | Apply timeout and circuit breaker to the gateway, returning declared unavailability and disabling fallback during model evaluation. | automated_test | explicit: DEI-6, DEI-30 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Second insufficiency after enrichment | Abstain without another enrichment loop | AC-02 |
| Gateway connection fails | Do not open a knowledge gap | AC-03, AC-04 |
| Evaluation mode enabled | No alternate model or fallback changes the run | AC-04 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-27 | In scope | Planning gate for AC-01 through AC-04 |
| DEI-28 | In scope | AC-01 |
| DEI-29 | In scope | AC-02 |
| DEI-30 | In scope | AC-03, AC-04 |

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
