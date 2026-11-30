# DEI-63: QA

## Verdict

**Pass for the README follow-up.** Cycle 5 verified the fix to the documented requests and found no new blockers. The user guide matches the retained DEI-63 evidence and gateway contract.

**Pass for local PR handoff.** All seven acceptance criteria are Covered at `ca2f848a094ba97b87064b46d023e383eee2b618`. P1 and P2 are Done, their verified inputs match the current head, and this closing cycle opened no findings. The implementing host's post-run audit, separate code review and any PR-only checks remain downstream gates.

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

### Cycle 2 reviewer

- Role and host: Independent QA reviewer context, Codex Desktop `26.1120.6357.0`.
- Spawn: `collaboration.spawn_agent` with `task_name=dei63_qa_followup`, `fork_turns=none` and the default role and model. The exact model identifier was unavailable.
- Permissions and inventory: The handoff requested read-only review without filesystem writes, escalation, network or connectors. The host exposed its general tool inventory without a reviewer-specific allowlist. Repository invocations used `functions.exec` with `exec_command`, `shell=cmd.exe`, `login=false` and workdir `<repo>`.
- Reviewed identities: Base `8733e7807f1c0323cc587928604638628329c026`; head `d2d677e4b3d30bd14399be5c5d4442c643c2d343`. Both resolved as commits and local `HEAD` matched the candidate. SPEC SHA-256 `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a`; PLAN SHA-256 `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a`. The committed and on-disk digests matched the recorded approval.
- Reviewer observation window: 2026-11-30 20:57 to 20:59 UTC. Git `2.56.0.windows.2` and Python `3.12.10`.
- Fresh offline observations: `git diff --check` on the scoped base-to-head diff exited 0. `git diff --exit-code` from live-tested `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7` to the candidate on the collection, Compose, ingress, stub and probe paths exited 0. The three new candidate receipt tests against the preceding normalizer blob failed on their expected assertions, exit 1. `python -B -m unittest discover -s docs/spikes/dei-63/probe -v` passed all 13 tests on the candidate, exit 0. `python -B docs/spikes/dei-63/probe/timing.py simulated-524` passed, exit 0. Both benchmark blobs matched the base, their new paths reported LF, and the tracked ignore rules matched both cache representatives. The live and Docker checks were reviewed through retained evidence.
- Invocation record: Codex Desktop tool transcript. The implementing host's post-run branch, HEAD, ignored-path and invocation-record audit was pending when the reviewer returned the report. The repository status check has limited visibility into actions outside the repository.
- Reviewer verdict: Blocked for local PR handoff pending both Done transitions and the closing QA cycle.

### Cycle 3 reviewer

- Role and host: Independent QA reviewer context, Codex Desktop `26.1120.6357.0`.
- Spawn: `collaboration.spawn_agent` with `task_name=dei63_qa_close`, `fork_turns=none` and the default role and model. The exact model identifier was unavailable.
- Permissions and inventory: The handoff requested read-only local review without writes, escalation, network or external connectors. The host exposed its general tool inventory without a reviewer-specific allowlist. Repository invocations used `functions.exec` with `exec_command`, `shell=cmd.exe`, `login=false` and workdir `<repo>`. A rule-marker search incidentally returned one generic marker line from `REVIEW.md`. The file was excluded from the scoped diff. The reviewer saw no verdict, findings or scope conclusions from that report and repeated the marker check on the implementation and evidence paths only.
- Reviewed identities: Base `8733e7807f1c0323cc587928604638628329c026`; head `ca2f848a094ba97b87064b46d023e383eee2b618`. Both resolved as commits and local `HEAD` matched the candidate. The preceding evidence candidate was `d2d677e4b3d30bd14399be5c5d4442c643c2d343`. Committed and on-disk SPEC SHA-256 `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a` and PLAN SHA-256 `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a` matched the recorded approval.
- Reviewer observation window: 2026-11-30 21:03:00 to 21:04:44 UTC. Git `2.56.0.windows.2` and Python `3.12.10`.
- Fresh offline observations: Scoped `git diff --no-ext-diff --check` exited 0. `git diff --no-ext-diff --exit-code` on the collection and executable paths from live-tested `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7` to the candidate exited 0. The scoped delta from `d2d677e` contained only QA and CHANGELOG transitions. Both benchmark blobs and LF normalization matched expectations, and both representative caches matched the tracked ignore rules. `python -B -m unittest discover -s docs/spikes/dei-63/probe -v` passed all 13 tests, exit 0. `python -B docs/spikes/dei-63/probe/timing.py simulated-524` classified the simulated edge read timeout, exit 0. All three relative handoff links resolved. The Cloudflare, Docker and Bruno runtime observations were reviewed through retained evidence.
- Invocation record: Codex Desktop tool transcript. The implementing host's post-run branch, HEAD, ignored-path and invocation-record audit was pending when the reviewer returned the report. The repository status check has limited visibility into actions outside the repository.
- Reviewer verdict: Pass for local PR handoff.

