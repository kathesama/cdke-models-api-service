# DEI-56: Train planning changelog

## 2026-11-29 UTC

- Read Jira DEI-56 through DEI-62 and DEI-63. The seven local members are in active sprint 548 and have no subtasks. DEI-63 has its own cloud scope.
- Verified the boundary proposal digest, the current GitHub/local main baseline and the earlier candidate branch comparison. Read historical docs and model evidence by immutable revision `f9403c44176436d127f6b4afdb08d3036e380c19`, preserving the untracked work in the current checkout.
- Prepared one common PLAN, seven SPEC files and the anchor's STATUS and SELF-REVIEW for human review. No runtime or Jira lifecycle change was executed during draft preparation.
- Verified the draft package structure with Python locally. All seven member SPEC files have 22 unique qualified ACs in total, all 22 are mapped in the sole common PLAN, and all four common anchor documents are present. Recorded digests in STATUS. This check does not represent native validation of the still-pending canonical Git branch or candidate behavior.

## 2026-11-29T22:11:00+00:00 | Review revision

- Updated DEI-57 and the common PLAN for JSON chat completions. Planned an HTTP 400 unsupported_streaming check with a vLLM call count of zero. Moved the tokenizer and context check to the local development fixture.
- Made DEI-59 local calibration independent of DEI-63. DEI-62 hands off the 60 s consumer margin check for real GKE integration after the stub spike. The cloud result does not gate the remaining local stories.
- Updated the DEI-2 description in Jira and verified it by read-back. JQL returned exactly DEI-56 through DEI-62 for those keys in active DEI Sprint 2 (548), all To Do.
- Codex verified the review draft with a local Python check (exit 0), matching 22 unique qualified ACs from seven SPECs to 22 PLAN rows and recalculating the SHA-256 from eight files. Review input digest: 8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321. Runtime and implementation checks remain pending.

## 2026-11-29T22:19:55+00:00 | DEI-56 execution start

- Katherine Aguirre approved the HTTP/JSON bundle `8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321` in chat. Verified it before copying to `feat/DEI-56-onprem-generation-gateway`, based on `9619752966f6389511ea3dc0616869a229aa6abd`. The 72 untracked Python caches stayed in the original worktree.
- Drafted the boundary ADR and corrected README and AGENTS project context. Inventoried 252 paths by blob at prototype revision `f9403c44176436d127f6b4afdb08d3036e380c19`. Jira was observed read-only.

## 2026-11-29T22:43:43+00:00 | DEI-56 review and DEI-57 gateway contract

- Verified the frozen bundle, the complete source inventory, and native workspace and plan checks. DEI-56 is ready for local review.
- Implemented the four-operation JSON gateway and versioned OpenAPI. Historical RED had two behavior assertion failures. Candidate regression passed 17 tests.
- Recorded the observed check scope and results in [DEI-57 checks](evidence/DEI-57/checks.md). Jira remains at the observed sprint state.

## 2026-11-30T00:14:54+00:00 | DEI-58 local review

- Verified all six pinned shards offline, passed 23 Python tests, and measured 120 valid JSON generations across both models and both paths on one visible RTX 5090. The initial device-reservation check rejected two visible CUDA devices. Readiness, effective kernels, versions, timings and raw samples are retained under evidence/DEI-58.

## 2026-11-30T00:23:43+00:00 | DEI-59 local execution

- RED observed readiness returning 200 during outage and no upstream cancellation on client disconnect. After implementing typed timeouts, readiness, metrics and cancellation, the full local test selection passed 27. The first GPU calibration cold request hit the 32 s budget. The repeat records unmeasured warmup before applying the calibrated request limits.

## 2026-11-30T00:40:20+00:00 | DEI-59 local review

- Passed 27 tests. Captured 16 load waves per model and cancellation with no remaining runtime requests. Gemma runtime stop produced typed HTTP 503 in 2.43 s; restart restored HTTP 200. Selected two active requests, four waiting, 6 s queue wait, 32 s upstream and 45 s total, as evidenced in DEI-59 and ops/compose/capacity.env.

## 2026-11-30T00:49:31+00:00 | DEI-60 local review

