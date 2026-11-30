# DEI-63 Cloudflare execution evidence

Date 2026-11-30. Observer Codex on the local host. Tested checkout `e9e43196ae535d448547fe3a1954eba27c8a59f7`. Bruno 4.4.0 used the Windows trust store with TLS validation active. The origin was the dedicated CPU-only synthetic stub. The approved SPEC and PLAN bundle matched its recorded digest.

## Live observations

| Check | Observed result |
|---|---|
| Provider preflight | The scoped operator token was active. The active zone and existing Zero Trust plan were Free. The hostname, Access applications and test token inventory were clear of spike resources. Bot Fight Mode was enabled and retained. |
| Access and origin | Two applications each owned an exclusive Service Auth policy and distinct required origin JWT audience. The four allowed paths selected their expected ingress. An unlisted path selected HTTP 404. The dedicated connector registered over its outbound network. Docker reported zero published host ports and an internal origin network. |
| First DNS window | The independent public resolver returned Cloudflare addresses. The effective local resolver retained an earlier NXDOMAIN. The runner withdrew DNS and restored the provider inventory before retry. |
| Second DNS window | Both the effective host resolver and independent public resolver returned addresses in the published Cloudflare ranges. The local hosts file contained zero overrides for the test hostname. All public responses tested by Bruno contained a Ray header. |
| Authorized Bruno calls | At 20:05:22 to 20:05:23 UTC, all four calls received HTTP 403 and Bruno exited 1. Security Events matched all four by hostname, route, time and client. Each event had service Security level, action Managed Challenge and rule `iuam` (Under Attack Mode). |
| Teardown | The exact DNS record, two temporary applications, two service tokens and the spike tunnel were removed. Provider lists matched the baseline. The immediate public check hit the same edge challenge while DNS was cached. A subsequent independent public DNS query returned NXDOMAIN for A and AAAA. Docker listed zero containers and zero networks for the spike project. Bot Fight Mode remained enabled. |

