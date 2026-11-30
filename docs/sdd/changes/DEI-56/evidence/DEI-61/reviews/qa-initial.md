# DEI-56: QA

## Verdict

**Blocked for the DEI-61 local package gate.** The package contains credible local test, GPU, Compose, and rollback receipts, but required DEI-61 evidence is incomplete. This verdict does not assess PR handoff, remote CI, or final train completion.

## Reviewer identity

- **Role:** Independent QA reviewer in a user-provided fresh, read-only Codex review. The exact spawn command and host version were not provided, so spawn independence cannot be independently attested from this session.
- **Model and permissions:** Codex, GPT-6; exact runtime version unavailable. Effective filesystem access was read-only. No connector or remote-service operation was used.
- **Reviewed input:** Branch `feat/DEI-56-onprem-generation-gateway`; base and current `HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`; uncommitted working tree. Review combined `git diff` against the base with direct inspection of selected untracked files. The 64 paths in `.resume/review-package/QA/input.json` matched their SHA-256 values. The manifest SHA-256 is `efe655f096973d4190135638fa1606540194ff4cb76be08493a52ce6eb30d273`.
- **Frozen inputs:** PLAN SHA-256 `6d94546ace659ecbe06ea9b51284faa226ad8bda64920f212f3497dbe7d15e86`. The seven SPEC digests appear in Train Coverage below; their recorded bundle digest is `8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321`.
- **Review window:** 2026-11-30, approximately 00:50–00:54 UTC.
- **Post-run check:** The branch, `HEAD`, and short status were unchanged at the last read-only check. The implementing host must perform the required full post-run status and invocation-record check after receiving this report; its result is unavailable here.

## AC coverage

“Covered” below means the selected source and packaged proof support that AC at this named local gate. It does not turn a prior receipt into a fresh test run by this reviewer.

