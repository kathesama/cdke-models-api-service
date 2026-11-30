# DEI-64 transport handoff

DEI-63 exercised a synthetic CPU origin with local Bruno on 2026-11-30. [The execution evidence](live-cloudflare.md) records the temporary rule, authorization boundaries and cleanup.

## Collection and inputs

- Repository `kathesama/cdke-models-api-service`.
- Tested revision `bb80f9fcf2bb88610ab439ac55ee9ce665c47df7`. Retrieve `bruno/` from this full revision with repository read access. Use Bruno CLI 4.4.0 and the process inputs in the [spike runbook](../../../../spikes/dei-63/README.md).
- Set `mode=integration`, the actual HTTPS hostname under `kathesama.ar`, the real model alias and expected metrics series. The test hostname and temporary credentials were withdrawn.
- Supply the inference and monitoring credentials separately. The inference routes also require the gateway bearer. DEI-68 owns the permanent workload identities and secret handling.

## Checks to repeat from GKE

- Confirm public DNS, TLS, the edge header, authorized model and completion requests, and the separate health and metrics identity.
- Check missing, invalid, retired and cross-scope Access credentials, typed gateway 401, and unmatched method and path rejection. Wait for the new credentials to succeed at the edge before revoking the prior pair. An earlier rotation measured 11.875 s of post-read-back polling before both replacements succeeded. The final run measured 0.188 s for readiness and confirmed both retired identities absent before probing them.
- Check Cloudflare Security Events if the authorized client receives a challenge. Under Attack Mode challenged the machine client before the scoped test rule. The scoped rule was removed after the spike.
- Measure the client deadline, upstream availability behavior, circuit breaker and infrastructure-error classification through the real consumer. The synthetic 75 s delay produced Bruno cancellation at **60.192 s**. The independent 180 s origin case produced a real Cloudflare 524 at **125.189 s**, with **65.189 s** above a 60 s consumer deadline. The simulated 524 classifier passed separately.
- With the dedicated connector stopped, the test route returned 530. After restart the four authorized operations returned 200. Recheck failure and recovery with the real service, without recording an infrastructure error as a CDKE knowledge gap.

DEI-12 owns the real Prometheus target checks. Follow the scoped [GKE gateway contract](../../../../operations/gke-handoff.md) for the real integration.
