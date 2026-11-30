# DEI-63: Planning changelog

## 2026-11-30T15:18:34+00:00 | Scope and approval draft

- Read DEI-63, its epic and the gateway, integration and identity references. Verified `To Do` with zero subtasks and without an active sprint. Confirmed the producer merge from GitHub and the UNLu working-copy baseline.
- Read sections 8.1 and 8.2 of the reconciled boundary proposal. Read official references for Access, Tunnel, Prometheus and the live cost assumptions. Observed public Cloudflare NS delegation and NXDOMAIN for the spike hostname.
- Drafted the standalone spike SPEC and PLAN for human review. Provider account rights, cluster reuse, image pins and exact cost remain execution preflight inputs. Implementation and provisioning are awaiting approval.

## 2026-11-30T15:27:45+00:00 | Scope corrected to isolated Internet access

- Replaced the unapproved GKE-pod draft after the maintainer narrowed the test. The dedicated Cloudflare path and synthetic local origin remain. An authorized client outside the origin LAN supplies the external vantage. The real GKE client, GPU gateway, app failure handling and Prometheus scrape are later integration work.
- Removed the proposed GKE resource and cost envelope. Recorded the intended zero incremental provider spend conditional on reuse and scope. Recorded the Jira wording gap for reconciliation.

## 2026-11-30T15:29:14+00:00 | Revised planning validation

- Passed Alexandria workspace, SPEC/PLAN and changelog validation in a disposable UNLu checkout. Presented the installed engineering catalog under the validator's source-layout lookup without changing the actual repositories or their Git indexes.
- Verified seven acceptance criteria, six mapped tasks, five runtime evidence rows and the SPEC/PLAN bundle SHA-256 `1b6e91af7d49afee82e807202bffa57747fb066dfde6162bfdfd5e841ac03bf1`. Runtime and provider checks remain pending execution.

## 2026-11-30T16:00:06+00:00 | Local Bruno revision and Jira description

- Revised AC-01, AC-03 through AC-07 and their mapped tasks and checks for local Bruno, public DNS and `cf-ray`, real and simulated 524, and Bot Fight Mode inventory and restoration.
- Verified Bruno's documented per-request timeout and report flags. The Windows planning shell did not resolve `bru`. The plan requires a smoke check on the pinned CLI with Python available for timed cases. Bruno secrets are passed in the child process environment and nonsecret overrides use `--env-var`.
- Updated the DEI-63 description in Jira and confirmed its text verbatim after normalizing Markdown bullet markers. Jira recorded 13:00 ART, with status `To Do`, parent DEI-2 and zero subtasks.
- Passed Alexandria workspace, SPEC/PLAN and changelog validation in a disposable UNLu checkout. Verified seven acceptance criteria, six mapped tasks, five runtime evidence rows and SPEC/PLAN bundle SHA-256 `aa6adcb36b4f42a5457458ac72cfe15d90553fc11a4dda6380f6c4c308c86805`. Provider and runtime checks remain pending execution.

## 2026-11-30T16:07:09+00:00 | Maintainer approval and preflight

- Recorded Katherine's approval in the Codex conversation of bundle `aa6adcb36b4f42a5457458ac72cfe15d90553fc11a4dda6380f6c4c308c86805`. The frozen PLAN digest is `e87bdafec5dc428b6bd26fb259d252b5c322a40604f518fa4a946aabe4bada52` and the frozen SPEC digest is `c16c0562ecb659b7a53a3c8f2c2219bee73b4ddb1187fe5aff637379773fb0fe`.
- Rechecked the frozen digests and passed Alexandria workspace, SPEC/PLAN and changelog validation. Read-only preflight confirmed UNLu `main` and the existing unstaged `AGENTS.md` edit, Docker Compose v5.7.1, Node.js and cloudflared. Bruno CLI was absent from the shell PATH.
- Branch create and checkout authority remains pending under the approved SPEC and Alexandria delivery rules.

## 2026-11-30T17:35:09+00:00 | CDKE repository correction

- Recorded the maintainer's correction directing the spike to `cdke-models-api-service` and clarifying that plan approval includes the documented branch, commit, push and PR workflow, with merge by the maintainer.
- Rebased the review package's target, base contract and delivery delegation on CDKE PR #2. The previous UNLu package remains historical and the seven AC rows retain identical bytes.
- Inspected the primary CDKE working copy on `main` at `8733e7807f1c0323cc587928604638628329c026`. It had zero commits ahead of its existing upstream and 72 untracked files, all under `__pycache__`. The branch departure check remains pending.
- Verified all 72 pending files have the `.pyc` extension. Passed Alexandria workspace, SPEC/PLAN and changelog validation against the CDKE baseline in a disposable validation checkout. The revised review package covers seven unchanged ACs, six mapped tasks and five runtime evidence rows. The SPEC/PLAN bundle SHA-256 is `d3cd951d95cf2308506c3add47d12819d37b498cc0cc348bd0f558bfc973b0ba`.

