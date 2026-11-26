# DEI-9: Reproducible local two-model by two-corpus evaluation

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-9 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Compare retrieval, answer quality, abstention and latency without evaluation leakage.

- In scope: Development/final sets, Codex-run local execution, frozen configuration, metadata and final 2 by 2 run.
- Out of scope: Cloud Storage or cloud fallback in model comparison.
- Dependencies: Sealed final question set prepared before v1; local outputs of DEI-5 through DEI-14.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Before v1 construction or calibration, seal disjoint sets of 24 development queries (16 answerable, 8 absent from the Portal) and 25 final queries (20 answerable, 5 absent), with source truth, a predefined rubric and correct-abstention rule. The final set cannot drive enrichment, prompts, thresholds or model selection. | review_check | explicit: DEI-9, DEI-36; inferred: PM review development-set size |
| AC-02 | Version the prompt, ordinal rubric scale/weights/aggregation, judge instructions and agreement protocol as repository files. Preserve the DEI-36 sealed rubric bytes; any development-pilot change to scoring dimensions, weights, scale or aggregation creates a new rubric version with renewed approval, not an in-place edit. In metadata.json record the sealed and active rubric hashes when different, other prompt/protocol hashes, generation parameters, model digest, quantization method/bit width, activation/KV dtype, vLLM/PyTorch/CUDA/driver versions, backend, code/corpus version, masking/randomization seed, and each judge's provider, model family, exact model/version and parameters. Neither judge may belong to the Qwen or Gemma families. | automated_test | explicit: DEI-9, DEI-38; inferred: PM dual-judge protocol; user 2026-11-26 executor amendment |
| AC-03 | Run Qwen3 14B-AWQ and Gemma 3 12B against v0 and v1 with fixed prompt, parameters and retrieval; compute Hit@k/MRR on answerable queries and rubric/citation/abstention/latency/error metrics by model. Implement quadratic-weighted Cohen kappa for paired ordinal overall-rubric scores, with tests on agreed, disagreed and missing-score inputs. | automated_test | explicit: DEI-9, DEI-37; inferred: PM agreement protocol |
| AC-04 | Codex runs four frozen final cells directly on the actual RTX 5090, disables fallback and invalidates outage-affected runs. Before the final run, pilot both judges on development responses in one initial scored pass and at most two revision-and-repilot cycles, for three scored pilots maximum. Revise only the rubric/judge protocol on development responses, log each version, paired scores, disagreements and quadratic-weighted kappa, and freeze the rubric scale, weights, aggregation, judges and instructions only if the predeclared kappa reaches at least 0.61. If the third pilot remains below 0.61, stop before final scoring and request a reviewed methodology change; do not add iterations or tune on final data. On all 100 valid final responses, a primary agent judge and an independent reviewer agent in a separate context each score every response; the reviewer never sees primary scores or rationale. Codex may be the primary judge only if its provider, model family and exact model/version are disclosed and recorded; otherwise use a separately configured identifiable primary agent judge. Mask model/corpus labels, randomize response order, record both complete score sets and every disagreement, and report final kappa against the 0.61 threshold. Prefer a different provider or model family for the independent judge; record both identities. If final agreement is below threshold, report rubric model ranking as unreliable without retuning on final data. Disclose agent-performed rather than human grading. | runtime_check | explicit: DEI-9, DEI-39; inferred: PM dual-judge protocol; user 2026-11-26 executor amendment |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| One final question lacks Portal evidence | Correct abstention is counted by the predefined rule | AC-01, AC-03 |
| Backend outage during a run | Mark that run invalid rather than count a knowledge gap | AC-04 |
| Prompt changes after freeze | Create a new version/run rather than mutate prior metadata | AC-02, AC-04 |
| Either judge's provider, family or exact model/version cannot be identified | Do not claim reproducible judge identities or score the final set until disclosed judge configurations are approved | AC-02, AC-04 |
| Final judge agreement is below 0.61 | Retain all scores and disagreements; report the rubric comparison as unreliable without tuning on final responses | AC-04 |
| Third development judge pilot is below 0.61 | Retain all three pilots and stop final scoring until the methodology is reviewed and approved | AC-04 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-36 | In scope, early planning prerequisite | AC-01 |
| DEI-37 | In scope | AC-03 |
| DEI-38 | In scope | AC-02 |
| DEI-39 | In scope | AC-04 |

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
