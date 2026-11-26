# DEI-2 local CDKE story train

**Anchor:** [DEI-2](https://kathesama.atlassian.net/browse/DEI-2)

**Tracker snapshot:** 2026-11-26

**Executor after amended approval:** Codex on the local Windows/WSL2 host

**Common amended plan awaiting renewed approval:** [DEI-2 PLAN](sdd/changes/DEI-2/PLAN.md)

This is the first delivery stage of the final project. All thirteen sprint
stories, DEI-3 through DEI-15, belong to the local CDKE repository and its
single Alexandria train. The forty existing subtasks retain their Jira keys.
The academic UNLu repository is a later cloud consumer of this local service.
Its GKE integration needs separate future stories and a separate approved plan.

## Ordered membership

| Order | Story | Local milestone |
| --- | --- | --- |
| 1 | [DEI-3](https://kathesama.atlassian.net/browse/DEI-3) | Local ADR and future consumer boundary |
| 2 | [DEI-4](https://kathesama.atlassian.net/browse/DEI-4) | Internal API/gateway contract and transport spike |
| 3 | [DEI-10](https://kathesama.atlassian.net/browse/DEI-10) | Local PostgreSQL and container persistence |
| 4 | [DEI-5](https://kathesama.atlassian.net/browse/DEI-5) | Inference gateway, selected models and GPU characterization |
| 5 | [DEI-7](https://kathesama.atlassian.net/browse/DEI-7) | CKAN corpus v0/v1 and standalone enrichment capability |
| 6 | [DEI-8](https://kathesama.atlassian.net/browse/DEI-8) | PostgreSQL hybrid retrieval and sufficiency |
| 7 | [DEI-6](https://kathesama.atlassian.net/browse/DEI-6) | CDKE API and one-pass orchestration |
| 8 | [DEI-12](https://kathesama.atlassian.net/browse/DEI-12) | Local telemetry, dashboards and alerts |
| 9 | [DEI-11](https://kathesama.atlassian.net/browse/DEI-11) | Local API admission and inference saturation behavior |
| 10 | [DEI-13](https://kathesama.atlassian.net/browse/DEI-13) | CI, images and local rollback |
| 11 | [DEI-14](https://kathesama.atlassian.net/browse/DEI-14) | Local replica/concurrency load matrix |
| 12 | [DEI-9](https://kathesama.atlassian.net/browse/DEI-9) | Frozen final two-model by two-corpus evaluation |
| 13 | [DEI-15](https://kathesama.atlassian.net/browse/DEI-15) | Evidence-based local handoff to the UNLu cloud stage |

DEI-16 records a teacher response when available and does not block this
train unless the teacher explicitly rejects the selected sizes. DEI-21 and
DEI-27 prepare SDD artifacts and approval before member implementation.
DEI-36 seals the development/final split at the same preflight despite its
parent DEI-9 occupying position 12. These subtasks do not add independent
acceptance contracts. All other in-scope child behavior is mapped to its
parent SPEC and the common DEI-2 PLAN.

## Planning and execution boundaries

- Create one SPEC per member at `docs/sdd/changes/{story}/SPEC.md` and the
  common PLAN, CHANGELOG, STATUS and SELF-REVIEW under
  `docs/sdd/changes/DEI-2/`. The PLAN references qualified member AC IDs.
- Prepare 24 development queries (16 answerable, 8 absent from the Portal)
  and seal 25 disjoint final queries (20 answerable, 5 absent) before v1
  construction or calibration. The formal DEI-9 run
  occurs only at position 12. Planning this input does not mark DEI-9 done.
- The GPU models are Qwen3 14B-AWQ and Gemma 3 12B. Measurements size local
  operation and do not reopen that model choice. An explicit teacher rejection
  triggers the documented 4B contingency and revised approval.
- The RTX 5090 execution path uses WSL2 for vLLM. Pin the validated driver,
  CUDA, vLLM and quantization stack before benchmarking. Compare 4-bit
  weights for both models; record their exact methods and do not silently
  change Gemma to bf16.
- Retrieval uses pinned `intfloat/multilingual-e5-small` embeddings, pgvector,
  PostgreSQL text search and RRF. Reranking is outside the fixed comparison.
- DEI-11 defines admission, rejection, timeout and recovery at a fixed local
  configuration. DEI-14 alone owns the 12-cell replica/concurrency matrix,
  routed through a single local reverse proxy.
- DEI-10 packages the DEI-4 stubs in Compose and verifies GPU passthrough;
  DEI-5 replaces the stub with the real gateway. In DEI-4 Codex first proves
  direct host, WSL2, Docker and RTX 5090 access from the approved CDKE working
  copy, with exact code/input identity and sanitized evidence. Codex then
  prepares, runs and records the five local RTX 5090 checks. Katherine does
  not execute tests. Standard CI runs on GitHub-hosted runners; GPU and
  rollback checks run locally through Codex, not a GitHub self-hosted runner.
- DEI-9 uses two separate agent judges for all 100 valid final responses.
  Their ordinal rubric and quadratic-weighted kappa threshold of 0.61 are
  piloted and frozen using development responses before the final run.
- The CDKE core and inference gateway are separate modules behind a stable
  contract. No model artifact, local persistence data or credential belongs in
  Git, an image or shared planning evidence.
- Start only the next eligible member after its predecessor's local gate.
  Keep future Jira stories To Do. Record subtask evidence and member-qualified
  AC coverage. Do not treat a plan, configured CI or installed skill as a run.
- Obtain explicit approval of the amended SPEC set and common PLAN before
  Codex implements changed criteria. Branch, commit, push, PR,
  cloud provisioning and tracker transitions are separately scoped operations.

## Deferred UNLu cloud backlog

After local CDKE is validated, create separate Jira stories for private and
authenticated GKE-to-local connectivity, cloud API deployment, PostgreSQL
StatefulSet/PVC and backups, Cloud Storage, workload identity and secrets,
KEDA scaling, cloud observability, OIDC delivery, the GKE replica/load matrix
and the final academic PDF/submission. The local measurements and handoff
inform those stories; they do not count as cloud validation.

This file records train identity and order. SPEC owns requirements and stable
ACs; the common PLAN owns the implementation sequence and validation intent.
