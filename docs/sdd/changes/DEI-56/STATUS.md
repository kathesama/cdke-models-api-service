# DEI-56: Train status

Current phase: local handoff verified for DEI-56 through DEI-62 on `feat/DEI-56-onprem-generation-gateway`. Katherine Aguirre approved this bundle in chat on 2026-11-29. All seven members are admitted to DEI Sprint 2 (548). Jira remains To Do.

| Order | Jira | SPEC | Qualified ACs | Current state |
|---|---|---|---|---|
| 1 | [DEI-56](https://kathesama.atlassian.net/browse/DEI-56) | [SPEC](../DEI-56/SPEC.md) | DEI-56 AC-01, DEI-56 AC-02, DEI-56 AC-03 | To Do, sprint 548. Local boundary and inventory review complete. |
| 2 | [DEI-57](https://kathesama.atlassian.net/browse/DEI-57) | [SPEC](../DEI-57/SPEC.md) | DEI-57 AC-01, DEI-57 AC-02, DEI-57 AC-03, DEI-57 AC-04 | To Do, sprint 548. JSON contract and both citation-bearing development prompt checks passed locally. |
| 3 | [DEI-58](https://kathesama.atlassian.net/browse/DEI-58) | [SPEC](../DEI-58/SPEC.md) | DEI-58 AC-01, DEI-58 AC-02, DEI-58 AC-03 | To Do, sprint 548. Both complete model profiles and the matched RTX 5090 benchmark verified. See evidence/DEI-58. |
| 4 | [DEI-59](https://kathesama.atlassian.net/browse/DEI-59) | [SPEC](../DEI-59/SPEC.md) | DEI-59 AC-01, DEI-59 AC-02, DEI-59 AC-03 | To Do, sprint 548. Both RTX 5090 calibration matrices, cancellations and controlled restart verified. |
| 5 | [DEI-60](https://kathesama.atlassian.net/browse/DEI-60) | [SPEC](../DEI-60/SPEC.md) | DEI-60 AC-01, DEI-60 AC-02, DEI-60 AC-03 | To Do, sprint 548. Compose startup, isolation, restart and bearer rotation verified. |
| 6 | [DEI-61](https://kathesama.atlassian.net/browse/DEI-61) | [SPEC](../DEI-61/SPEC.md) | DEI-61 AC-01, DEI-61 AC-02, DEI-61 AC-03 | To Do, sprint 548. 37 tests, local image build and stub smoke, physical upgrade and rollback verified. Independent QA and code review completed. |
| 7 | [DEI-62](https://kathesama.atlassian.net/browse/DEI-62) | [SPEC](../DEI-62/SPEC.md) | DEI-62 AC-01, DEI-62 AC-02, DEI-62 AC-03 | To Do, sprint 548. Handoff, consumer fixture, walkthrough and ACL evidence recorded. The local handoff passed its review gate. |

### Protected inputs and pending gates

- The consolidated [QA](QA.md) and [code review](REVIEW.md) passed the local delivery gate. The [physical package](evidence/DEI-60/complete-profile/compose-smoke.json), [local smoke](evidence/DEI-61/complete-profile/local-smoke.json) and [rollback](evidence/DEI-61/complete-profile/rollback.json) refer to the gateway image in the [UNLu handoff](../../../operations/gke-handoff.md).
- Historical local evidence is linked from [PLAN](PLAN.md) at `f9403c44176436d127f6b4afdb08d3036e380c19`. The candidate contract checks are recorded. Follow the evidence link for runtime coverage. Keep final evaluation inputs sealed and the historical branch unchanged.
- DEI-57 context measurement and DEI-59 admission calibration run locally. DEI-63 is To Do outside DEI Sprint 2 and can run its stub independently. The GKE consumer validates end-to-end headroom against its 60 s timeout after the spike, with the real gateway. This cloud check does not gate DEI-60 through DEI-62.
- Local implementation of the frozen package is approved. The previous branch request covers local branch creation and preservation of untracked files. Jira transitions, commits, remote delivery and cloud provisioning remain separate scope.

### Review input identity

Bundle SHA-256: `8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321`. Compute the bundle from lexically sorted UTF-8 lines with the path relative to `docs/sdd/changes/`, a space, the file SHA-256 and a single LF. Only the seven SPEC files and common PLAN are in this digest.

| Relative path | SHA-256 of file bytes |
|---|---|
| `DEI-56/PLAN.md` | `6d94546ace659ecbe06ea9b51284faa226ad8bda64920f212f3497dbe7d15e86` |
| `DEI-56/SPEC.md` | `c7b9c15310bf95989af2423cfaebade03d078689f1833bfd60524c5a7e64d1de` |
| `DEI-57/SPEC.md` | `9e7cd4ae5801421d26ab40b8d8021ef6becdd385e3b0cd03084b61f1bf9d7c5d` |
| `DEI-58/SPEC.md` | `8ed06ea9c1fceb8f9729da848e559bd060aed4f49ea48628834342c05abe0dc9` |
| `DEI-59/SPEC.md` | `0b3e77d452aea4ed198ea5f1f4411166a5c5675ed8ac79a79ef742675b197af1` |
| `DEI-60/SPEC.md` | `953a21d632f8c60996e173cb697865f43856447b1f796682bcf77993190ed1e2` |
| `DEI-61/SPEC.md` | `404fa8ed8bf89a8e99e8ab40e7d9a64eb8647e3cde99a5ab99e675229d708cd3` |
| `DEI-62/SPEC.md` | `644c1fca63b29eac218b91290157d33be4952a6076f1f52ccd93b03e9cdc255a` |
