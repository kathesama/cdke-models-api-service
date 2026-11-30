# DEI-63 repository layout verification

Observer: Codex implementing session. Recorded 2026-11-30T19:01:18+00:00.
Source before relocation: `3694ff8047712341889eb5dd20ce2c271535bbad`. Approved layout bundle `6c7fc2bfa951088b14f5474ff1e1c89931ad7aa9c9725e57af801be54c5b20be`.

| Check | Outcome |
|---|---|
| File identity | All 28 files were relocated. All 19 collection files under root `bruno/` match their original Git blobs. The two content changes within those moves were the runbook paths and the smoke runner collection lookup. The production inference files match the prior source. |
| Unit and gateway regression | From `docs/spikes/dei-63/`, ran `python -B -m unittest discover -s stub` and `python -B -m unittest discover -s probe`, exit 0 with 5 and 9 tests. From CDKE root, ran `python -B -m pytest -p no:cacheprovider -q tests/contracts tests/local tests/integration`, exit 0 with 37 tests. |
| Compose and ingress | Compose 5.7.1 rendered the newly located config with an internal origin and zero published ports. cloudflared 2026.5.0 validated the ingress and selected the expected four routes and closed fallback. Both exited 0. |
| Local Docker | The relocated Compose definition started the temporary non-root stub. It answered internal readiness with zero host port bindings. The temporary project returned to baseline after container and network teardown. Exit 0. |
| Bruno Desktop | Closed the workspace reference to the old path, opened from the CDKE root `bruno/` directory and observed the versioned collection and requests in the sidebar. |
| Bruno CLI | Ran `python -B probe/bruno_smoke.py --bru-js <tmp>/bru.js` from the relocated spike with Bruno 4.4.0. Eight loopback requests passed. The `--missing-ray` run produced the expected failed Ray assertion and exited 0 for the harness. |
| Extended local timing | Ran the same harness with `--timing`, exit 0. Client deadline at 60.202 s without HTTP response. Separate simulated 524 at 185.017 s with the synthetic Ray assertion. Smoke runner SHA-256 `92709f5ab0b6f8c000baa85d065ef6627d4cf25f7f223f1e9518e70030d3e397`. |
| Alexandria | Workspace, SPEC/PLAN and changelog validation passed against the exact layout bundle in a disposable validation checkout. |
| Tracker | Read back the description change to root `bruno/` in DEI-63. Status remained To Do with parent DEI-2 and label `cdke-onprem-gateway`. |

The timing results are loopback evidence. Live Cloudflare acceptance and the related push and PR gate remain pending.

## Runbook working-directory verification

Observed at 2026-11-30T19:06:31+00:00. From root `bruno/`, Compose config without `-f` failed with exit 1 and no configuration file. The previous relative Python path exited 2 because the file could not be opened.

From root `bruno/`, ran `docker compose -f ../docs/spikes/dei-63/compose.yaml -p cdke-dei63-layout-logs logs stub` on a temporary isolated Compose project. It retrieved the sanitized event for an internal readiness call. The container and network were removed and the project returned to baseline. Exit 0.

In the same working directory, `python -B ../docs/spikes/dei-63/probe/timing.py simulated-524` exited 0 with the synthetic classification. The operator now uses these explicit paths after switching into the Bruno directory.
