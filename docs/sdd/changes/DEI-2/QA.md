# DEI-13: QA

## Verdict

**Fail** for the DEI-13 local gate at head `6c04107879d5dfa8ab1f8fa7fe3963d61564239b`. The recorded local tests and fixture image smokes passed. The WSL2 script does not restore the baseline when the candidate smoke fails, an edge case required by the SPEC. Independent CR remains pending.

## Reviewer identity

- Role: independent QA reviewer in a fresh Codex subagent context; cycle 1.
- Host and spawn: Codex collaboration subagent `/root/dei13_qa_default`; host tool version and exact spawn definition were not exposed.
- Permissions: read-only requested by the implementing agent. The host did not report a restricted effective tool inventory; write-capable tools were available. I used filesystem reads and `git diff`/`git status` only. The implementing agent must perform the required post-run check.
- Model: GPT-6 family per host instruction; exact model identifier not exposed.
- Base/head: `3d55e668000b80d847de53f37d5518529d6de840` / `6c04107879d5dfa8ab1f8fa7fe3963d61564239b`.
- SPEC SHA-256: `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f`.
- PLAN SHA-256: `991e9a5ae405328533fefb0e642d18cf9f109be73af52cba8f5bbf4453966d97f`.
- Review end: 2026-11-26T21:57:45Z. Start time was not exposed by the host.
- Invocation record: not exposed to reviewer. Post-run check: pending with implementing agent.
- Scope: DEI-13 local gate and eligibility to start DEI-14. I did not read the CR report.

## AC coverage

| SPEC AC | Status | Evidence / input identity | Cycle |
|---|---|---|---|
| DEI-13 AC-01 | Partial | `DEI-13-local-gate.json`: 27 gateway tests passed, exit 0; pinned-base fixture image `sha256:f4d7f0db…a1e385` built and smoked, exits 0. Recorded at head `97b5e882…` plus dirty-input digest `87bf3001…`; relevant test and image source did not change through reviewed head. Independent CR and post-run QA verification remain pending. | 1 |
| DEI-13 AC-02 | Partial | `DEI-13-local-gate.json`: 71 application tests passed, exit 0; pinned-base fixture image `sha256:4b2c3804…1a34` built and smoked, exits 0. Same input qualification and pending reviews as AC-01. | 1 |
| DEI-13 AC-03 | Partial | `DEI-13-wsl-package-rollback.json` and paired smokes show a successful candidate-to-baseline fixture sequence in Ubuntu WSL2 at head `53e6e975…`. Current source digest matches its recorded `49f2dc53…`, but that digest excludes the rollback and smoke scripts. The required failed-candidate rollback path is absent. | 1 |

## Train Coverage

| Member | SPEC input identity | AC status | Member evidence | Tracker state | Remaining gate |
|---|---|---|---|---|---|
| DEI-13 | SHA-256 `7009594790b25c96b8ccb096f68ffd2b97f4e48e5161b9d1938125d41719747f` | Three Partial | Local-gate, hosted-CI and WSL2 rollback JSON records; reviewed scripts and workflow | In Progress per recorded read-back; not independently queried | Repair and observe failed-candidate rollback; bind executed script and command to evidence; fresh QA and separate CR |
| DEI-14 | Future member, outside this QA scope | Not assessed | No DEI-14 execution reviewed | To Do per train record | DEI-13 local gate first |

## Test Evidence

- Unit and integration: The recorded gateway selection passed 27 tests; the application selection passed 71. I did not rerun tests because this review was read-only and the tests may write repository state.
- Package smoke: Both fixture images built and ran with `--network none`, exit 0. The Dockerfile uses a base image digest and copies only `src/cdke` and the fixture smoke script.
- WSL2 runtime: Candidate and baseline each returned an answer with one citation for development D01 and abstained for D17. This exercised the successful switch only, using a delayed fixture runtime.
- UI, accessibility and visual checks: N/A; this change has no UI surface.

### Execution Evidence

| Command or named check | Outcome | Exit code or N/A | Observer | UTC timestamp | Revision or input digest |
|---|---|---|---|---|---|
| `PYTHONPATH=src python -m pytest -q tests/contracts tests/integration/test_gateway_queue.py tests/integration/test_backend_failure.py` | 27 passed, retained record | 0 | Codex | 2026-11-26T21:47:46Z | Head `97b5e882…`; uncommitted diff SHA-256 `87bf3001…` |
| `PYTHONPATH=src python -m pytest -q tests/unit tests/api tests/integration --ignore=tests/integration/test_persistence.py evaluation/datasets/test_build_dei36.py` | 71 passed, retained record | 0 | Codex | 2026-11-26T21:47:44Z | Same identity |
| `docker build -q -f ops/ci/Dockerfile --build-arg PROFILE=gateway -t cdke-ci-gateway:0.1.0 .`; `docker run --rm --network none cdke-ci-gateway:0.1.0 gateway` | Build and smoke passed; image ID recorded | 0 / 0 | Codex | Aggregate record 2026-11-26T21:48:44Z | Same identity |
| `docker build -q -f ops/ci/Dockerfile --build-arg PROFILE=api -t cdke-ci-api:0.1.0 .`; `docker run --rm --network none cdke-ci-api:0.1.0 api` | Build and smoke passed; image ID recorded | 0 / 0 | Codex | Aggregate record 2026-11-26T21:48:44Z | Same identity |
| WSL2 rollback invocation | Successful candidate and baseline smoke records exist; exact executed command and exit code are absent from the retained record | N/A | Codex | 2026-11-26T20:59:10Z to 20:59:31Z | Head `53e6e975…`; source digest `49f2dc53…`, excluding scripts |

