# CDKE deployment stages and component boundaries

This is the DEI-3 design diagram, not an observed deployment. Solid arrows
denote planned local data flow; the dotted boundary denotes a separate
future cloud consumer. See [the ADR](../adr/local-cdke.md) for the decision
and [the approved train PLAN](../sdd/changes/DEI-2/PLAN.md) for gates.

```mermaid
flowchart LR
  Client["Local client"] --> Proxy["One local reverse-proxy entrypoint"]
  Proxy --> API["Local CDKE FastAPI instances<br/>predict / healthz / metrics"]
  API --> Retrieval["Evidence sufficiency + hybrid retrieval<br/>PostgreSQL text search + E5/pgvector + RRF"]
  Retrieval --> DB[("External local PostgreSQL/pgvector state<br/>v0 and v1 source snapshots")]
  Corpus["Read-only CKAN metadata<br/>datos.gob.ar"] --> Ingest["Versioned corpus ingestion<br/>bounded gap enrichment"]
  Ingest --> DB
  API --> Gateway["Authenticated internal inference gateway<br/>transport decided and proven in DEI-4"]
  Gateway --> Embed["Pinned E5 CPU embeddings"]
  Gateway --> Runtime["Linux/WSL2 vLLM<br/>RTX 5090 claimed; not yet verified"]
  Runtime --> Weights[("External local model store<br/>Qwen3 14B-AWQ or Gemma 3 12B 4-bit")]
  Dev["Sealed development questions<br/>24; v1 calibration allowed"] --> Eval["Local 2 by 2 evaluation, DEI-9"]
  Final["Sealed final questions<br/>25; no calibration"] --> Eval
  Eval -. "future execution, no results claimed" .-> API
```

```mermaid
flowchart LR
  Local["Local CDKE provider<br/>first train; no cloud validation"] -. "future contract and separately approved secure connection" .-> UNLu["UNLu cloud consumer<br/>future stories only"]
  UNLu -. "not in this train" .-> GKE["GKE and cloud state<br/>not provisioned or tested here"]
```

The local API owns request identity, evidence/abstention and failure
classification; the gateway owns model serving, not CKAN or CDKE policy.
PostgreSQL data, credentials and weights remain external to Git and images.
The inference transport and effective topology remain DEI-4 decisions.
The CPU/GPU runtime, Docker routing and persistence arrows are plans until
their own required checks run. Neither the diagram nor a local benchmark
is evidence of UNLu cloud integration.