| Member-qualified SPEC AC | Status | Evidence and limit | Cycle |
|---|---|---|---|
| DEI-56 AC-01 | Covered | `docs/adr/hybrid-generation-boundary.md:6-46`, README boundary change, and `evidence/DEI-57/checks.md:5-9`. | 1 |
| DEI-56 AC-02 | Covered | `docs/architecture/gateway-extraction-inventory.md:3-22` and path-level inventory; source revision and dispositions recorded. | 1 |
| DEI-56 AC-03 | Partial | Seven-member sequence and distinct stub/real handoffs are in `PLAN.md:14-26`. Approval is asserted in `CHANGELOG.md:17-20`, while PLAN and SPEC headers still say pending. Original approval and preservation checks were not independently supplied. | 1 |
| DEI-57 AC-01 | Covered | OpenAPI has the four operations; `src/cdke/inference/api.py:228-265` and the recorded 17 contract-test pass in `evidence/DEI-57/checks.md:14-22`. | 1 |
| DEI-57 AC-02 | Partial | Local bearer, route, and zero-runtime-call checks appear in `tests/contracts/test_inference_api.py` and `src/cdke/inference/api.py:196-226`. Separate GKE Access identities await the cloud boundary. | 1 |
| DEI-57 AC-03 | Covered | Bounded body, non-streaming validation, token budget, and typed errors in `src/cdke/inference/api.py:196-226,265-345`; relevant contract tests and recorded pass. | 1 |
| DEI-57 AC-04 | Partial | Two real-model context receipts and the common selection rule are in `evidence/DEI-57/`. Delivery and validation with the cloud consumer remain for DEI-62/integration. | 1 |
| DEI-58 AC-01 | Partial | `models/manifest.yaml` and `evidence/DEI-58/artifacts.json` record six shard digests; `method.md` describes offline verification. No command, exit, observer, and UTC receipt binds the asserted hash verification to this candidate. | 1 |
| DEI-58 AC-02 | Covered | Both model receipts in `evidence/DEI-58/` record RTX 5090, image, versions, kernels, parameters, and sequential valid runs. | 1 |
| DEI-58 AC-03 | Covered | Versioned workloads, `evidence/DEI-58/method.md`, and both result JSON files distinguish the new JSON workload from historical streaming measurements. | 1 |
| DEI-59 AC-01 | Partial | Queue implementation and integration tests cover saturation, waits, cancellation, and deadlines; 27 tests are reported. Exact RED/GREEN commands and matching source identity are not retained. | 1 |
| DEI-59 AC-02 | Covered | `src/cdke/inference/api.py:228-256,298-345`, integration tests, and the Gemma outage/recovery receipt support distinct readiness, metrics, and typed recovery. | 1 |
| DEI-59 AC-03 | Covered | Both `evidence/DEI-59/*capacity.json` files record 16 waves each, offered concurrency through ten, latency, status distribution, throughput, VRAM, and cancellation. `ops/compose/capacity.env` versions the selected limits. | 1 |
| DEI-60 AC-01 | Covered | `evidence/DEI-60/compose-smoke.json` records two services, RTX 5090 selection, restart, and health; `ops/compose/compose.yaml` and runbook provide the package and prerequisites. | 1 |
| DEI-60 AC-02 | Covered | Compose configuration and topology receipt support the private runtime network, zero default published ports, loopback-only optional gateway bind, read-only roots, and reduced permissions. | 1 |
| DEI-60 AC-03 | Partial | Rotation and unchanged database-container observation are recorded in the Compose receipt. Host secret-file policy and absence of credentials from all argv/log/image surfaces lack a complete observed check. | 1 |
| DEI-61 AC-01 | Partial | `evidence/DEI-61/local-smoke.json` reports 27 passed, successful stub smoke, and image IDs. It omits the executed commands, observer, and candidate source/input identity required by [PLAN.md](PLAN.md#L50). Hosted CI is correctly marked unrun. | 1 |
| DEI-61 AC-02 | Partial | `evidence/DEI-61/rollback.json` reports real-GPU HTTP 200, injected failure, restored image, and unchanged runtime. The “candidate” differs from baseline only by a build label, so an actual package upgrade is unproven. | 1 |
| DEI-61 AC-03 | Not Covered | This is the first returned QA report. No independent CR report or resolved-finding record was present; the consolidated train review follows DEI-62. | 1 |
| DEI-62 AC-01 | Not Covered | Consumer fixture and handoff verification are later work; they are absent from the selected package. | 1 |
| DEI-62 AC-02 | Not Covered | A local runbook exists, but its required second-reader walk-through and complete cloud handoff are not evidenced. | 1 |
| DEI-62 AC-03 | Not Covered | Exact final build/profile handoff and DEI-63 status are not present in the selected package. The real GKE deadline check remains a separate later trigger. | 1 |

## Train Coverage

| Member | SPEC SHA-256 | AC status | Member evidence | Tracker state | Remaining gate |
|---|---|---|---|---|---|
| DEI-56 | `c7b9c15310bf95989af2423cfaebade03d078689f1833bfd60524c5a7e64d1de` | 2 Covered, 1 Partial | ADR, inventory, plan, `DEI-57/checks.md` | To Do in sprint 548, per recorded status; no live tracker check | Approval/preservation trace |
| DEI-57 | `9e7cd4ae5801421d26ab40b8d8021ef6becdd385e3b0cd03084b61f1bf9d7c5d` | 2 Covered, 2 Partial | Contract tests, two model smokes, checks | Same recorded state | Cloud identity and handoff |
| DEI-58 | `8ed06ea9c1fceb8f9729da848e559bd060aed4f49ea48628834342c05abe0dc9` | 2 Covered, 1 Partial | Manifest, artifact summary, two benchmark receipts | Same recorded state | Hash-verification execution record |
| DEI-59 | `0b3e77d452aea4ed198ea5f1f4411166a5c5675ed8ac79a79ef742675b197af1` | 2 Covered, 1 Partial | Tests, capacity receipts, measured profile | Same recorded state | Test chronology/input identity |
| DEI-60 | `953a21d632f8c60996e173cb697865f43856447b1f796682bcf77993190ed1e2` | 2 Covered, 1 Partial | Compose source and smoke/rotation receipt | Same recorded state | Secret hygiene proof |
| DEI-61 | `404fa8ed8bf89a8e99e8ab40e7d9a64eb8647e3cde99a5ab99e675229d708cd3` | 2 Partial, 1 Not Covered | Local-smoke and rollback receipts | Same recorded state | Source-bound execution proof, genuine upgrade, CR |
| DEI-62 | `644c1fca63b29eac218b91290157d33be4952a6076f1f52ccd93b03e9cdc255a` | 3 Not Covered | No selected member evidence | Same recorded state | Handoff member and later consolidated review |

## Test Evidence

- **Unit/contract:** The package reports 17 contract tests at DEI-57 and 27 selected tests at DEI-61. I inspected the tests and receipts but did not rerun them.
- **Integration:** Admission, outage/recovery, deadline, and disconnect tests are present. DEI-59 receipts include real-GPU load waves and cancellation observations.
- **E2E/local package:** The package reports a private-network stub smoke and a Qwen RTX 5090 Compose/rollback smoke. No cloud E2E or hosted CI run is claimed.
- **Manual:** ADR, inventory, contract, Compose, and runbook were inspected. There is no UI surface, so design, visual, responsive, and accessibility checks are N/A.

### Execution Evidence

| Command or named check | Outcome | Exit code | Observer | UTC | Revision or input digest |
|---|---|---:|---|---|---|
| SHA-256 comparison of every `input.json` property with its selected file | 64/64 matched | 0 | This reviewer | 2026-11-30 00:53 UTC | Manifest SHA-256 `efe655f0…30d273` |
| `git diff --stat 9619752966f6389511ea3dc0616869a229aa6abd` plus `git status --short --branch`; direct inspection of selected untracked files | Tracked and untracked inputs identified; branch and `HEAD` unchanged at final check | 0 | This reviewer | 2026-11-30 00:54 UTC | Base above; 64-file manifest |
| DEI-57 contract run, as recorded in `evidence/DEI-57/checks.md` | 17 passed | 0, recorded | Author receipt | 2026-11-29 22:43 UTC | Frozen SPEC/PLAN bundle; candidate source digest absent |
| DEI-61 selected pytest, runtime build, and stub smoke, as recorded in `local-smoke.json` | 27 passed; build and stub exits reported as 0 | 0, recorded | Author receipt | 2026-11-30 00:49 UTC | Image IDs recorded; exact source digest and invocation absent |
| DEI-60 Compose and DEI-61 rollback, as recorded in their JSON receipts | Local Qwen generation, rotation, candidate failure, and restore reported | Partial exits recorded | Author receipts | 2026-11-30 00:49 UTC | Image IDs recorded; exact source digest absent |

### CI Evidence

| Workflow | Run | Revision | Outcome | Observer | UTC |
|---|---|---|---|---|---|
| Hosted CI | None supplied | N/A | Not observed; explicitly outside this local gate | Package receipt | 2026-11-30 00:49 |

## Risk Review

The two operational risks at this gate are evidence provenance and upgrade coverage. Image IDs identify local artifacts, but the receipts do not establish which exact uncommitted source bytes produced them. The rollback restores the baseline after an empty-secret failure, but it does not exercise a changed gateway package. The local 45-second gateway budget and the cloud consumer’s 60-second end-to-end margin remain distinct; the real-path margin is a later cloud check.

## Complexity Review

The package uses the existing Python, FastAPI, Docker Compose, and vLLM surfaces. I found no supported reason to add a new abstraction or dependency for this gate. The rollback helper’s two image builds add apparent upgrade coverage without an upgraded payload; the simpler, stronger check is to identify a real candidate change and test that image. No `sdd-simplification:` marker was found in the reviewed change files, so a debt-harvest result was not triggered by a marker.

## Engineering Rule Packs

No engineering mini-pack is explicitly selected in the frozen PLAN; none was treated as active. The backend, TDD/evidence, review-independence, and PR-evidence standards apply to the API, runtime, packaging, and proof reviewed here.

## Design System Review

N/A. The selected change has no frontend or visual surface.

## Gaps

Required for the **DEI-61 local package gate**: a source-bound command/result record, a real candidate-upgrade exercise, and independent code review with finding disposition. The earlier partial ACs need the specific verification noted in the coverage table. DEI-62 and real GKE integration remain separate later gates; they are not counted as DEI-61 test failures.

## Recommendation

**Not ready for the named DEI-61 local package gate.** Preserve the current receipts, add the missing proof against a precisely identified candidate, then run a fresh QA cycle on the resulting inputs.

## Findings

- **P1 · Related · blocking**
  - New (reviewer, cycle 1): The DEI-61 receipts report outcomes and image IDs but omit exact executed commands, observer, and a digest binding the built gateway to the selected uncommitted source. See [local-smoke.json](evidence/DEI-61/local-smoke.json#L1), [rollback.json](evidence/DEI-61/rollback.json#L1), and [PLAN.md](PLAN.md#L50). The reported success cannot be tied conclusively to the 64 reviewed file bytes.

- **P2 · Related · blocking**
  - New (reviewer, cycle 1): The candidate and baseline are built from the same Dockerfile and source; only `CDKE_PACKAGE_REVISION` changes the image label. The injected failure replaces the secret with an empty file. This proves image switching and recovery from that configuration failure, but not a candidate package upgrade. See [verify_local_package.py](../../../../scripts/local-checks/verify_local_package.py#L136) and [Dockerfile](../../../../ops/gateway/Dockerfile#L3).

- **P3 · Related · blocking**
  - New (reviewer, cycle 1): DEI-61 AC-03 requires independent QA and CR at the candidate gate. No prior `QA.md` or `REVIEW.md` was present, and [SELF-REVIEW.md](SELF-REVIEW.md#L9) still says candidate assessment is pending. This returned QA report does not supply an independent CR or a completed finding loop.

- **P4 · Related · blocking**
  - New (reviewer, cycle 1): DEI-58’s offline weight-verification assertion has a digest summary and method, but no retained execution record with command, result/exit, observer, and UTC for the six shard checks. See [artifacts.json](evidence/DEI-58/artifacts.json#L1), [method.md](evidence/DEI-58/method.md#L3), and [PLAN.md](PLAN.md#L41).

- **P5 · Related · non-blocking**
  - New (reviewer, cycle 1): Planning/status prose is stale relative to the candidate. [PLAN.md](PLAN.md#L3) still says implementation approval is pending and later says the repository remains on `main`; [STATUS.md](STATUS.md#L3) still names DEI-60 as the current phase. The changelog records later approval and work. Reconcile the snapshot without rewriting the frozen acceptance contract or earlier changelog entries.

## Cycles

- Cycle 1 · 2026-11-30 00:54 UTC · base `9619752966f6389511ea3dc0616869a229aa6abd`, selected-input manifest `efe655f096973d4190135638fa1606540194ff4cb76be08493a52ce6eb30d273` · **Blocked**, DEI-61 local package · P passed 0 · P failed 0 · P opened 5.
