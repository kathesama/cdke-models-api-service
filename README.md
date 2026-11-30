# cdke-models-api-service

On-premise GPU generation gateway for CDKE. It serves Qwen3 14B-AWQ and Gemma 3
12B sequentially through vLLM on the RTX 5090. The versioned OpenAI-compatible
chat contract uses HTTP/JSON without streaming.

The CDKE application, CPU E5 embeddings, retrieval, PostgreSQL and evaluation
belong to [infra-cloud-unlu-aguirre](https://github.com/kathesama/infra-cloud-unlu-aguirre).
See the [architecture decision](docs/adr/hybrid-generation-boundary.md) and
[extraction inventory](docs/architecture/gateway-extraction-inventory.md).
