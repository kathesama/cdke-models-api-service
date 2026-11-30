# DEI-63: QA

## Verdict

**Fail for local PR handoff.** AC-02 and AC-04 are Partial. The retained evidence establishes the public transport, successful requests, layered denials, timing and recovery. It leaves gaps in the direct-origin and connector-side JWT checks and in the sequence linking old-token revocation to the denial probes.

## Reviewer identity

- Role and host: Independent QA reviewer context, Codex Desktop `26.1120.6357.0`.
- Spawn: `collaboration.spawn_agent` with `task_name=dei63_qa_review`, `fork_turns=none` and the default role and model. The handoff supplied the candidate revisions, artifact paths and read-only review scope.
- Permissions and inventory: The handoff requested read-only review with no filesystem writes, escalation, network or external connectors. The host exposed the general Codex tool inventory and did not report a reviewer-specific tool allowlist. Repository invocations used `functions.exec` with `exec_command`, `shell=cmd.exe`, `login=false` and workdir `<repo>`.
- Model: Default inherited Codex model. The exact identifier was unavailable.
- Base: `8733e7807f1c0323cc587928604638628329c026`. Head: `3a9b274b4e7619c692bd62b31498625df89d704c`. Both resolved as commits. `HEAD` resolved to the supplied candidate.
- SHA-256, verified from the committed and on-disk inputs: SPEC `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a`; PLAN `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a`. The amendment approval with these digests is recorded in CHANGELOG.
- Reviewer observation window: 2026-11-30 20:38:39 to 20:40:52 UTC.
- Invocation record: Codex Desktop tool transcript. The implementing host owns the separate pre/post branch, HEAD, ignored-path and invocation-record checks. Their final result was pending when the reviewer returned this report. Actions outside the repository would require invocation evidence to verify.
- Reviewer verdict: Fail for local PR handoff.

## AC coverage

| SPEC AC | Status | Evidence / input identity | Cycle |
|---|---|---|---|
| DEI-63 AC-01 | Covered | `evidence/live-cloudflare.md:9–12,32–36` records the Free zone and Zero Trust plan, scoped operator preflight, original Bot Fight Mode decision, hosts check and successful effective/public DNS comparison after the cache cleared. Bruno 4.4.0 is recorded at `evidence/live-cloudflare.md:3`; the approved scope, time window and teardown are in PLAN. | 1 |
| DEI-63 AC-02 | Partial | `compose.yaml` and `cloudflare/tunnel.template.json` define the internal origin, connector-only egress, closed fallback and required per-route Access audiences. `evidence/live-cloudflare.md:10,32–36` records read-back, outbound registration, zero published ports and successful public TLS requests. The planned controlled direct-origin IPv4/IPv6 outcomes and an explicit verification of signature and audience enforcement at the connector are absent from the retained observations. See P1. | 1 |
| DEI-63 AC-03 | Covered | `evidence/live-cloudflare.md:36,45` records all four authorized Bruno requests returning 200 with the expected contract, Ray assertions and correlated origin events. The versioned cases exercise separate inference and monitoring credentials, synthetic model identity and the named metrics series. Bruno collection and executable spike files match the live-tested `6d3a5b3ff6b7737fbed41a43c4532b818f28fdea`. | 1 |
| DEI-63 AC-04 | Partial | `evidence/live-cloudflare.md:37–38,45,49–57` records edge 401s with zero origin events for missing, invalid and cross-group credentials, typed origin 401s and the 405/404 route checks. Both old identities also received edge 401s with zero origin events. The evidence lacks a completed revocation or token-inventory read-back before those two requests. See P2. | 1 |
| DEI-63 AC-05 | Covered | `evidence/live-cloudflare.md:39–45` records the 75 s origin fixture and response-free 60.157 s deadline, the independent 180 s origin fixture and real HTTP 524 at 125.358 s with Ray, and connector cutoff HTTP 530 at 0.291 s followed by four recovered 200s. The separately simulated 524 classifier also passed in this review. | 1 |
| DEI-63 AC-06 | Covered | `evidence/live-cloudflare.md:41,49–59` records dedicated connector cutoff and recovery, replacement credentials working after bounded readiness polling, both prior Access credentials failing and the prior bearer receiving typed 401. It also records final provider and Docker cleanup, cached-route HTTP 530 and final Bot Fight Mode read-back. AC-04 separately requires evidence of the token state at the time of the old-token probes. | 1 |
| DEI-63 AC-07 | Covered | `evidence/dei-64-handoff.md` pins repository, full tested SHA and root `bruno/`, describes environment-only inputs and reports the 65.358 s margin. It assigns permanent secret ownership to DEI-68 and actual scraping to DEI-12. The handoff, runbook and evidence retain public-safe results and process-scoped credential instructions. The tested and candidate collection trees match. | 1 |

