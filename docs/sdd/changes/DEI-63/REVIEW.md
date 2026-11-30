# DEI-63: code review

## Verdict

**Ready for the README follow-up.** Cycle 5 verified both documentation fixes and found no new findings in the changed README.

**Ready for local PR handoff.** Cycle 3 reviewed `ca2f848a094ba97b87064b46d023e383eee2b618`. P1 and P2 are Done after the verified cycle 2 fixes. The scoped diff from the cycle 2 head contains only the review record. The exact tested collection, receipt normalizer, stub and connector configuration are unchanged from live revision `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7`. The retained Access read-back, JWT verifier and origin isolation evidence covers AC-02. The pinned collection, sanitized evidence and measured timeout margin cover AC-07. All seven criteria are covered at this gate. The coverage table and recommendation below record cycle 1. The current offline run passed 13 probe tests, five stub tests, the simulated 524, the benchmark recheck entry point and the scoped diff check. This verdict covers independent code review. The implementing agent verifies the aggregate handoff gate. Remote CI remains unobserved and human merge is downstream.

## Reviewer identity

- Role and host: independent code reviewer, Codex Desktop `26.1120.6357.0`.
- Spawn: `collaboration.spawn_agent` with `task_name="dei63_cr_review"`, `fork_turns="none"` and the default role and model. The handoff supplied the input paths under `<repo>` and the base and head revisions.
- Permissions and inventory: read-only inspection requested. The host exposed a managed workspace-write sandbox, shell execution, editing tools and deferred connectors. Repository inspection used `functions.exec` and `exec_command` with `cmd.exe`, without escalation, writes or remote access. Review coordination used the Codex internal agent channel.
- Model: host default. The exact identifier was unavailable.
- Base `8733e7807f1c0323cc587928604638628329c026`. Head `3a9b274b4e7619c692bd62b31498625df89d704c` on `feat/DEI-63-cloudflare-internet-spike`.
- SHA-256 verified with `certutil`: SPEC `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a`. PLAN `bdcd7f89285f25eb11e02ca524bf1e0f7a6f1f855d87d052b6b0fbc4e0e8a6a`.
- Review window: first observed clock sample `2026-11-30T20:39:02Z`. Final sample `2026-11-30T20:41:22Z`. Exact spawn time unavailable.
- Invocation record: Codex child-session transcript. Parent post-run verification of branch, head, status including ignored files, and tool invocations is pending at return. The parent records it separately.
- Gate and verdict: local PR handoff, Not ready.

### Cycle 2

- The independent code reviewer ran in Codex Desktop `26.1120.6357.0` via `collaboration.spawn_agent` with `task_name="dei63_cr_followup"`, `fork_turns="none"` and the host default role and model. The exact model identifier was unavailable.
- The handoff supplied immutable revisions and paths under `<repo>` and requested read-only inspection. The host exposed a managed workspace-write sandbox, shell execution, editing tools and deferred connectors. The reviewer used `functions.exec` and `exec_command` with `cmd.exe` for repository reads and offline checks, plus the Codex internal agent channel for coordination. The run used no escalation, file writes or remote access.
- Base `8733e7807f1c0323cc587928604638628329c026`. Head `d2d677e4b3d30bd14399be5c5d4442c643c2d343` on `feat/DEI-63-cloudflare-internet-spike`.
- `certutil` verified SPEC SHA-256 `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a` and PLAN SHA-256 `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a`. The PLAN digest corrects the earlier transcription.
- First observed UTC sample `2026-11-30T20:57:33Z`. Final sample `2026-11-30T20:59:22Z`. Exact spawn time unavailable.
- The Codex child-session transcript holds the invocation record. Parent verification of branch, head, status including ignored files, report history and tool invocations was pending at return.
- The code-review verdict at the local PR-handoff gate was Ready.

### Cycle 3

