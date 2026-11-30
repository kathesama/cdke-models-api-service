# DEI-63: Planning status

Phase: Live acceptance verified and local PR handoff passed.
Target: `cdke-models-api-service`.
Base: `main` at `8733e7807f1c0323cc587928604638628329c026`, the merge of gateway PR #2.
Branch: `feat/DEI-63-cloudflare-internet-spike`.

The maintainer clarified that DEI-63 is implemented and delivered entirely in the CDKE repository. The prior package named the cloud consumer. Its approved files remain historical. The seven acceptance criteria and local Bruno test scope carry forward. DEI-64, DEI-68 and real Prometheus integration belong to their existing follow-up stories.

At branch departure the primary CDKE copy was clean on `main`. The repository-local exclude ignored 72 Python caches. The first spike commit adds the repository-wide rules to the tracked `.gitignore`.

Read back the updated [DEI-63 issue](https://kathesama.atlassian.net/browse/DEI-63) at 14:57 ART on 2026-11-30. The title and description identify the on-premise spike in CDKE. `cdke-onprem-gateway` replaced `cdke-unlu-cloud`. The issue remains `To Do`, under DEI-2, with zero subtasks.

The DEI-64 handoff will pin the exact tested CDKE commit and Bruno collection path. PR review will treat committed evidence as public.

## Package identity

| Candidate file | SHA-256 |
|---|---|
| `DEI-63/PLAN.md` | `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a` |
| `DEI-63/SPEC.md` | `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a` |

Bundle SHA-256: `6c7fc2bfa951088b14f5474ff1e1c89931ad7aa9c9725e57af801be54c5b20be`.

The bundle hashes the lexically sorted UTF-8 records `<path> <file SHA-256>\n`. Paths are relative to `docs/sdd/changes/` and each record ends with one LF.

Katherine authorized this layout amendment in Codex, instructing the agent to proceed with the spike and Bruno moves. The two files above are frozen. The approved delegation covers branch, implementation, staging/commit, push and PR for CDKE. Live provider actions retain separate scope.

The shared ignore rules and frozen plan were recorded in signed commit `4c510c5b98a2aad41738b83fd1dc7faff07775b4`. See the [local evidence](evidence/local-validation.md) for individual AC results. The signed branch is ready for authorized PR publication and human merge.

## Local review

QA cycle 4 gave **Pass with risks** for local functional preflight on signed commit `7df58871dd034e08255fa55c72fced04a64e8e81`. QA P1 through P4 and REV P1 through P2 were closed after read-only independent verification. CR verified its fixes on the exported diff. Its sandbox did not run the unit tests or compute digests independently. The implementing session recorded those checks. Raw independent reports and invocation records are retained locally.

The candidate passed 14 unit tests and 37 gateway regressions, with 84% branch coverage of the origin, timing probe and receipt normalizer. Bruno 4.4.0 recorded the local deadline at 60.218 s without HTTP response and a simulated 524 at 185.024 s. The local Docker origin answered readiness with zero published ports, and the temporary container and network were removed. Bot Fight Mode was enabled in the Cloudflare baseline. This was the baseline before the live attempts.

The spike moved to `docs/spikes/dei-63/` and the versioned collection moved to root `bruno/`. Historical runs retain their original commit and paths.

The [layout validation](evidence/layout-validation.md) records the relocated checks. DEI-63 Jira and Bruno Desktop were verified on the new collection location. Six local legacy directories contained only ignored Python caches, with 24 files copied to local backup before removal.

Independent QA rated the relocation **Pass with risks** on `4baad882c6bee037c7dd27f34311e9cdfb7feea6`. CR verified the runbook fix against the exact export. The implementing host verified the read-only session records, candidate identity and unchanged status including ignored paths, and closed QA P5 and REV P3. The raw review reports are retained locally with the reported sandbox limits. This review covered the local relocation.

## Live Cloudflare gate

At 20:05 UTC, Bruno received four HTTP 403 challenges from Cloudflare Security level, rule `iuam`. The dedicated provider and Docker resources were withdrawn and independent public DNS returned NXDOMAIN. The [live evidence](evidence/live-cloudflare.md) records the receipt correction and the remaining ACs. Katherine approved the temporary exact-host Under Attack rule. The subsequent run passed authorized calls, denials, deadlines, the real 524 and connector cutoff/recovery. Replacement credentials returned 401 on the immediate check after policy read-back. DNS, Access, the tunnel and the temporary rule were withdrawn. The isolated recheck succeeded after 11.875 s of readiness polling. Both retired Access identities were denied at the edge, the retired bearer was denied at the stub, and the replacement identities passed the last four checks. The live evidence covers all seven criteria and the temporary rule is absent. The DEI-64 handoff pins the tested commit and measured timeout margin.

The first PR-handoff review raised incomplete receipt assertions, connector identity/isolation evidence and missing chronological revocation evidence. The reporter was hardened in `bb80f9f`. The final live matrix and local isolation and signature checks are retained in the linked evidence. The fresh reviewers independently verified the fixes. The closing gate returned QA Pass and code review Ready with all seven ACs Covered and zero open findings.

The closing review input is `ca2f848a094ba97b87064b46d023e383eee2b618`. The parent verified the unchanged branch, HEAD, ignored-path status and exact prior report content. The host returned scoped read-only reviewer tool-use attestations and the final report text. QA recorded one incidental generic marker line from a search across the other report and repeated the check on the authorized files. The search exposed no verdict or findings. Remote CI has no configured workflow on the branch. Human integration remains pending.
