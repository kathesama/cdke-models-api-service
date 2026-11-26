# DEI-2: local CDKE train implementation plan

Status: executor amendment proposed 2026-11-26; renewed approval pending for changed inputs.
Canonical acceptance contracts: the thirteen member SPECs in this repository.
Source: Jira DEI-2, thirteen stories and forty subtasks read on 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Baseline and protected work

- Primary repository: `cdke-models-api-service`. Before planning it was on `main` at `3d55e668000b80d847de53f37d5518529d6de840`, two local commits ahead of `origin/main`. Recheck before branch work. Preserve all live and untracked work.
- The repository had README and Alexandria installation but no service implementation. The current SPECs, train record and this PLAN are planning artifacts, not runtime results.
- The planning host has Python 3.12.10, pytest 8.3.4, Docker Compose v5.7.1 and a local NVIDIA GPU inventory. Codex executes on the actual Windows host and must verify the RTX 5090, VRAM and WSL2 GPU access before any hardware result claim.
- Keep model weights, credentials and container state outside Git and images. Use `MODEL_STORE_DIR` and a separate configured persistence root. Do not record the private credential file path.
- Managed `.alisd/`, skill exposures, Git internals and the separate UNLu repository are protected from this local implementation scope.

## Ordered members and child work

Each member owns one editable SPEC. Child descriptions are planning inputs; their behavior maps to member ACs. Before member 1 implementation, execute the preflight in order: DEI-21 and DEI-27 prepare all thirteen SPECs and this common PLAN for human approval; after approval, DEI-36 seals the disjoint development/final question sets and rubric. DEI-36 is an early input owned by DEI-9, whose final evaluation remains member 12. Its early completion does not complete DEI-9 or permit use of final answers. DEI-16 remains a nonblocking teacher follow-up unless the teacher explicitly rejects the selected model sizes.

| Order | Member SPEC | Child items | Local gate |
|---|---|---|---|
| 1 | [DEI-3](../DEI-3/SPEC.md) | DEI-16, DEI-17 | ADR and stage boundary reviewed |
| 2 | [DEI-4](../DEI-4/SPEC.md) | DEI-18, DEI-19, DEI-20 | Internal contract and failure spike observed |
| 3 | [DEI-10](../DEI-10/SPEC.md) | DEI-41, DEI-42, DEI-43, DEI-44 | Persistent local stack and restore observed |
| 4 | [DEI-5](../DEI-5/SPEC.md) | DEI-21, DEI-22, DEI-23, DEI-24, DEI-25, DEI-26, DEI-40 | Gateway and selected models characterized |
| 5 | [DEI-7](../DEI-7/SPEC.md) | DEI-31, DEI-32, DEI-33; cross-story input DEI-36 | CKAN v0/v1 and enrichment validated |
| 6 | [DEI-8](../DEI-8/SPEC.md) | DEI-34, DEI-35 | Hybrid retrieval and sufficiency validated |
| 7 | [DEI-6](../DEI-6/SPEC.md) | DEI-27, DEI-28, DEI-29, DEI-30 | One-pass CDKE API validated |
| 8 | [DEI-12](../DEI-12/SPEC.md) | DEI-47, DEI-48 | Telemetry and alerts observed |
| 9 | [DEI-11](../DEI-11/SPEC.md) | DEI-45, DEI-46 | Admission and saturation observed |
| 10 | [DEI-13](../DEI-13/SPEC.md) | DEI-49, DEI-50, DEI-51 | Local fixture checks, WSL2 rollback and independent QA/CR observed |
| 11 | [DEI-14](../DEI-14/SPEC.md) | DEI-52, DEI-53 | Twelve local load cells recorded |
| 12 | [DEI-9](../DEI-9/SPEC.md) | DEI-36, DEI-37, DEI-38, DEI-39 | Four valid final evaluation cells recorded |
| 13 | [DEI-15](../DEI-15/SPEC.md) | DEI-54, DEI-55 | Local cloud handoff reviewed |

## Dependency sequence