- The independent code reviewer ran in Codex Desktop `26.1120.6357.0` via `collaboration.spawn_agent` with `task_name="dei63_cr_close"`, `fork_turns="none"` and the host default role and model. The exact model identifier was unavailable.
- The handoff supplied immutable revisions and paths under `<repo>` and requested read-only inspection. The host exposed a managed workspace-write sandbox, shell execution, editing tools and deferred connectors. The reviewer used `functions.exec` and `exec_command` with `cmd.exe` for repository reads and offline checks, `clock__curr_time` for UTC samples and the Codex internal agent channel for coordination. No escalation, file writes, external connectors or remote access occurred. Live Cloudflare, Docker and GPU operations were assessed through retained evidence or configuration as applicable.
- Base `8733e7807f1c0323cc587928604638628329c026`. Head `ca2f848a094ba97b87064b46d023e383eee2b618` on `feat/DEI-63-cloudflare-internet-spike`.
- `certutil` verified SPEC SHA-256 `b46f8ad79bc8e269bac83c53af79f41a5dc24f9ad882d942d310610fb2606a7a` and PLAN SHA-256 `bdcd7f89285f25eb11e02ca524bf1e0f7ac6f1f855d87d052b6b0fbc4e0e8a6a`.
- First observed UTC sample `2026-11-30T21:03:10Z`. Final sample `2026-11-30T21:04:15Z`. Exact spawn time unavailable.
- The Codex child-session transcript holds the invocation record. Parent verification of branch, head, status including ignored files, report history and tool invocations was pending at return.
- The code-review verdict at the local PR-handoff gate was Ready.

### README follow-up reviewers

- Cycle 4 used the fresh Codex Desktop context `dei63_readme_cr`.
- Cycle 5 used the fresh Codex Desktop context `dei63_readme_cr2` and reviewed README SHA-256 `28ca2e0e2eece392f44784a675489cf0fe57d1950b97c3ae572c12b466ee92e7` against `a197bc6f89f72fdc164862c1b1077a650dc62e65`.
- Both contexts received local read-only assignments. The host exposed its general tool inventory. Their reported actions were local reads and checks, with no escalation, provider calls or writes. The post-run branch, HEAD, status and report hashes were unchanged. The examples were reviewed statically.

## Findings

