# DEI-5: Reusable local inference gateway

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-5 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Serve the selected models and an embedding profile behind a stable domain-neutral contract.

- In scope: Local gateway API, model artifacts, GPU generation, CPU/GPU embedding profile, queue and telemetry.
- Retrieval reranking is excluded from the fixed baseline; adding it requires a separate decision and new comparable evaluation runs.
- Out of scope: CKAN/CDKE domain logic and GKE deployment.
- Dependencies: DEI-4 internal contract, DEI-10 external model storage and approved common PLAN.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Expose a versioned OpenAI-compatible generation contract with health, typed errors, timeout semantics and effective model/runtime metadata. | automated_test | explicit: DEI-5, DEI-22 |
| AC-02 | Keep Qwen3 14B-AWQ and Gemma 3 12B outside images/repositories, pin artifact revisions and digests, validate licenses/integrity, and lock exact vLLM, Python, PyTorch, quantization dependency, CUDA runtime/toolkit and Windows NVIDIA driver versions for the RTX 5090/WSL2 host before benchmarking. | manual_check | explicit: DEI-5, DEI-40; inferred: PM runtime reproducibility review |
| AC-03 | Codex benchmarks both selected models sequentially with vLLM direct under WSL2 on the actual RTX 5090 before the gateway exists. Use native vLLM-compatible 4-bit checkpoints, not GGUF or llama.cpp: Qwen3 14B-AWQ as selected and Gemma 3 12B with a vetted 4-bit path. Use one versioned fixed input/output workload, warmup and repeated runs at one and two concurrent requests. Record exact artifact, quantization method, activation/KV dtype, effective kernel, startup, VRAM, actual input/output token counts, time to first token, decode output tokens per second, p50/p95 end-to-end latency and concurrency. Do not treat a successful load as a performance result. Do not silently switch Gemma to bf16; a failed 4-bit compatibility gate requires a revised approved plan. | runtime_check | clarified: DEI-5, DEI-23; inferred: PM quantization/WSL2 review; user 2026-11-26 executor amendment |
| AC-04 | Expose a configurable CPU/GPU embedding profile with a stable response schema and pinned model identity; no reranking is in the fixed baseline. | automated_test | clarified: DEI-5, DEI-25 |
| AC-05 | Bound admission, queue and concurrent inference, preserve weights across restarts and expose saturation, failure and recovery telemetry. | runtime_check | explicit: DEI-5, DEI-26 |
| AC-06 | Codex verifies both selected generation models sequentially through the real gateway on the RTX 5090 using the benchmarked vLLM runtime and fixed workload, preserving effective model, digest and runtime metadata. Record gateway time to first token, decode output tokens per second and end-to-end latency beside the direct-vLLM results to expose gateway overhead. | runtime_check | clarified: DEI-5, DEI-24; explicit: user 2026-11-26 executor amendment |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Model artifact missing or corrupt | No silent substitution; load fails with typed status | AC-02, AC-03 |
| Queue at capacity | Reject or time out within declared limits | AC-05 |
| Model switch after a run starts | Effective model/digest remains attributable to each response | AC-01, AC-06 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-21 | In scope | Planning gate for AC-01 through AC-06 before member implementation |
| DEI-22 | In scope | AC-01 |
| DEI-23 | In scope | AC-03 |
| DEI-24 | In scope | AC-06 |
| DEI-25 | In scope | AC-04 |
| DEI-26 | In scope | AC-05 |
| DEI-40 | In scope | AC-02 |

## Approval and change control

- Canonical repository: cdke-models-api-service.
- Common implementation PLAN: ../DEI-2/PLAN.md.
- Implementation approval: pending review of this SPEC and the common PLAN.
- No branch, commit, push, PR, cloud provisioning or tracker transition is authorized by this draft.
- Material changes to scope, ACs, checks or dependencies require renewed review.
- Retired AC IDs: none.

## Risks and open decisions

- Actual transport and runtime choices must be resolved at their named train gates; changes to this proposed contract return to planning.
- No implementation, QA, CI or runtime outcome is claimed by this SPEC.
