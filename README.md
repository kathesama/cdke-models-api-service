# cdke-models-api-service

Local CDKE API, retrieval and reusable inference gateway are being built under
the [DEI-2 train](docs/DEI-2-story-train.md). The repository has approved
specifications, a sealed development/final evaluation split, a validated local
Compose skeleton and a real gateway benchmark for Qwen3 14B-AWQ and Gemma 3
12B GPTQ on the RTX 5090. The full CDKE application and retrieval path remain
later train work.

The [local architecture ADR](docs/adr/local-cdke.md) and
[stage diagrams](docs/architecture/local-cdke.md) describe a planned
FastAPI application, read-only CKAN corpus, PostgreSQL/pgvector hybrid
retrieval and separate vLLM inference gateway on Linux/WSL2. DEI-4 selected
private HTTP/1.1 transport and DEI-5 exercised real vLLM through the gateway.
Reranking is excluded from the fixed local
comparison. UNLu cloud integration is a later, separately planned stage.