1. Preflight before any member code/config: DEI-21 and DEI-27 produce the thirteen SPECs and common PLAN and secure human approval. Then DEI-36 prepares 24 development questions (16 answerable, 8 absent) and seals 25 disjoint final questions (20 answerable, 5 absent) plus truth sources, rubric and abstention rule. Record version and hash; the evaluator cannot reveal final answers to implementation/calibration. Preserve DEI-9 as member 12.
2. Resolve DEI-3 local boundaries. In DEI-4, prove Codex's direct access to the actual Windows/WSL2 host and RTX 5090 (DEI-4 AC-05) before API-to-gateway runtime checks with a minimal stub. A material transport or execution-channel change revises affected SPECs and this PLAN before dependent implementation.
3. Implement DEI-10 external state and PostgreSQL/pgvector before indexing. Package the lightweight DEI-4 API/gateway stubs in Compose, verify one reverse-proxy entrypoint for 1/2/3 stub API instances, and probe GPU passthrough without requiring the DEI-5 gateway image. Inventory the actual RTX 5090, VRAM, Windows driver, WSL2 distribution/kernel and CUDA runtime/toolkit. Check backup and restore. DEI-5 AC-06 replaces the stub and validates real gateway serving.
4. Before DEI-23, pin exact model revisions/digests and the validated WSL2, vLLM, PyTorch, CUDA/driver and quantization versions in a reproducible manifest. Benchmark Qwen3 14B-AWQ and Gemma 3 12B sequentially with vLLM direct on the RTX 5090. Target native vLLM-compatible 4-bit checkpoints, not GGUF or llama.cpp: AWQ for Qwen and a vetted 4-bit method for Gemma. The [PyTorch Gemma 3 12B AWQ-INT4 checkpoint](https://huggingface.co/pytorch/gemma-3-12b-it-AWQ-INT4/blob/main/README.md) is a candidate to review, not a pinned or RTX 5090-validated choice. Use one versioned fixed workload with warmup and repeated runs at one and two concurrent requests; record actual token counts, time to first token, decode output tokens per second, p50/p95 latency, effective kernel, quantization, activation/KV dtype and VRAM. Do not fall back silently to Gemma bf16; if no 4-bit path works, return to SPEC/PLAN approval before changing precision or runtime. Then serve through the DEI-5 gateway (DEI-24), compare its timing and token rate with direct vLLM, implement DEI-7 corpus/enrichment and DEI-8 fixed retrieval, and integrate in DEI-6. No final question may drive v1 or calibration; no reranking is in this baseline.
5. Add DEI-12 local observability, DEI-11 admission, DEI-13 CI/package and DEI-14 load before DEI-9 freezes and executes the four comparison cells. On development responses, pilot two blinded agent judges in one initial scored pass and at most two revision-and-repilot cycles, for three scored pilots maximum. Record each version, paired scores, disagreements and quadratic-weighted kappa. Freeze judge identities, instructions, ordinal score scale, weights, aggregation and agreement method only if the predeclared 0.61 threshold is reached; otherwise stop before final scoring and seek a reviewed methodology change. Both judges score every valid final response independently. Complete DEI-15 handoff last.
6. Keep Qwen3 14B-AWQ and Gemma 3 12B as the selected models. Record actual device, quantization, revision, digest, runtime, memory and latency. If the teacher explicitly rejects these sizes, propose Qwen3 4B and Gemma 3 4B, revise and approve the affected SPEC/PLAN, and rerun comparable measurements. No silent model substitution.
7. UNLu cloud is excluded. Its GKE connection, PVC, Cloud Storage, Workload Identity, KEDA, OIDC, cloud load matrix and final PDF require new stories and a separate approved plan.

## Implementation and validation mapping

The paths below are proposed destinations; README.md already exists. A behavior-specific RED must precede each executable change, followed by the unchanged test at GREEN and fresh regression. Missing imports, host access or setup are not RED. Document-only criteria use named review. All observations are pending.

| Qualified AC | Child mapping | Planned destination | Planned check |
|---|---|---|---|
| DEI-3 AC-01 | DEI-17 | docs/adr/local-cdke.md | architecture review (review_check) |
| DEI-3 AC-02 | DEI-17 | docs/architecture/local-cdke.md; README.md | diagram and scope review (review_check) |
| DEI-3 AC-03 | DEI-16, DEI-17 | docs/adr/local-cdke.md | teacher-size contingency review (review_check) |
| DEI-4 AC-01 | DEI-18 | docs/contracts/inference-api.md | Windows/WSL2 transport decision review (review_check) |
| DEI-4 AC-02 | DEI-19 | tests/integration/test_transport.py | authenticated cross-boundary local request (runtime_check) |
| DEI-4 AC-03 | DEI-19 | tests/integration/test_transport.py | negative identity and reachability (runtime_check) |
| DEI-4 AC-04 | DEI-20 | tests/integration/test_transport.py | outage and recovery (runtime_check) |
| DEI-4 AC-05 | DEI-19 | scripts/local-checks/probe-host.sh; tests/local/test_host_probe.py | Codex host/WSL2/GPU/Docker access, exact input identity and wrong-context rejection (runtime_check) |
| DEI-10 AC-01 | DEI-41 | docs/operations/local-resources.md | RTX 5090, WSL2, driver/CUDA and external-state review (review_check) |
| DEI-10 AC-02 | DEI-42, DEI-43 | ops/compose/compose.yaml; db/migrations/; tests/integration/test_persistence.py | backup and restore (runtime_check) |
| DEI-10 AC-03 | DEI-43 | ops/compose/compose.yaml; ops/proxy/; scripts/local-checks/dei-10-ac-03.sh; tests/integration/test_stack.py | DEI-4 stub routing, Compose health, GPU passthrough probe and restart (runtime_check) |
| DEI-10 AC-04 | DEI-44 | src/cdke/config.py; tests/security/test_secrets.py | negative secret and image check (runtime_check) |
| DEI-5 AC-01 | DEI-22 | src/cdke/inference/api.py; tests/contracts/test_inference_api.py | generation contract test (automated_test) |
| DEI-5 AC-02 | DEI-40 | models/manifest.yaml; ops/runtime-lock.yaml; scripts/fetch_models.py | license, revision, hash and WSL2 runtime lock review (manual_check) |
| DEI-5 AC-03 | DEI-23 | scripts/benchmark_vllm.py; scripts/local-checks/dei-5-ac-03.sh; tests/hardware/test_gpu_models.py | sequential 4-bit direct-vLLM token-rate and latency benchmark on RTX 5090 (runtime_check) |
| DEI-5 AC-04 | DEI-25 | src/cdke/inference/embeddings.py; tests/contracts/test_embedding_api.py | embedding profile contract test (automated_test) |
| DEI-5 AC-05 | DEI-26 | src/cdke/inference/queue.py; tests/integration/test_gateway_queue.py | queue saturation and restart (runtime_check) |
| DEI-5 AC-06 | DEI-24 | src/cdke/inference/runtime.py; scripts/local-checks/dei-5-ac-06.sh; tests/hardware/test_gateway_models.py | sequential generation and direct-vLLM versus gateway timing comparison (runtime_check) |
| DEI-7 AC-01 | DEI-31 | docs/data/ckan-source-inventory.md; corpus/manifests/ | source provenance review (review_check) |
| DEI-7 AC-02 | DEI-32 | src/cdke/corpus/ckan.py; src/cdke/corpus/index.py; tests/unit/test_corpus.py | read-only, dedup and version tests (automated_test) |
| DEI-7 AC-03 | DEI-33 | src/cdke/corpus/enrichment.py; tests/integration/test_enrichment.py | gap and idempotency tests (automated_test) |
| DEI-7 AC-04 | DEI-36 | evaluation/datasets/development.json; evaluation/datasets/final.json | dataset separation review (review_check) |
| DEI-8 AC-01 | DEI-34 | src/cdke/retrieval/hybrid.py; src/cdke/retrieval/embeddings.py; tests/integration/test_hybrid_retrieval.py | pinned E5 protocol, RRF and source-rank test (automated_test) |
| DEI-8 AC-02 | DEI-35 | src/cdke/retrieval/sufficiency.py; tests/unit/test_sufficiency.py | threshold and error separation (automated_test) |
| DEI-8 AC-03 | DEI-35 | src/cdke/retrieval/citations.py; tests/unit/test_citations.py | citation-source integrity (automated_test) |
| DEI-6 AC-01 | DEI-28 | src/cdke/api/main.py; tests/api/test_predict.py | endpoint contract test (automated_test) |
| DEI-6 AC-02 | DEI-29 | src/cdke/orchestration/flow.py; tests/unit/test_cdke_flow.py | one-reevaluation test (automated_test) |
| DEI-6 AC-03 | DEI-30 | src/cdke/orchestration/answer.py; tests/api/test_abstention.py | citation, abstention and infra-error test (automated_test) |
| DEI-6 AC-04 | DEI-30 | src/cdke/gateway/client.py; tests/integration/test_backend_failure.py | timeout and circuit breaker (automated_test) |
| DEI-12 AC-01 | DEI-47 | src/cdke/telemetry.py; tests/unit/test_telemetry.py | correlation and secret-redaction test (automated_test) |
| DEI-12 AC-02 | DEI-47 | ops/observability/; tests/integration/test_metrics.py | local scrape and panel check (runtime_check) |
| DEI-12 AC-03 | DEI-48 | ops/observability/alerts.yaml; tests/integration/test_alerts.py | controlled alert fire and clear (runtime_check) |
| DEI-11 AC-01 | DEI-45 | src/cdke/api/inflight.py; tests/integration/test_inflight.py | in-flight and instance test (runtime_check) |
| DEI-11 AC-02 | DEI-46 | src/cdke/inference/queue.py; tests/integration/test_overload.py | queue-full response test (runtime_check) |
| DEI-11 AC-03 | DEI-46 | tests/integration/test_recovery.py | fixed-configuration rejection, timeout and recovery probe (runtime_check) |
| DEI-13 AC-01 | DEI-49 | .github/workflows/local-ci.yml; ops/ci/Dockerfile; tests/contracts/; tests/integration/test_gateway_queue.py | Local gateway test selection, fixture image build/smoke and independent QA/CR (runtime_check) |
| DEI-13 AC-02 | DEI-50 | .github/workflows/local-ci.yml; ops/ci/Dockerfile; tests/unit/; tests/api/; tests/integration/ | Local CDKE test selection, fixture image build/smoke and independent QA/CR (runtime_check) |
| DEI-13 AC-03 | DEI-51 | scripts/local-checks/dei-13-rollback-wsl.sh; docs/sdd/changes/DEI-2/DEI-13-wsl-package-rollback.json | Codex-run local WSL2 package smoke and rollback (runtime_check) |
| DEI-14 AC-01 | DEI-52 | loadtest/local-k6.js; loadtest/matrix.json | 12-cell script validation (automated_test) |
| DEI-14 AC-02 | DEI-53 | scripts/local-checks/dei-14-ac-02.sh; loadtest/results/; docs/performance/local-load.md | 12-cell local measurement (runtime_check) |
| DEI-9 AC-01 | DEI-36 | evaluation/datasets/; docs/evaluation/rubric.md | preflight 24-dev/25-final sealed split and rubric review (review_check) |
| DEI-9 AC-02 | DEI-38 | evaluation/prompts/system-v1.txt; evaluation/rubric/; docs/evaluation/judge-protocol-codex-v2.md; src/cdke/evaluation/metadata.py | prompt, both judge identities/configurations, masking seed, precision/runtime version and hash test (automated_test) |
| DEI-9 AC-03 | DEI-37 | src/cdke/evaluation/runner.py; src/cdke/evaluation/metrics.py; tests/evaluation/test_agreement.py | runner, metrics and quadratic-weighted kappa tests (automated_test) |
| DEI-9 AC-04 | DEI-39 | scripts/local-checks/dei-9-ac-04.sh; evaluation/runs/; docs/evaluation/final-analysis.md | Codex-executed four-cell frozen hardware run, two independent full-set judge score files, disagreement ledger and kappa against 0.61 (runtime_check) |
| DEI-15 AC-01 | DEI-54 | README.md; docs/architecture/; docs/operations/; docs/api/ | documentation versus evidence review (review_check) |
| DEI-15 AC-02 | DEI-55 | docs/handoff/unlu-cloud.md; docs/evaluation/; docs/performance/ | handoff traceability review (review_check) |

## Validation and evidence contract

- Current checks: `alisd validate workspace/spec-plan/changelog` for supported artifact layouts, `python --version`, `python -m pytest --version`, `docker compose version` and `nvidia-smi`. These only establish tool availability or structure, not CDKE behavior.
- Planned behavior checks: `python -m pytest -q` on the named new tests, then the scoped suite and fresh regression. Tests and package setup do not yet exist, so these are planned commands, not current successes.
- Planned local runtime checks: `docker compose -f ops/compose/compose.yaml config`, scoped stack start/restart, PostgreSQL backup/restore, authenticated gateway request, controlled outage, scrape/alert probes, local rollback, twelve-cell load run and four-cell frozen evaluation. The Compose file and scripts do not yet exist.
- For every runtime check record environment, exact command, observer, UTC timestamp, exit code, revision/input digest, expected and observed result in `docs/sdd/changes/DEI-2/CHANGELOG.md` or reviewed evidence. Codex owns preparation, local execution and evidence review on the actual RTX 5090 host. A cloud GPU, simulation or script dry run does not close a local hardware AC. Katherine is not assigned to run commands, collect logs or grade responses.
- Review each member against its SPEC, child items and selected engineering obligations. Favor one modular Python application with a separate inference gateway boundary. Review SRP for orchestration and DIP for CKAN/runtime adapters; do not introduce speculative abstraction layers.
- Preserve failed and partial evidence. STATUS is a snapshot, CHANGELOG append-only, SELF-REVIEW an author assessment. Independent read-only QA and CR are required at the consolidated train gate. Structural validation alone cannot prove runtime success.

### Codex direct local execution on the RTX 5090

Before DEI-4 AC-02, Codex must complete DEI-4 AC-05 from the existing CDKE working copy. Record the repository root, active train branch, HEAD and a digest of the exact dirty inputs used; a HEAD alone does not identify staged or unstaged implementation. Probe Windows GPU inventory, Ubuntu WSL2 distribution/kernel and GPU visibility, and Docker daemon access with exact commands and exit codes. Verify the RTX 5090 is the selected device rather than the co-present RTX 5060 Ti. Reject an unexpected repository, branch, missing input identity or inaccessible GPU/WSL2/Docker before any dependent check. Retain sanitized observations in the train evidence.

Codex runs the checked-in local scripts through the host's scoped command controls and WSL2, without registering a GitHub self-hosted runner or publishing a dispatcher on `main`. A local preflight checks the context before each hardware or stateful script. Never fetch or execute an arbitrary remote ref, print credentials or private paths, or infer success from a Windows-only GPU inventory. If host access is denied by the sandbox, retry the same bounded read-only probe through the approved host channel and retain both results. Runtime commands that modify state remain limited to the approved train scope and declared persistence roots. A failed preflight stops only dependent local runtime work; Codex continues independent approved work.

Codex must deliver, review and run a checked-in shell wrapper for each gate below inside WSL2. Each wrapper accepts pinned configuration, prints command names and redacted arguments with expected outcomes, reports nonzero exit on failure, and emits a sanitized evidence bundle with UTC time, host/GPU/runtime inventory, code and input digests, exit codes and measured values. The local execution record and output digest identify the observer. Never include credentials, model-store paths or raw private configuration in the bundle.

| Gate | Codex-run script | Required local observation |
|---|---|---|
| DEI-10 AC-03 | `scripts/local-checks/dei-10-ac-03.sh` | DEI-4 stubs start in Compose, proxy routes 1/2/3 stub API instances, WSL2/Docker GPU passthrough probe succeeds, restart preserves state |
| DEI-5 AC-03 | `scripts/local-checks/dei-5-ac-03.sh` | Both pinned native 4-bit models load sequentially in direct vLLM on the RTX 5090; record fixed workload, actual tokens, time to first token, decode tokens/s, p50/p95 latency, VRAM, startup, concurrency and exact precision/kernel |
| DEI-5 AC-06 | `scripts/local-checks/dei-5-ac-06.sh` | Real gateway replaces stub and serves both models sequentially; compare time to first token, decode tokens/s and end-to-end latency with direct vLLM plus metadata, health and error behavior |
| DEI-14 AC-02 | `scripts/local-checks/dei-14-ac-02.sh` | All 12 replica/concurrency cells run through one proxy, retaining errors and GPU queue measurements |
| DEI-9 AC-04 | `scripts/local-checks/dei-9-ac-04.sh` | Four frozen final cells run with fallback disabled; outage-affected runs are invalid and blinded rubric evidence is retained |

If Codex cannot access the host or a script's output is incomplete, leave the corresponding AC Partial or Not Covered and stop that member's gate. Codex must not substitute a simulated or different-GPU result or ask Katherine to execute the check.

### DEI-13 CI runner and usage decision

- Following the user's no-budget QA/CR decision, DEI-49 and DEI-50 run the checked-in gateway/API/corpus/retrieval/evaluation test selections, pinned-base fixture builds and isolated smokes on the approved local host. Record exact commands, exit codes, image IDs and input identity. Fresh independent DEI-13 QA and CR must inspect this evidence and find no blocking issue before the local gate permits DEI-14. A later consolidated train QA/CR remains required. The GitHub-hosted workflow is manual and dormant; the earlier run with no allocated runner is disclosed, not counted as a passing check. No paid runner, account billing change or optional rerun is part of this train.
- DEI-51 package smoke and rollback, and the five GPU checks, run locally through Codex's scoped host command channel, not through GitHub Actions. Preserve revision/input identity and sanitized evidence for each run. GitHub-hosted PR/push CI never targets the personal GPU host.
- Codex clears only ephemeral work created by each check; persistent model and database volumes remain under the declared local storage configuration. No self-hosted GitHub runner is registered for this train.

## Security and operation bounds

- CKAN is read-only and limited to authorized public sources. Store identifiers, licenses, URLs and content hashes with corpus versions.
- API timeout, circuit breaker and bounded gateway queue distinguish infrastructure unavailability from insufficient evidence. Never open a CDKE gap for an outage.
- Local configuration injects secrets and external state without copying their values or host paths into Git, CI, logs or reports. Check image contents and access-denied behavior.
- The final evaluation uses a frozen prompt file, fixed parameters and retrieval, no fallback, and invalidates any run affected by infrastructure. Hit@k/MRR apply to the twenty answerable queries; model comparison uses rubric, citations, abstention, latency and errors. Preserve the sealed DEI-36 rubric bytes and hash; the proposed [Codex-local judge addendum](../../../evaluation/judge-protocol-codex-v2.md) supersedes only its old Devin identity sentence after renewed approval. The ordinal overall rubric score is judged twice on all 100 valid responses, with model/corpus labels hidden and order randomized. Codex orchestrates both judges but may serve as primary only if its provider, model family and exact model/version can be recorded. Otherwise select a separately configured, identifiable primary agent judge before final scoring. An independent reviewer agent gets a separate context and never sees primary scores or rationale. Neither judge belongs to the Qwen or Gemma families. Record each provider, model family, exact model/version and parameters; prefer a different provider or family for the second judge. If either identity is undisclosed, stop final scoring and revise the judge assignment before using final responses.
- Pilot judge agreement on development responses only: one initial scored pass and no more than two revision-and-repilot cycles, three scored pilots total. Keep the sealed DEI-36 `rubric.md` immutable; version judge-instruction revisions separately. A change to scoring dimensions, weights, scale or aggregation requires a new rubric file and renewed approval, never an in-place edit of the sealed file. Keep each active rubric/judge-protocol version, paired scores, disagreements and kappa. Freeze rubric, judge instructions, identities, score scale, masking scheme and quadratic-weighted Cohen kappa only after reaching the predeclared 0.61 threshold; if the third pilot fails, stop final scoring for methodology review. Record both sealed and active rubric hashes in metadata when they differ. Report final kappa, both complete score sets and every disagreement. If final kappa is lower, retain the data and report rubric-based model ranking as unreliable; do not recalibrate on final questions. Describe this as agent-performed grading, not human grading.
- Equal 4-bit weight width controls one precision variable, but AWQ Qwen and the vetted Gemma path may use different quantization methods. Record that limitation in the analysis; never describe the result as a pure model-only comparison unless method and activation/KV precision are also matched. The runtime/driver lock is produced from the verified host before the DEI-23 benchmark, not guessed in this draft.
- Official compatibility references for the runtime gate: [vLLM GPU installation](https://docs.vllm.ai/en/latest/getting_started/installation/gpu/), [vLLM quantization](https://docs.vllm.ai/en/stable/features/quantization/) and [NVIDIA CUDA on WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html).

## Codex execution and delivery handoff

1. Re-read Jira, all thirteen SPECs, all forty children, this PLAN, installed AGENTS.md and relevant Alexandria standards. Reconcile branch, tracked/untracked state, source revisions and actual tool access.
2. Obtain one explicit human approval of the exact SPEC set and common PLAN. Record approved file digests and delegation in STATUS/CHANGELOG. A material change returns to the affected approval gate.
3. Complete DEI-36's 24-development/25-final sealed question sets and rubric as the first approved execution input. Record their digests before any v1 construction, prompt or threshold calibration; keep DEI-9's final evaluation at position 12. Establish DEI-4 AC-05 before local runtime checks; Codex prepares and executes the five GPU scripts and records their observed outputs.
4. Start only the next eligible member in the order above. Transition that Jira item or subtask only if the actual DEI workflow and scoped delegation allow it. Keep future members To Do. Complete its RED, implementation, unchanged GREEN, regression, runtime check and factual log before the next. For DEI-13, the local gate additionally requires the two fresh independent reviews named above; an unexecuted hosted workflow is not acceptance evidence.
5. At the end, run fresh independent QA and CR across all member SPECs. Prepare one local train PR only if delivery operations are explicitly delegated. Human merge and final Jira closure remain separate.

## Approval and delegation proposal

- The prior 14-input bundle was approved under SHA-256 `0d957fff808957e10f89a5f43bfbbd0bf7a2e7878cdd8291cd941313f8d8eeb7`. The user's 2026-11-26 direction authorized this Codex-local executor amendment; renewed approval of the actual changed SPEC/PLAN bytes is pending before changed criteria are implemented.
- Proposed bounded implementation delegation after amended approval: local code/tests/configuration in `cdke-models-api-service`, downloads only from reviewed pinned model sources, Codex-run local Docker/GPU checks through scoped host commands, and member Jira transitions only with observed provider affordance and explicit scope.
- Proposed delivery delegation after approval: one `feat/DEI-2-local-cdke` branch in the existing working copy, normal signed commits/hooks, push and one review PR, only if the approver explicitly includes these operations.
- Excluded: writes to UNLu, cloud provisioning/spend, credential publication, merge, auto-merge, force-push, release/tag and final tracker closure.
- Stop on changed AC/order/transport scope, unverified model license/revision, unavailable required host access, failed check, secret exposure, unexpected tracker/worktree state or missing independent review.

## Open planning gates

- DEI-4 has not selected transport; the exact package/dependency choices and generated API schemas may need revision after the spike.
- The 24 development and 25 final query sets were sealed during preflight; their identities and audit are in STATUS/CHANGELOG. They must remain separate from v1 calibration.
- A Windows RTX 5090 inventory has been observed, while WSL2 GPU access, CUDA/runtime lock, a pinned compatible vLLM build and Gemma 4-bit serving remain unverified runtime gates. If Gemma 4-bit fails, revise the approved comparison before substituting bf16.
- No implementation, CI, Docker runtime, GPU benchmark, evaluation, QA, CR or PR is claimed by this PLAN.
- The installed `alisd validate spec-plan --ticket DEI-2` expects an anchor SPEC, but DEI-2 is an epic and the train method places editable ACs only in the thirteen member SPECs. Do not fabricate a duplicate DEI-2 SPEC to satisfy that single-ticket validator. The member-to-plan reference audit is recorded in the planning CHANGELOG; this validator limitation remains visible for review.
- The train now uses the existing `feat/DEI-2-local-cdke` branch. Its staged and unstaged planning/implementation work is preserved; a dirty-input digest is required for local checks until a reviewed commit identifies the input. No reset, stash or extra worktree is used to manufacture a clean state.
- The staged `.github/workflows/local-gpu.yml` is a superseded remote-execution draft from the earlier plan. Preserve it during amendment review, but exclude it from train delivery after approval; do not publish it on `main` or register a self-hosted runner. DEI-4 AC-05 instead requires observed Codex access to the actual host/WSL2/RTX 5090 before local runtime claims.
