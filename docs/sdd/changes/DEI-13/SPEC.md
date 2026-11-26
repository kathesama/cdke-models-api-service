# DEI-13: Local CI, images and rollback

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-13 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Automate reproducible tests and packaging of the local CDKE stack.

- In scope: Gateway and CDKE API/corpus/evaluation CI on GitHub-hosted runners, pinned images, and a Codex-executed local rollback check in WSL2.
- Out of scope: OIDC or cloud deployment.
- Dependencies: DEI-5, DEI-6 and DEI-10 implementation.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Run gateway contract, behavior and packaging checks on standard GitHub-hosted CI without real weights or credentials, with job timeout and recorded private-repository compute usage. No PR/push job may access the local GPU host. | runtime_check | explicit: DEI-13, DEI-49; inferred: PM CI runner/billing review; user 2026-11-26 executor amendment |
| AC-02 | Run CDKE API, corpus, retrieval and evaluation checks plus image build/smoke on standard GitHub-hosted CI, with job timeout and recorded private-repository compute usage. No real GPU model or local state is required. | runtime_check | explicit: DEI-13, DEI-50; inferred: PM CI runner/billing review |
| AC-03 | Build a versioned local package with pinned digests and have Codex demonstrate smoke and rollback to the prior known version directly in WSL2 from the approved CDKE working copy; record exact code/input identity and observed local evidence without exposing secrets. No GitHub self-hosted runner or `main` dispatcher is used. | runtime_check | explicit: DEI-13, DEI-51; user 2026-11-26 executor amendment |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| CI has no GPU | Use bounded contract fixtures and keep hardware evidence separate | AC-01 |
| Secret file exists locally | CI artifact excludes it | AC-01, AC-02 |
| New image smoke fails | Local rollback restores prior package | AC-03 |
| Hosted CI exhausts included compute usage | Record consumption and stop optional reruns before incurring unreviewed charges | AC-01, AC-02 |
| PR job attempts local GPU access | CI configuration has no path to the personal host, its credentials or real model weights | AC-01, AC-03 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-49 | In scope, CDKE local repository | AC-01 |
| DEI-50 | In scope, CDKE local repository | AC-02 |
| DEI-51 | In scope, CDKE local repository | AC-03 |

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
