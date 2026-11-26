# DEI-11: Local admission, inference queue and saturation

Status: proposed; approval pending.
Source: Jira DEI-11 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Bound local API and GPU demand without implying cloud autoscaling.

- In scope: In-flight metric, configurable local API instances/workers, gateway queue and recovery.
- Out of scope: KEDA and GKE scaling.
- Dependencies: DEI-5 queue, DEI-6 API and DEI-12 telemetry.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Expose an in-flight request metric and configure bounded local API instance/worker capacity independently of GPU inference. | runtime_check | explicit: DEI-11, DEI-45 |
| AC-02 | Bound local inference concurrency and waiting queue and expose deterministic saturation to API callers. | runtime_check | explicit: DEI-11, DEI-46 |
| AC-03 | At one fixed local API configuration, verify admitted requests, queue-full rejection, timeout and recovery without recording operational failures as CDKE gaps. DEI-14 alone owns the 1/2/3 by 1/2/5/10 load matrix. | runtime_check | clarified: DEI-11, DEI-46 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Queue full | Caller receives declared overload response | AC-02 |
| API instances increase | GPU queue remains independently bounded | AC-01, AC-02 |
| Gateway recovers | Requests succeed without fake gap records | AC-03 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-45 | In scope | AC-01 |
| DEI-46 | In scope | AC-02, AC-03 |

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
