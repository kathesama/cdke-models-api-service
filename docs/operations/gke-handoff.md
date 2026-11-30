# Consume the on-premise generation gateway from UNLu

## Consumer inputs

Use [the versioned OpenAPI](../contracts/openapi.yaml), the
[HTTP error contract](../contracts/inference-api.md) and the
[local operator runbook](gateway-local.md). The generation operation accepts
text chat and returns a single JSON result. Discover the active alias from
`GET /v1/models` and send it in `POST /v1/chat/completions`. Keep the request
ID and the returned model, revision, artifact digest, runtime and token
usage. Validate identity before recording a generation. The
`cdke.artifact_sha256` field identifies the entire model profile, including
the tokenizer, chat template, configuration and every weight shard.

The candidate gateway image is `sha256:f5924855697f2232231c9cbe62db00d8c4762c1594b7d9847ccdc12529c8bffd`.
The pinned vLLM image is
`sha256:4823596c11e8077ec69bd5ecf6520909610a76d7002a2aca7dc63efa5f6b6dc3`.
The [functional rollback receipt](../sdd/changes/DEI-56/evidence/DEI-61/complete-profile/rollback.json)
records the prior image, startup rejection of a mismatched manifest,
restoration and successful redeployment of the candidate.
The [Compose receipt](../sdd/changes/DEI-56/evidence/DEI-60/complete-profile/compose-smoke.json)
records the tested runtime topology and credential rotation. The vLLM rebuild in
[the local gate](../sdd/changes/DEI-56/evidence/DEI-61/complete-profile/local-smoke.json)
is a build check alongside the pinned image's physical proof.
Model and runtime identity
come from [the model manifest](../../models/manifest.yaml) and
[the runtime lock](../../ops/runtime-lock.yaml). Use the
[versioned capacity profile](../../ops/compose/capacity.env) for local
admission. Local proof includes isolated vLLM benchmarks, load and
cancellation, a controlled runtime outage, a Compose startup, credential
rotation and a gateway-only rollback. The historical streaming comparisons
are attributed separately in the [benchmark method](../sdd/changes/DEI-56/evidence/DEI-58/method.md).

## Cloud prerequisites and sequencing

As observed in Jira, [DEI-63](https://kathesama.atlassian.net/browse/DEI-63)
is To Do. Its authorized spike starts with a synthetic stub. Cloudflare
Tunnel connects outward from the origin. The agreed spike hostname is
`cdke-spike-api.kathesama.ar`, with Access protecting each approved path.
The GPU machine needs no published Internet IP or incoming port.

- Give GKE an inference Access identity for `POST /v1/chat/completions`
  and `GET /v1/models`, plus the separate gateway bearer for those calls.
- Give the monitoring client its own Access identity for `GET /healthz`
  and `GET /metrics`. Use `ready=true` on the health path when checking
  runtime readiness. Keep method and path permissions scoped to the four
  contract operations. Rotate and revoke the two Access identities and the
  gateway bearer independently.
- Check Access authorization, origin isolation, unauthorized rejection,
  timeout, health and metrics first with the DEI-63 stub. Connection and
  provisioning scope, cost and credentials belong to the cloud stage.

[DEI-64](https://kathesama.atlassian.net/browse/DEI-64) applies the observed
spike configuration to the real gateway after the handoff. Measure the
end-to-end margin against the consumer's initial 60-second deadline under
normal load, queueing and failure. The local gateway deadline is 45 seconds.
Record the actual network and connector overhead. GKE owns the circuit
breaker and maps upstream timeouts, connector failure and vLLM outages to
infrastructure unavailability. A 524 belongs in that same category.
Capacity rejection is observable separately. Record request failures without
creating knowledge gaps. The comparison keeps fallback disabled and keeps
the sealed queries out of operational probes.

The executable [consumer fixture](../../tests/contracts/test_consumer_fixture.py)
covers valid and invalid bearer identity, model discovery, 429, timeout,
outage, recovery and request IDs. Use
`python -B -m pytest -p no:cacheprovider -q tests/contracts/test_consumer_fixture.py`
from the repository root.

Keep one selected evidence record unchanged for both models, including its
citation marker `[1]`, source ID, public URL and text SHA-256. In development,
render the same prompt with each pinned tokenizer and reserve 192 output
tokens. Both renders must fit the 4096-token starting context. Map an
overflow to the typed budget error and keep the selected record consistent.
The [local tokenizer observations](../sdd/changes/DEI-56/evidence/DEI-57/checks.md#final-citation-bearing-prompt-recheck)
establish this rule. Validate it on the real ranked evidence in UNLu before
sealing the evaluation configuration.

E5 on CPU in its GKE Deployment, PostgreSQL and its PVC, KEDA, cluster
observability, the [DEI-14](https://kathesama.atlassian.net/browse/DEI-14)
load matrix and [DEI-9](https://kathesama.atlassian.net/browse/DEI-9)
final evaluation use their own cloud evidence. The local operator can deliver
this package while those checks and the 60-second margin are pending.
