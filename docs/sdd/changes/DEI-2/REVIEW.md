# DEI-13: code review

## Verdict

**Ready** for the independent CR portion of the DEI-13 local gate at head `9b3ee72a142991b2403345a805d176232b63a7b4`. P1–P4 are Done, no new material finding was identified, and the latest change since cycle 3 affects only this report. This verdict does not establish the separate independent QA result or the parent’s post-run independence check, both required before DEI-14 admission. Hosted CI run `45894326373` executed zero steps and supplies no acceptance evidence. The earlier Recommendation below records the preclosure assessment; this Verdict is the current CR assessment.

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

- Cycle 2 reviewer role, host tool and version: Fresh independent CR subagent through Codex collaboration; host version not reported.
- Spawn mechanism: `collaboration.spawn_agent(task_name=dei13_cr_cycle2, fork_turns=none)` with a read-only task instruction; exact parent invocation not visible to this reviewer.
- Requested permissions and effective inventory: Read-only behavior requested. The host exposed shell access, a JavaScript runtime, write-capable tools and connectors. Only local reads, `git diff`, `git status`, hashing and clock calls were used. No file or remote write was invoked.
- Model: Exact model identifier not reported to this reviewer.
- Base and head: `3d55e668000b80d847de53f37d5518529d6de840` to `0d89d84c59ee8438d0d28a1d785b6935ad3b3beb`; `git status --short` showed only untracked `.github/workflows/local-gpu.yml`, outside the reviewed committed diff.
- Handed-over SHA-256: DEI-13 SPEC `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f`; DEI-2 PLAN `991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97f`. Both were independently confirmed from current bytes. Current WSL2 script SHA-256 `d06a1d06da553131d211623ac5626cd8bacb4a84a811458bfa60b71f71563ef4` matches the retained WSL2 records.
- Review period: 2026-11-26; exact start not host-reported, first explicit clock observation 22:09:38 UTC; last explicit clock observation 22:12:58 UTC.
- Post-run check and invocation record: Parent post-run check pending. No separate invocation record was supplied to this reviewer. Intermittent shell initialization errors prevented some shell calls; read-only JavaScript `git diff` and filesystem reads supplied the scoped diff and hashes.
- Assessed gate and verdict: DEI-13 local gate before DEI-14, **Not ready**.

- Cycle 3 reviewer role, host tool and version: Fresh independent CR subagent through Codex collaboration; host version not reported.
- Spawn mechanism: `collaboration.spawn_agent(task_name=dei13_cr_cycle3, fork_turns=none)` with a read-only task instruction; exact parent invocation is not visible to this reviewer.
- Requested permissions and effective inventory: Read-only behavior requested. The host exposed shell access, a JavaScript runtime, write-capable tools and connectors without a restricted read-only inventory. Only local reads, `git diff`, `git status`, hashing and clock calls were used; no file or remote write was invoked. Direct shell initialization failed for some reads, so read-only JavaScript filesystem and Git calls supplied the inputs.
- Model: Exact model identifier not reported to this reviewer.
- Base and head: `3d55e668000b80d847de53f37d5518529d6de840` to `0e03e1f6001ab68fd908cc533e9aba448e347158`. `git status --porcelain --untracked-files=all` showed only untracked `.github/workflows/local-gpu.yml`, outside the reviewed committed diff.
- Handed-over SHA-256: DEI-13 SPEC `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f`; DEI-2 PLAN `991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97f`. Both were independently confirmed from current bytes.
- Review period: 2026-11-26; start not host-reported, first explicit clock observation 22:25:02 UTC; last explicit clock observation 22:25:33 UTC.
- Post-run check and invocation record: Parent post-run check pending. No separate invocation record was supplied to this reviewer.
- Assessed gate and verdict: DEI-13 local gate before DEI-14, **Not ready** pending finding closure and the separate gate checks.

