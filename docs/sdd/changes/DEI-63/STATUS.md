# DEI-63: Planning status

Phase: Local functional preflight complete with risks. Live provider window and final acceptance remain pending.
Target: `cdke-models-api-service`.
Base: `main` at `8733e7807f1c0323cc587928604638628329c026`, the merge of gateway PR #2.
Branch: `feat/DEI-63-cloudflare-internet-spike`.

The maintainer clarified that DEI-63 is implemented and delivered entirely in the CDKE repository. The prior package named the cloud consumer. Its approved files remain historical. The seven acceptance criteria and local Bruno test scope carry forward. DEI-64, DEI-68 and real Prometheus integration belong to their existing follow-up stories.

The primary CDKE working copy is clean on `main`. The existing 72 Python cache files are ignored by the repository-local exclude file. The first spike commit adds the repository-wide rules to the tracked `.gitignore`.

Read back the updated [DEI-63 issue](https://kathesama.atlassian.net/browse/DEI-63) at 14:57 ART on 2026-11-30. The title and description identify the on-premise spike in CDKE. `cdke-onprem-gateway` replaced `cdke-unlu-cloud`. The issue remains `To Do`, under DEI-2, with zero subtasks.

The DEI-64 handoff will pin the exact tested CDKE commit and Bruno collection path. PR review will treat committed evidence as public.

## Package identity

| Candidate file | SHA-256 |
|---|---|
| `DEI-63/PLAN.md` | `5f36ebb52116ed1ffa624959c5026081969ab674ac7a856f02024e0a3c9af899` |
| `DEI-63/SPEC.md` | `29275e168e05c0fd745dbdb43d65ee61fb5373dd2773ec7d8ca96aeeb2482b84` |

Bundle SHA-256: `a32b690ddf042b3de5023a1f9750a8afc7dcb2ad1cea23fe577bb46596288d85`.

The bundle hashes the lexically sorted UTF-8 records `<path> <file SHA-256>\n`. Paths are relative to `docs/sdd/changes/` and each record ends with one LF.

Katherine approved this bundle on 2026-11-30 in Codex, replying “aprobado” immediately after the digest was presented. The two files above are frozen. The approved delegation covers branch, implementation, staging/commit, push and PR for CDKE. Live provider actions retain separate scope.

The shared ignore rules and frozen plan were recorded in signed commit `4c510c5b98a2aad41738b83fd1dc7faff07775b4`. See the [local evidence](evidence/local-validation.md) for individual AC results. The Cloudflare endpoint has no live observation in this package. The push and PR gate remain pending live evidence.

## Local review

QA cycle 4 gave **Pass with risks** for local functional preflight on signed commit `7df58871dd034e08255fa55c72fced04a64e8e81`. QA P1 through P4 and REV P1 through P2 were closed after read-only independent verification. CR verified its fixes on the exported diff. Its sandbox did not run the unit tests or compute digests independently. The implementing session recorded those checks. Raw independent reports and invocation records are retained locally.

The candidate passed 14 unit tests and 37 gateway regressions, with 84% branch coverage of the origin, timing probe and receipt normalizer. Bruno 4.4.0 recorded the local deadline at 60.218 s without HTTP response and a simulated 524 at 185.024 s. The local Docker origin answered readiness with zero published ports, and the temporary container and network were removed. Bot Fight Mode was enabled in the Cloudflare baseline. The scoped approval for the live window remains pending.
