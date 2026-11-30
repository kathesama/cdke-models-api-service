# DEI-63: Verify the isolated Internet path to the on-premise stub

Status: proposed; SPEC and PLAN approval pending.
Repository: `cdke-models-api-service`. Source: the [DEI-63 issue](https://kathesama.atlassian.net/browse/DEI-63), the reconciled boundary proposal sections 8.1 and 8.2, and Katherine's scope correction on 2026-11-30. The approved producer input is [merged gateway PR #2](https://github.com/kathesama/cdke-models-api-service/pull/2).
Plan: [DEI-63 PLAN](PLAN.md).

## Purpose and scope

Prove that Bruno CLI on the local host can reach a CPU-only synthetic stub through the public hostname `https://cdke-spike-api.kathesama.ar`, Cloudflare Tunnel and Access. The hostname is DNS-public and access-controlled. The connector initiates the tunnel outward. The local origin has no published host ports, public origin IP or direct Internet ingress. A single authorized call from a phone on mobile data is optional evidence from a second network.

The stub returns synthetic responses compatible with the relevant parts of the merged gateway contract. The exercise uses the local stub, dedicated Tunnel and Access policies, and the versioned Bruno collection. DEI-64 covers the GKE consumer, real gateway on the RTX 5090, application circuit breaker and CDKE gap behavior. The real Prometheus scrape belongs to the later observability work (DEI-12), using the workload identity and secrets in DEI-68. Cloudflare terminates TLS at its edge, and only synthetic content is authorized for this exercise.

## Acceptance criteria

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Verify the Cloudflare zone, hostname, Tunnel and Access entitlements, operator permissions and pinned local Bruno CLI. Inventory Bot Fight Mode and record the authorized decision before publishing. Confirm the hosts file and local DNS do not override the public route. Before live requests, record that the host's effective DNS answers are within Cloudflare's published ranges and consistent with public DNS. Scope temporary resources, expiry and cleanup before publication. | review_check | DEI-63 and 2026-11-30 Bruno revision |
| AC-02 | Establish one outbound-only Tunnel to the private stub origin. Enable and read back Access protection before publishing the hostname. Verify the expected JWT signature and per-route application audience in cloudflared and confirm absence of direct origin exposure or stub ports bound on the host. | runtime_check | DEI-63 and reconciled proposal |
| AC-03 | Use local Bruno against the public HTTPS hostname to verify `POST /v1/chat/completions` and `GET /v1/models` with the inference Access token and a separate gateway bearer. Verify synthetic JSON and model identity. With the dedicated monitoring token, verify `GET /healthz` and a named series in `GET /metrics`. Assert a nonempty `cf-ray` on each HTTP response. | runtime_check | DEI-63 and merged gateway OpenAPI |
| AC-04 | With the same Bruno collection and `cf-ray` assertion on HTTP responses, verify that missing, invalid, revoked and cross-group Access credentials are rejected before the stub. With a valid inference Access token, a missing or invalid gateway bearer returns typed HTTP 401 at the stub. Reject unrelated methods and paths before a synthetic handler. Correlate safe fixture IDs and counters to distinguish rejection layers. | runtime_check | DEI-63 and reconciled proposal |
| AC-05 | Observe a 60 s client deadline against a 75 s stub delay. In a separate live test, set the stub to delay 180 s without sending headers and give the client more than 180 s. Require a real HTTP 524 with `cf-ray` and record elapsed time at receipt. Verify 524 classification separately with a simulated fixture. Verify the public route fails when the dedicated connector is stopped and recovers when restored. Use Bruno for timed requests if its pinned CLI passes the deadline preflight, with the local Python probe as fallback. A deadline that yields no HTTP response cannot supply a response header. | runtime_check | Agreed timeout evidence, scoped to the isolated client |
| AC-06 | Rotate both temporary Access identities and the stub bearer, prove replacements work and prior credentials fail, and exercise the dedicated connector cutoff. Remove the spike routes, revoke remaining credentials and verify exclusive resource cleanup against the baseline inventory. If Bot Fight Mode was changed, restore the original setting, and read back its final state in all cases. | runtime_check | DEI-63 and reconciled proposal |
| AC-07 | Deliver the versioned `.bru` collection under `spikes/dei-63/bruno/`. Give DEI-64 the exact tested CDKE commit and collection path so it can retrieve that revision with repository read access and run it by changing only environment inputs. Provide public-safe evidence of local-run context, DNS and hosts checks, `cf-ray` assertion results, producer and runner versions, route and policy read-back, actual status and timing, TLS boundary and cleanup. Keep credentials in process-scoped runtime inputs. Omit headers, request and response bodies, IP addresses and secrets from published evidence. Hand off the observed timeout margin to DEI-64 and secret ownership to DEI-68. | review_check | DEI-63, DEI-64 and DEI-68 |

## Edge cases and boundaries

| Case | Boundary / expected behavior | Related AC |
|---|---|---|
| Public DNS resolves the hostname | The local host uses Cloudflare IPs without a hosts or private DNS override. Each HTTP response includes `cf-ray`. The private stub receives no direct Internet ingress. | AC-01, AC-02 |
| Access is valid and the inference bearer is missing | The stub returns typed 401 before invoking the synthetic completion handler. | AC-04 |
| The two Access identities are swapped | Both cross-group attempts are denied at Access and produce zero stub observations. | AC-04 |
| A caller uses an unrelated method or an extra path | The connector or method guard rejects it before the handler. | AC-04 |
| The origin sleeps 75 s | The local client deadline fires at about 60 s without an HTTP response. | AC-05 |
| The origin sleeps 180 s and sends nothing | The test requires a real Cloudflare 524 with `cf-ray`. A different result is recorded as observed and leaves this check unmet. | AC-05 |
| Bot Fight Mode challenges the API client | Identify the challenge separately from Access and follow the approved zone-level decision. Verify the original mode at teardown. | AC-01, AC-06 |

## Related work and decisions

| Work item | Scope decision | Reason / SPEC AC reference |
|---|---|---|
| DEI-63 | In scope | Public Internet path exercised from local Bruno, AC-01 through AC-07. |
| DEI-2 | Context | Epic for the hybrid deployment. |
| DEI-57 and DEI-62 | Contract inputs | Merged producer OpenAPI and handoff identify the synthetic fixture shape. |
| DEI-64 | Successor | Real GKE consumer, real gateway on the RTX 5090, application resilience and end-to-end deadline evidence. |
| DEI-68 | Related follow-up | Workload identities and secret ownership for FastAPI and Prometheus. |
| DEI-12 | Related follow-up | Real Prometheus scrape and application observability. |

## Approval and change control

- Implementation branch `feat/DEI-63-cloudflare-internet-spike` in the primary `cdke-models-api-service` working copy.
- The Jira description records the standalone spike with local Bruno in `cdke-models-api-service`. DEI-63 is currently in `To Do`.
- Human approval covers the exact SPEC and PLAN digests. Cloudflare mutations, scoped provider actions and tracker operations require recorded delegation.
