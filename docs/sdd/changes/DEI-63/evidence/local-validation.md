# DEI-63 local execution evidence

Observer: Codex implementing session. Recorded at 2026-11-30T18:21:34+00:00.
Input: approved bundle `a32b690ddf042b3de5023a1f9750a8afc7dcb2ad1cea23fe577bb46596288d85`, based on gateway merge `8733e7807f1c0323cc587928604638628329c026`.

All commands below used local synthetic fixtures. Provider resources, live DNS, Bot Fight Mode, real Access applications and real tunnel outcomes remain outside these observations.

| Scope | Method | Observed |
|---|---|---|
| Local origin | `python -B -m unittest discover -s stub -v` | RED on a 404 baseline with five behavior mismatches; the unchanged five tests passed against the implemented stub. |
| Timing and safe output | `python -B -m unittest discover -s probe -v` | Seven passing unit tests. The isolated 524 classifier also passed via `python -B probe/timing.py simulated-524`. |
| Executable code | Coverage.py 7.13.5, branch coverage across the stub, Python timing probe and Bruno receipt normalizer | 84% combined. Stub 82%, Python timing probe 81%, receipt normalizer 89%. |
| Routes and authentication boundaries | `docker compose -p cdke-dei63 config --format json` with synthetic inputs; `cloudflared tunnel ingress validate` and six route selections | Compose 5.7.1 rendered an internal private origin, egress on the connector only and zero published ports. cloudflared 2026.5.0 matched four routes with two required audience placeholders and closed unmatched paths. This is configuration evidence. |
| Bruno regular cases | `python -B probe/bruno_smoke.py --bru-js <pinned-cli>`, Bruno 4.4.0 | Eight request and contract cases passed against a synthetic loopback edge. No synthetic credential or request-body marker survived the report and log checks. |
| Bruno missing Ray | Same command with `--missing-ray` | The HTTP 200 case failed the expected Ray assertion with no fake Ray header. |
| Bruno timing preflight | Same command with `--timing` | A 75 s stub produced a client deadline at **60.158 s** with no HTTP response. The longer case accepted a **simulated** 524 after 75.015 s. |
| Gateway regression | `python -B -m pytest -p no:cacheprovider -q tests/contracts tests/local tests/integration` | 37 passed. The runner emitted an existing pytest-asyncio configuration deprecation warning. |

## Acceptance coverage

| ID | Status | Local observation and remaining evidence |
|---|---|---|
| DEI-63 AC-01 | Partial | Pinned Bruno runs locally. Provider inventory, authorization, baseline Bot Fight Mode and effective DNS before live calls are pending. |
| DEI-63 AC-02 | Partial | Local route selection and Compose topology were validated. Provider policy read-back and live isolation proof are pending. |
| DEI-63 AC-03 | Partial | Loopback contract, model identity, health and metric passed. Public HTTPS and applied Access policy evidence are pending. |
| DEI-63 AC-04 | Partial | Local bearer/method/path denials and Ray assertion passed. Cloudflare identity denial and origin counter correlation are pending. |
| DEI-63 AC-05 | Partial | Verified the local deadline and separately simulated 524. A live 524, connector cutoff and recovery are pending. |
| DEI-63 AC-06 | Not Covered | Live credential replacement, revocation and cleanup are pending. |
| DEI-63 AC-07 | Partial | Versioned collection, sanitized local receipts and retrieval instructions exist. The tested live revision, real margin and cleanup evidence are pending. |

## Follow-up preflight evidence

Observer: Codex implementing session. Findings checked and recorded at 2026-11-30T18:29:49+00:00.

| Named check | Exit and observation | Input identity |
|---|---|---|
| Bruno loopback timing with the longer synthetic edge response | Exit 0. The 75 s origin exceeded the client deadline at 60.188 s, with no HTTP response. The separate case accepted a simulated 524 after 185.023 s under the configured 210 s timeout. No real Cloudflare timing is inferred. | Timing smoke SHA-256 `929787bf3c45724dedd4af6cb3fac898f7a0113011c40cd9f21de42a06a245d6`, with the collection from `70ae7a219135628cddf27d46fffe0eb3c58dd2be`. |
| Isolated Compose startup and health check | Exit 0. Synthetic bearer file was readable in the non-root stub on Docker Desktop. The container answered internal readiness. Docker inspect showed an internal origin network and zero host bindings. The exact temporary container and network were removed and the project returned to baseline. | Stub, Compose file and collection from `70ae7a219135628cddf27d46fffe0eb3c58dd2be`. Used an existing local Python 3.12 image by immutable local ID. The live connector was outside this test. |
| Read-only provider and resolver baseline | No matching spike DNS record appeared in the Free zone dashboard. Bot Fight Mode was enabled. A hosts-file check found no override and the effective resolver returned no address. No provider configuration was modified. | Existing `kathesama.ar` zone and expected spike hostname. |
| Original behavioral RED identity | Exit 1 with five HTTP behavior mismatches. The 404-only fixture SHA-256 was reconstructed from the original emitted source. | RED fixture `8269f86fabc8414fc310f113764c9d1aa0640ca765b5e07cf5c7239847d699a2`; unchanged test file `10285aa68bfd9749212cdaba34b8b7078ef172ebb603234e4aa7987d855ef1af`. |

## Timing receipts regression

Observer: Codex implementing session. Recorded at 2026-11-30T18:34:28+00:00. Code review found that Bruno receipts could report a timed case as passing without a measured duration. Added two tests that failed on the prior candidate with exit 1 and passed after requiring measured durations. The Python fallback now enforces measured edge timing as well. The follow-up ran nine probe unit tests with exit 0. The local deadline, simulated 524 and reported timings are distinct results; a live edge timing remains pending.
