# DEI-10: Local persistence and reproducible CDKE stack

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-10 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Create a recoverable local environment for CDKE before corpus and service implementation.

- In scope: Resource sizing, external state, PostgreSQL/pgvector, Compose, secrets and backup/restore.
- Out of scope: GKE, Helm, PVC, Cloud Storage and Workload Identity.
- Dependencies: DEI-3 architecture and the lightweight API/gateway stubs from DEI-4; the real inference gateway is delivered by DEI-5.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Inventory the actual RTX 5090, VRAM, RAM, CPU and disk, plus WSL2 distribution/kernel, Windows NVIDIA driver, CUDA runtime/toolkit and Docker GPU access; record configurable external locations for weights and state. | review_check | explicit: DEI-10, DEI-41; inferred: PM hardware/WSL2 review |
| AC-02 | Run PostgreSQL/pgvector with an external persistent volume, versioned schema and an observed backup/restore path. | runtime_check | explicit: DEI-10, DEI-42 |
| AC-03 | Codex packages and verifies the DEI-4 API/gateway stubs, database, telemetry and one reverse proxy/load balancer through Compose with health checks, bounded resources and restart persistence; routes 1/2/3 stub API instances through the same proxy entrypoint and verifies WSL2/Docker GPU passthrough on the actual host with a lightweight probe. Replacing the stub with the real inference gateway belongs to DEI-5 AC-06. | runtime_check | explicit: DEI-10, DEI-43; inferred: PM ordering and proxy/WSL2 review; user 2026-11-26 executor amendment |
| AC-04 | Keep credentials, model weights and state out of Git/images while injecting local secrets and checking allowed and denied access. | runtime_check | explicit: DEI-10, DEI-44 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Database container restarts | State survives and migrations remain idempotent | AC-02, AC-03 |
| Backup is restored to a clean volume | Known corpus and metadata are recovered | AC-02 |
| Secret is absent | Dependent service fails clearly without embedding a fallback credential | AC-04 |
| Real gateway image is not built yet | Compose validates stub routing and GPU passthrough; DEI-5 later validates the real gateway | AC-03, DEI-5 AC-06 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-41 | In scope | AC-01 |
| DEI-42 | In scope | AC-02 |
| DEI-43 | In scope | AC-02, AC-03 |
| DEI-44 | In scope | AC-04 |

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