### CI Evidence

| Workflow | Run | Revision | Outcome | Observer | UTC timestamp |
|---|---|---|---|---|---|
| `local-ci.yml` | GitHub run `45894326373` | `53e6e975ed0bacb1cf3dd366b32f9be32128dcd9` | Failed before runner allocation; both jobs executed zero steps. No CI test evidence. | Codex provider observation retained in `DEI-13-hosted-ci.json` | 2026-11-26T20:55:45Z |

The current workflow is manual dispatch only. Its trigger changed after the local runs; the local test selections and fixture image sources did not.

## Risk Review

- **Rollback failure path:** `set -e` exits at a failed `smoke candidate`; the `EXIT` trap removes the candidate containers and network. The baseline start occurs later, so it is skipped. Impact: the SPEC’s failed-smoke recovery behavior is unproven and the check leaves no baseline test pair running. Mitigation: handle candidate smoke failure by starting and verifying the known baseline, preserve failure evidence, then return a failure exit.
- **Input provenance:** The WSL2 record names an earlier HEAD and hashes 37 application/package files, but excludes the rollback wrapper and smoke script. Impact: it does not prove the exact executable check bytes used. Mitigation: hash those scripts and record the exact invocation and exit code in a fresh run.
- **Mutable image tags:** The wrapper inspects image IDs, then starts containers by tags. A tag change between those operations could run bytes different from the recorded IDs. Mitigation: start by inspected immutable image IDs.
- **Secrets and isolation:** The fixture CI Dockerfile has a narrow copy list and no-network smoke runs. The WSL2 script mounts external secrets read-only. I found no secret values in the reviewed evidence.

## Complexity Review

- Status: No unnecessary abstraction found in the DEI-13 fixture packaging.
- Findings: The rollback failure branch can be handled within the existing wrapper.
- Debt markers: No `sdd-simplification:` marker found in the reviewed DEI-13 implementation files; no debt harvest triggered by this scope.

## Engineering Rule Packs

- Selected: No exact engineering pack or obligation ID was identified for this member in the reviewed PLAN or evidence.
- Backend lens: Applicable because the change packages and checks gateway/API services. No public API contract change was introduced by the DEI-13 diff.
- Validation gap: Failure-path execution and exact WSL2 script identity remain required.

## Design System Review

- Status: N/A.
- Evidence: No visual design, component or frontend file changed for this gate.
- Gaps: None in this lens.

## Gaps

- Missing test: A controlled failed-candidate smoke proving baseline restoration.
- Missing evidence: Exact WSL2 command, exit code, and digest of the executed rollback and smoke scripts.
- Partial ACs: AC-01 and AC-02 await completed independent QA and separate CR; AC-03 also has the findings below.
- Follow-up: Reassess DEI-13 after fixes and fresh observations. DEI-14 must wait for the local DEI-13 gate.

## Recommendation

**Not ready for the DEI-13 local gate or DEI-14.** The hosted run is correctly disclosed as unexecuted and is not the blocker under the approved no-budget amendment.

## Findings

- **P1 · Related · blocking**
  - New (reviewer, cycle 1): In `scripts/local-checks/dei-13-rollback-wsl.sh:118-120`, a failed candidate smoke exits under `set -e` before the baseline `start_pair`. The `EXIT` trap at line 59 only removes temporary resources. This does not meet the SPEC’s “new image smoke fails” rollback case.
  - Fixed (implementer, `64e5e89`): candidate failure is handled explicitly; a controlled failed-smoke run returned exit 1 after the baseline started and passed the answer/abstention smoke.
- **P2 · Related · blocking**
  - New (reviewer, cycle 1): `DEI-13-wsl-package-rollback.json` records HEAD `53e6e975…` and a source digest, while `scripts/local-checks/dei-13-rollback-wsl.sh:135-145` constructs that digest without the rollback wrapper or `dei-13-package-smoke.py`. The wrapper was added to the committed tree after that HEAD. The retained record also lacks the exact executed WSL2 command and exit code, so AC-03’s exact code/input identity is incomplete.
  - Fixed (implementer, `64e5e89`): both scripts are included in the source digest and recorded individually; normal and injected WSL2 records contain invocation, exit code and head `64e5e89`.
- **P3 · Related · blocking**
  - New (reviewer, cycle 1): `scripts/local-checks/dei-13-rollback-wsl.sh:46-49,73-91,116-120` inspects immutable image IDs but starts candidate and baseline containers by mutable tags. The recorded IDs therefore do not bind the bytes actually started if a tag changes between inspection and launch, contrary to AC-03’s pinned-digest package requirement.
  - Fixed (implementer, `64e5e89`): the candidate and baseline pairs now start by the inspected immutable image IDs; both fresh records retain those IDs.

## Cycles

- Cycle 1 · 2026-11-26T21:57:45Z · head `6c04107879d5dfa8ab1f8fa7fe3963d61564239b` · Fail · P passed 0 · P failed 0 · P opened 3.
