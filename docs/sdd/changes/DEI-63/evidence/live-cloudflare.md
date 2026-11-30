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
| Gateway regression | 37 tests passed on the tested checkout. |
| Alexandria and approved bundle | Workspace and changelog reported clear. The approved bundle matched. The installed spec-plan validator looked for the engineering catalog under `content/` and reported `CATALOG_UNAVAILABLE`; the installed catalog is under `.alisd/`. |

## Acceptance impact

| SPEC AC | Status | Current evidence |
|---|---|---|
| DEI-63 AC-01 | Covered | Zone, entitlements, pinned client, scoped operator, DNS and Bot Fight Mode preflight observed. |
| DEI-63 AC-02 | Partial | Private connector and security configuration verified. Edge challenge prevented a successful authorized public call. |
| DEI-63 AC-03 | Partial | Four public responses carried a Ray header. All four returned a challenge instead of the expected contract. |
| DEI-63 AC-04 | Not Covered | Denial matrix pending a viable live client path. |
| DEI-63 AC-05 | Not Covered | Public deadline, real 524 and connector recovery checks pending. |
| DEI-63 AC-06 | Partial | Exclusive resource cleanup, negative DNS and Bot Fight Mode read-back verified. Live rotation, revocation and explicit cutoff cases pending. |
| DEI-63 AC-07 | Partial | Root collection and public-safe evidence available. Exact successful test revision, measured margin and final handoff pending. |
