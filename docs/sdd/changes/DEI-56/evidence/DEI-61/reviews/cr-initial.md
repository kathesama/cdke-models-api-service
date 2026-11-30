# DEI-56: code review

## Verdict

**Not ready for the DEI-61 local package gate.** The selected package contains local test, GPU, Compose and rollback receipts, but the source and proof leave five related findings open. This verdict assesses the local package only. DEI-62 handoff and cloud integration remain later gates.

## Reviewer identity

- **Role and scope:** Fresh read-only Codex CR review of the uncommitted `feat/DEI-56-onprem-generation-gateway` working tree. Base and current HEAD: `9619752966f6389511ea3dc0616869a229aa6abd`. No prior `REVIEW.md` existed.
- **Input identity:** The 63 selected files matched their SHA-256 values in the CR `input.json`. Manifest SHA-256: `06e464098f8da3c791a284a11ccad55857c29c3289df7282e38a9cd532f038f8`. SHA-256 of the base diff, excluding `QA.md` and `CHANGELOG.md`: `228911520827b81667c86d94feb8033e25e0f00e07fe91b70c56319f726c90b9`. The review considered that diff and the selected untracked files together.
- **Frozen acceptance inputs:** `DEI-56/PLAN.md` `6d94546ace659ecbe06ea9b51284faa226ad8bda64920f212f3497dbe7d15e86`; SPEC digests: DEI-56 `c7b9c15310bf95989af2423cfaebade03d078689f1833bfd60524c5a7e64d1de`, DEI-57 `9e7cd4ae5801421d26ab40b8d8021ef6becdd385e3b0cd03084b61f1bf9d7c5d`, DEI-58 `8ed06ea9c1fceb8f9729da848e559bd060aed4f49ea48628834342c05abe0dc9`, DEI-59 `0b3e77d452aea4ed198ea5f1f4411166a5c5675ed8ac79a79ef742675b197af1`, DEI-60 `953a21d632f8c60996e173cb697865f43856447b1f796682bcf77993190ed1e2`, DEI-61 `404fa8ed8bf89a8e99e8ab40e7d9a64eb8647e3cde99a5ab99e675229d708cd3`, DEI-62 `644c1fca63b29eac218b91290157d33be4952a6076f1f52ccd93b03e9cdc255a`.
- **Host record:** Filesystem sandbox reported read-only; no remote tool was called. An installed `codex-cli 0.171.0` was observed, but this session’s host version, exact spawn command, full effective tool inventory and invocation record were not exposed. Model: GPT-6; exact variant not exposed. Start time was not instrumented; first UTC clock observation was `2026-11-30T00:53:17Z`, last was `2026-11-30T00:57:21Z`.
- **Post-run control:** All 63 selected hashes still matched on recheck. The implementing host’s required full status and invocation-record comparison remains pending; this report does not claim that control passed.

## Findings

- **P1 · Related · blocking · High**
  - **New (reviewer, cycle 1):** `src/cdke/inference/api.py:69-86,334-345` accepts an assistant message with `content: null` and any nonempty `finish_reason`, then increments success and token metrics and returns HTTP 200. A truncated or textless completion can therefore count as a valid generation, contrary to the incomplete-response check in `DEI-56/PLAN.md:45` for **DEI-59 AC-02**. Reject incomplete or textless results with a typed failure before `telemetry.success()`, and add negative runtime-response tests.

- **P2 · Related · blocking · High**
  - **New (reviewer, cycle 1):** `ops/compose/compose.yaml:7,40-42` accepts the gateway model ID, runtime alias and external model folder independently. `src/cdke/inference/server.py:23-34` checks only the ID against the manifest; `src/cdke/inference/api.py:175-181,340-345` reports that manifest’s revision and digest after checking only the runtime’s served alias. A misconfigured folder can consequently be reported as the approved checkpoint without the gateway establishing that those weights were mounted. The supplied smoke script selects a consistent folder, so it does not exercise this case. Bind or validate the ID, alias and verified folder as one profile at startup, then test a mismatched selection. This affects effective identity and model-selection claims in **DEI-57 AC-01, DEI-58 AC-01 and DEI-61 AC-01**.