## Train Coverage

N/A. DEI-63 is a standalone change. DEI-64, DEI-68 and DEI-12 are successor work.

## Test Evidence

- Unit: Independently ran the ten probe tests successfully with bytecode generation disabled. Retained author evidence records five origin tests, the reporter false-positive regression and 81% combined branch-enabled coverage for the measured spike modules. This review did not rerun origin tests or coverage.
- Integration: Reviewed the retained author runs for Compose, ingress selection, local Docker readiness, pinned Bruno smoke and the 37 gateway regressions. Reviewed benchmark relocation evidence and independently checked workload blob identity and LF attributes. No Docker, Bruno smoke, gateway, GPU or vLLM runs were performed in this cycle.
- E2E: Reviewed the retained author Cloudflare runs, including the initial challenge, the subsequent authorized run and rotation. No live calls were made in this cycle.
- Manual/visual: Inspected the active PR template, approved inputs, executable and configuration diff, evidence and handoff. The spike adds no UI.

### Execution Evidence

| Command or named check | Outcome | Exit code or N/A | Observer | UTC timestamp | Revision or input digest |
|---|---|---|---|---|---|
| Git base/head resolution, candidate path/diff inspection and `git diff --no-ext-diff --check` | Resolved the supplied revisions and inspected the scoped candidate. No whitespace errors. An initial CMD caret-quoting error was corrected before identity verification. | 0 after correction | QA reviewer, Git `2.56.0.windows.2` | 2026-11-30 20:38–20:40 | Candidate and base in Reviewer identity |
| SHA-256 from Git blobs and on-disk approved inputs | Both matched the supplied and recorded approval digests. | 0 | QA reviewer, Python `3.12.10` | 2026-11-30 20:38–20:40 | SPEC and PLAN digests in Reviewer identity |
| `python -B -m unittest discover -s docs/spikes/dei-63/probe -v` | 10 passed. | 0 | QA reviewer, Python `3.12.10` | 2026-11-30 20:38–20:40 | Candidate executable inputs |
| `python -B docs/spikes/dei-63/probe/timing.py simulated-524` | Classified the simulated HTTP 524 as an edge read timeout. | 0 | QA reviewer, Python `3.12.10` | 2026-11-30 20:38–20:40 | Candidate executable inputs |
| Git diff of live-tested and candidate collection and executable spike paths | Identical executable and collection content. The spike README changed. Local paths used for QA checks matched the candidate. | 0 | QA reviewer, Git `2.56.0.windows.2` | 2026-11-30 20:38–20:40 | `6d3a5b3ff6b7737fbed41a43c4532b818f28fdea` and candidate |
| Git workload blob, attributes and cache rules checks | Both benchmark workloads retained their base blobs. Both new paths resolve to LF normalization. The tracked cache rules match representative paths. | 0 | QA reviewer, Git `2.56.0.windows.2` | 2026-11-30 20:38–20:40 | Candidate and base in Reviewer identity |
| Behavior-specific origin RED/GREEN and reporter regression RED/GREEN | Author records an origin 404 baseline with five behavior mismatches and unchanged tests passing, plus a reproduced receipt false positive and unchanged regression passing. The original origin RED fixture digest was reconstructed, as disclosed in the evidence. | 1 at RED and 0 at GREEN, retained evidence | Codex implementing session | 2026-11-30, `evidence/local-validation.md` and `evidence/live-cloudflare.md` | Approved bundle, retained test identities and reporter correction leading to `6d3a5b3` |
| Actual Cloudflare transport and rotation | Retained evidence records the initial challenge, successful authorized rerun, failure and recovery matrix, and subsequent credential rotation and cleanup. | Initial challenged Bruno run 1; expected client deadline 1; final scoped provider runner 0. Individual exit codes otherwise as recorded in source. | Codex implementing session, Bruno `4.4.0` | 2026-11-30 20:05–20:33 | Initial `e9e43196ae535d448547fe3a1954eba27c8a59f7`; successful live runs `6d3a5b3ff6b7737fbed41a43c4532b818f28fdea` |

