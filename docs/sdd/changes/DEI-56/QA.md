# DEI-56: QA

## Verdict

**Pass with risks for the DEI-56 through DEI-62 consolidated local technical QA handoff.** All 22 member-qualified ACs have source and packaged evidence for the named local gate. The corrected original DEI-59 RED establishes a behavioral disconnect and cancellation failure before implementation. The two setup `TypeError` cases do not establish per-consumer or deadline RED. The unchanged test file passed later, a fresh regression passed, and a separate post-implementation observation supports the per-consumer and consumed-deadline behavior at the PLAN’s DEI-59 AC-01 scope.

The paired host receipt validates the earlier candidate-level QA and CR runs. P3 and P8 pass in this cycle; no new QA finding was identified. **The implementing host still must validate this returned report and the counterpart result, check their post-run records, and complete finding disposition before counting the paired handoff.** This reviewer cannot observe its own post-run check.

This is a local technical verdict. Hosted CI and real GKE integration were not observed. The package demonstrates local bearer, route and private-network controls; separate external Access identities and the real consumer’s 60-second margin remain cloud checks.

This publication view preserves the verdict and finding history. The [original cycle 4 report](https://github.com/kathesama/cdke-models-api-service/blob/0b9c6a0c179dd7630bb8b58483b92e11e4ad3949/docs/sdd/changes/DEI-56/QA.md) retains the historical execution tables and earlier risk sections.

## Reviewer identity

- **Role:** Independent QA reviewer in a user-provided fresh, read-only Codex review. The exact spawn command and host version were not provided, so spawn independence cannot be independently attested from this session.
- **Model and permissions:** Codex, GPT-6; exact runtime version unavailable. Effective filesystem access was read-only. No connector or remote-service operation was used.
- **Reviewed input:** Branch `feat/DEI-56-onprem-generation-gateway`; base and current `HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`; uncommitted working tree. Review combined `git diff` against the base with direct inspection of selected untracked files. The 64 paths in `.resume/review-package/QA/input.json` matched their SHA-256 values. The manifest SHA-256 is `efe655f096973d4190135638fa1606540194ff4cb76be08493a52ce6eb30d273`.
- **Frozen inputs:** PLAN SHA-256 `6d94546ace659ecbe06ea9b51284faa226ad8bda64920f212f3497dbe7d15e86`. The seven SPEC digests appear in Train Coverage below; their recorded bundle digest is `8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321`.
- **Review window:** 2026-11-30, approximately 00:50–00:54 UTC.
- **Post-run check:** The branch, `HEAD`, and short status were unchanged at the last read-only check. The implementing host must perform the required full post-run status and invocation-record check after receiving this report; its result is unavailable here.

**Cycle 2 reviewer identity**

- **Role and host:** User-designated fresh independent QA review in Codex, GPT-6. Host tool version and exact spawn mechanism were not exposed.
- **Permissions and tools:** Repository filesystem reported read-only. Read-only shell inspection through `functions.exec`/`exec_command` was used. The host did not supply a complete effective tool inventory or an invocation record; no remote-service tool was called.
- **Inputs:** Base and `HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`, uncommitted tracked diff plus selected untracked files. All **84/84** paths in the supplied `input.json` matched their SHA-256 values. Manifest SHA-256: `fce7d24550d80fe4f579f3a370570483d3361176811eb671a3f1e004fa6a590e`. The frozen PLAN and seven SPEC digests are recorded in Train Coverage.
- **Time:** Review start was not recorded by the host; final read-only identity check was at 2026-11-30 01:32 UTC.
- **Post-run limit:** Branch and `HEAD` matched the base at the final check, and all selected hashes still matched. A byte-for-byte comparison of the complete pre-run and post-run status and a host invocation-record audit are unavailable to this reviewer. The implementing host must complete that check before counting this QA cycle.
- **Verdict and gate:** **Fail**, DEI-56 through DEI-62 consolidated local handoff.

**Cycle 3 reviewer identity**

- **Role and host:** User-designated fresh independent QA review in Codex. Host version and spawn command were not exposed to this reviewer.
- **Permissions and tools:** The repository filesystem was read-only. I used read-only shell inspection and local hash calculations; no remote-service tool was called. A complete host-reported effective tool inventory and invocation record were not available here.
- **Inputs:** Base and `HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`, branch `feat/DEI-56-onprem-generation-gateway`, tracked diff against the base and selected untracked files. **106/106** selected paths matched `input.json`; its SHA-256 is `4666f292b4306d91a650bf6a4af50059ecb2252b62dedd00a61772e8224a9402`. The PLAN SHA-256 is `6d94546ace659ecbe06ea9b51284faa226ad8bda64920f212f3497dbe7d15e86`; all seven SPEC hashes matched the identities retained in Train Coverage.
- **Observation time:** Final selected-file, branch and `HEAD` check: 2026-11-30 02:08:17 UTC. The host did not provide a review-start timestamp.
- **Post-run limit:** The implementing host must compare full pre-run and post-run status, validate the invocation record, and check both paired results before counting this cycle. Those post-run results cannot be observed within this returned report.
- **Verdict and gate:** **Fail**, DEI-56 through DEI-62 consolidated local handoff.

**Cycle 4 reviewer identity**

- **Role and host:** User-designated fresh independent QA review in Codex, GPT-6. Exact host version and spawn command were not exposed.
- **Permissions and tools:** Effective repository filesystem was read-only. Read-only PowerShell and Python inspection used `functions.exec`/`exec_command`; no remote-service tool was called. The complete host tool inventory and invocation record are not available within this reviewer run.
- **Inputs:** Branch `feat/DEI-56-onprem-generation-gateway`; base and `HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`; uncommitted tracked diff plus selected untracked files. All **110/110** selected paths matched the supplied `input.json`; manifest SHA-256 `c4fe8128f3c78e0b8973c894b41b576efd3bca82812d164440a83aca994f272b`. The frozen PLAN and seven SPEC SHA-256 values remain those in Train Coverage. Recomputed smoke source digest `8df3148592dc6e2949eaeb85246dce0e473e24c7faaae5f1858925827cbf33da` and package digest `1d4c9bc86954cb1b0796f78bbbb640e2afda83051d5372444efbe89c76527d09` match the complete-profile receipts.
- **Time:** Review-start timestamp was not exposed; final selected-file, branch and `HEAD` read-only check was 2026-11-30 02:23:23 UTC.
- **Post-run limit:** The implementing host must validate this returned report, the full pre/post Git status, the invocation record and the counterpart result after both role-isolated reports return. This reviewer cannot observe its own post-run check. [Paired host check](evidence/DEI-61/reviews/paired-host-check.json#L1) records the earlier valid QA/CR finish pair without exposing counterpart findings.
- **Verdict and gate:** **Pass with risks**, DEI-56 through DEI-62 consolidated local technical QA handoff.

## AC coverage

| SPEC AC | Status | Evidence / input identity | Cycle |
|---|---|---|---|
| DEI-56 AC-01 | Covered | Boundary ADR (`docs/adr/hybrid-generation-boundary.md`), README and the four approved operation pairs establish the gateway, GKE and E5 responsibilities. | 4 |
| DEI-56 AC-02 | Covered | Extraction inventory (`docs/architecture/gateway-extraction-inventory.md`) records the source revision, path dispositions and isolation conditions. | 4 |
| DEI-56 AC-03 | Covered | PLAN (`docs/sdd/changes/DEI-56/PLAN.md`) separates stub and real-gateway gates; approval-and-scope (`docs/sdd/changes/DEI-56/evidence/approval-and-scope.md`) records the original approval event identity, approved bundle and preserved historical branch. The complete-profile Compose receipt records unchanged PostgreSQL state. Original chat was not independently opened in this read-only package review. | 4 |
| DEI-57 AC-01 | Covered | OpenAPI (`docs/contracts/openapi.yaml`), API source (`src/cdke/inference/api.py`), contract tests and the recorded contract run support the four operations and JSON identity contract. | 4 |
| DEI-57 AC-02 | Covered | API authentication (`src/cdke/inference/api.py`), route tests (`tests/contracts/test_inference_api.py`) and private Compose topology (`docs/sdd/changes/DEI-56/evidence/DEI-60/complete-profile/compose-smoke.json`) support the local bearer, early rejection and monitoring boundary. GKE handoff (`docs/operations/gke-handoff.md`) assigns distinct inference and monitoring Access identities; external Access enforcement is a future cloud observation, not a local result. | 4 |
| DEI-57 AC-03 | Covered | API validation (`src/cdke/inference/api.py`) and contract tests (`tests/contracts/test_inference_api.py`) cover stream rejection, body and budget limits, typed errors and early rejection without a runtime call. | 4 |
| DEI-57 AC-04 | Covered | Renderer (`scripts/local-checks/probe_gateway_context.py`) includes a citation marker, source ID, URL and text digest. The Qwen (`docs/sdd/changes/DEI-56/evidence/DEI-57/rechecked/qwen3-14b-awq.json`) and Gemma (`docs/sdd/changes/DEI-56/evidence/DEI-57/rechecked/gemma-3-12b-gptq-4b-128g.json`) receipts record 16 v0 and 16 v1 tokenizer checks per model, with the 192-token reserve; the handoff (`docs/operations/gke-handoff.md`) states the shared selection rule. See P6. | 4 |
| DEI-58 AC-01 | Covered | Manifest (`models/manifest.yaml`), offline verifier (`scripts/fetch_models.py`), earlier verification receipt (`docs/sdd/changes/DEI-56/evidence/DEI-58/verification.json`), and current rechecked model receipts (`docs/sdd/changes/DEI-56/evidence/DEI-58/rechecked/qwen3-14b-awq.json`) support pinned revisions and complete-file checks. External weights were not rehashed by this reviewer. | 4 |
| DEI-58 AC-02 | Covered | Runtime lock (`ops/runtime-lock.yaml`) and both rechecked model receipts record the RTX 5090, runtime image and software, parameters, kernel, text and model identity from sequential runs. | 4 |
| DEI-58 AC-03 | Covered | Versioned workload (`benchmarks/workload-json-v1.json`), method (`docs/sdd/changes/DEI-56/evidence/DEI-58/method.md`) and both rechecked benchmark receipts contain direct and gateway measurements with source hashes captured before and after execution. Historical streaming measurements remain separately attributed. See P7. | 4 |
| DEI-59 AC-01 | Covered | The original RED (`docs/sdd/changes/DEI-56/evidence/DEI-59/test-first-observation.json`) records disconnect cancellation failure at 00:16:01 UTC before the first implementation write at 00:17:08, with test SHA-256 `2c747384…48b275a8`. The two `TypeError` setup failures establish no behavioral RED. Unchanged-test GREEN (`docs/sdd/changes/DEI-56/evidence/DEI-59/test-chronology.json`) reports 4 passed; complete-profile regression (`docs/sdd/changes/DEI-56/evidence/DEI-61/complete-profile/local-smoke.json`) reports 37 passed. Consumed-deadline observation (`docs/sdd/changes/DEI-56/evidence/DEI-59/consumed-deadline.json`) separately shows same-bearer 429 before tokenization and a total 1 s budget spanning queue and generation with cancellation and released slots. Queue/API source (`src/cdke/inference/queue.py`) matches the selected hashes. See P8. | 4 |
| DEI-59 AC-02 | Covered | API (`src/cdke/inference/api.py`), telemetry, integration tests and the rechecked outage/recovery receipt support distinct liveness/readiness, metrics, typed failures and recovery. | 4 |
| DEI-59 AC-03 | Covered | Both rechecked calibration receipts (`docs/sdd/changes/DEI-56/evidence/DEI-59/rechecked/qwen3-14b-awq.json`) and Gemma receipt (`docs/sdd/changes/DEI-56/evidence/DEI-59/rechecked/gemma-3-12b-gptq-4b-128g.json`) record 16 waves per model, concurrency through ten, valid-response metrics, rejection, cancellation, VRAM and a controlled restart. Their execution-time source hashes match the selected source; capacity.env (`ops/compose/capacity.env`) versions the chosen limits. See P7. | 4 |
| DEI-60 AC-01 | Covered | Compose (`ops/compose/compose.yaml`), runtime lock (`ops/runtime-lock.yaml`) and the complete-profile receipt (`docs/sdd/changes/DEI-56/evidence/DEI-60/complete-profile/compose-smoke.json`) record two services, RTX 5090 selection, restart and health. | 4 |
| DEI-60 AC-02 | Covered | Compose, the loopback overlay and the complete-profile topology receipt support an internal runtime network, no default published ports, optional loopback binding and restricted mounts and permissions. | 4 |
| DEI-60 AC-03 | Covered | The complete-profile receipt records bearer rotation and unchanged database state; the ACL smoke (`docs/sdd/changes/DEI-56/evidence/DEI-61/functional-upgrade/acl-smoke.json`) and package checker (`scripts/local-checks/verify_local_package.py`) address external-file permissions and argv, environment and log checks. These are packaged observations, not a fresh host inspection by this reviewer. | 4 |
| DEI-61 AC-01 | Covered | Current smoke receipt (`docs/sdd/changes/DEI-56/evidence/DEI-61/complete-profile/local-smoke.json`) records 37 passed, runtime build, private stub smoke and image IDs. Its source digest `8df31485…827cbf33da` matches the selected source scope. Hosted CI is recorded as unrun. | 4 |
| DEI-61 AC-02 | Covered | Rollback receipt (`docs/sdd/changes/DEI-56/evidence/DEI-61/complete-profile/rollback.json`) records distinct prior and candidate image IDs, a manifest-mismatch startup failure, prior-image restoration, generation and candidate redeployment. Its package digest `1d4c9bc8…89c76527d09` matches the selected source; server.py (`src/cdke/inference/server.py`) implements the candidate check. | 4 |
| DEI-61 AC-03 | Covered | Paired host receipt (`docs/sdd/changes/DEI-56/evidence/DEI-61/reviews/paired-host-check.json`) records distinct QA and CR finish reports, matching approved bundle, read-only execution, unchanged worktree/index and no logged write events after the complete-profile receipts. This QA cycle assesses the candidate and dispositions within this role. The implementing host performs the live pair’s post-run validation, counterpart finding check and final handoff decision after both reports return; those future results are not claimed here. See P3. | 4 |
| DEI-62 AC-01 | Covered | Consumer fixture (`tests/contracts/test_consumer_fixture.py`), OpenAPI (`docs/contracts/openapi.yaml`) and the source-bound package test receipt cover bearer responses, model discovery, 429, timeout, outage, recovery and request IDs. | 4 |
| DEI-62 AC-02 | Covered | Local runbook (`docs/operations/gateway-local.md`), GKE handoff (`docs/operations/gke-handoff.md`) and the second-reader walkthrough (`docs/sdd/changes/DEI-56/evidence/DEI-62/runbook-walkthrough.md`) cover operating and identity steps. The runbook contains the corrected rollback-body rebuild and candidate image check; physical checks are in earlier receipts. | 4 |
| DEI-62 AC-03 | Covered | Handoff (`docs/operations/gke-handoff.md`) identifies the current candidate and runtime image IDs, local profile, recorded DEI-63 To Do status, and scheduled DEI-64 real-gateway 60-second margin check. The SPEC permits this handoff before the separately scheduled cloud checks. | 4 |

## Train Coverage

| Member | SPEC input identity | AC status | Member evidence | Tracker state | Remaining gate |
|---|---|---|---|---|---|
| DEI-56 | sha256:c7b9c15310bf95989af2423cfaebade03d078689f1833bfd60524c5a7e64d1de `docs/sdd/changes/DEI-56/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/approval-and-scope.md` | To Do (last Jira read-back) | Human review and merge |
| DEI-57 | sha256:9e7cd4ae5801421d26ab40b8d8021ef6becdd385e3b0cd03084b61f1bf9d7c5d `docs/sdd/changes/DEI-57/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-57/checks.md` | To Do (last Jira read-back) | Human review and merge |
| DEI-58 | sha256:8ed06ea9c1fceb8f9729da848e559bd060aed4f49ea48628834342c05abe0dc9 `docs/sdd/changes/DEI-58/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-58/method.md` | To Do (last Jira read-back) | Human review and merge |
| DEI-59 | sha256:0b3e77d452aea4ed198ea5f1f4411166a5c5675ed8ac79a79ef742675b197af1 `docs/sdd/changes/DEI-59/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-59/consumed-deadline.json` | To Do (last Jira read-back) | Human review and merge |
| DEI-60 | sha256:953a21d632f8c60996e173cb697865f43856447b1f796682bcf77993190ed1e2 `docs/sdd/changes/DEI-60/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-60/complete-profile/compose-smoke.json` | To Do (last Jira read-back) | Human review and merge |
| DEI-61 | sha256:404fa8ed8bf89a8e99e8ab40e7d9a64eb8647e3cde99a5ab99e675229d708cd3 `docs/sdd/changes/DEI-61/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-61/complete-profile/rollback.json` | To Do (last Jira read-back) | Human review and merge |
| DEI-62 | sha256:644c1fca63b29eac218b91290157d33be4952a6076f1f52ccd93b03e9cdc255a `docs/sdd/changes/DEI-62/SPEC.md` | Covered | `docs/sdd/changes/DEI-56/evidence/DEI-62/runbook-walkthrough.md` | To Do (last Jira read-back) | Human review and merge |

## Test Evidence

Codex ran 37 tests and measured 90% statement coverage for the gateway. The physical observations are linked from each affected AC row. The app test workflow was unobserved on the reviewed head and remains separate from the observed security check.

### Execution Evidence

| Command or named check | Outcome | Exit code or N/A | Observer | UTC timestamp | Revision or input digest |
|---|---|---|---|---|---|
| Local gateway pytest and Coverage.py run | Success (37 tests, 90% statement coverage) | 0 | Codex | 2026-11-30T12:56:27Z | sha256:bf8f6fc5bcd332cc60310a333a570ac825b1be6f870513e3a12ecfef382e0c2f `docs/sdd/changes/DEI-56/evidence/DEI-61/delivery-validation.json` |

### CI Evidence

| Workflow | Run | Revision | Outcome | Observer | UTC timestamp |
|---|---|---|---|---|---|
| GitGuardian Security Checks | 141862913137 | 0b9c6a0c179dd7630bb8b58483b92e11e4ad3949 (receipt sha256:bf8f6fc5bcd332cc60310a333a570ac825b1be6f870513e3a12ecfef382e0c2f `docs/sdd/changes/DEI-56/evidence/DEI-61/delivery-validation.json`) | Success (observed on 0b9c6a0c179dd7630bb8b58483b92e11e4ad3949) | Codex via GitHub Checks API | 2026-11-30T12:54:10Z |

## Risk Review

The following text records the earlier QA cycle. Use the latest verdict and coverage above for the current state.

The two operational risks at this gate are evidence provenance and upgrade coverage. Image IDs identify local artifacts, but the receipts do not establish which exact uncommitted source bytes produced them. The rollback restores the baseline after an empty-secret failure, but it does not exercise a changed gateway package. The local 45-second gateway budget and the cloud consumer’s 60-second end-to-end margin remain distinct; the real-path margin is a later cloud check.

## Complexity Review

The package uses the existing Python, FastAPI, Docker Compose, and vLLM surfaces. I found no supported reason to add a new abstraction or dependency for this gate. The rollback helper’s two image builds add apparent upgrade coverage without an upgraded payload; the simpler, stronger check is to identify a real candidate change and test that image. No `sdd-simplification:` marker was found in the reviewed change files, so a debt-harvest result was not triggered by a marker.

## Engineering Rule Packs

No engineering mini-pack is explicitly selected in the frozen PLAN; none was treated as active. The backend, TDD/evidence, review-independence, and PR-evidence standards apply to the API, runtime, packaging, and proof reviewed here.

## Design System Review

N/A. The selected change has no frontend or visual surface.

## Gaps

The following text records the earlier QA cycle. Use the latest verdict and coverage above for the current state.

Required for the **DEI-61 local package gate**: a source-bound command/result record, a real candidate-upgrade exercise, and independent code review with finding disposition. The earlier partial ACs need the specific verification noted in the coverage table. DEI-62 and real GKE integration remain separate later gates; they are not counted as DEI-61 test failures.

## Recommendation

The following text records the earlier QA cycle. Use the latest verdict and coverage above for the current state.

**Not ready for the named DEI-61 local package gate.** Preserve the current receipts, add the missing proof against a precisely identified candidate, then run a fresh QA cycle on the resulting inputs.

## Findings

- **P1 · Related · blocking**
  - New (reviewer, cycle 1): The DEI-61 receipts report outcomes and image IDs but omit exact executed commands, observer, and a digest binding the built gateway to the selected uncommitted source. See [local-smoke.json](evidence/DEI-61/local-smoke.json#L1), [rollback.json](evidence/DEI-61/rollback.json#L1), and [PLAN.md](PLAN.md#L50). The reported success cannot be tied conclusively to the 64 reviewed file bytes.
  - Fixed (author, current uncommitted candidate): Added the source-bound smoke and functional rollback receipts with exact commands and image identities.
  - Pass (reviewer, cycle 2, selected manifest `fce7d245…fa6a590e`): Recomputed the current smoke source digest `a1a44913…cc40be0` and package digest `93f1b96b…7f11cb`; both match the DEI-61 functional receipts. Those receipts now identify the commands or named smoke method, observer, outcome and images. This pass is confined to the recorded local checks.
  - Done (author): latest independent Pass, candidate digest `5a3798491466354683fc3d46d58bb34cd2b0471c71b5213a9c0e1066c7f00120`.

- **P2 · Related · blocking**
  - New (reviewer, cycle 1): The candidate and baseline are built from the same Dockerfile and source; only `CDKE_PACKAGE_REVISION` changes the image label. The injected failure replaces the secret with an empty file. This proves image switching and recovery from that configuration failure, but not a candidate package upgrade. See [verify_local_package.py](../../../../scripts/local-checks/verify_local_package.py#L136) and [Dockerfile](../../../../ops/gateway/Dockerfile#L3).
  - Fixed (author, current uncommitted candidate): Rehearsed an actual alias-enforcement upgrade, controlled failure, prior-image restore and candidate redeployment.
  - Pass (reviewer, cycle 2, selected manifest `fce7d245…fa6a590e`): [server.py](../../../../src/cdke/inference/server.py#L28) enforces the pinned alias. The [rollback receipt](evidence/DEI-61/functional-upgrade/rollback.json#L1) identifies distinct prior and candidate images, reports candidate startup failure with a mismatched alias, and records prior-image restoration, generation and candidate redeployment. The prior image ID also appears in the rechecked DEI-60 receipt.
  - Done (author): latest independent Pass, candidate digest `5a3798491466354683fc3d46d58bb34cd2b0471c71b5213a9c0e1066c7f00120`.

- **P3 · Related · blocking**
  - New (reviewer, cycle 1): DEI-61 AC-03 requires independent QA and CR at the candidate gate. No prior `QA.md` or `REVIEW.md` was present, and [SELF-REVIEW.md](SELF-REVIEW.md#L9) still says candidate assessment is pending. This returned QA report does not supply an independent CR or a completed finding loop.
  - Fixed (author, current uncommitted candidate): Recorded the separate first-round review host audits. The consolidated QA and CR attest this gate independently.
  - Fail (reviewer, cycle 2, selected manifest `fce7d245…fa6a590e`): The package audit receipts mark their earlier runs counted, but both selected consolidated audit receipts have `same_worktree_and_index: false` and `counted_for_independence: false`. The selected inputs contain no valid replacement consolidated CR report or completed finding disposition. This QA answer also requires the implementing host’s post-run check before it can count as an independent cycle. DEI-61 AC-03 remains Partial.
  - Fixed (author, current uncommitted candidate): Retained audit metadata for the two valid previous consolidated reviews. The final pair uses separate fresh read-only contexts and its disposition is checked by the author at handoff.
  - Fail (reviewer, cycle 3, selected manifest `4666f292…7224a9402`): The [QA closure audit](evidence/DEI-61/reviews/qa-closure-host-audit.json#L1) and [CR closure audit](evidence/DEI-61/reviews/cr-closure-host-audit.json#L1) attest earlier read-only runs. They predate the current complete-profile receipts and do not validate the final pair or its finding dispositions. The counterpart report is excluded by the review-independence standard. The implementing host’s final paired-result and post-run checks are still required before DEI-61 AC-03 can be Covered.
  - Fixed (author, current uncommitted candidate): The implementing host archived the two completed read-only review audits and paired-host-check.json records the original input, report and tool identities without revealing counterpart findings. Section Reviewer inputs assigns the live paired-result decision to the implementing host at handoff.
  - Pass (reviewer, cycle 4, selected manifest `c4fe8128…94f272b`): [paired-host-check.json](evidence/DEI-61/reviews/paired-host-check.json#L1) identifies distinct QA and CR finish invocations and reports with matching approved bundle, unchanged worktree/index and no logged writes. Both finish runs followed the complete-profile local receipts. The candidate package/source digests still match those receipts. The implementing host, not this isolated QA reviewer, checks the counterpart findings and this live report’s post-run status and invocation record after both reports return. No candidate-level independence defect remains in the evidence visible to this role.
  - Done (author): latest independent Pass, candidate digest `0d86d2c538f327966b255ae05b3b8c92db7b36e24711e52cb5d60abef9018b83`.

- **P4 · Related · blocking**
  - New (reviewer, cycle 1): DEI-58’s offline weight-verification assertion has a digest summary and method, but no retained execution record with command, result/exit, observer, and UTC for the six shard checks. See [artifacts.json](evidence/DEI-58/artifacts.json#L1), [method.md](evidence/DEI-58/method.md#L3), and [PLAN.md](PLAN.md#L41).
  - Fixed (author, current uncommitted candidate): Re-ran the six offline pinned shard checks with command, UTC, observer and input SHA-256 receipts.
  - Pass (reviewer, cycle 2, selected manifest `fce7d245…fa6a590e`): [verification.json](evidence/DEI-58/verification.json#L1) records two `--verify-only` invocations, exit 0, observer, UTC and matching manifest/verifier digests; its two and four shard counts align with the manifest and artifact summary. The reviewer did not rehash the external weights.
  - Done (author): latest independent Pass, candidate digest `5a3798491466354683fc3d46d58bb34cd2b0471c71b5213a9c0e1066c7f00120`.

- **P5 · Related · non-blocking**
  - New (reviewer, cycle 1): Planning/status prose is stale relative to the candidate. [PLAN.md](PLAN.md#L3) still says implementation approval is pending and later says the repository remains on `main`; [STATUS.md](STATUS.md#L3) still names DEI-60 as the current phase. The changelog records later approval and work. Reconcile the snapshot without rewriting the frozen acceptance contract or earlier changelog entries.
  - Fixed (author, current uncommitted candidate): Recorded the current execution phase and the approval receipt while retaining the frozen draft headers.
  - Pass (reviewer, cycle 2, selected manifest `fce7d245…fa6a590e`): [STATUS.md](STATUS.md#L3) now names DEI-62 final local review on the actual branch, and [approval-and-scope.md](evidence/approval-and-scope.md#L1) explains the frozen draft headers. The PLAN remains unchanged as the approved input.
  - Done (author): latest independent Pass, candidate digest `5a3798491466354683fc3d46d58bb34cd2b0471c71b5213a9c0e1066c7f00120`.

- **P6 · Related · blocking**
  - New (reviewer, cycle 2): DEI-57 AC-04 requires fully rendered development prompts **including citations**. [probe_gateway_context.py](../../../../scripts/local-checks/probe_gateway_context.py#L141) tokenizes a system prompt and `Question: … Evidence: {evidence}` with raw content only; `development_cases` discards source metadata at lines 45–50. The DEI-57 token counts therefore do not prove the required citation-bearing prompt budget. Recheck both pinned tokenizers with the actual development citation rendering and retain the matching receipt before treating this AC as Covered.
  - Fixed (author, current uncommitted candidate): Rendered the selected public record with citation marker, source ID, URL and text digest. Rechecked both model tokenizers with exact source identity.
  - Pass (reviewer, cycle 3, selected manifest `4666f292…7224a9402`): [probe_gateway_context.py](../../../../scripts/local-checks/probe_gateway_context.py#L45) now builds the citation-bearing evidence string, and [recheck_gpu_evidence.py](../../../../scripts/local-checks/recheck_gpu_evidence.py#L39) asserts its marker and checks the 192-token reserve. Both [Qwen](evidence/DEI-57/rechecked/qwen3-14b-awq.json#L1) and [Gemma](evidence/DEI-57/rechecked/gemma-3-12b-gptq-4b-128g.json#L1) receipts record 32 development prompt counts and matching selected source hashes. The reported maxima, 512 and 487, fit the recorded 4096 context with reserve.
  - Done (author): latest independent Pass, candidate digest `1a10679b7c75d4ecdfc452cc88b0f43c9fbbac340b1d140927e636b8c32c3cba`.

- **P7 · Related · blocking**
  - New (reviewer, cycle 2): The DEI-58 and DEI-59 GPU results are real local receipts, but their later [DEI-58 execution record](evidence/DEI-58/execution.json#L1) and [DEI-59 execution record](evidence/DEI-59/execution.json#L1) explicitly say gateway or launcher digests were reconstructed by reversing subsequent edits. The package does not retain an execution-time snapshot or original tool record that verifies those reconstructed bytes. Keep the measurements attributed to their earlier stage, and provide independently checkable input provenance or fresh measurements for the claimed exact-source comparison. DEI-58 AC-03 and DEI-59 AC-03 remain Partial.
  - Fixed (author, current uncommitted candidate): Repeated both direct/gateway benchmarks and both calibration matrices with a source manifest captured before launch and checked after execution.
  - Pass (reviewer, cycle 3, selected manifest `4666f292…7224a9402`): [recheck_gpu_evidence.py](../../../../scripts/local-checks/recheck_gpu_evidence.py#L19) fingerprints 12 inputs before each model run and rejects changes at the end. The [Qwen](evidence/DEI-58/rechecked/qwen3-14b-awq.json#L1) and [Gemma](evidence/DEI-58/rechecked/gemma-3-12b-gptq-4b-128g.json#L1) benchmark receipts and their DEI-59 calibration counterparts record execution times, exit 0 and matching input hashes. I compared those 12 hashes with the current selected source; all matched. These are fresh attributed local measurements, not a rerun by this reviewer.
  - Done (author): latest independent Pass, candidate digest `1a10679b7c75d4ecdfc452cc88b0f43c9fbbac340b1d140927e636b8f9992de1f3450559d9e51`.

- **P8 · Related · blocking**
  - New (reviewer, cycle 2): [test-first-observation.json](evidence/DEI-59/test-first-observation.json#L1) says a DEI-59 behavioral RED occurred before the edit, but records that claim at 01:19 UTC without the original execution timestamp or retained full result. [test-chronology.json](evidence/DEI-59/test-chronology.json#L1) is a later baseline replay; under the TDD standard, a retrospective replay does not establish original chronology. The later GREEN and regression receipt supports current behavior, while DEI-59 AC-01 remains Partial for test-first evidence.
  - Fixed (author, current uncommitted candidate): Retained the observed original RED stdout, invocation timestamp and first implementation edit timestamp. The chronological replay remains separate.
  - Fail (reviewer, cycle 3, selected manifest `4666f292…7224a9402`): The [original-result receipt](evidence/DEI-59/test-first-observation.json#L1) now records RED at 00:17:05 UTC, before the first implementation write at 00:17:32 UTC, and preserves the unchanged test digest. It shows behavioral readiness and disconnect failures, but `test_single_consumer_limit_and_waiter_cancellation` and `test_queue_timeout_and_total_deadline_are_bounded_independently` failed with unexpected-keyword `TypeError` before the per-consumer and deadline assertions ran. Those setup failures do not qualify as RED for the respective DEI-59 AC-01 behaviors under [TDD/evidence](../../../../.alisd/standards/tdd-evidence.md#L15). The later [replay](evidence/DEI-59/test-chronology.json#L1) and passing package test receipt cannot establish original chronology for them.
  - Fixed (author, current uncommitted candidate): Corrected the original event timestamps against the primary tool records and preserved the actual disconnect failure before the first implementation write. Added consumed-deadline.json with same-bearer overflow and the measured total budget spanning queueing and generation. The two earlier setup failures remain excluded as RED.
  - Pass (reviewer, cycle 4, selected manifest `c4fe8128…94f272b`): [test-first-observation.json](evidence/DEI-59/test-first-observation.json#L1) retains the original disconnect TimeoutError at 00:16:01 UTC before the 00:17:08 first implementation write, a meaningful RED for DEI-59 AC-01 cancellation/release. The unchanged test file digest appears in the [later GREEN](evidence/DEI-59/test-chronology.json#L1), with fresh [37-test regression](evidence/DEI-61/complete-profile/local-smoke.json#L1). The two original unexpected-keyword TypeErrors remain setup failures, not RED for per-consumer or deadline behavior. The [post-implementation consumed-deadline receipt](evidence/DEI-59/consumed-deadline.json#L1) separately reports three same-bearer 429 rejections before tokenization, 0.469–0.485 s queueing plus 0.531–0.547 s generation, total 1.015–1.032 s, typed 504, cancellation and zero remaining slots, with current API/queue hashes. This satisfies the PLAN’s RED/GREEN and error/capacity evidence at the DEI-59 AC-01 scope without attributing those later observations to the original RED.
  - Done (author): latest independent Pass, candidate digest `0d86d2c538f327966b255ae05b3b8c92db7b36e24711e52cb5d60abef9018b83`.

## Cycles

- Cycle 1 · 2026-11-30 00:54 UTC · base `9619752966f6389511ea3dc0616869a229aa6abd`, selected-input manifest `efe655f096973d4190135638fa1606540194ff4cb76be08493a52ce6eb30d273` · **Blocked**, DEI-61 local package · P passed 0 · P failed 0 · P opened 5.
- Cycle 2 · 2026-11-30 01:32 UTC · base/`HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`, 84 selected inputs, manifest `fce7d24550d80fe4f579f3a370570483d3361176811eb671a3f1e004fa6a590e` · **Fail**, DEI-56 through DEI-62 consolidated local handoff · P passed 4 · P failed 1 · P opened 3.
- Cycle 3 · 2026-11-30 02:08 UTC · base/`HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`, 106 selected inputs, manifest `4666f292b4306d91a650bf6a4af50059ecb2252b62dedd00a61772e8224a9402` · **Fail**, DEI-56 through DEI-62 consolidated local handoff · P passed 2 · P failed 2 · P opened 0.
- Cycle 4 · 2026-11-30 02:23 UTC · base/`HEAD` `9619752966f6389511ea3dc0616869a229aa6abd`, 110 selected inputs, manifest `c4fe8128f3c78e0b8973c894b41b576efd3bca82812d164440a83aca994f272b` · **Pass with risks**, DEI-56 through DEI-62 consolidated local technical QA handoff · P passed 2 · P failed 0 · P opened 0.