- **P3 · Related · blocking · High**
  - **New (reviewer, cycle 1):** `scripts/local-checks/verify_local_package.py:136-138,190-217` builds both “baseline” and “candidate” from the same checkout. `build()` at lines 36-39 changes only the image label. The different image IDs in `evidence/DEI-61/rollback.json:3-11` therefore show a switch between two labels of the same source, followed by an empty-secret startup failure. They do not demonstrate rollback to a **previously pinned version** required by **DEI-61 AC-02**. Stage the actual prior pinned image and candidate image by immutable IDs, inject the candidate failure, and record restoration of health and generation on the prior version.

- **P4 · Related · blocking · Medium**
  - **New (reviewer, cycle 1):** `scripts/ci/smoke.py:136-145` rebuilds a runtime image but runs its isolated stub with the gateway image. `evidence/DEI-61/local-smoke.json:7-8` records rebuilt runtime image `sha256:7595…` and locally pinned runtime image `sha256:4823…`; `evidence/DEI-60/compose-smoke.json:4` shows the GPU package used the latter. The rebuilt runtime artifact has no recorded runtime smoke, while the package uses a different artifact. Qualify the rebuild as a build-only check, or run and lock the rebuilt artifact with the applicable GPU checks before claiming it as the verified package image. This limits **DEI-61 AC-01 and AC-02**.

- **P5 · Related · blocking · Medium**
  - **New (reviewer, cycle 1):** `evidence/DEI-61/local-smoke.json:2-12` and `rollback.json:2-12` record timestamps, selected outcomes and image IDs, but omit the exact top-level invocations, observer, tool versions and a digest binding the executed gateway source and tests to this uncommitted candidate. The runtime-lock digest alone does not bind those inputs. The scripts describe possible commands; their presence does not establish which invocation produced each receipt. The DEI-58 artifact summary likewise has no execution timestamp or command. Retain sanitized command, exit, observer, UTC time, versions and explicit input-hash scope for each required observation, then repeat affected checks if the executed inputs cannot be established. This blocks full evidence coverage for **DEI-58 AC-01 and DEI-61 AC-01/02**, and limits attribution of the other local receipts.

## Security Review

- **Status:** Reviewed the bearer check, request forwarding, Compose network, mounts and image inputs in the selected package. The inference bearer is checked before runtime calls; the inspected forwarding path sends a request ID without forwarding the bearer or Access secret. Compose defaults to an internal network with no published port and uses an external secret and read-only model mount.
- **Finding:** P2 is an integrity risk for the reported model identity. No secret value was found in the selected receipts inspected. This was not a full outgoing-history or Gitleaks publication check.

## Test and CI Review

- **Reported local observations:** `evidence/DEI-57/checks.md` reports 17 contract tests passing after two historical RED assertions. DEI-58 and DEI-59 JSON files record local model, benchmark and capacity observations. DEI-60 records an RTX 5090 Compose smoke and bearer rotation. DEI-61 `local-smoke.json` reports 27 tests passing, a runtime build and a private stub smoke; `rollback.json` reports the image switch and restore.
- **Reviewer checks:** Selected-file hash comparison and `git diff --check` passed. I did not execute pytest, Docker, model loading or rollback in this read-only review. P5 limits how firmly the earlier receipts can be tied to the selected source.
- **CI:** Not observed. The DEI-61 receipt explicitly says hosted CI did not run for this local gate.

## PR Readiness

The table uses **Covered**, **Partial** and **Not Covered** for the named local gate. “Partial” preserves a local observation while identifying the missing behavior or proof. DEI-62 is a later member, not a failed DEI-61 cloud check.