## 2026-11-30T17:57:13+00:00 | Jira, cache rules and collection handoff

- Verified that the 72 Python cache files are locally ignored and the CDKE working copy is clean on `main`. The planned first spike commit adds the tracked ignore rules.
- Updated DEI-63 in Jira. Read back and matched the revised title and description, replacement label `cdke-onprem-gateway`, status `To Do` and parent DEI-2.
- Updated AC-07 and its PLAN mapping to record the tested CDKE revision and path for Bruno reuse by DEI-64. Explicitly scoped evidence checks to future public visibility.
- Passed Alexandria workspace, SPEC/PLAN and changelog validation against the CDKE base in a disposable validation checkout. Verified seven ACs, six mapped tasks, five runtime evidence rows and bundle SHA-256 `a32b690ddf042b3de5023a1f9750a8afc7dcb2ad1cea23fe577bb46596288d85`.

## 2026-11-30T18:05:39+00:00 | Maintainer approval and branch

- Recorded approval for bundle `a32b690ddf042b3de5023a1f9750a8afc7dcb2ad1cea23fe577bb46596288d85`, PLAN `5f36ebb52116ed1ffa624959c5026081969ab674ac7a856f02024e0a3c9af899` and SPEC `29275e168e05c0fd745dbdb43d65ee61fb5373dd2773ec7d8ca96aeeb2482b84`.
- Confirmed the primary CDKE working copy was clean with zero local commits ahead of its existing upstream. Rechecked the bundle and native Alexandria validators, then created and verified `feat/DEI-63-cloudflare-internet-spike` at the reviewed gateway merge.

## 2026-11-30T18:21:34+00:00 | Local fixture validation

- Implemented the isolated stub, Compose and tunnel templates, Bruno collection, timing probe and report sanitizer on the approved CDKE branch.
- Recorded RED/GREEN, 12 local unit tests, 37 gateway regressions, 84% combined branch coverage on executable fixture modules, the eight Bruno cases and loopback timing in the local evidence. The 524 result was simulated.
- Required live Access controls, edge-generated 524, cutoff/recovery, rotation and teardown remain pending at the provider authorization gate.

## 2026-11-30T18:29:49+00:00 | Follow-up on local QA and code review

- The independent local review cycle reported that the longer Bruno timing check was inconclusive and that the requested Git diff could not be read in the reviewer sandbox. QA also required actual stub startup with isolated container credentials.
- Exercised a longer synthetic response after 180 seconds, verified origin startup and cleanup in Docker, and added the exact local results and input hashes to the retained evidence.
- Observed the existing Free zone and enabled Bot Fight Mode in a read-only dashboard preflight. The live test window remains pending.

## 2026-11-30T18:34:28+00:00 | Timing evidence enforcement

- Independent QA confirmed the exported diff, extended Bruno timing and local container startup in cycle 2. The separate CR reviewed the extended timing and opened REV P2 for missing duration acceptance.
- Reproduced REV P2 with two failing assertions and fixed both timed Bruno receipts. The parallel Python edge fallback also requires a measured response beyond the 60 s cutoff and within its own deadline.

## 2026-11-30T18:44:14+00:00 | Local acceptance evidence and review closure

- On `7df58871dd034e08255fa55c72fced04a64e8e81`, ran `python -B probe/bruno_smoke.py --bru-js <tmp>/bru.js --timing` with Bruno 4.4.0, exit 0. Recorded the response-free deadline at 60.218 s and a simulated 524 at 185.024 s. The receipt normalizer SHA-256 is `3d91d7acb7a8d0283b60811a30a07ebb6b5b018507227ab6c01ee733b4a17077`.
- Closed QA P1 through P4 and REV P1 through P2. Both final reviewers examined the same head in separate read-only Codex CLI 0.171.0 sessions with no Apps or approvals. The no-write invocation and unchanged Git state checks passed, including ignored paths. No exact model identity was emitted.
- QA cycle 4 UTC interval 18:39:44 to 18:42:54, original output SHA-256 `46b52c4ebff72e5ed1653e022f125c35d91bc3391724a8e92fef5e597f53fc23`. CR cycle 3 retry UTC interval 18:37:46 to 18:40:00, original output SHA-256 `a68a361695c87db221aa7b63114e9ae768bdb1907b8f224868eba76aac8d1f99`. Host limitations are preserved in the local reports.
- Revalidated the frozen plan in a disposable validation checkout of the signed head. The direct invocation still expects the source-layout engineering catalog. Live provider acceptance, push and PR remain pending.

