# ADR: local CDKE boundary and future cloud consumer

Status: accepted as the DEI-3 design baseline. DEI-4 selected and observed
the local HTTP stub transport; model serving, persistence and cloud results
remain pending their named story gates.

## Context

CDKE is built and evaluated locally first. The UNLu infrastructure repository
is a future cloud consumer, not the current deployment. The approved train
orders DEI-3, DEI-4, DEI-10, DEI-5, DEI-7, DEI-8 and DEI-6 before local
operations and evaluation. This ADR records the boundary rather than claiming
that any service, container, GPU channel or cloud connection already works.

## Decision

- Keep a modular local FastAPI application responsible for `/predict`,
  `/healthz` and `/metrics`, request IDs, bounded one-pass orchestration,
  evidence checks and typed failures. It calls an inference gateway behind
  an authenticated, versioned internal HTTP/1.1 JSON contract. DEI-4
  compared this with gRPC and selected the HTTP path after a stub spike
  across Windows loopback and Docker Desktop's WSL2 engine. The observed
  path and comparison are in `../contracts/inference-api.md`.
- The gateway owns CPU embeddings using a pinned
  `intfloat/multilingual-e5-small` revision and GPU generation using vLLM
  under Linux/WSL2 on the user-identified RTX 5090. Device identity,
  container passthrough, CUDA, PyTorch, vLLM, quantization kernel and
  performance are **not verified**. DEI-4 AC-05 established direct Ubuntu
  WSL2 access to the RTX 5090 (32607 MiB, driver 617.14) and Docker
  daemon 29.9.3 via `docker.exe` interop from the approved working copy.
  It does not publish a GitHub dispatcher or register a self-hosted runner.
- Compare Qwen3 14B-AWQ with Gemma 3 12B using native vLLM-compatible
  4-bit weight checkpoints, one model loaded at a time. Qwen AWQ is the
  selected baseline; the Gemma 4-bit artifact and effective kernel remain a
  compatibility gate, not a proven choice. Do not substitute GGUF,
  llama.cpp or bf16 silently. Pin and hash the actual model revisions and
  runtime after host validation. DEI-5 benchmarks both models directly
  against vLLM before repeating the identical workload through the gateway.
- Read only authorized public CKAN metadata from the Portal Nacional de
  Datos Publicos (`https://datos.gob.ar`). Record source IDs, URLs,
  timestamps, licenses and hashes. Version the local corpus v0/v1;
  development questions may guide controlled v1 enrichment, but the sealed
  final questions cannot drive construction or calibration.
- PostgreSQL with pgvector stores local corpus/retrieval state. Combine
  pinned E5 vector similarity and PostgreSQL text search with reciprocal
  rank fusion; check source sufficiency before answering. Reranking is not
  part of this fixed comparison. A gap may trigger one bounded,
  read-only-source enrichment and one reevaluation, not an unbounded loop.
  Persist database state and weights outside the repository and images, in
  separately configured local roots. Backups and restore are DEI-10 runtime
  work, not an ADR result.
- The local API boundary validates identity and limits exposure; never
  expose the inference runtime directly. Inject credentials through local
  configuration, never into source, images, logs or evidence. The DEI-4
  spike observed an API bound only to Windows `127.0.0.1:18184` for the
  test, private internal API/gateway and gateway/runtime bridges, zero
  host-published gateway/runtime ports and 401 for missing or invalid
  gateway identity. The real service must use a secret mount and repeat
  these checks. TLS is unnecessary within the proved same-host private
  bridges; a future cross-host link requires a separate authenticated,
  encrypted transport decision.

## Failure and measurement boundaries

| Condition | Local handling; owner of validation |
|---|---|
| CKAN timeout or source error | Record source failure; do not interpret as an absent fact or create a false knowledge gap (DEI-7). |
| Insufficient retrieved evidence | Record the gap; optionally enrich within one pass, then cite retrieved evidence or abstain (DEI-6/8). |
| Gateway identity failure | Reject the request; do not expose vLLM or serve anonymous generation (DEI-4). |
| Timeout, connection loss or saturated queue | Typed unavailability or bounded rejection; circuit breaker and recovery, not a knowledge-gap answer (DEI-4/5/6/11). |
| Failure in a final comparison cell | Disable fallback, invalidate the affected run and preserve errors separately from quality metrics (DEI-9). |

The DEI-4 disposable spike returned 504 after a 407 ms gateway response
timeout, 503 after a stopped gateway took about 4 seconds to resolve as
unavailable, and 200 after restart. Docker service-name resolution made
the stopped-container path longer than the configured HTTP timeout. DEI-6
must impose and test an end-to-end deadline in the real API. The spike used
an ephemeral test identity; DEI-10/5 must repeat isolation and authentication
with their actual stack. Evidence is in the DEI-4 host and transport JSON
records under `../sdd/changes/DEI-2/`.

The local evaluation compares two models against corpus v0 and v1 using
the same pinned prompt, retrieval and generation configuration. DEI-36
sealed 24 development queries and 25 disjoint final queries, with an
ordinal rubric and explicit correct-abstention rule before v1.
DEI-9 alone executes four final cells and records Hit@k/MRR on answerable
questions, citations, rubric quality, abstentions, latency and errors. Two
blinded agents score valid responses independently; development-only
pilots must reach quadratic-weighted kappa >= 0.61 in at most three
scored passes or final scoring stops. No pilot, GPU benchmark, model
comparison or cloud result is claimed by this ADR.

## Stage boundary and change control

UNLu may consume a future authenticated CDKE API, but GKE provisioning,
GKE-to-local connectivity, PVC/Cloud Storage, Workload Identity, OIDC,
KEDA, cloud load tests and the final course report have separate stories
and approval. The diagram labels them as future work, never as a running
integration or validated cloud path.

The local 14B-AWQ/12B matrix remains selected while DEI-16 waits for the
teacher's reply. Only an **explicit rejection of these sizes** triggers the
academic contingency of Qwen3 4B and Gemma 3 4B. Before any substitution,
revise the affected SPECs and common PLAN, obtain new explicit approval,
pin compatible artifacts and repeat comparable measurements. A transport
or execution-channel change after DEI-4 also requires approved change
control where it materially alters the frozen SPEC/PLAN. No teacher
rejection or model runtime verification has been observed.

## Consequences

Separating application, corpus/retrieval and inference makes local failure
classification and the later cloud consumer boundary explicit. The
disposable Windows/WSL2 HTTP path is observed. Production service identity
and deadlines, container GPU passthrough, source licenses, quantization
compatibility and benchmark evidence remain gated by their respective
stories; documentation is not a replacement for those runtime observations.
