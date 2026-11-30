# DEI-58 artifact, runtime, and benchmark method

- AC-01. The manifest and verification logic come from the immutable
  [prototype revision](https://github.com/kathesama/cdke-models-api-service/tree/f9403c44176436d127f6b4afdb08d3036e380c19).
  Use `scripts/fetch_models.py --verify-only` once per model with the external
  model root. Both records include approved revision, license, and per-shard
  size and SHA-256. Qwen uses AWQ 4-bit and Gemma uses GPTQ 4-bit.
- AC-02. The pinned local runtime is checked by image digest, version, driver
  and selected CUDA device. The Docker Desktop distribution runs under WSL2.
  The disposable fixture selects the RTX 5090 by hardware identity and mounts
  weights read-only. The run records its observed kernel and parameters.
  Docker's device reservation on WSL2 initially left both devices visible
  to CUDA. The fixture applies the locked CUDA environment as well and probes
  for exactly one visible device before loading any weights.
- AC-03. Use the same versioned synthetic JSON chat request in both paths,
  at concurrency one and two, with two warmup and ten measured batches.
  The fixture uses the locked image with eager execution and prefix caching
  disabled for matched local measurements. Direct uses loopback HTTP. Gateway
  uses the in-process HTTP API and forwards to the same loopback runtime.
  The JSON client measures response latency and retokenizes visible answer
  text separately. TTFT and decode time are differences between the dedicated
  engine's histogram counters before and after each measured group. TTFT is
  engine-side, since the consumer receives a single JSON response. VRAM samples
  taken between batches represent the observed device residency. These are
  local results before the final package and the GKE connection.

## Historical comparison context

Historical DEI-5 used the archived [workload](https://github.com/kathesama/cdke-models-api-service/blob/f9403c44176436d127f6b4afdb08d3036e380c19/benchmarks/workload-v1.json),
which generated fixed 128-token streaming responses with `ignore_eos`.
Compare each pair only within its own workload and serving mode.

| Historical model | Concurrency | Direct p50 seconds | Historical gateway p50 seconds |
|---|---:|---:|---:|
| Qwen | 1 | 0.916 | 0.945 |
| Qwen | 2 | 0.962 | 0.975 |
| Gemma | 1 | 0.896 | 0.924 |
| Gemma | 2 | 0.944 | 0.988 |

Original receipts at the prototype revision are
`docs/sdd/changes/DEI-2/DEI-5-{qwen,gemma-gptq}-final-{direct,gateway}-benchmark.json`.
The current JSON run has its own request options, latency basis and raw receipts.

## Final source-bound repetition

- [Qwen3 14B-AWQ](rechecked/qwen3-14b-awq.json) verified 12 profile files before launch and records the effective runtime and matched JSON measurements.
- [Gemma 3 12B GPTQ](rechecked/gemma-3-12b-gptq-4b-128g.json) verified 16 profile files before launch and records the effective runtime and matched JSON measurements.

The execution receipts contain the matching input digests captured before and after each run.
