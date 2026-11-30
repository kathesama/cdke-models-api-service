# DEI-63 Cloudflare transport spike

This fixture checks public HTTPS access to an isolated CPU-only origin. It uses synthetic responses and leaves all production gateway and consumer services outside the spike.

## Local validation

Run from `docs/spikes/dei-63/`:

```text
python -B -m unittest discover -s stub -v
python -B -m unittest discover -s probe -v
python -B probe/timing.py simulated-524
cloudflared tunnel --config cloudflare/tunnel.template.json ingress validate
```

Use Bruno CLI 4.4.0. The baseline collection uses its safe sandbox, no cookie jar, no redirects and standard HTTPS certificate validation. The run command below expects a preselected set of `.bru` files, so timing and credential rotation cases run separately with the correct fixture state.

To reproduce the synthetic loopback checks, run `python -B probe/bruno_smoke.py --bru-js <path-to-pinned-cli-bin/bru.js>`. Add `--missing-ray` to verify the negative Ray assertion or `--timing` to verify the 60 s cutoff and the longer configured deadline. The loopback 524 is simulated.

## Before publishing

1. Record the approved Cloudflare zone, operator permissions, cleanup deadline and original Bot Fight Mode setting. If it is enabled, get a documented decision for retaining it or temporarily disabling it for the zone. Check Under Attack Mode separately. A temporary exception requires explicit approval and must match only the spike hostname. Remove it in teardown.
2. Use a dedicated named Tunnel with credentials scoped to it. Create one Access application for the exact inference paths and one for the exact monitoring paths below. Use only each application's own Service Auth policy and temporary token. Record and read back policy action, allowed identity and distinct audiences. After issuance, store credential values in an operator-only location outside this repository.
3. Render `cloudflare/tunnel.template.json` into a private file with the tunnel UUID, team name and the two application audiences. Validate that the placeholders are all replaced, each audience is nonempty and distinct, and the correct JWT is required on each route. Run `cloudflared tunnel --config <private-config> ingress validate` and `ingress rule` for the four approved URLs and at least one unlisted path. The final rule returns HTTP 404.
4. Set `SPIKE_PYTHON_IMAGE` and `SPIKE_CLOUDFLARED_IMAGE` to approved image digests. Set `SPIKE_TUNNEL_CONFIG`, `SPIKE_TUNNEL_CREDENTIALS` and `SPIKE_BEARER_FILE` to the private file paths. Render `docker compose -p cdke-dei63 config` and inspect it locally. Do not retain the raw output. The origin network is internal, only the connector also has an egress network, and neither container publishes a host port.
5. Start the two spike containers with `docker compose -p cdke-dei63 up -d`. Verify the dedicated connector is running, stub has no host port mappings and there is no authorized alternative direct route to the stub. Publish the dedicated hostname only after the Access policies are active and their scope is read back.

| Access application | Routes | Origin credential |
|---|---|---|
| Inference | `POST /v1/chat/completions`, `GET /v1/models` | Gateway bearer |
| Monitoring | `GET /healthz`, `GET /metrics` | None at the stub |

Before issuing live requests, review the client's hosts file and compare the effective A/AAAA answers with a public DNS resolver. Verify all returned addresses belong to Cloudflare's published networks, with at least one usable address and no private override. Record only the pass/fail of those checks.

## Run the collection

Pass the required credentials via process environment from the operator's private credential store. Supply `SPIKE_INFERENCE_ID` and `SPIKE_INFERENCE_SECRET` for inference, `SPIKE_MONITOR_ID` and `SPIKE_MONITOR_SECRET` for monitoring, and `SPIKE_GATEWAY_BEARER` for the inference origin. Supply `SPIKE_INVALID_ID`, `SPIKE_INVALID_SECRET` and `SPIKE_INVALID_BEARER` with synthetic invalid inputs for negative cases. Use `SPIKE_RETIRED_ID` and `SPIKE_RETIRED_SECRET` for previously valid, now revoked credentials. Clear the process environment after use.

