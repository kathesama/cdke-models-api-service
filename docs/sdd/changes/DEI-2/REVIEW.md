# DEI-13: code review

## Verdict

**Not ready** for the DEI-13 local gate or admission of DEI-14. The recorded local checks and successful WSL2 candidate and baseline smokes support part of the acceptance criteria. The failed-candidate rollback path remains unverified, and two findings are open. The hosted CI run executed no steps and supplies no acceptance evidence.

## Reviewer identity

- Reviewer role, host tool and version: Fresh independent CR subagent through Codex collaboration; host version not reported.
- Spawn mechanism: `collaboration.spawn_agent(task_name=dei13_cr_default, fork_turns=none)` with a read-only task instruction. Exact parent invocation is not visible to this reviewer.
- Permissions and effective inventory: Read-only behavior requested. The host exposed shell access and write-capable tools; no write-capable tool or connector was invoked. The host did not provide a restricted read-only inventory.
- Model: Exact model identifier not reported to this reviewer.
- Base and head: `3d55e668000b80d847de53f37d5518529d6de840` to `6c04107879d5dfa8ab1f8fa7fe3963d61564239b`; working tree also contains untracked `.github/workflows/local-gpu.yml`, excluded from the reviewed committed diff.
- Handed-over SHA-256: DEI-13 SPEC `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f`; DEI-2 PLAN `991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97f`. Both were independently confirmed from current bytes.
- Review period: 2026-11-26, approximately 21:49–21:56 UTC.
- Post-run check and invocation record: Parent post-run check pending. No separate invocation record was supplied to this reviewer.
- Assessed gate and verdict: DEI-13 local gate before DEI-14, **Not ready**.

## Findings

- **P1 · Related · blocking**
  - New (reviewer, cycle 1): `scripts/local-checks/dei-13-rollback-wsl.sh:117–121`, high severity. With `set -e` at line 2, a failed candidate start or smoke exits directly through the cleanup trap at lines 54–59. The baseline pair starts only after `smoke candidate` succeeds. Thus the SPEC’s failed-new-image edge case does not restore or smoke the prior package; the retained WSL2 evidence records only the successful candidate path. Handle candidate failure explicitly, start and verify the known baseline even on that path, retain both outcomes, and run a controlled failure-path check.
  - Fixed (implementer, `64e5e89`): candidate failure now leads to a verified baseline pair; the injected failed-smoke run exited 1 and recorded `rollback_ok=true`.
- **P2 · Related · non-blocking**
  - New (reviewer, cycle 1): `scripts/local-checks/dei-13-rollback-wsl.sh:99–104`, medium severity. The smoke container receives the entire working copy as a read-only mount, including the ignored `.env`, although its script reads only `dei-13-package-smoke.py` and `evaluation/datasets/development.json`. This unnecessarily exposes local configuration and unrelated files to the fixture container. Mount only those required files or a minimal temporary input directory, then repeat the smoke.
  - Fixed (implementer, `64e5e89`): the smoke container now mounts only the smoke script and development questions; both normal and injected WSL2 runs passed baseline smoke.

## Security Review

- Status and touched surfaces: Docker build contexts, local secret mounts, runtime networking, and the fixture container were inspected.
- Finding: P2. The CI Docker context excludes `.env`, and the committed hosted workflow uses standard GitHub-hosted runners with no personal GPU dispatch. The untracked `local-gpu.yml` is outside the reviewed committed change and must remain excluded from delivery under the approved local-only scope.

## Test and CI Review

- Local evidence: `DEI-13-local-gate.json` records 27 passing gateway tests, 71 passing application tests, two pinned-base fixture image builds, and two isolated image smokes, all with exit code 0. These are recorded observations; this read-only review did not rerun them. The record identifies head `97b5e882...` plus an uncommitted diff digest without a stated hash scope. Subsequent committed changes affect the workflow, SPEC, PLAN, and evidence, not the reviewed test or production source paths.
- WSL2 evidence: `DEI-13-wsl-package-rollback.json` records distinct candidate and baseline API image IDs and successful answer and abstention smokes on an isolated fixture. It does not demonstrate rollback after candidate failure.
- Hosted CI: Run `45894326373` at `53e6e975...` failed before runner allocation; both jobs had zero steps because of the recorded billing or spending-limit annotation. No hosted test or image result is claimed. The current workflow is manual dispatch only.
- No tests or commands that write in the repository were run by this reviewer.

## PR Readiness

- Active template and CHANGELOG: No repository PR template was located under `.github`. CHANGELOG was excluded from this independent CR input. PR handoff was not the gate assessed here.
- QA: Independent QA was not read or assessed in this CR. Its current result and the parent’s post-run independence check must be verified separately before the local gate.
- AC coverage at this gate:

  | AC | Review coverage | Basis |
  |---|---|---|
  | AC-01 | Partial | Local gateway selection and fixture build/smoke recorded; required independent QA/CR gate remains open. |
  | AC-02 | Partial | Local application selection and fixture build/smoke recorded; required independent QA/CR gate remains open. |
  | AC-03 | Partial | Successful WSL2 candidate and baseline smokes recorded; failed-candidate rollback behavior is unverified (P1). |

- Risks: An untracked GPU dispatcher remains in the working tree. It is not part of head `6c041078...` and should not be included in a later delivery without an approved scope change.

## Engineering Rule Packs

- Selected: No DEI-13-specific engineering pack filename or obligation ID was identified in the inspected PLAN mapping.
- Review lens: `.alisd/standards/backend.md` applies to the image and runtime boundary. The workflow changes no public API contract.

## Complexity Review

- Status: No avoidable abstraction or dependency finding in the scoped DEI-13 implementation.
- `sdd-simplification:` markers: None found in the inspected DEI-13 paths. No marker is needed to address P1 or P2.

## Design System Review

- N/A. The change has no UI or visual surface.

## Recommendation

**Not ready for the DEI-13 local gate or DEI-14.** Resolve P1 and P2, obtain fresh affected evidence and a new independent CR cycle, and verify the separate independent QA result and post-run checks. Keep hosted CI marked unexecuted.

## Cycles

- Cycle 1 · 2026-11-26 21:56 UTC · head `6c04107879d5dfa8ab1f8fa7fe3963d61564239b` · Not ready · P passed: 0 · P failed: 0 · P opened: P1, P2.