- Cycle 4 reviewer role, host tool and version: Fresh independent CR subagent through Codex collaboration; host version not reported.
- Spawn mechanism: Fresh subagent `/root/dei13_cr_cycle4` with a read-only task instruction; the exact parent invocation is not visible to this reviewer.
- Requested permissions and effective inventory: Read-only behavior requested. The host exposed shell access, JavaScript orchestration, write-capable tools and connectors without a restricted read-only inventory. This reviewer used local reads, `git diff`, `git status`, hashing and clock calls only; no file or remote write was invoked.
- Model: Exact model identifier not reported to this reviewer.
- Base and head: `3d55e668000b80d847de53f37d5518529d6de840` to `9b3ee72a142991b2403345a805d176232b63a7b4`. `git status --porcelain --untracked-files=all` showed only untracked `.github/workflows/local-gpu.yml`, outside the reviewed committed diff. The diff from cycle 3 head to this head changes only `docs/sdd/changes/DEI-2/REVIEW.md`.
- Handed-over SHA-256: DEI-13 SPEC `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f`; DEI-2 PLAN `991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97f`. Both were independently confirmed from current bytes. The WSL2 script, smoke script, development dataset and runtime stub hashes match the retained WSL2 records.
- Review period: 2026-11-26; start not host-reported, first explicit clock observation 22:32:30 UTC; last explicit clock observation 22:33:41 UTC.
- Post-run check and invocation record: Parent post-run check pending. No separate invocation record was supplied to this reviewer.
- Assessed gate and verdict: Independent CR portion of the DEI-13 local gate, **Ready**.

## Findings

- **P1 · Related · blocking**
  - New (reviewer, cycle 1): `scripts/local-checks/dei-13-rollback-wsl.sh:117–121`, high severity. With `set -e` at line 2, a failed candidate start or smoke exits directly through the cleanup trap at lines 54–59. The baseline pair starts only after `smoke candidate` succeeds. Thus the SPEC’s failed-new-image edge case does not restore or smoke the prior package; the retained WSL2 evidence records only the successful candidate path. Handle candidate failure explicitly, start and verify the known baseline even on that path, retain both outcomes, and run a controlled failure-path check.
  - Fixed (implementer, `64e5e89`): candidate failure now leads to a verified baseline pair; the injected failed-smoke run exited 1 and recorded `rollback_ok=true`.
  - Pass (reviewer, cycle 2, head `0d89d84c59ee8438d0d28a1d785b6935ad3b3beb`): `scripts/local-checks/dei-13-rollback-wsl.sh:129–151` starts and smokes the baseline pair even when candidate startup or smoke fails. `DEI-13-wsl-failure-probe.json` records an injected candidate smoke failure, exit 1 and `rollback_ok=true`; `DEI-13-wsl-rollback-after-candidate-failure-smoke.json` records an answered request and an abstention. The script hash in the retained record matches the reviewed script.
  - Done (implementer): CR cycle 2 Pass at head `0d89d84`.
- **P2 · Related · non-blocking**
  - New (reviewer, cycle 1): `scripts/local-checks/dei-13-rollback-wsl.sh:99–104`, medium severity. The smoke container receives the entire working copy as a read-only mount, including the ignored `.env`, although its script reads only `dei-13-package-smoke.py` and `evaluation/datasets/development.json`. This unnecessarily exposes local configuration and unrelated files to the fixture container. Mount only those required files or a minimal temporary input directory, then repeat the smoke.
  - Fixed (implementer, `64e5e89`): the smoke container now mounts only the smoke script and development questions; both normal and injected WSL2 runs passed baseline smoke.
  - Pass (reviewer, cycle 2, head `0d89d84c59ee8438d0d28a1d785b6935ad3b3beb`): `scripts/local-checks/dei-13-rollback-wsl.sh:109–113` mounts only the smoke script and development dataset into the WSL2 fixture container. The current script hash matches the normal and injected WSL2 records, and both retained baseline smoke records show answered and abstained outcomes. This Pass applies to the WSL2 script identified in P2; the separate PowerShell script is addressed in P3.
  - Done (implementer): CR cycle 2 Pass at head `0d89d84`.