- P1 · Related · blocking
  - New (reviewer, cycle 1): `docs/spikes/dei-63/probe/bruno_receipt.py:17–29,65`, high severity for acceptance evidence. A passing Ray assertion and a request-level `pass` suffice when the report omits the named contract assertion. A synthetic input reproduced `passed=True` for a `health` HTTP 403 with only the Ray assertion, and for an undeclared case with no HTTP status. The current regression at `docs/spikes/dei-63/probe/test_receipts.py:35–45` covers an explicitly failed assertion and leaves the omission unchecked. Require known case IDs, a valid HTTP status and the expected passing assertions for HTTP cases. Preserve the separate response-free deadline rule. Add regression cases for the omitted assertion and unknown case, and revalidate the retained live receipts before relying on them for handoff.
  - Fixed (implementer, `bb80f9f`): The receipt requires a versioned case, a valid HTTP status and the passing exact contract and Ray assertions. The response-free deadline remains distinct. Three regressions and the fresh live matrix verify the fix. See evidence/live-cloudflare.md.
  - Pass (reviewer, cycle 2): On `d2d677e4b3d30bd14399be5c5d4442c643c2d343`, `bruno_receipt.py:15–56` validates the case against the collection and requires an integer HTTP status in range, the passing exact contract and Ray assertions, and no failed assertions. The response-free deadline uses a separate elapsed-time and timeout-error check. `python -B -m unittest discover -s docs/spikes/dei-63/probe -v` passed all 13 tests with exit 0, including the three omission cases at `test_receipts.py:50–81` and the deadline checks. The standalone simulated 524 and scoped diff check also exited 0. The 20:47 to 20:55 UTC retained live record identifies the hardened revision `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7`, four passing authorized receipts, denial outcomes and both timing outcomes. Git confirmed ancestry and no diff from that revision to the reviewed head under `bruno/` and `docs/spikes/dei-63/`. [Live evidence](evidence/live-cloudflare.md#final-verification-after-the-independent-findings)
  - Done (implementer): Verified Pass of cycle 2 at `d2d677e`.
- P2 · Related · blocking
  - New (reviewer, cycle 1): `docs/sdd/changes/DEI-63/evidence/live-cloudflare.md:9–12,36–38,66`, high severity for AC-02 evidence. The report records distinct audiences, Access denials with zero origin events, the internal network and zero host port bindings. It does not establish that the connector verified the expected JWT signature, that the Access read-back preceded DNS publication, or the outcome of the controlled direct-origin IPv4 and IPv6 checks specified in `PLAN.md:32–34`. Edge denials exercise the Access layer. Add a sanitized, revision-bound record of the connector verification, the ordered policy and DNS events, and both direct-origin check outcomes from retained observations. Keep AC-02 Partial if any required observation is unavailable.
  - Fixed (implementer, `bb80f9f`): Recorded the ordered Access read-back and DNS publication, both configured audience checks, the pinned release verifier tests and controlled family-aware direct-origin checks. See evidence/live-cloudflare.md.
  - Pass (reviewer, cycle 2): On `d2d677e4b3d30bd14399be5c5d4442c643c2d343`, the Compose and ingress files agree with the retained observations at `evidence/live-cloudflare.md:63–75`. The record places both exact-path Service Auth read-backs before outbound connector registration and DNS publication. It records successful authorized calls through cloudflared 2026.11.2 with Access required and separate audience lists. The recorded release-source verifier checks accepted an expected signed token and rejected wrong or absent audiences and an untrusted signing key with the expected audience. The verifier exited 0 at 20:47:24 UTC. The 20:43:30 UTC isolation check recorded an internal 200, zero host bindings, failed host IPv4 and IPv6-mapped connections, no assigned native IPv6 address and a failed connection from a separate bridge. Git confirmed the Compose, ingress and stub are unchanged from the recorded live revision. The review inspected the retained observations and configuration without executing provider or Docker operations. [Live evidence](evidence/live-cloudflare.md#final-verification-after-the-independent-findings)
  - Done (implementer): Verified Pass of cycle 2 at `d2d677e`.
- P3 · Related · blocking
  - New (reviewer, cycle 4): The HTTPS checks validated only the first URL. Default redirect handling could forward credential headers and obscure the edge response.
  - Fixed (implementer, README in this commit): All five requests disallow redirects, matching the versioned Bruno collection.
  - Pass (reviewer, cycle 5): Verified all five requests set `-MaximumRedirection 0`, matching `bruno/collection.bru:10`.
  - Done (implementer): Verified Pass of cycle 5.
- P4 · Related · probe reliability
  - New (reviewer, cycle 4): The 64-token example could exhaust the Qwen budget before an answer and produce a typed incomplete response.
  - Fixed (implementer, README in this commit): The example uses the verified local prompt, 128 output tokens and temperature zero.
  - Pass (reviewer, cycle 5): The body agrees with `docs/operations/gateway-local.md:85` and adds explicit non-streaming behavior.
  - Done (implementer): Verified Pass of cycle 5.

## Security Review

- Reviewed the separation of the inference and monitoring identities, per-route JWT audience configuration, bearer check, closed fallback, origin and connector networks, and process-scoped Bruno credentials. The live record distinguishes edge rejection from origin rejection using per-case origin events.
- The connector evidence gap is P2. P1 affects the integrity of receipts used to describe those boundaries. The review covered the scoped diff and sanitized evidence. An outgoing-history secret scan and provider state were outside the observed review.

## Test and CI Review

- On reviewed head, `python -B -m unittest discover -s docs/spikes/dei-63/probe -v` passed 10 tests with exit 0. The separate in-memory omission check reproduced P1. `python -B docs/spikes/dei-63/probe/timing.py simulated-524` passed with exit 0. The scoped `git diff --check` also exited 0.
- The author evidence records 5 origin and 10 probe tests, 37 gateway regressions, and 81% combined branch-enabled coverage for the later spike candidate. It records a behavioral RED and GREEN for the receipt correction. The original stub RED fixture digest was reconstructed from its emitted source. These are recorded author observations. [Local evidence](evidence/local-validation.md), [layout evidence](evidence/layout-validation.md), [live evidence](evidence/live-cloudflare.md)
- Verified that live revision `6d3a5b3ff6b7737fbed41a43c4532b818f28fdea` is an ancestor of the reviewed head and that `bruno/`, the probe, stub, Compose and ingress template have no diff between those two revisions. The benchmark recheck entry point loaded with `--help`, exit 0. GPU, Docker and live provider execution were not repeated in this cycle.
- CI: **Not observed**. No authoritative workflow run, revision or result was inspected.

## PR Readiness

- Reviewed the active [PR template](../../../../.github/pull_request_template.md). The scoped diff supports proposed `release:none` based on its isolated test fixture, documentation and benchmark-path relocation. The final PR declaration and integration method remain to be verified. CHANGELOG and independent QA are assessed by the implementing agent at handoff.
- The review used the pinned gateway OpenAPI 1.0.0, the hybrid-generation ADR and the scoped diff. The two benchmark workloads moved with Git reporting 100% content similarity. The scripts point to the relocated workload, and the LF attribute follows the moved files.

| SPEC AC | Status | Applicability and evidence |
|---|---|---|
| DEI-63 AC-01 | Covered | Preflight record identifies the scoped operator, Free entitlements, Bruno 4.4.0, retained Bot Fight Mode, and the effective and public DNS and hosts checks before successful operation. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-02 | Partial | Runtime record supports outbound registration, per-route audiences and zero published ports. The remaining trust, ordering and isolation checks are P2. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-03 | Covered | Recorded live operator observations show four HTTP 200 results with the expected contracts, Ray assertions and origin events. P1 applies to standalone receipt reliability. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-04 | Covered | Recorded Access, bearer, method and path denials include Ray assertions and distinguish zero origin events from origin-side rejection. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-05 | Covered | Recorded deadline and real 524, independently checked simulated classifier, and recorded connector cutoff and recovery. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-06 | Covered | Both replacement Access identities and the new bearer succeeded. Retired credentials failed at their expected layers. Inventory returned to baseline, the temporary rule disappeared, and Bot Fight Mode was read back as enabled. [Live evidence](evidence/live-cloudflare.md) |
| DEI-63 AC-07 | Partial | The collection, exact tested revision, timeout margin and successor ownership are recorded. P1 and P2 leave gaps in evidence validation and route-protection attestation. [DEI-64 handoff](evidence/dei-64-handoff.md) |

The SPEC and PLAN place all seven DEI-63 criteria at or before this gate. DEI-64, DEI-68 and DEI-12 own the later GKE, workload-identity and Prometheus work.

## Engineering Rule Packs

- `release-it.mini.md` REL-01. Author evidence records client cancellation at 60.157 s without an HTTP response, live Cloudflare 524 at 125.358 s with a Ray assertion, and the dedicated connector returning 530 before service recovered. The reviewed client sets 60 s and 210 s deadlines for the distinct cases. The separate simulated 524 classifier passed in this cycle. [Live evidence](evidence/live-cloudflare.md)
- `release-it.mini.md` REL-03. Monitoring exercises `/healthz` and a named series through its own Access identity. Case-correlated origin events and edge status distinguish rejection and cutoff layers. The live record measures 11.875 s of polling before both replacement identities became usable. The recorded diagnostic evidence is for the isolated spike. Real application circuit breaking, load behavior and Prometheus integration belong to the named successor work. [Live evidence](evidence/live-cloudflare.md), [DEI-64 handoff](evidence/dei-64-handoff.md)

## Complexity Review

- The standard-library fixture, pinned Bruno collection and small fallback probe serve the explicit transport checks. The fallback enforces a total deadline and the receipt normalizer is the publication boundary. P1 can be addressed within that boundary.
- No `sdd-simplification:` marker was found in the reviewed implementation.

## Design System Review

- N/A. The diff covers an HTTP fixture, client collection, test tooling, evidence and repository layout. It adds no user interface requiring component, state, accessibility, responsive or visual review.

## Recommendation

Resolve P1 and P2 and obtain a fresh independent review of the corrected revision before local PR handoff. Carry the verified AC evidence into the active template. Record remote CI at its actual gate before human merge.

## Cycles

- Cycle 1 · 2026-11-30T20:41:22Z · `3a9b274b4e7619c692bd62b31498625df89d704c` · Not ready for local PR handoff · P passed 0 · P failed 0 · P opened 2.
- Cycle 2 · 2026-11-30T20:59:22Z · `d2d677e4b3d30bd14399be5c5d4442c643c2d343` · Ready for local PR handoff · P passed 2 · P failed 0 · P opened 0.
- Cycle 3 · 2026-11-30T21:04:15Z · `ca2f848a094ba97b87064b46d023e383eee2b618` · Ready for local PR handoff · P passed 0 · P failed 0 · P opened 0.
- Cycle 4 · 2026-11-30T21:30:32Z observed · Initial README draft · Not ready for the documentation gate · P opened: P3, P4.
- Cycle 5 · 2026-11-30T21:32:36Z observed · README diff SHA-256 `233b1ac365cec0140558ee4bf8cc7fa2da2e1aef621cdf394de4abf12b481216` · Ready for the documentation gate · P passed: P3, P4 · P failed: none · P opened: none.