The [Cloudflare challenge response documentation](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/) describes the challenge response observed on the immediate teardown probe. The [configuration rules reference](https://developers.cloudflare.com/rules/configuration-rules/settings/#im-under-attack) provides a hostname-scoped setting for a retry subject to maintainer approval.

## Receipt correction

The pinned Bruno reporter can emit a request-level pass alongside a failed contract test. The first live summary therefore mislabeled the four 403 results despite CLI exit 1. The new regression reproduces a 403 with a passed Ray test and a failed contract test. The same test passed after the normalizer required every reported test to pass.

| Command or named check | Result |
|---|---|
| New reporter regression before and after the implementation | RED exit 1 with `AssertionError: True is not false`, then GREEN exit 0 on the unchanged test. |
| Origin and probe suites | 5 origin tests and 10 probe tests passed. |
| Bruno pinned CLI local smoke and negative Ray check | Eight loopback cases passed. The negative case had HTTP 200 with a failed Ray assertion and a failed receipt, as expected. |
| Gateway regression | 37 tests passed on the tested checkout. The subsequent spike candidate ran 15 origin and probe unit tests with 81% combined branch-enabled coverage across the executable spike modules. |
| Alexandria and approved bundle | Workspace and changelog reported clear. The approved bundle matched. The installed spec-plan validator looked for the engineering catalog under `content/` and reported `CATALOG_UNAVAILABLE`; the installed catalog is under `.alisd/`. The same validator cleared the exact frozen files in an isolated Git checkout containing that catalog at its expected path. |

## Authorized hostname-scoped run

On 2026-11-30 during the 20:14 to 20:29 UTC run, Katherine approved a temporary Configuration Rule disabling Under Attack Mode for the exact test hostname. Cloudflare displayed the active exact-host match. The rule selected only the Under Attack setting. Bot Fight Mode and all three pre-existing Configuration Rules stayed active. The tested source revision was `6d3a5b3`.

| Runtime check | Observed result |
|---|---|
| Public origin and credentials | Local and independent DNS resolved into Cloudflare ranges after the local cache cleared. Access, distinct JWT audiences, closed fallback and zero host port bindings passed read-back. All four authorized Bruno cases returned HTTP 200 and the expected contract, with one received and one handled origin event per case. |
| Access denial | Missing, invalid and both cross-application Access credentials returned HTTP 401, with zero origin events. |
| Origin denial | Missing or invalid gateway bearer returned typed HTTP 401. An unrelated method returned HTTP 405. Each produced one origin received and denied event, and zero handler events. The unlisted path returned HTTP 404 and produced zero origin events. |
| Consumer deadline | The authorized request reached the fixture with a 75 s configured delay. Bruno reported a response-free client timeout at 60.157 s and exited 1 as expected. |
| Real and simulated 524 | The authorized request reached the 180 s delay fixture. The Cloudflare edge returned HTTP 524 at 125.358 s with a Ray assertion. The observed margin above 60 s was 65.358 s. The simulated classifier passed separately. |
| Dedicated connector cutoff and recovery | The stopped connector returned edge HTTP 530 in 0.291 s with zero origin events. Restart restored all four authorized HTTP 200 responses and their expected origin counters. |
| Credential replacement first attempt | Directly after policy read-back, all four new-credential operations received HTTP 401. A read-only follow-up confirmed an edge response without a challenge. Successful replacement, revocation and recovery evidence remained open at that point. |
| Teardown | Provider lists matched baseline. A public request with the cached DNS answer returned HTTP 530. Docker retained zero spike containers. The temporary rule was removed and the Rules overview showed the original three active Configuration Rules. |

All HTTP responses listed above passed the Ray assertion except the response-free client timeout. The local resolver cache and provider propagation timing are operational inputs to a rerun.

## Credential rotation and final teardown

Between 20:30 and 20:33 UTC, a second exact-host run on `6d3a5b3ff6b7737fbed41a43c4532b818f28fdea` verified credential replacement. After reading back both updated policies, the runner checked the live data plane every five seconds with a 110 s limit. Both new identities returned HTTP 200 and passed the Ray check after 11.875 s of polling. The four Bruno cases returned 200 with the replacement credentials.

| Rotation and cleanup check | Observed result |
|---|---|
| Retired inference Access identity | HTTP 401 at Access with zero origin events. |
| Retired monitoring Access identity | HTTP 401 at Access with zero origin events. |
| Retired gateway bearer using the new inference identity | Typed HTTP 401 at the origin, one received and one denied event, zero handler events. |
| Final recovery | All four authorized Bruno cases returned 200 with the replacement credentials. All HTTP cases asserted the Ray header. |
| Withdrawal | Cloudflare DNS, Access application, token and tunnel inventories matched the baseline. A public request with the cached DNS answer returned HTTP 530. Docker reported the spike project absent. Cloudflare showed three original active Configuration Rules and the temporary rule absent. Bot Fight Mode was read back as enabled. |

The rotation lifecycle lasted 38.953 s, excluding initial provisioning and final cleanup. The scoped provider runner exited 0. The [DEI-64 transport handoff](dei-64-handoff.md) pins the tested collection and measured timeout margin.

## Final verification after the independent findings

The final live matrix ran from 20:47 to 20:55 UTC on `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7`, which hardens the receipt normalizer. The runner completed successfully. The rule remained scoped to the exact spike hostname for the approved test. Public HTTPS TLS was validated with the Windows trust store and terminated at Cloudflare. The internal origin served synthetic content.

| Check | Observed result |
|---|---|
| Access before public DNS | Both Service Auth applications, their exact destinations, one identity each and their different JWT audiences passed provider read-back first. Next, the pinned connector validated ingress and registered outbound with zero published host ports. Then the proxied spike DNS record was created and read back. Only after effective and public DNS were verified did the exact-host Configuration Rule become active and Bruno send requests. |
| Connector JWT behavior | The locally run image identified cloudflared 2026.11.2. On both selected ingress groups the configuration had Access required and the corresponding one-element audience list. The code at that release installs its JWT verifier for each required rule. Valid authorized public calls reached the handlers through that configuration. The published release-source verifier suite separately accepted a signed token for the expected audience and rejected the synthetic wrong/absent audience cases. A local test against the same verifier also rejected a synthetic JWT whose audience matched but whose signing key was untrusted. The verifier binary exited 0 at 20:47:24 UTC. Temporary Windows build files were removed after their file lock released. The live Access denials below exercise the edge rather than the isolated release-source test. |
| Direct origin isolation | At 20:43:30 UTC, a local-only instance of the same Compose stub returned 200 from within its own container. It had one internal network and zero Docker host-port bindings. Targeted host connect attempts over IPv4 and an IPv6-mapped socket failed. The origin also had zero assigned native IPv6 addresses. A disposable client on the separate Docker bridge could not connect. The local test removed its container and network and exited 0. The Compose file and stub were identical on the live revision. |
| Valid and invalid public inputs | The corrected receipt passed all four authorized HTTP 200 operations. Four wrong Access inputs returned 401 with zero origin events. Two bearer failures returned typed 401 and the wrong method returned 405. Each reached the origin once and was denied before handler invocation. The unlisted path returned 404 with zero origin events. |
| Timing and recovery | The 75 s fixture yielded a 60.192 s response-free client deadline. The separate 180 s fixture yielded a real 524 at 125.189 s with a Ray assertion and origin receipt, giving a 65.189 s margin above 60 s. The simulated classifier passed. Stopping the connector produced 530 in 0.299 s with zero origin events. Restart restored all four HTTP 200 operations. |
| Replacement and revocation order | Both replacements passed the policy and live readiness checks, followed by four Bruno HTTP 200s. The runner then deleted both old Access service tokens and listed the provider inventory **before** sending either retired request. Both old identities were absent and both replacements present. The two retired tests then returned 401 at Access with zero origin events. With the new inference identity, the retired bearer returned typed 401 at the stub with one received and one denied event and zero handler events. All four final authorized operations returned 200. |
| Final teardown | Cloudflare provider lists matched baseline and the public route returned 530. Docker retained zero spike resources. The separate Configuration Rule was removed and Cloudflare again showed three original active rules. Bot Fight Mode was read back as enabled. |

The source reference for the connector is [the 2026.11.2 ingress factory](https://github.com/cloudflare/cloudflared/blob/2026.11.2/ingress/ingress.go#L398-L407) and its [JWT verifier](https://github.com/cloudflare/cloudflared/blob/2026.11.2/ingress/middleware/jwtvalidator.go#L26-L77). The synthetic Go tests used released source revision `dc57315806d5` in a temporary copy and artificial signing keys.

The three new receipt regressions for missing contract assertion, missing HTTP status and unversioned case failed before the fix and passed unchanged afterward. The 5 origin and 13 probe tests passed. The executable modules reached 82% combined branch-enabled coverage, with at least 81% for each measured module. The eight pinned Bruno loopback cases and the expected missing-Ray failure also passed. Earlier sanitized runs remain recorded above. The final live matrix used the hardened reporter and a fresh provider read-back.

## Acceptance impact

| SPEC AC | Status | Current evidence |
|---|---|---|
| DEI-63 AC-01 | Covered | Zone, entitlements, pinned client, scoped operator, DNS and Bot Fight Mode preflight observed. |
| DEI-63 AC-02 | Covered | Access protection read back before DNS, expected connector JWT behavior and controlled IPv4/IPv6 isolation observed. |
| DEI-63 AC-03 | Covered | All four authorized Bruno cases passed their real public contract and Ray assertions. |
| DEI-63 AC-04 | Covered | Both retired tokens were absent from the provider inventory before their edge 401s. All Access, bearer, method and path denials verified at the expected layers. |
| DEI-63 AC-05 | Covered | Response-free deadline, real 524, simulated 524 and connector cutoff and recovery observed. |
| DEI-63 AC-06 | Covered | Cutoff, recovery, credential replacement, revocation and full scoped teardown observed. |
| DEI-63 AC-07 | Covered | Pinned collection, public-safe observations and DEI-64 handoff with measured margin recorded. |
