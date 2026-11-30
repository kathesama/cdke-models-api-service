# DEI-63: Isolated Cloudflare Internet access spike

Canonical contract: [SPEC](SPEC.md).
Status: proposed; implementation and Cloudflare execution are pending approval.

## Baseline, protected work and capabilities

- `cdke-models-api-service/main` is at merge `8733e7807f1c0323cc587928604638628329c026`. Use `docs/contracts/openapi.yaml` and `docs/operations/gke-handoff.md` from that revision for the stub. Keep the existing gateway, model files and unrelated working-copy files out of the change. [Merged PR #2](https://github.com/kathesama/cdke-models-api-service/pull/2)
- Sections 8.1 and 8.2 of the reconciled proposal at `c410b14b823f25d6b23e9a0bbe7f392ba001787ddf3813b35979a2a3bdbdf8da` supply the topology and security agreement. Katherine's revisions set the scope to local Bruno over the public Cloudflare hostname.
- On 2026-11-30 Google Public DNS returned two Cloudflare nameservers for `kathesama.ar` and NXDOMAIN for the spike hostname. Recheck the provider account, entitlements and route collision in execution preflight. `bru` was absent from the planning shell's PATH. Pin and verify the chosen CLI locally before publication.
- The local Git exclude already covers Python caches and `main` is clean. The first spike commit added `__pycache__/` and `*.pyc` to the tracked `.gitignore` outside the Alexandria-managed block. Verify with `git check-ignore -v` that the tracked rules match representative Python caches.

## Implementation mapping

Use a small disposable origin and Bruno CLI on the local host. In `cdke-models-api-service`, keep the executable spike under `docs/spikes/dei-63/`, the collection in the repository-root `bruno/` directory and SDD evidence under `docs/sdd/changes/DEI-63/`.

| Task | SPEC AC IDs | Planned change / files | Boundary / risk |
|---|---|---|---|
| TASK-01 | DEI-63 AC-01 | Inventory Cloudflare zone, Access, Bot Fight Mode, DNS, local overrides, scope and teardown. Check the pinned Bruno CLI and account route collision. | Read-only inventory first. Record how the zone-level check will be handled before publication. |
| TASK-02 | DEI-63 AC-02, DEI-63 AC-03, DEI-63 AC-04, DEI-63 AC-05 | Keep the synthetic HTTP origin and contract fixtures under `docs/spikes/dei-63/stub/` and the isolated Compose configuration at `docs/spikes/dei-63/compose.yaml`. Include the operator-controlled delay fixtures. | Stub and connector share only their dedicated private origin network. The connector also has a bounded egress path. |
| TASK-03 | DEI-63 AC-02, DEI-63 AC-04, DEI-63 AC-06 | Define redacted ingress and Access rollout configuration under `docs/spikes/dei-63/cloudflare/`. Verify Auth policies and audiences before creating the hostname route. | Dedicated Tunnel, exact path matches, two subject-scoped Access identities. |
| TASK-04 | DEI-63 AC-01, DEI-63 AC-03, DEI-63 AC-04, DEI-63 AC-05, DEI-63 AC-07 | Add the versioned `.bru` collection in `bruno/`, check effective DNS and prove per-request timing and report sanitization locally. Use the timing probe under `docs/spikes/dei-63/probe/` if the pinned Bruno CLI fails timing preflight. | Parameterize environment inputs for later reuse. Assert `cf-ray` on each public HTTP response. |
| TASK-05 | DEI-63 AC-05, DEI-63 AC-06 | Run the 75 s deadline case, the real 524 with the 180 s stub delay, the simulated 524 classifier fixture, connector stop/restore and credential rotation. | REL-01 and REL-03. Only the dedicated connector is interrupted. |
| TASK-06 | DEI-63 AC-06, DEI-63 AC-07 | Verify baseline restoration, record the tested collection's CDKE commit and path, and publish sanitized evidence and handoff in `docs/sdd/changes/DEI-63/`. Collect independent QA and review. | Confirm Bot Fight Mode at baseline and review the full PR candidate as if the repository were public. |

## Design and test method

The Alexandria backend lens applies to the versioned HTTP boundary. Validate the fake origin against the pinned producer OpenAPI. The fixture carries a synthetic model alias, supported JSON options, typed bearer authorization errors and the original health and metrics route shapes. Bruno is the primary CLI. The spike uses synthetic fixtures without application persistence or a Kubernetes deployment.

### Private origin and public HTTPS from Bruno

Use one dedicated Tunnel and two self-hosted Access applications on the agreed hostname. Associate each of the completion and model URLs with the named inference Service Auth token. Associate each health and metrics URL with the monitoring token. Use exact path matching at the connector and scope `originRequest.access.required`, the team and expected audience to each ingress group. An unmatched ingress does not forward to the stub. At the stub apply the exact method/path guard and require the independent bearer for inference. Reject an unintended route or policy bypass before publishing DNS. [Cloudflare application paths](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/) · [Cloudflare origin JWT parameters](https://developers.cloudflare.com/tunnel/reference/origin-parameters/#access)

The dedicated cloudflared container reaches `http://stub:8080` on its internal Docker network. Verify empty host port bindings, outbound connector transport and absence of direct origin ingress under the controlled IPv4 and IPv6 checks. Bruno uses the public HTTPS hostname with normal TLS validation. Before live requests, check the hosts file, compare the host's effective A/AAAA resolution with public DNS, and confirm every returned address is in Cloudflare's published ranges, with at least one usable address and no local override. Each public request with an HTTP response asserts a nonempty `cf-ray` without logging its value. A response-free timeout records the transport result. One authorized call from a phone on mobile data can add evidence from another network. Use synthetic content because TLS terminates at Cloudflare. [Cloudflare IP addresses](https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/) · [Cloudflare HTTP headers](https://developers.cloudflare.com/fundamentals/reference/http-headers/#cf-ray)

Keep the Bruno requests and assertions versioned as `.bru` with an environment-driven base URL and fixture inputs. Use `--env-var` for nonsecret overrides. Supply Access token IDs and secrets and the gateway bearer through the child process environment at runtime and read them with `bru.getProcessEnv()`. Keep literal credentials out of arguments, `.bru` files, environment files, console output and reports. Generate evidence with `--reporter-json --reporter-skip-all-headers --reporter-skip-body`, using an output path for the JSON report. Inspect both the report and errors with synthetic secret markers before retaining live evidence. Keep an allowlist of case IDs, outcomes, status, elapsed time and assertion results if the reporter exposes additional fields. [Bruno CLI secret handling](https://blog.usebruno.com/official-bruno-docker-image-and-github-action#security-and-secrets) · [Bruno built-in reporters](https://github.com/usebruno/bruno-docs/blob/main/v3/bru-cli/builtInReporters.mdx)

The DEI-64 handoff records the CDKE repository, full tested commit SHA and `bruno/` path. A DEI-64 operator with read access retrieves that directory from the pinned revision and runs its collection with DEI-64 environment inputs. The versioned source stays in CDKE.

Treat all files in the PR as potentially public. Retain only the allowlisted results and redacted read-back, including pass/fail for the DNS, hosts and `cf-ray` checks. Keep raw IP addresses, header values, bodies, secrets and raw reports out of committed evidence. Inspect the full proposed PR diff and each commit to be pushed for those values before publication.

Read the Prometheus-format `/metrics` response with the dedicated monitoring token and assert the stub series in Bruno. The actual Prometheus target `up`, workload identity and GKE integration are successor checks. Test-only fault selection stays in the operator-controlled fixture configuration and outside the public API surface.

### Bot Fight Mode preflight

Read and record the zone's Bot Fight Mode state. On Free, WAF custom rules and Page Rules cannot skip it. If it is enabled, document and authorize the selected approach before publication. A windowed disable affects the entire zone and requires specific approval. Otherwise keep the setting and document how operator-owned automation is verified without relaxing Access or origin isolation. Treat a challenge as a separate result from Access rejection. If the mode was changed, restore it during cleanup and read it back even when the test is interrupted. [Cloudflare Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/)

### Transport resilience

Bruno documents `req.setTimeout(milliseconds)` as a per-request override. Before publishing, record the pinned version and verify that it honors a 60,000 ms cutoff and accepts a 210,000 ms timeout on controlled local delay fixtures. Check elapsed time with a monotonic client-side clock and confirm timeout errors and HTTP responses can be reported separately. If Bruno cannot prove that deadline behavior, use the local Python probe with an explicit total deadline for the timed cases. Bruno still runs the rest of the collection. [Bruno scripting reference](https://github.com/usebruno/bruno-docs/blob/main/testing/script/javascript-reference.mdx#reqsettimeoutmilliseconds)

Run separate attempts with retries and redirects disabled. With a 75 s stub delay, require client cancellation at about 60 s and record the observed duration and timeout class. For the real 524, confirm the authorized request arrived at the stub, have the stub withhold response headers and body for 180 s, and set the client deadline to 210 s. Require the live HTTP 524 with `cf-ray` and record the elapsed time from request start to receipt, including the measured margin above 60 s. A different edge status, a client deadline or a successful 180 s response leaves the live check unmet. Current first-party error guidance and the limits table both give 125 s as the default Proxy Read Timeout. Record the actual result for this route. Inject a separate synthetic 524 into the selected client's result classification and label that evidence simulated. Stop only the dedicated connector, observe the public route failure and restore it before verifying recovery. [Cloudflare 524 guidance](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-524/) · [Cloudflare connection limits](https://developers.cloudflare.com/fundamentals/reference/connection-limits/)

### Repository layout amendment

Move the existing collection to the repository-root `bruno/` directory and the remaining fixture files to `docs/spikes/dei-63/`. Update the probe's collection lookup, runbook commands and current DEI-63 and DEI-64 handoff references. Preserve historical evidence with its original paths and commit identities. Re-run origin and probe unit tests, Compose render, ingress validation and the pinned Bruno checks from the new paths. Reopen the collection in Bruno Desktop. Update the DEI-63 Jira description after the move under the tracker scope.

## Validation and design applicability

| SPEC AC | Applicability | Test / named review | Expected RED or baseline | Design review |
|---|---|---|---|---|
| DEI-63 AC-01 | Non-executable preflight review | Confirm account, Bot Fight Mode baseline and decision, local Bruno version, hosts file and effective public DNS before requests. | Initial public DNS observation recorded. Provider and local DNS read-back remain execution evidence. | Reuse the existing domain, account and host. |
| DEI-63 AC-02 | Runtime and configuration check | Verify applied ingress rules and JWT audience, origin isolation and public access before/after publication. | The private fixture is the only reachable origin before the Tunnel is active. | Exact Access policies and outbound connector with zero host port bindings. |
| DEI-63 AC-03 | Test-first fixture and runtime check | Assert pinned synthetic shape and identity. Run the four approved calls in Bruno with `cf-ray` checks. | Initial fixture lacks the contract and matching model identity. | Separate inference and monitoring credentials. |
| DEI-63 AC-04 | Test-first fixture and runtime check | Verify denied attempts with `cf-ray`, before/after origin counters and the typed bearer response. | A permissive fixture fails method, identity and handler-counter assertions. | Make denial at each trust boundary observable. |
| DEI-63 AC-05 | Test-first fixture and runtime check | Verify the pinned Bruno deadline or run the Python probe. Record the client deadline, live 524, simulated 524 and connector failure/recovery as distinct observations. | A runner that cannot enforce the intended deadline or distinguish the result classes fails preflight. | REL-01 and REL-03. Real app breaker and gap checks belong to the integration. |
| DEI-63 AC-06 | Runtime and inventory check | Verify credential replacement and revocation, dedicated-connector cutoff, teardown and Bot Fight Mode read-back. | Inventory includes spike-only resources and the original zone setting. | Restore the original setting and preserve shared resources. |
| DEI-63 AC-07 | Non-executable evidence and handoff review | Verify collection retrieval by exact CDKE commit and path. Review public-safe JSON, DNS and route evidence, timing margin, teardown and successor ownership. | Draft records planning observations and upcoming runtime checks. | Use fresh independent QA and CR in execution. |

Planned fixture paths become runnable after implementation. Use targeted contract checks and rendered Compose/ingress inspection. Repository Helm and Terraform commands have no runtime role in this isolated spike.

### Runtime Check Contract

| AC | Environment | Command | Observer | Timestamp | Expected outcome | Observed outcome |
|---|---|---|---|---|---|---|
| AC-02 | Isolated host, approved Cloudflare zone and local Bruno | Named check: ingress and Access read-back, origin port inspection and public TLS request | Codex operator | Pending execution | One Access-protected HTTPS endpoint with no direct origin ingress | Pending execution |
| AC-03 | Bruno on the local host and private stub | Named check: four allowed method/path pairs, assigned credentials, `cf-ray`, schemas and metric | Codex operator | Pending execution | Synthetic completion, model record, health and named metrics series | Pending execution |
| AC-04 | Local Bruno and redacted origin counters | Named check: Access, bearer and method/path denial matrix with `cf-ray` on each HTTP response | Codex operator | Pending execution | Only allowed identities and methods reach the authorized handlers | Pending execution |
| AC-05 | Local Bruno or Python timing probe, private stub and dedicated connector | Named check: 75 s delay/60 s deadline, 180 s delay/210 s deadline, simulated 524, connector stop and restore | Codex operator | Pending execution | Client deadline with no HTTP response, live 524 with `cf-ray` and measured elapsed time, independently classified simulated 524 and recovered public path | Pending execution |
| AC-06 | Approved test credentials and scoped provider resources | Named check: rotation, revocation, emergency cutoff, teardown and Bot Fight Mode read-back | Codex operator | Pending execution | Replacement works, retired tokens fail, spike-only resources disappear and Bot Fight Mode matches baseline | Pending execution |

### Engineering Rule Packs

| Pack | Selection | Reason | Active Obligations | Required Validation Impact |
|---|---|---|---|---|
| clean-architecture.mini.md | Not selected | The spike has one fixture and one primary HTTP client. | N/A | N/A |
| clean-code.mini.md | Not selected | Repository baseline readability rules cover the fixture. | N/A | N/A |
| code-complete.mini.md | Not selected | The route and denial matrix defines validation at the trust boundaries. | N/A | N/A |
| domain-driven-design.mini.md | Not selected | The probe has no domain model. | N/A | N/A |
| domain-driven-design-distilled.mini.md | Not selected | The agreed source/consumer boundary already determines scope. | N/A | N/A |
| implementing-domain-driven-design.mini.md | Not selected | No aggregates, outbox or business persistence are used. | N/A | N/A |
| patterns-of-enterprise-application-architecture.mini.md | Not selected | No production service layer is introduced. | N/A | N/A |
| a-philosophy-of-software-design.mini.md | Not selected | Direct HTTP and the stub cover the test without extra modules. | N/A | N/A |
| refactoring.mini.md | Not selected | The spike adds isolated fixtures. | N/A | N/A |
| refactoring-guru.mini.md | Not selected | The existing application code stays outside the fixture. | N/A | N/A |
| working-effectively-with-legacy-code.mini.md | Not selected | The merged versioned OpenAPI is the fixture input. | N/A | N/A |
| the-pragmatic-programmer.mini.md | Not selected | Single contract source and inventory-backed teardown cover ownership. | N/A | N/A |
| release-it.mini.md | Selected | The Internet dependency can stall, fail and recover. | REL-01, REL-03 | DEI-63 AC-05 checks timeout and recovery. DEI-63 AC-03 through DEI-63 AC-06 retain metrics and failure observations. |
| data-intensive.mini.md | Not selected | The spike uses synthetic fixtures and no data store. | N/A | N/A |

## Resource scope, duration and cost

Use Bruno CLI on the existing local Docker host, the existing `kathesama.ar` Cloudflare zone and a dedicated temporary Tunnel with its two narrowly scoped Access apps and test tokens. The plan proposes **USD 0 incremental provider spend**, conditional on existing entitlements and reuse. The test window is **up to two hours** from enabling the route through teardown. Check account entitlements and CLI capabilities first. Any billable feature requires separate approval before activation.

After evidence is captured, remove the spike-only hostname/route, applications or policies, tunnel and credentials. Restore Bot Fight Mode if changed and read it back. Preserve existing DNS and services and verify cleanup with provider read-back and a negative public-path probe. Compare the exact resource list and deletion scope with the baseline inventory before teardown.

## Execution and handoff

1. Approve this SPEC/PLAN fingerprint. Verify tracker admission, record Git and provider permissions, and inventory Bot Fight Mode and local CLI capabilities.
2. Prepare the local synthetic fixture and Bruno collection. Read back Access policies, route audience and origin isolation before creating the DNS route. Verify effective public DNS before live calls.
3. Run success, rejection, timeout, live and simulated 524, and recovery checks as defined above. Record safe IDs, codes, elapsed time, `cf-ray` assertion results and counters.
4. Rotate, revoke and tear down the scoped resources. Restore the initial Bot Fight Mode state and verify it. Review the evidence for future public visibility and obtain independent QA/CR. Hand DEI-64 the pinned collection reference, measured margin above 60 s and cases to repeat against the real GKE client. Give DEI-68 the access-role and rotation results for the workload identities, including Prometheus.

## Approval gate

This approval is for the isolated Internet test plan. Record the approved digest, chosen Bruno version, account scope, Bot Fight Mode decision, lifecycle and cleanup before publication. GKE, Prometheus and real gateway integration remain in their respective follow-up plans.

## Delivery delegation

Approval covers the in-place move from `spikes/dei-63/` on the existing `feat/DEI-63-cloudflare-internet-spike` branch, local validation, explicit staging and Conventional Commits scoped to the old and new paths and the change records. It also covers push to that named branch on the CDKE `origin` and PR creation against CDKE `main` after the required checks, independent QA and CR. Use the active CDKE PR template. The maintainer performs the merge. Preserve unrelated working-copy content. Jira transitions and live Cloudflare changes retain their own scoped delegation.