### CI Evidence

| Workflow | Run | Revision | Outcome | Observer | UTC timestamp |
|---|---|---|---|---|---|
| Remote PR checks | Pending | `3a9b274b4e7619c692bd62b31498625df89d704c` | Not observed | QA reviewer | 2026-11-30 20:40 UTC |

## Risk Review

- DNS caching and Access policy propagation affected the tested calls. Retained evidence records DNS withdrawal and retry, an immediate post-cutover 401, and successful bounded readiness polling. The runbook carries those operational steps.
- The initial 403s were attributed to the Under Attack Mode challenge. The later run used a temporary exact-host rule, and the evidence records its removal and final Bot Fight Mode read-back.
- The fixture has body-size and socket-time bounds and deliberately stalls synthetic requests. Evidence covers isolated, low-volume checks. Production admission, circuit breaking, availability classification and real scraping remain successor validations.
- The workload relocation preserved both Git blobs and LF normalization. The author reported a mocked benchmark load and fingerprint check. Timing and hardware equivalence were outside the relocation exercise.

## Complexity Review

- The fixture uses the Python standard library, Docker's internal network, Cloudflare's native ingress controls and the pinned Bruno collection. The separate timing fallback and receipt normalizer address distinct runner and evidence needs.
- No `sdd-simplification:` marker was found in the reviewed change files.

## Engineering Rule Packs

- `release-it.mini.md` REL-01: The retained live deadline, separate real and simulated 524, connector failure and recovery, and bounded credential-readiness polling cover the selected stall and recovery scope. The Python simulated classifier also passed independently.
- `release-it.mini.md` REL-03: The selected diagnostic scope uses a named metrics series and safe case/stage events to distinguish origin behavior from edge denials and connector cutoff. The evidence covers a synthetic diagnostic fixture. Production scale, the actual Prometheus target and circuit-breaker behavior remain DEI-12 and DEI-64 work.

## Design System Review

N/A. The backend lens applies to the synthetic HTTP and integration boundary. The fixture uses the relevant contract from the pinned producer merge and adds no visual interface or design-system changes.

## Gaps

- AC-02 needs retained evidence for both direct-origin address families and the connector's JWT verification. AC-04 needs a chronological linkage between the verified revocation and the two denial probes.
- The author recorded that the installed SPEC/PLAN validator failed with `CATALOG_UNAVAILABLE` under the installed layout and passed against the frozen files in the isolated validation layout. This cycle verified the frozen hashes.
- Separate CR, host post-run verification and any applicable remote checks remain downstream gates.

## Recommendation

**Not ready for local PR handoff.** Recover the two missing observations from authorized retained run records if available. Any new live verification requires separately scoped provider authority. Reassess the affected criteria in a fresh independent cycle after the evidence is recorded.

## Findings

- P1 · Related · blocking
  - New (reviewer, cycle 1): `SPEC.md:18` and `PLAN.md:34` require the connector JWT verification and controlled IPv4/IPv6 direct-origin checks. `evidence/live-cloudflare.md:10,32–36` establishes topology, configured audiences, successful public calls and zero published ports. It supplies neither a controlled result for direct-origin IPv4/IPv6 nor an explicit connector-side signature and audience result. Add the sanitized outcomes from the actual run, including method, UTC, input revision and pass/fail. Keep addresses and token values out of the report.
  - Fixed (implementer, `bb80f9f`): Recorded ordered provider read-back, the signed-ingress path, the same released verification code and controlled direct access outcomes in evidence/live-cloudflare.md.
- P2 · Related · blocking
  - New (reviewer, cycle 1): `SPEC.md:20` requires denial with revoked credentials. `evidence/live-cloudflare.md:49–57` establishes that the old identities were denied after cutover and that final inventories returned to baseline, while line 68 describes the identities as revoked. A policy switch alone can produce the same old-token 401. Record the sanitized revocation operation/read-back and its order relative to both old-token requests so the retained evidence verifies the revocation case.
  - Fixed (implementer, `bb80f9f`): The final run read the provider inventory after both deletions and before either retired request. Both old identities were absent, both new identities were present, and both old attempts produced edge 401 with zero origin events. See evidence/live-cloudflare.md.

## Cycles

- Cycle 1 · 2026-11-30 20:40:52 UTC · `3a9b274b4e7619c692bd62b31498625df89d704c` · Fail for local PR handoff · P passed: none · P failed: none · P opened: P1, P2.
