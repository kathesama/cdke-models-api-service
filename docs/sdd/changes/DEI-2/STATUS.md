# DEI-2: current train status

Phase: Codex-local executor amendment approved; DEI-4 and DEI-10 local gates verified, DEI-5 In Progress.
Outcome: Preflight and DEI-3 documentation gate reviewed; DEI-4 transport and DEI-10 external state, stub stack, clean restore and RTX 5090 container selection passed. No real CDKE/model serving, benchmark, final evaluation or cloud result claimed.
Resume step: On the existing `feat/DEI-2-local-cdke` branch, verify DEI-5 sprint admission and implement its pinned 4-bit vLLM runtime and gateway. Keep sealed final truth out of implementation/calibration. The staged GitHub dispatcher is a superseded draft and is excluded from delivery.

## Snapshot

- Anchor: [DEI-2](https://kathesama.atlassian.net/browse/DEI-2).
- Repository: `cdke-models-api-service`, primary working copy on `feat/DEI-2-local-cdke`; branch HEAD `3d55e668000b80d847de53f37d5518529d6de840`, identical to `main` at branch creation. Recheck before execution.
- Source: active DEI sprint, thirteen stories and forty subtasks read on 2026-11-26.
- Installed Alexandria: 0.1.0-dev.0.
- Prior implementation approval: user message received 2026-11-26 for the original bundle SHA-256 below; independently computed from local bytes at 2026-11-26 04:43 UTC. The user's later 2026-11-26 instruction requested a Codex-local executor amendment, and the user explicitly approved restoration of the sealed rubric plus the exact amended 15-input bundle `c75457cae027371e8547c23fd78252f308199913b457fc77f530d4ae4d78aedb`. The superseded digest `086310dfd0bf6e187ecb22b2b4f3126018294f69400f89d6e18715a8745fb2e4` is not authorized.
- Prior approved bundle SHA-256: `0d957fff808957e10f89a5f43bfbbd0bf7a2e7878cdd8291cd941313f8d8eeb7` over lexically sorted repository-relative `<path> <file-sha256>\n` UTF-8 lines for the following historical frozen inputs:

| Prior approved input | SHA-256 |
|---|---|
| `docs/sdd/changes/DEI-10/SPEC.md` | `c72eb61ae7c09ca5efffd1782fc32bb9fa479ff6b33e4a39946e584f7786050e` |
| `docs/sdd/changes/DEI-11/SPEC.md` | `33d024f41a13208587e21b9844d5acec34d24079e3ad4e2fd6e95fb11c137eec` |
| `docs/sdd/changes/DEI-12/SPEC.md` | `97f7c01ff5c5ad75d728fe9039233d7c33fb3da603acaf546434434d04f0ec66` |
| `docs/sdd/changes/DEI-13/SPEC.md` | `80baa0b1f0a61f65886bafd27f432aa5388fe85811a4b0a811bbbd1937081463` |
| `docs/sdd/changes/DEI-14/SPEC.md` | `9796d75782a8e70c6abb1ba0422e0a7ca8a9c38a9d0323befe881ed7446dd00d` |
| `docs/sdd/changes/DEI-15/SPEC.md` | `9eb4c6b9193892ddf89ce7ac5ec8c31c38b4e2a561631ca0aed918013251da7f` |
| `docs/sdd/changes/DEI-2/PLAN.md` | `b139aa0e9162f687b1ba0866b990a8fff90bb1bcb79b594f15c8a13885a27ed5` |
| `docs/sdd/changes/DEI-3/SPEC.md` | `ad74c98885ce27cf2c4156984df44e2ee3741e0c4e7cee9e712f12b72b3510d0` |
| `docs/sdd/changes/DEI-4/SPEC.md` | `fd3c249a7503d43e572903f8a72982e8c6076fd23b5e4d0ae7110af26287c414` |
| `docs/sdd/changes/DEI-5/SPEC.md` | `3fbc63aa6478a6aaa28fa136ec61b4ec050a831f119912da5f5ec7524b559367` |
| `docs/sdd/changes/DEI-6/SPEC.md` | `e8167959334357eef7d79f51f0da0a58875f22d758755eb9c169f6a64ed4b15e` |
| `docs/sdd/changes/DEI-7/SPEC.md` | `1d84c75afe485120a0cf747f29faf3b1606c1d5faca8b8880bd28ebf99ad7610` |
| `docs/sdd/changes/DEI-8/SPEC.md` | `8b37cbd832249bbaf5924e483e2e3d175aa76fbea5887938081cc37b33b6de7a` |
| `docs/sdd/changes/DEI-9/SPEC.md` | `ac792f9afcd4ba6ae43e0759523a95f7b9b2f98478812a2bd671de47dbc07ad6` |

- Approved amended 15-input bundle SHA-256: `c75457cae027371e8547c23fd78252f308199913b457fc77f530d4ae4d78aedb`, computed by the same sorted `<path> <file-sha256>\n` method over the thirteen member SPECs, common PLAN and versioned judge protocol. Eight prior inputs changed, six retain their prior hashes and the protocol is new. This is the current authorized implementation baseline.

| Changed input | Proposed SHA-256 |
|---|---|
| `docs/sdd/changes/DEI-10/SPEC.md` | `e0a03737f087578c80fb3ee25f0bac64b88ff7059d76fb8329cc2e92fcca1999` |
| `docs/sdd/changes/DEI-13/SPEC.md` | `ae6fc7fcf918032c021e98ed8c5639d3554f57756e1d62c6796c6d91ebc1ac24` |
| `docs/sdd/changes/DEI-14/SPEC.md` | `2ee4416681b3f351ae015eda6f1e11a4987b48295339432e0e5eec391ff64f51` |
| `docs/sdd/changes/DEI-15/SPEC.md` | `872b354ad8fabe8ee594bd34c1baa4e72fca667199c09ee8339ddb805a03fdd0` |
| `docs/sdd/changes/DEI-2/PLAN.md` | `511660260c9e4048e0f51d665946ac944363c68296443c1816a1d147254f4d0c` |
| `docs/sdd/changes/DEI-4/SPEC.md` | `43df6fe5a6bae4666ffc139664cc1be277064b8b301cb2baa0345ca3dbb0085c` |
| `docs/sdd/changes/DEI-5/SPEC.md` | `2600846ed433697d10f098e053bc652a1684f7c7c5f8889ff6a3557868a389e0` |
| `docs/sdd/changes/DEI-9/SPEC.md` | `e93868d9ffa41f080dee78f768bd08677367d0827a3a4a9961d3a4335ad9b0b1` |
| `docs/evaluation/judge-protocol-codex-v2.md` | `b5918e50ced6523ae263fb1b2cacc94b61124fab40325078994479c0178085c2` |

- Delegation: local implementation, tests, verified reviews, reviewed pinned source downloads and controlled Docker/GPU checks through Codex on this host; the existing `feat/DEI-2-local-cdke` branch, normal signed/hooked commits, push and one review PR under the earlier scoped approval. Jira updates require observed verification and read-back; no merge or inferred final story closure. No UNLu cloud work. Preserve staged and unrelated work. The old remote-dispatch path is superseded by the approved Codex-local amendment.
- The prior approval froze 14 input bytes; the newly approved 15-input bundle is now frozen. The embedded proposed/pending labels in those approved files describe their authoring state, not a second approval gate. No AC is claimed complete until its observed checks run.
- The DEI-36 data-freeze generator and scoped test exist, DEI-3 has documentation-only author review, DEI-4/10 local infrastructure checks passed and DEI-5 has real GPU and gateway evidence. The complete CDKE application, CI, final evaluation and independent QA/CR remain unobserved.
- Alexandria `alisd 0.1.0-dev.0` was found by absolute path and `validate workspace` plus `validate changelog` passed on this planning revision. `validate spec-plan --ticket DEI-2` returned `SPEC_UNAVAILABLE` because the single-ticket validator expects an epic SPEC; the train uses thirteen member SPECs. The revised mapping has 13 SPECs, 46 ACs, 46 PLAN references, 46 SELF-REVIEW rows and all 40 child keys represented; repeat the structural audit after any further edit.

## Ordered member references

| Order | Member | SPEC | AC count | Jira state | Current step | Evidence/next gate |
|---|---|---|---:|---|---|---|
| 1 | DEI-3 | [SPEC](../DEI-3/SPEC.md) | 3 | In Progress, read back 2026-11-26 | Local design gate reviewed | DEI-3 AC-01/02/03: named ADR, diagram and contingency review in CHANGELOG; shared PR/independent review pending |
| 2 | DEI-4 | [SPEC](../DEI-4/SPEC.md) | 5 | In Progress, read back 2026-11-26 | Local transport gate passed; common PR review pending | AC-01/02/03/04/05 Covered by design review, direct host proof and disposable Docker stub; real service remains later work |
| 3 | DEI-10 | [SPEC](../DEI-10/SPEC.md) | 4 | In Progress, read back 2026-11-26 | Local stack gate passed; common PR review pending | AC-01/02/03/04 Covered by inventory, clean restore, 1/2/3 stub routing, GPU probe and secret checks |
| 4 | DEI-5 | [SPEC](../DEI-5/SPEC.md) | 6 | In Progress, read back 2026-11-26 | Local gate passed; common PR review pending | Both 4-bit models and real gateway benchmarked on RTX 5090; admission, outage/recovery and E5 CPU/GPU observed; six ACs covered in SELF-REVIEW |
| 5 | DEI-7 | [SPEC](../DEI-7/SPEC.md) | 4 | In Progress, read back 2026-11-26 | Local gate passed; common PR review pending | Complete CKAN source snapshot, deterministic v0/v1 PostgreSQL index, development-only v1 and real gap/outage proof; four ACs covered in SELF-REVIEW |
| 6 | DEI-8 | [SPEC](../DEI-8/SPEC.md) | 3 | In Progress, DEI-35 transitioned 2026-11-26 | Local gate passed | 3,326 E5 vectors, real v0/v1 hybrid probe, 24-item development pilot, frozen threshold 0.842, citation tests, 94 fresh tests; common independent QA/CR pending |
| 7 | DEI-6 | [SPEC](../DEI-6/SPEC.md) | 4 | In Progress with DEI-28/29/30, read back 2026-11-26 | Local gate passed | Real D01/D17 API, D02 gap/delta/repeat, evaluation freeze and 503 without new gap; 112 fresh tests; common independent review pending |
| 8 | DEI-12 | [SPEC](../DEI-12/SPEC.md) | 3 | In Progress with DEI-47/48, read back 2026-11-26 | Local gate passed | Real API telemetry, Prometheus/Loki/Grafana read-back and controlled alert checks recorded; shared independent QA/CR pending |
| 9 | DEI-11 | [SPEC](../DEI-11/SPEC.md) | 3 | In Progress with DEI-45/46, read back 2026-11-26 | Local gate passed | Real API/gateway with delayed private runtime: admission, queue full, wait timeout and recovery observed; shared independent QA/CR pending |
| 10 | DEI-13 | [SPEC](../DEI-13/SPEC.md) | 3 | In Progress with DEI-49/50/51, read back 2026-11-26 | Hosted CI gate blocked by GitHub account billing | AC-03 WSL2 candidate/rollback passed; AC-01/02 local equivalents passed, but GitHub allocated no runner to PR #1; do not start DEI-14 before hosted CI succeeds |
| 11 | DEI-14 | [SPEC](../DEI-14/SPEC.md) | 2 | To Do on 2026-11-26 | Future member | DEI-13 local gate; no AC covered |
| 12 | DEI-9 | [SPEC](../DEI-9/SPEC.md) | 4 | To Do on 2026-11-26 | Future member | DEI-36 early input sealed; final evaluation awaits DEI-14 local gate |
| 13 | DEI-15 | [SPEC](../DEI-15/SPEC.md) | 2 | To Do on 2026-11-26 | Future member | DEI-9 local gate; no AC covered |

DEI-21, DEI-27 and DEI-36 are preflight subtasks with verified deliverables and Jira status name `Done` after separate read-back of To Do -> In Progress -> In Revision -> Done on 2026-11-26. Jira returned status category `In Progress` for its status named Done; do not silently reinterpret that metadata. This does not close their DEI-5/DEI-6/DEI-9 parent stories. The single-ticket `alisd validate spec-plan --ticket DEI-2` is inapplicable to a train without an anchor SPEC; its `SPEC_UNAVAILABLE` is a tool limitation, neither a failed acceptance criterion nor a prerequisite for starting. The read-only audit of 13 SPECs, 46 criteria and 46 PLAN references is retained as a review, not represented as an automated validator. DEI-36 prepared 24 development questions (16 sourced, 8 absent) and 25 final questions (20 sourced, 5 absent) against the public Portal Nacional de Datos Publicos CKAN catalog; the final set was sealed before any member implementation. DEI-9 remains member 12 and its remaining ACs are not claimed. DEI-16 is a nonblocking teacher follow-up unless the teacher rejects the baseline sizes.

## Current gaps and next permitted action

- DEI-4 selected the local HTTP/1.1 JSON transport after a Windows-to-WSL2 Docker stub spike; `DEI-4-transport-spike.json` records 200, 401, 504, 503, recovery and private port inspection with cleanup. The stopped-gateway path took about 4 seconds because of Docker service-name resolution; DEI-6 must enforce a real API end-to-end deadline. DEI-4 AC-05 has a direct WSL2 host proof in `DEI-4-host-probe.json`: Windows and Ubuntu both identify the RTX 5090 (32607 MiB, driver 617.14); Ubuntu accesses Docker server 29.9.3 through `docker.exe` WSL interop because native Docker WSL integration is disabled. DEI-10 then proved Docker GPU passthrough and effective RTX 5090 selection in `DEI-10-gpu-probe.json`; this is not a vLLM compatibility or benchmark result. The 24/25 disjoint query sets and their source snapshot are authored and sealed at `evaluation/datasets/` under `seal.json` SHA-256 `1aab06159f394d2c869f528818860f337ea10a15327f6866846a0c7bb2949896`; `final.json` SHA-256 `a23740167d73d23fa563bb6cd0f5765613cb18c47719652e66600c66035aab6e`. Do not inspect final answers during v1 construction or calibration. Gemma 4-bit vLLM support remains a runtime gate.
- A read-only AC mapping audit counted 13 SPECs, 46 distinct member-qualified AC IDs and 46 PLAN references, with zero missing/extra IDs; this is a named review rather than a successful `spec-plan` command. The official Portal Nacional de Datos Publicos identifies its public CKAN catalog at `https://datos.gob.ar`; a paginated read-only snapshot observed 1293 unique IDs, complete page counts and 36 public CC BY 4.0 metadata sources. The negative items assert only the absence of their *exact dataset titles* from that catalog snapshot, not absence of arbitrary facts in linked resources. A separate audit confirmed split, disjointness, source fields, negative titles and hashes; four live `package_show` samples matched the frozen metadata. No final answers were used for calibration.
- The train is now on `feat/DEI-2-local-cdke`. A one-time branch recovery created the branch at the existing `HEAD` without changing the 33 pending path states or index; the pre/post preservation manifest matched exactly (SHA-256 `35a41af5d41a39991efd4c5b3f21395eca44def56049b85bd565aa1638c716b9`). The installed create-branch skill still rejects pending work when departing another branch; this Alexandria process defect is tracked in [ALISD-109](https://kathesama.atlassian.net/browse/ALISD-109), not a CDKE implementation gate. No commit, push or PR is claimed.
- Both staged and unstaged `git diff --check` passed after re-staging the plan files and normalizing `AGENTS.md` to LF. `.gitattributes` pins LF for root instructions and this train's planning files.
- Under the approved amendment, Codex owns preparation, direct local execution and evidence for DEI-10 AC-03, DEI-5 AC-03/AC-06, DEI-14 AC-02 and DEI-9 AC-04. DEI-4 AC-05 and DEI-10's container GPU check passed on the actual Windows/WSL2/RTX 5090 host. The model runtime and comparative hardware checks remain open; Katherine is not assigned to execute them.
- DEI-13 retains GitHub-hosted runners for non-GPU CI, with private-repo compute usage tracked. Local GPU and rollback checks use Codex's scoped host commands under the approved amendment. No GitHub self-hosted runner or default-branch dispatcher is part of the amended train.
- A staged draft `.github/workflows/local-gpu.yml` exists from the prior remote-execution plan; its working-copy SHA-256 is `9d670c6cbe030f93920d7d13410bccdfe81221b598f8ec4548793820d433d7fa`. Preserve it during amendment review, then exclude it from delivery; it is not approved for publication on `main`. DEI-4 selected local HTTP/1.1 transport and DEI-5 subsequently verified real vLLM and gateway serving.
- The versioned DEI-36 rubric defines two separately contextualized agent judges for all 100 valid final responses, at most three scored development pilots (one initial pass and two revision-and-repilot cycles), and a quadratic-weighted kappa threshold of 0.61 with complete disagreement evidence. Failure at the third pilot stops final scoring for methodology review. Judge identities and agreement have not been observed.
- The approved Codex-local judge identity amendment is in `docs/evaluation/judge-protocol-codex-v2.md`. After the user's explicit approval, `docs/evaluation/rubric.md` was restored to its sealed SHA-256 `2891ad19af4b215350bd2c82920ee50f24d032968b84457ed62e5f2a4abc1a96`, matching `seal.json`. The historical rubric's Devin identity sentence is superseded for future runs by the separately versioned protocol. No final data or seal file was edited.
- DEI-5 local gate passed with Qwen3 14B-AWQ and Gemma 3 12B GPTQ 4-bit under one pinned vLLM/WSL2 runtime and the actual RTX 5090. Each model has 30 direct and 30 final-image gateway measurements on the same synthetic workload; their different quantization methods are disclosed, so model-only attribution is not claimed. E5-small passed actual CPU and CUDA/5090 probes. The gateway's bounded queue rejected excess load, reported runtime outage as 503 and recovered after restart with unchanged Gemma weight hashes. `DEI-5-*final*`, `DEI-5-capacity-probe.json`, `DEI-5-outage-probe.json`, `DEI-5-recovery-probe.json` and the append-only CHANGELOG hold the observed details. Fresh scoped tests passed 58/58. The invalid TorchAO Gemma attempt and older superseded benchmarks remain retained only as history; the local gate does not imply consolidated independent QA/CR, PR or final Jira closure.
- The installed `alisd 0.1.0-dev.0` `validate workspace --ticket DEI-2` returned clear (exit 0); `validate spec-plan --ticket DEI-2` returned `SPEC_UNAVAILABLE` (exit 2) because this single-ticket command expects an epic SPEC. It is inapplicable, not a mandatory structural gate for the approved train. `alisd self-update` was attempted but had no usable release credential; this warning does not block work with the installed version. `alisd install` refused an uncommitted tracked worktree without altering it. No reset or stash performed.
- This mutable STATUS is not approval, an acceptance contract or runtime evidence. Requirements remain in member SPECs; factual work goes in append-only CHANGELOG.
