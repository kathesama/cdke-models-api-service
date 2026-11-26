# DEI-12: Local CDKE observability and alerts

Status: proposed; approval pending.
Source: Jira DEI-12 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Make requests, backend failures, abstention and gaps observable.

- In scope: Local correlated logs, metrics, dashboards and case-specific alerts.
- Out of scope: GKE monitoring deployment.
- Dependencies: DEI-6 local API and DEI-10 telemetry substrate.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Emit correlated local request, retrieval, backend, response, error, abstention and gap telemetry without secrets. | automated_test | explicit: DEI-12, DEI-47 |
| AC-02 | Provide local Prometheus/Grafana/Loki views separating API health, backend availability and CDKE outcomes. | runtime_check | explicit: DEI-12, DEI-47 |
| AC-03 | Trigger and clear local alerts for backend unavailability, elevated abstention and open gaps using controlled conditions. | runtime_check | explicit: DEI-12, DEI-48 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| One expected abstention | No false outage alert | AC-03 |
| Backend outage | Availability alert fires and request trace remains linked | AC-01, AC-03 |
| Secret-bearing input | Log output remains sanitized | AC-01 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-47 | In scope | AC-01, AC-02 |
| DEI-48 | In scope | AC-03 |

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