| Qualified AC | Local-gate coverage | Source and proof reviewed |
|---|---|---|
| DEI-56 AC-01 | Covered | `docs/adr/hybrid-generation-boundary.md`, `README.md`, `AGENTS.md`, `evidence/DEI-57/checks.md` |
| DEI-56 AC-02 | Covered | `docs/architecture/gateway-extraction-inventory.md`, `evidence/DEI-57/checks.md`; the reported 252-path comparison was not independently rerun |
| DEI-56 AC-03 | Partial | `DEI-56/PLAN.md`, `DEI-56/STATUS.md`; the PLAN still describes approval as pending while STATUS records approval, and the primary approval record was outside these selected inputs |
| DEI-57 AC-01 | Partial | `src/cdke/inference/api.py`, `docs/contracts/openapi.yaml`, `tests/contracts/test_inference_api.py`, `evidence/DEI-57/checks.md`; P2 affects effective identity |
| DEI-57 AC-02 | Partial | API middleware, contract tests and `ops/compose/compose.yaml` support the local boundary; execution-input attribution remains limited by P5. The Access identity is a cloud-stage responsibility |
| DEI-57 AC-03 | Partial | API validation and contract tests cover the stated request/error cases; current execution-input attribution remains limited by P5 |
| DEI-57 AC-04 | Partial | `scripts/local-checks/probe_gateway_context.py`, two model smoke receipts and `evidence/DEI-57/checks.md` contain local token counts and an evidence-selection rule. A consumer-facing handoff of that rule is still pending |
| DEI-58 AC-01 | Partial | `models/manifest.yaml`, `scripts/fetch_models.py`, local tests and `evidence/DEI-58/artifacts.json`; P2 and P5 |
| DEI-58 AC-02 | Partial | `ops/runtime-lock.yaml`, runtime launcher and both model receipts report sequential RTX 5090 runs; P5 limits candidate attribution |
| DEI-58 AC-03 | Partial | Versioned workloads, benchmark script, method and both benchmark receipts; P5 limits candidate attribution |
| DEI-59 AC-01 | Partial | `src/cdke/inference/queue.py`, API code, integration tests and capacity receipts; P5 limits execution attribution |
| DEI-59 AC-02 | Partial | `src/cdke/inference/runtime.py`, API code and integration tests; P1 is a behavior gap |
| DEI-59 AC-03 | Partial | `docs/operations/gateway-capacity.md` and both DEI-59 capacity receipts show the selected local profile; P5 limits execution attribution |
| DEI-60 AC-01 | Partial | Compose, runtime launcher, runbook and `evidence/DEI-60/compose-smoke.json` report GPU selection, health and restart; P5 limits execution attribution |
| DEI-60 AC-02 | Partial | Base Compose and loopback overlay define the intended isolation; Compose receipt reports observed bindings and mounts, subject to P5 |
| DEI-60 AC-03 | Partial | External secret, read-only mount, rotation script and Compose receipt support the local check, subject to P5 |
| DEI-61 AC-01 | Partial | `scripts/ci/smoke.py`, selected tests and `local-smoke.json`; P2, P4 and P5 |
| DEI-61 AC-02 | Partial | `scripts/local-checks/verify_local_package.py` and `rollback.json`; P3, P4 and P5 |
| DEI-61 AC-03 | Not Covered | This CR opened findings. Independent QA was not read or assessed here; disposition and consolidated review remain pending |
| DEI-62 AC-01 | Not Covered | OpenAPI and local tests exist, but the DEI-62 consumer fixture and handoff check are later work |
| DEI-62 AC-02 | Not Covered | `docs/operations/gateway-local.md` exists; the DEI-62 handoff runbook review is pending |
| DEI-62 AC-03 | Not Covered | `docs/operations/gke-handoff.md` is absent. The DEI-63 status and real-link 60-second margin belong to the later handoff and cloud checks |

No active consumer PR template or PR was available in the current tree. `CHANGELOG.md` finding dispositions and `QA.md` were excluded from this isolated CR review. PR handoff needs a fresh assessment after fixes and DEI-62 changes; remote CI remains unobserved.

## Engineering Rule Packs

- **Selected:** No engineering pack filename or obligation ID was selected in the frozen PLAN. The backend, TDD/evidence and PR-evidence standards were applied as review lenses.
- **Contract:** The OpenAPI file has a version and the four intended operations. P2 limits the truth of its effective-model identity claim.

## Complexity Review

- **Status:** The bounded admission controller and private runtime wrapper serve explicit ACs. I found no separate, evidenced simplification that would preserve those contracts while resolving the findings.
- **Debt markers:** No accepted `sdd-simplification:` marker was identified in the selected implementation.

## Design System Review

N/A. The selected change has no UI or visual design surface.

## Recommendation

**Not ready for the DEI-61 local package gate.** Resolve P1 through P5, retain source-bound local receipts for affected checks, and obtain a fresh independent review of the changed inputs. Complete DEI-61 AC-03 at its review gate. DEI-62 and the real cloud-link checks retain their planned later ownership.

## Cycles

- Cycle 1 · first recorded clock `2026-11-30T00:53:17Z`, last `2026-11-30T00:57:21Z` · base diff `228911520827b81667c86d94feb8033e25e0f00e07fe91b70c56319f726c90b9`, selected manifest `06e464098f8da3c791a284a11ccad55857c29c3289df7282e38a9cd532f038f8` · **Not ready** · P passed 0 · P failed 0 · P opened 5.