- **P3 · Related · blocking**
  - New (reviewer, cycle 2): `scripts/local-checks/dei-13-rollback.ps1:61–65`, medium severity. This checked-in alternate host check still runs the fixture container with `-v "${repo}:/repo:ro"`. The same script reads the ignored `.env` at line 73, so the entire working copy, including local configuration, is exposed to the fixture despite its need for only the smoke script and development dataset. Narrow the two mounts as in the WSL2 script and verify the PowerShell check if it remains an executable DEI-13 path.
  - Fixed (implementer, `9300256`): the PowerShell path now delegates to the authoritative WSL2 checker and has no Docker mount of its own. After fixing Windows path conversion, normal and injected runs through the wrapper returned the expected 0 and 1 with baseline smoke successful.
  - Pass (reviewer, cycle 3, head `0e03e1f6001ab68fd908cc533e9aba448e347158`): `scripts/local-checks/dei-13-rollback.ps1:6–18` resolves the WSL2 script, invokes it with the optional failure injection and returns its exit code; it has no Docker invocation or repository mount. The delegated WSL2 script mounts only the smoke script and development dataset at lines 114–118. Fresh normal and injected WSL2 records match the current WSL2 script SHA-256 and report successful baseline smokes. Those JSON records identify the WSL2 invocation, not the optional PowerShell entry point; wrapper execution itself is not independently established by those records.
  - Done (implementer): CR cycle 3 Pass at head `0e03e1f`.
- **P4 · Related · blocking**
  - New (reviewer, cycle 2): `scripts/local-checks/dei-13-rollback-wsl.sh:126–128,159–181`, medium severity. The recorded `candidate_source_sha256` is calculated after the smokes from a selected live-file list. That list excludes `evaluation/datasets/development.json`, which supplies both questions, and `scripts/local-checks/dei-11-runtime-stub.py`, which runs as the private fixture. The record also gives no dirty-input digest for those files at execution time. A change to either input can change the observed result while leaving the recorded source digest unchanged, so the retained run does not establish the SPEC’s exact smoke input identity. Bind the dataset and runtime stub bytes to each run, retain a hash scope and worktree identity, and rerun the affected checks.
  - Fixed (implementer, `9300256`): both mounted inputs are included in `candidate_source_sha256`, have matching pre/post SHA-256 values, and were clean against HEAD in both new WSL2 records. The initial fix omitted these mounts; this revision closes that recorded gap for fresh review.
  - Pass (reviewer, cycle 3, head `0e03e1f6001ab68fd908cc533e9aba448e347158`): `scripts/local-checks/dei-13-rollback-wsl.sh:57–58,153–203` records pre/post hashes for the development dataset and runtime stub, includes both in the source scope, and records their clean status against HEAD. Both fresh WSL2 records report stable matching hashes and `mounted_inputs_clean_at_record=true`. I independently hashed the current 41-file scope and reproduced `candidate_source_sha256=6a90157fda4f942b9c084f1a36c5c98c4b28fdbdc4c587f6032d63cb0d3f2b76`. The script, smoke script, dataset and stub hashes also match the retained records. Changes after recorded head `9300256` affect evidence and review records, not these executable inputs.
  - Done (implementer): CR cycle 3 Pass at head `0e03e1f`.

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
  | AC-01 | Partial | Local gateway test selection and pinned fixture build/smoke are recorded; the required independent QA and completed CR finding lifecycle remain separate gate checks. Hosted CI executed no steps. |
  | AC-02 | Partial | Local application test selection and pinned fixture build/smoke are recorded; the required independent QA and completed CR finding lifecycle remain separate gate checks. Hosted CI executed no steps. |
  | AC-03 | Covered by reviewed local records | Normal and injected-failure WSL2 records identify the script and input hashes, distinct candidate and baseline API images, successful answer and abstention smokes, and successful rollback after candidate smoke failure. This review did not rerun the stateful check. |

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

**Not ready for the DEI-13 local gate or DEI-14.** Resolve P3 and P4, obtain fresh affected evidence and a new independent CR cycle, and verify the separate independent QA result and post-run checks. Keep hosted CI marked unexecuted.

## Cycles

- Cycle 1 · 2026-11-26 21:56 UTC · head `6c04107879d5dfa8ab1f8fa7fe3963d61564239b` · Not ready · P passed: 0 · P failed: 0 · P opened: P1, P2.
- Cycle 2 · 2026-11-26 22:12 UTC · head `0d89d84c59ee8438d0d28a1d785b6935ad3b3beb` · Not ready · P passed: P1, P2 · P failed: 0 · P opened: P3, P4.
- Cycle 3 · 2026-11-26 22:25 UTC · head `0e03e1f6001ab68fd908cc533e9aba448e347158` · Not ready pending finding closure and separate gate checks · P passed: P3, P4 · P failed: 0 · P opened: 0.
- Cycle 4 · 2026-11-26 22:33 UTC · head `9b3ee72a142991b2403345a805d176232b63a7b4` · Ready for independent CR portion · P passed: 0 · P failed: 0 · P opened: 0.
