## DEI-62 AC-02 second-reader walkthrough

**Method:** Read-only, non-executable walkthrough of command discovery, startup, health, credential rotation and rollback. I checked the runbooks, both Compose files, linked local receipts and the [DEI-56 plan](../../PLAN.md). All local links in the two runbooks resolved. **Observer:** Codex second reader. **Observed:** 2026-11-30 01:24–01:25 UTC. No Docker command, network request or procedure step was executed.

| Step | Source check | Result |
|---|---|---|
| Discover and start | [Local runbook](../../../../../operations/gateway-local.md#L14) identifies host checks, weight verification, external settings and the Compose command. [Base Compose](../../../../../../ops/compose/compose.yaml#L1) defines only gateway and runtime on an internal network; the [overlay](../../../../../../ops/compose/compose.loopback.yaml#L1) binds only the gateway to loopback. | **Pass, source walkthrough.** |
| Health and identity | The runbook distinguishes `/healthz` from `/healthz?ready=true`, then probes model discovery and generation. Its expected identity checks align with the manifest and contract. The [Compose receipt](../DEI-60/rechecked/compose-smoke.json) records the earlier local topology and restart. | **Pass, documented steps and linked prior evidence.** No fresh health observation. |
| Credentials | The runbook keeps the bearer outside the repo and checks old-token 401 and new-token authentication after gateway-only recreation. The Compose receipt records that rotation **on the baseline image**; the [ACL receipt](../DEI-61/functional-upgrade/acl-smoke.json) records a protected temporary Windows bearer file. The [GKE handoff](../../../../../operations/gke-handoff.md#L40) separates inference and monitoring Access identities from the gateway bearer. | **Pass with evidence limit:** the linked rotation result does not establish candidate-image rotation. |
| Rollback | The [rollback receipt](../DEI-61/functional-upgrade/rollback.json) records distinct candidate and prior image IDs, restoration, candidate redeployment and an unchanged runtime container. | **Actionable gap:** the runbook’s rollback probe rediscovers `$active` but reuses `$body` built before rollback. Rebuild `$body` from `$active.id` after restoring settings, so a model change does not make the generation check misleading. See [rollback steps](../../../../../operations/gateway-local.md#L120). |

**Verdict: Partial walkthrough pass.** The procedure and linked local evidence cover the requested path, with the rollback probe correction above. The handoff names a candidate image ID, while the startup example builds and selects a local tag; add an explicit image-ID comparison before using that tag for the candidate handoff. No current runtime, ACL or cloud state was verified.

## Author follow-up

- The candidate image check now inspects the exact tested image ID before startup.
- The rollback probe rebuilds the JSON body from the discovered alias before testing generation.
- The walkthrough is a read-through. Physical device, rotation and rollback observations remain in the linked package receipts.
