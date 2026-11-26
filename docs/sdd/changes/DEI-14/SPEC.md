# DEI-14: Local replica and concurrency load evaluation

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-14 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Measure API scaling and inference bottlenecks independently of final answer quality.

- In scope: Script and observed local matrix of 1/2/3 API instances by 1/2/5/10 concurrent requests.
- Out of scope: GKE load claims or final evaluation questions as load input.
- Dependencies: DEI-11 capacity, DEI-12 telemetry and runnable local stack.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Automate the 12 local instance/concurrency combinations through the single Compose reverse-proxy entrypoint with documented input, environment and configuration. | automated_test | explicit: DEI-14, DEI-52; inferred: PM review of proxy routing |
| AC-02 | Codex runs every combination directly on the actual RTX 5090 host from the approved CDKE working copy, records latency, throughput, errors, instance behavior and GPU queue saturation, then explains the local bottleneck. | runtime_check | explicit: DEI-14, DEI-53; user 2026-11-26 executor amendment |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Backend saturates at high load | Report overload rather than discard failed requests | AC-02 |
| One local API instance starts cold | Capture warm-up separately from steady state | AC-02 |
| One matrix cell fails | Retain failure evidence and rerun only with recorded reason | AC-02 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-52 | In scope | AC-01 |
| DEI-53 | In scope | AC-02 |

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
