# DEI-2: author self-review

## Verdict

Pending author assessment after implementation. This file is initialized for the local train planning gate and does not claim independent QA or CR.

## Review scope and identity

- Author review scope: all thirteen member SPECs and the common PLAN.
- Source snapshot: Jira DEI-2 active sprint, 2026-11-26.
- Preplanning repository HEAD: `3d55e668000b80d847de53f37d5518529d6de840`.
- Approved SPEC/PLAN digests, implementation diff and actual test observations: pending.
- Independent read-only QA and CR: not yet performed.

## AC coverage

| Qualified SPEC AC | Status | Evidence/input identity | Design and regression assessment |
|---|---|---|---|
| DEI-4 AC-01 | Covered | `docs/contracts/inference-api.md` compares HTTP and gRPC, selects versioned HTTP/1.1 JSON with bearer identity and specifies tested loopback/private-bridge bind limits; `docs/adr/local-cdke.md` records decision after `DEI-4-transport-spike.json` | Author design review only; real service repeats controls at DEI-10/5/6 |
| DEI-4 AC-02 | Covered | `DEI-4-transport-spike.json`: Windows loopback to WSL2 API/gateway/runtime stub, authenticated 200, 15 ms observed request | Stub result; no model inference claimed |
| DEI-4 AC-03 | Covered | `DEI-4-transport-spike.json`: missing/invalid gateway identity 401; Docker inspection shows no published gateway/runtime port and API only on 127.0.0.1 | Real stack isolation remains a later check |
| DEI-4 AC-04 | Covered | `DEI-4-transport-spike.json`: timeout 504 in 407 ms, stopped gateway 503 in 4000 ms, restart recovered; ADR records Docker DNS delay | The 4000 ms outage is an observed limit and DEI-6 needs an explicit end-to-end deadline |
| DEI-4 AC-05 | Covered | `DEI-4-host-probe.json`: approved bundle, branch, code/input digests, Ubuntu WSL2/Windows RTX 5090 identity, driver 617.14 and Docker server 29.9.3; `tests/local/test_host_probe.py` covers wrong context | Docker accessed via Windows CLI interop; container GPU passthrough remains DEI-10 |
| DEI-3 AC-01 | Covered | `docs/adr/local-cdke.md` lines 14-76; named DEI-3 design and link review in CHANGELOG | Author documentation review only; GPU, transport and service behavior remain pending their own ACs |
| DEI-3 AC-02 | Covered | `docs/architecture/local-cdke.md` lines 1-37; `README.md` lines 3-14; named DEI-3 stage review | UNLu cloud is explicitly future; no cloud validation claimed |
| DEI-3 AC-03 | Covered | `docs/adr/local-cdke.md` lines 86-93; named teacher contingency review | DEI-16 teacher reply remains pending; no model substitution allowed without new approval |
| DEI-5 AC-01 | Covered | `src/cdke/inference/api.py`, contract RED/GREEN, actual authenticated gateway generation, model listing and embeddings; 401/413/415/429/503/504 typed paths, bounded JSON, retry header, SSE, pinned metadata and OpenAPI tested | Consolidated independent review pending; midstream transport loss cannot change a status after SSE headers are sent |
| DEI-5 AC-02 | Covered | `models/manifest.yaml`, `ops/runtime-lock.yaml`, hash-verified Qwen AWQ and Gemma GPTQ 4-bit artifacts, license sources, external read-only mounts, WSL2/CUDA/driver package lock and `DEI-5-*final-runtime.json` | Qwen AWQ and Gemma GPTQ quantization differ; invalid TorchAO attempt retained as diagnostic, not comparison |
| DEI-5 AC-03 | Covered | `DEI-5-qwen-final-direct-benchmark.json`, `DEI-5-gemma-gptq-final-direct-benchmark.json`, paired runtime/VRAM files; `scripts/local-checks/dei-5-ac-03.sh`, `tests/hardware/test_gpu_models.py` | Both 30-request direct cells use one manifest/workload/lock; exploratory and invalid reports excluded |
| DEI-5 AC-04 | Covered | Pinned E5-small CPU and RTX 5090 CUDA probes, actual gateway embedding response, profile schema and prefix/normalization tests; `DEI-5-e5-cpu-probe.json`, `DEI-5-e5-cuda-probe.json` | GPU embeddings are a selectable profile, not the measured generation baseline |
| DEI-5 AC-05 | Covered | `DEI-5-capacity-probe.json` (429,200,429), `DEI-5-outage-probe.json` (503), `DEI-5-recovery-probe.json` (200, failure/recovery counters), post-restart Gemma hash recheck; bounded queue tests | Observed one real restart on Gemma; no outage was treated as a knowledge gap |
| DEI-5 AC-06 | Covered | Final `DEI-5-qwen-final-gateway-benchmark.json`, `DEI-5-gemma-gptq-final-gateway-benchmark.json`, direct-versus-gateway pairs, `scripts/local-checks/dei-5-ac-06.sh` and `tests/hardware/test_gateway_models.py`; both use image `sha256:a8445df745aa31fc995453f29d5d72d0d3503e7cd382f359e74d5043452dea26` | Synthetic local throughput only; model quality awaits DEI-9 and consolidated independent review awaits train gate |
| DEI-7 AC-01 | Covered | `docs/data/ckan-source-inventory.md`, `corpus/manifests/ckan-20261126-local-v0.json` and external retained source files: 1,293 `package_show` observations, 664 license/status eligible, zero source failures; each has ID, URL, license, time and source/file hashes | Corpus v0/v1 records and PostgreSQL index remain DEI-7 AC-02; final evaluation data was not used for selection |
| DEI-7 AC-02 | Covered | `src/cdke/corpus/{ckan,snapshot,index,materialize,postgres}.py`, `corpus/manifests/{ckan-20261126-local-v0,v0,v1}.json`, external JSONL, `DEI-7-v0-postgres.json`, `DEI-7-v1-postgres.json`; 667 v0 and 2,659 v1 lexical rows from 664 eligible sources, v0 reload idempotent | E5 vectors and hybrid RRF retrieval belong to DEI-8; v1 uses only development field types, not final questions or selected sources |
| DEI-7 AC-03 | Covered | `src/cdke/corpus/enrichment.py`, `src/cdke/corpus/gaps.py`, four RED/GREEN integration tests and `DEI-7-gap-enrichment.json`; a development gap created one delta row, repeat resolved idempotently, absence abstained and CKAN timeout generated a separate `request_events` failure while the gap stayed open | Delta version retains parent, source/content hashes and one bounded row; final CDKE request orchestration belongs to DEI-6 |
| DEI-7 AC-04 | Covered | `corpus/manifests/v1.json` binds the sealed development hash and three field types, `docs/data/corpus-versions.md` documents all-source enrichment; neither final questions nor evaluation-selected sources entered the v1 builder | The v1 policy uses development field types and applies to all 664 eligible packages; the frozen final evaluator is deferred to DEI-9 |
| DEI-8 AC-01 | Covered | Pinned E5 passage/query profile, 3,326 real pgvector rows in `DEI-8-vector-index.json`, v0/v1 PostgreSQL text plus vector RRF in `DEI-8-hybrid-probe.json`, deterministic ranking and provenance tests | Development D01-D03 source ranks were 1-3 in both versions; final queries remain sealed |
| DEI-8 AC-02 | Covered | `src/cdke/retrieval/sufficiency.py`, `evaluation/sufficiency-policy.json`, `DEI-8-sufficiency-pilot.json`: all 16 development positives supported in v1, all 8 negatives rejected, fixed cosine threshold 0.842; outage propagates as `RetrievalUnavailable` | v0's title/notes corpus produced no labeled field evidence; this conservative limit is disclosed in corpus documentation |
| DEI-8 AC-03 | Covered | `src/cdke/retrieval/citations.py` and eight citation tests reject invented source ID, hash, URL, version, record, quote and missing marker | Integration into generated API responses belongs to DEI-6; no final-answer citation claim yet |
| DEI-6 AC-01 | Covered | `src/cdke/api/main.py`, generated `/openapi.json`, `docs/contracts/cdke-api.md`, `tests/api/test_predict.py`; real `DEI-6-api-probe.json` observed health/metrics, request IDs and typed response | API image is local and private; Compose production wiring remains DEI-13 |
| DEI-6 AC-02 | Covered | `src/cdke/orchestration/flow.py`, `src/cdke/corpus/delta.py`, unit RED/GREEN and real `DEI-6-enrichment-probe.json` plus repeat: CKAN D02 v0 became one `v0-gap-*` row and one reevaluation, with same gap/version on repeat | Evaluation mode disables enrichment and reuses neither development delta nor final questions |
| DEI-6 AC-03 | Covered | Real D17 abstention, D01 v1 answer with exact source citation, D02 v0 delta citation, `DEI-6-evaluation-mode.json`, `DEI-6-gateway-outage.json`, citation validator and error tests | Qwen's empty think wrapper is removed; nonempty trace and invalid citation are typed 502 |
| DEI-6 AC-04 | Covered | `src/cdke/gateway/client.py` applies pinned model identity, absolute async timeout and bounded circuit; five backend tests including slow-response deadline; real gateway stop returned 503 and `DEI-6-outage-db-readback.json` retained 5 gaps with `infrastructure_failure:GatewayUnavailable` | Real outage used image before final source-title lookup and absolute-timeout update; those changes have fresh tests and a final image build but need a later real-stack smoke at DEI-12/13 |
| DEI-10 AC-01 | Covered | `docs/operations/local-resources.md`, `DEI-4-host-probe.json` and `DEI-10-gpu-probe.json`: CPU/RAM/disk, 5090/5060, WSL2, driver, container CUDA 12.8/PyTorch 2.9.1 and effective 5090 selection; ignored `.env` names external roots | Ubuntu host `nvcc` absent; vLLM runtime device must be rechecked in DEI-5 |
| DEI-10 AC-02 | Covered | PG16/pgvector 0.8.7 external bind mount, `db/migrations/001_initial.sql` and `002_cdke_state.sql` for corpus, gaps, requests and evaluations; `tests/integration/test_persistence.py` RED/GREEN; fixture retained after DB restart; current `DEI-10-backup-restore.json` proves clean backup/restore of data, metadata, extension and schema versions 1/2 | Successful backup and clean restored directory retained outside repo |
| DEI-10 AC-03 | Covered | `ops/compose/compose.yaml`, proxy and Prometheus configs; `DEI-10-stack-probe.json` proves 1/2/3 API replicas through one loopback proxy, all healthchecks, bounded services, metric `up=1`, private ports and restart persistence; `DEI-10-gpu-probe.json` proves Docker GPU passthrough | Uses DEI-4 stubs; DEI-5 replaces gateway with real serving |
| DEI-10 AC-04 | Covered | `.gitignore` excludes `.env`; external restricted secret directory; `DEI-10-stack-probe.json` records positive/negative per-service secret access and no published database/runtime ports; `DEI-10-secret-probe.json` records missing-secret exit 1 | DEI-5 subsequently verified external read-only weights and the image context; this row records the DEI-10 secret gate |
| DEI-12 AC-01 | Covered | Correlated allowlisted telemetry and metrics in `src/cdke/telemetry.py`, `src/cdke/api/main.py`; RED/GREEN tests, 118-test regression and `DEI-12-traffic-rest.json` | Author assessment; independent QA/CR pending |
| DEI-12 AC-02 | Covered | `DEI-12-one-observability.json` and `DEI-12-live-observability.json`: real API target healthy, 20 Loki events, five Grafana panels and two provisioned datasources | Author assessment; independent QA/CR pending |
| DEI-12 AC-03 | Covered | `DEI-12-live-observability.json` shows all three firing; `DEI-12-alert-clear.json` shows outage and abstention clear; Prometheus rule test proves open-gap clear and no backend alert from one abstention | Open-gap clear was a controlled rule fixture; persistent open gap retained; independent QA/CR pending |
| DEI-11 AC-01 | Covered | `DEI-11-api-admission.json`: one real API worker with capacity 1, inflight gauge, 200/429/200 admission and recovery; `docs/operations/local-capacity.md` | Author assessment; independent QA/CR pending |
| DEI-11 AC-02 | Covered | `DEI-11-admission-probe.json`: actual gateway running 1, waiting 1, wait timeout 2s, 429 queue full and 504 queue timeout via real API | Delayed private runtime fixture, not a GPU throughput claim; independent QA/CR pending |
| DEI-11 AC-03 | Covered | Fixed one-instance probe 200/504/429/200, unchanged open-gap count 1, backend-unavailable 0 and 122-test regression | Author assessment; DEI-14 owns 12-cell matrix; independent QA/CR pending |
| DEI-13 AC-01 | Partial | `DEI-13-local-gate.json`: versioned gateway selection passed 27 local tests and rebuilt pinned-base fixture image passed isolated smoke; `DEI-13-hosted-ci.json` records the separate unexecuted GitHub attempt | Local behavior observed; independent QA/CR required by amended SPEC; no hosted CI claim |
| DEI-13 AC-02 | Partial | `DEI-13-local-gate.json`: versioned application selection passed 71 local tests and rebuilt pinned-base fixture image passed isolated smoke; `DEI-13-hosted-ci.json` records the separate unexecuted GitHub attempt | Local behavior observed; independent QA/CR required by amended SPEC; no hosted CI claim |
| DEI-13 AC-03 | Covered | `DEI-13-wsl-package-rollback.json` and paired smokes: Ubuntu WSL2 kernel, exact branch/HEAD/source digest, candidate and prior API/gateway image IDs, answer and abstention on both versions | Delayed private runtime fixture, not GPU throughput or production traffic; independent QA/CR pending |
| DEI-14 AC-01 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-14 AC-02 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-9 AC-01 | Covered | DEI-36 v1 `evaluation/datasets/seal.json` SHA-256 `1aab06159f394d2c869f528818860f337ea10a15327f6866846a0c7bb2949896`; separate split/source/absence/hash audit and rubric review recorded in CHANGELOG | Author preflight review only; DEI-9 final evaluation and independent QA/CR remain pending |
| DEI-9 AC-02 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-9 AC-03 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-9 AC-04 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-15 AC-01 | Not Covered | Pending implementation and observed check | Pending author assessment |
| DEI-15 AC-02 | Not Covered | Pending implementation and observed check | Pending author assessment |

Required Partial, Not Covered or stale evidence prevents a successful completion verdict. The AC text is only in each member SPEC.

## Findings, risks and limits

- Current risk: internal transport and exact package/runtime choices require the DEI-4 spike.
- Codex-local WSL2 GPU access and actual model benchmarks are not yet confirmed.
- RTX 5090 identity, WSL2 GPU passthrough, locked vLLM/CUDA/driver versions and Gemma 4-bit compatibility are pending direct observation.
- The 24 development and 25 final queries are not yet authored or sealed.
- Neither agent judge's exact provider/model/version, separate context, development-pilot agreement or final full-set scores have been observed.
- Local-only work must not be reported as GKE/cloud validation.
- SOLID, security, recovery and regression findings remain pending implementation review.

## Follow-up

After approved implementation, perform an actual author assessment. Request independent read-only QA and CR through the available host, then record their separate reports. Do not relabel this file as independent review.