- Compose rendered exactly two services and no default published ports. The RTX 5090 fixture ran with a private network, read-only mounts and a loopback-only gateway. Gateway restart and rotation passed (old 401, new 200). The original PostgreSQL container was unchanged. The initial Triton noexec failure was resolved with its bounded executable cache mount.

## 2026-11-30T01:09:45+00:00 | DEI-61 local verification complete

- Resolved the first QA and CR observations in the candidate. Recorded exact weight and admission checks, rejected incomplete generations, verified mounted shards at startup, pinned the configured alias and re-ran secret hygiene. The functional upgrade rejected an alias mismatch, restored the prior gateway image and redeployed the candidate with HTTP 200. The final source-bound local gate passed 33 tests and the private stub and runtime build. Runtime rebuild is build-only; physical checks use the pinned image.

## 2026-11-30T01:09:47+00:00 | DEI-62 consolidated review

- Prepared the consumer fixture and GKE handoff with exact candidate and runtime image IDs, operator instructions, DEI-63 status and the separate DEI-64 end-to-end 60 s check. The final 33-test run includes the consumer fixture. Jira observations were read-only.

## 2026-11-30T01:27:44+00:00 | DEI-62 final local review

- Recorded scoped execution and source attribution for the already observed DEI-58 and DEI-59 GPU runs and the original test-first observation. DEI-62 now conveys the exact evidence-selection rule. Its independent runbook walkthrough and interface corrections are retained. Re-ran 33 tests and the isolated stub with the protected Windows ACL. Discarded the consolidated cycle whose Git state changed; preserved its audits and resumed fresh independent reports on the corrected candidate.

## 2026-11-30T02:28:27+00:00 | DEI-56 through DEI-62 local handoff

- Verified seven frozen SPECs and 22 mapped criteria. Both native Alexandria checks and the worktree whitespace checks passed. The local regression suite passed 37 tests.
- Verified 12 Qwen profile files and 16 Gemma profile files. Repeated the citation-bearing development checks, 120 matched benchmark responses and 16 capacity waves per model on the RTX 5090. Both models returned six valid responses and four HTTP 429s in the 10-request wave under the selected profile. The controlled vLLM outage returned 503 and recovered to 200.
- Verified physical startup, external bearer rotation and a functional rollback for `sha256:f5924855697f2232231c9cbe62db00d8c4762c1594b7d9847ccdc12529c8bffd`. The candidate rejected a mismatched manifest, the prior gateway generated after restoration, and redeployment succeeded. The original PostgreSQL container remained unchanged.
- Independent QA reported `Pass with risks for the DEI-56 through DEI-62 consolidated local technical QA handoff.` and code review reported `Ready for the CR technical assessment of the DEI-56 through DEI-62 consolidated local handoff.`. The read-only host audits for [QA](evidence/DEI-61/reviews/qa-recheck.json) and [code review](evidence/DEI-61/reviews/cr-recheck.json) attest the reviewed inputs and report identities. Hosted CI and the real GKE link remain separate from the verified local handoff.

## 2026-11-30T12:00:34+00:00 | DEI-61 checkout reproducibility

- Reproduced a Windows checkout mismatch with Git core.autocrlf=true. Git projected 52 CRLF lines into the pinned model manifest, changing its SHA-256 and causing the startup identity check to reject it. Added path-scoped LF attributes for the gateway inputs and the frozen planning and evidence records.
- A disposable Git checkout with the same autocrlf setting preserved all 44 selected candidate files byte-for-byte. Verified the model manifest pin, three other runtime-lock inputs, the current benchmark workload against both GPU receipts, and the approved SPEC/PLAN bundle. [Checkout check](evidence/DEI-61/windows-checkout.json)

## 2026-11-30T13:05:11+00:00 | DEI-56 gateway PR evidence

- The approved Alexandria PR template was published on the existing branch. The PR targets main and remains under human control. Refreshed only the presentation of current QA evidence. The original review findings and reviewer identity history remain unchanged. The original report is linked from QA.md.
- Verified the current section layout with the native evidence checker. Recorded 37 passing tests and 90 percent gateway statement coverage, plus the actual GitGuardian result at the template commit. Hosted application tests remain unobserved.