### README follow-up reviewers

- Cycle 4 used the fresh Codex Desktop context `dei63_readme_qa`.
- Cycle 5 used the fresh Codex Desktop context `dei63_readme_qa2` and reviewed README SHA-256 `28ca2e0e2eece392f44784a675489cf0fe57d1950b97c3ae572c12b466ee92e7` against `a197bc6f89f72fdc164862c1b1077a650dc62e65`.
- Both contexts received local read-only assignments. The host exposed its general tool inventory. Their reported actions were local reads and checks, with no escalation, provider calls or writes. The post-run branch, HEAD, status and report hashes were unchanged. PowerShell registry restrictions limited the independent review to static checks.

## AC coverage

| SPEC AC | Status | Evidence / input identity | Cycle |
|---|---|---|---|
| DEI-63 AC-01 | Covered | `evidence/live-cloudflare.md:3,9–12,30–36,63–67` records pinned Bruno 4.4.0, Free zone and Zero Trust entitlements, scoped operator and clear inventory, the Bot Fight Mode decision, the hosts check and effective/public DNS verification before requests. `PLAN.md:101–112` defines the approved resource scope, window and teardown. | 3 |
| DEI-63 AC-02 | Covered | `evidence/live-cloudflare.md:63–69,75` records both Access applications and audiences read back before DNS, the outbound connector, zero host port bindings and successful public HTTPS. The released verifier accepted correctly signed and scoped JWTs and rejected wrong and absent audiences and an untrusted signing key. The controlled local run showed the stub answering internally, failed IPv4 and IPv6-mapped host connects, no native IPv6 assignment and denial from a separate Docker bridge. Compose, ingress and stub match the live-tested revision. P1 is Done. This cycle verified the retained evidence at the current head. | 3 |
| DEI-63 AC-03 | Covered | `evidence/live-cloudflare.md:63,67–70,77` records the four authorized HTTP 200 cases through the isolated TLS path. The reviewed candidate receipt requires both the Ray and named contract assertions. The collection checks synthetic completion and model identity and the named metrics series, using separate inference and monitoring credentials. The collection and receipt code match the live-tested revision. | 3 |
| DEI-63 AC-04 | Covered | `evidence/live-cloudflare.md:67–72` records four edge Access denials with zero origin events, typed origin 401s, method 405 and path 404 with the expected handler boundaries. Both old Access identities were absent from provider inventory before their separate edge 401s with zero origin events. The collection and receipt code match the live-tested revision, and the fresh offline probe tests passed. P2 is Done. | 3 |
| DEI-63 AC-05 | Covered | `evidence/live-cloudflare.md:63,71` records a 75 s origin delay and response-free 60.192 s deadline, the independent 180 s origin fixture and real 524 at 125.189 s with Ray, and connector cutoff 530 at 0.299 s followed by four recovered HTTP 200s. This cycle reran the simulated classifier offline with exit 0. | 3 |
| DEI-63 AC-06 | Covered | `evidence/live-cloudflare.md:71–73` records connector cutoff and recovery, successful replacement identities, ordered deletion and rejection of the two old identities, typed rejection of the old bearer, final successful requests, restoration of baseline cloud and Docker inventories and final Bot Fight Mode read-back. | 3 |
| DEI-63 AC-07 | Covered | `evidence/dei-64-handoff.md:5–20` pins the repository, tested revision `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7`, root `bruno/` path and environment-only inputs. It records the 65.189 s margin and DEI-68 secret ownership and DEI-12 scrape ownership. The final evidence retains TLS, policy, timing and teardown outcomes in sanitized form. The tested and candidate collection and executable trees match. All three relative handoff links resolved. | 3 |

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
  - Pass (reviewer, cycle 2): Verified `evidence/live-cloudflare.md:63–69,75` on `d2d677e4b3d30bd14399be5c5d4442c643c2d343`. Access was read back before DNS. The configured verifier's released source checks covered expected, wrong and absent audiences and a matching audience signed with an untrusted key. Live authorized traffic passed the configured connector. The controlled direct-origin observations included IPv4 and IPv6-mapped failed host connects, no native IPv6 address, zero host port bindings and failed access from a second bridge. The candidate matched the live-tested Compose, ingress and stub.
  - Done (implementer): Verified Pass of cycle 2 at `d2d677e`.