## 2026-11-30T18:56:35+00:00 | Approved repository layout amendment

- Recorded maintainer authority for bundle `6c7fc2bfa951088b14f5474ff1e1c89931ad7aa9c9725e57af801be54c5b20be`, PLAN `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a` and SPEC `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a`.
- Moved the spike to `docs/spikes/dei-63/` and moved the identical versioned Bruno cases. Updated the runbook and smoke runner paths. The existing generation service did not change.

## 2026-11-30T19:01:18+00:00 | Verified the relocated spike and collection

- Verified 28 relocations and identical bytes for the 19 collection files. Local stub and probe tests, 37 gateway regressions, Docker readiness and cleanup, Compose and ingress and native SDD planning checks passed.
- Re-ran pinned Bruno on the relocated collection and smoke runner. Eight regular checks and the negative Ray check passed. Long timing exited 0 with a 60.202 s client deadline and a separate simulated 524 at 185.017 s.
- Reopened root `bruno/` in Bruno Desktop. Verified the corrected Jira description at 15:57 ART. Removed six local untracked legacy directories after verifying and backing up their 24 ignored Python caches.

## 2026-11-30T19:06:31+00:00 | Review follow-up for runbook paths

- QA P5 and REV P3 found that Compose discovery failed after the operator moved into root `bruno/`. Verified the original missing Compose file and missing relative probe from that directory.
- Corrected every affected Compose, log and timing invocation in the runbook. Verified actual isolated stub events and local simulated 524 classification from the stated working directory. The temporary Docker project returned to baseline.

## 2026-11-30T19:10:41+00:00 | Local relocation review closure

- Closed QA P5 and REV P3 after independent reviewers passed the runbook fix on signed candidate `4baad882c6bee037c7dd27f34311e9cdfb7feea6`. The final Bruno tree was `ed3e414aaa0086bfe6c03c107661a6b0ebfd4b84` and the final spike tree was `7dce035fe0501532ef991da05877b2f17539f770`. Verified that only README instructions changed in those trees since the successful local relocation exercise on `762c33a`. Ran the corrected README commands from root Bruno on the final configuration.
- QA and CR ran in separate Codex CLI read-only sessions with Apps and approvals disabled. The host comparison confirmed unchanged HEAD, branch and full status including ignored paths and zero prohibited events. QA UTC interval 19:06:52 to 19:09:57 and output SHA-256 `3e933e58bb7f5b298c8f630992f2cdf285fbcc20fdca6216bcfac999aacda563`. CR UTC interval 19:06:52 to 19:08:59 and output SHA-256 `8811af228f92a4bd13b0c8444be8c5bb557ad04bed70159357ca47c1f3c54da4`. Raw reports and host records remain local. The CR report qualified its overall verdict because the complete identity and host comparison were unavailable in the reviewer session; those checks are recorded here.

## 2026-11-30T19:15:08+00:00 | Approved benchmark workload relocation

- The maintainer approved including the benchmark directory move in the same DEI-63 PR as a separate commit. Relocated both versioned JSON workloads to `docs/benchmarks/`. Updated the runner, GPU evidence recheck and LF normalization rule for the new path.
- Kept one active workload path in the benchmark runner and derived the recheck fingerprint key from it. Historical receipts and approved planning documents retain their recorded revisions and paths.
- Verified both JSON files byte-for-byte against the parent Git blobs and checked the new LF attributes. The active JSON workflow retained SHA-256 `6c6a74996d942cb3294eb6253614dde091d5abe41db499803f69e5e490fafcf3`. Loaded it in the runner before a mocked transport and computed all 12 recheck fingerprints from outside the repo. The 37 gateway regression tests passed. Validation did not use the GPU or contact vLLM.

## 2026-11-30T20:10:18+00:00 | Cloudflare execution and Bruno receipt correction