From `bruno/`, use a report path outside the checkout:

```text
bru run completion.bru models.bru health.bru metrics.bru --disable-cookies --noproxy --env-var mode=spike --env-var base_url=https://cdke-spike-api.kathesama.ar --env-var model=cdke-spike-synthetic --env-var metric_name=cdke_spike_up --reporter-json <private-report-path> --reporter-skip-all-headers --reporter-skip-body
```

Use the same flags with the explicit negative cases `access-missing.bru`, `access-invalid.bru`, `monitor-token-for-models.bru`, `inference-token-for-health.bru`, `bearer-missing.bru`, `bearer-invalid.bru`, `method-denied.bru` and `path-denied.bru`. From root `bruno/`, read the stub's structured events with `docker compose -f ../docs/spikes/dei-63/compose.yaml -p cdke-dei63 logs stub`. Edge rejections must have zero corresponding stub events. Bearer and method rejections reaching the stub have a `received` and `denied` event but no `handled` event. The fixture logs only case ID, stage and safe route category. Confirm denial at the correct layer for each observed status.

Convert every JSON report using `python -B ../docs/spikes/dei-63/probe/bruno_receipt.py <private-report-path>`. Retain only the sanitized result. Use distinct reports for each test phase. Any Bot Fight Mode event must be recorded separately from Access results. One call from mobile data is optional.

## Timeouts, recovery and teardown

Run the collection and Python probe commands below from root `bruno/`. For each Compose action in this section, use `docker compose -f ../docs/spikes/dei-63/compose.yaml -p cdke-dei63`.

1. Set `SPIKE_DELAY_SECONDS=75` and recreate the stub in the dedicated Compose project. Run `client-deadline.bru` alone and record the actual time from the sanitized report. Bruno should exit nonzero because it received no HTTP response. The receipt must classify the client deadline and contain no HTTP status.
2. Recreate the stub with `SPIKE_DELAY_SECONDS=180`. Run `edge-524.bru` alone with the versioned 210 s deadline. Confirm the case reached the stub and record the real Cloudflare status, elapsed time and margin above 60 s. A local or injected 524 never passes this step. Run `python -B ../docs/spikes/dei-63/probe/timing.py simulated-524` separately. If local Bruno timing preflight fails, run `python -B ../docs/spikes/dei-63/probe/timing.py client-deadline` and `python -B ../docs/spikes/dei-63/probe/timing.py edge-524` against the same fixture settings.
3. Restore the normal stub delay and stop only the dedicated connector. Run `connector-down.bru`. Restart the connector and repeat the healthy calls. Record the observed status, elapsed time and recovery.
4. Rotate both Access identities and the stub bearer. Read back the policies and wait for both replacement identities to return HTTP 200 with a Ray header. Use a bounded readiness wait before revocation. Rerun allowed cases with the new credentials. After revocation, use `access-retired.bru` for the retired inference token and `monitor-retired.bru` with `SPIKE_RETIRED_MONITOR_ID` and `SPIKE_RETIRED_MONITOR_SECRET` for the retired monitoring token. Both must return Access denial with zero stub events. Use `bearer-invalid.bru` with the retired bearer to verify the typed 401. Use the clean new credentials for the final recovery confirmation.
5. Withdraw the spike DNS route and revoke the remaining test credentials. Stop the dedicated Compose project and remove only the spike-owned provider objects. Restore Bot Fight Mode if changed. Compare the final route, app, token, tunnel and bot mode read-back with the baseline and record a negative public-route check.

Keep all committed evidence public-safe. The DEI-64 handoff records the full tested CDKE commit, this collection's `bruno/` directory, the observed edge margin and the cases to repeat from GKE. The collection remains in CDKE and can be retrieved from its pinned revision by a user with repository read access. Set `mode=integration` and the actual allowed `kathesama.ar` host, model, series and credentials through the DEI-64 environment. DEI-68 owns the workload identity and permanent secret handling.