- P2 · Related · blocking
  - New (reviewer, cycle 1): `SPEC.md:20` requires denial with revoked credentials. `evidence/live-cloudflare.md:49–57` establishes that the old identities were denied after cutover and that final inventories returned to baseline, while line 68 describes the identities as revoked. A policy switch alone can produce the same old-token 401. Record the sanitized revocation operation/read-back and its order relative to both old-token requests so the retained evidence verifies the revocation case.
  - Fixed (implementer, `bb80f9f`): The final run read the provider inventory after both deletions and before either retired request. Both old identities were absent, both new identities were present, and both old attempts produced edge 401 with zero origin events. See evidence/live-cloudflare.md.
  - Pass (reviewer, cycle 2): Verified `evidence/live-cloudflare.md:63,70–73` on `d2d677e4b3d30bd14399be5c5d4442c643c2d343`. Both replacements succeeded before the deletions. The provider inventory confirmed both old identities absent and both replacements present before either retired-token request. Each retired-token request then received edge 401 with zero origin events. The candidate collection and receipt code matched the live-tested revision.
  - Done (implementer): Verified Pass of cycle 2 at `d2d677e`.
- P3 · Related · blocking
  - New (reviewer, cycle 4): All five PowerShell examples followed redirects by default. A redirect could carry the custom Access credential headers beyond the configured endpoint.
  - Fixed (implementer, README in this commit): All five requests use `-MaximumRedirection 0`.
  - Pass (reviewer, cycle 5): Verified the flag on all requests and the HTTPS guard before adding Access headers. The seven local links and the scoped diff check passed.
  - Done (implementer): Verified Pass of cycle 5.

## Cycles

- Cycle 1 · 2026-11-30 20:40:52 UTC · `3a9b274b4e7619c692bd62b31498625df89d704c` · Fail for local PR handoff · P passed: none · P failed: none · P opened: P1, P2.
- Cycle 2 · 2026-11-30 20:59 UTC · `d2d677e4b3d30bd14399be5c5d4442c643c2d343` · Blocked for local PR handoff pending Done transitions and closing cycle · P passed: P1, P2 · P failed: none · P opened: none.
- Cycle 3 · 2026-11-30 21:04:44 UTC · `ca2f848a094ba97b87064b46d023e383eee2b618` · Pass for local PR handoff · P passed: none · P failed: none · P opened: none.
- Cycle 4 · 2026-11-30 21:29–21:31 UTC · Initial README draft · Fail for the documentation gate · P opened: P3.
- Cycle 5 · 2026-11-30 · README diff SHA-256 `233b1ac365cec0140558ee4bf8cc7fa2da2e1aef621cdf394de4abf12b481216` · Pass for the documentation gate · P passed: P3 · P failed: none · P opened: none.