- Executed the dedicated Cloudflare and Docker preflight. The first run encountered a negative local DNS cache and restored the baseline. The second reached Cloudflare with local and public DNS on Cloudflare ranges.
- Correlated the four HTTP 403 responses at 20:05 UTC with Security Events and the Under Attack Mode rule. Restored the provider inventory and verified NXDOMAIN and zero spike Docker containers and networks.
- Reproduced the reporter false positive with the new test, exit 1, and verified the unchanged test after the fix, exit 0. The origin and probe suites and two pinned Bruno smoke checks passed.
- Preserved the approved bundle. Recorded [the live gate evidence](evidence/live-cloudflare.md). Authorized application responses, the live failure cases and the PR gate remain pending.

## 2026-11-30T20:31:00+00:00 | Authorized Cloudflare transport and timing run

- Katherine authorized a temporary Configuration Rule scoped to the exact spike hostname. Created it after verifying Access and DNS, ran with Bot Fight Mode active and removed it during teardown.
- Ran the four authorized requests, edge and origin denials, client deadline, real and simulated 524, and connector cutoff and recovery. Measured 60.157 s client deadline and 125.358 s edge timeout.
- Confirmed an immediate 401 on replacement credentials after policy read-back. Removed all resources from the run and verified the baseline. Started a scoped recheck with a bounded data-plane readiness wait.

## 2026-11-30T20:34:44+00:00 | Verified rotation and final teardown

- Confirmed both replacement Access identities after 11.875 s of live readiness polling. Verified old inference and monitoring credentials received 401 at Access, and the retired bearer received typed 401 at the stub. All four final authenticated calls passed.
- Confirmed Cloudflare inventories matched baseline, the temporary Configuration Rule was absent, Bot Fight Mode was enabled, and the withdrawn route returned HTTP 530.
- Recorded all seven live AC observations and the DEI-64 handoff. Updated the runbook with the observed propagation gate and the temporary Under Attack rule scope.

## 2026-11-30T20:56:25+00:00 | Independent findings and fresh live validation

- Preserved the initial independent QA and code-review reports. The fresh Codex Desktop reviewer contexts used scoped reads. Parent verified HEAD, branch, ignored-path status and both invocation records before capturing the reports.
- Reproduced three incomplete-receipt false-pass cases at RED, fixed the normalizer in `bb80f9f` and passed the same tests at GREEN. Local spike tests passed 18 of 18 with 82% branch-enabled coverage. Pinned Bruno loopback contract and negative Ray checks passed.
- Verified local IPv4 and IPv6-mapped direct denial, no assigned native origin IPv6, the separate Docker network boundary and the fixed cloudflared release's JWT validation.
- Reran the full matrix with complete receipts. Confirmed policy read-back before DNS and both retired tokens absent before their rejection probes. Measured 60.192 s client deadline, 125.189 s live 524 and working recovery. Withdrew DNS, applications, credentials, tunnel, containers, networks and the temporary exact-host rule. Updated the DEI-64 pinned source and margin.

## 2026-11-30T21:02:11+00:00 | QA cycle 2 finding verification

- The fresh QA reviewer covered all seven ACs, passed P1 and P2 at `d2d677e` and opened zero findings. Both moved to Done. The closing QA cycle is pending.
- Parent verified the unchanged HEAD, branch, ignored-path status and prior report content. The scoped reviewer return records the actual methods used and reserved the remaining verification to the parent.

## 2026-11-30T21:02:11+00:00 | Code review cycle 2 finding verification

- The fresh code reviewer passed P1 and P2 at `d2d677e` and opened zero findings. Both moved to Done. The closing code review cycle is pending.
- Parent verified the same repository identity and report history. The reviewer reported scoped local checks and zero writes or remote actions.

## 2026-11-30T21:07:54+00:00 | Closing QA cycle

- The independent QA reviewer returned Pass for local PR handoff at `ca2f848`, with 7 of 7 ACs Covered and P1 and P2 Done. The parent verified the reviewed worktree identity and retained the reviewer return including the disclosed incidental generic marker and scoped recheck.

## 2026-11-30T21:07:54+00:00 | Closing code review cycle

- The independent code reviewer returned Ready for local PR handoff at `ca2f848` with both findings Done and zero new findings. The parent verified the same reviewed worktree identity and preserved the historical report. The review and execution evidence support authorized PR publication. Human merge remains pending.

## 2026-11-30T21:34:04Z | Gateway API usage in the root README

- Added local and Cloudflare-protected PowerShell examples, the per-route credential and header reference, trace fields and typed errors.
- Checked both PowerShell examples with mocked HTTP using local and remote configuration, with five requests per run and redirects disabled. All seven relative links resolved. The inference and consumer contract suite passed 17 tests. The scoped diff check passed.
- Independent README QA and code review passed their follow-up cycles after the redirect and probe fixes. The review records identify the exact candidate and methods.
