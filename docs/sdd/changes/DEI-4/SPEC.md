# DEI-4: Local API-to-gateway contract and transport

Status: executor amendment proposed 2026-11-26; renewed approval pending.
Source: Jira DEI-4 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Choose and prove the internal contract between local CDKE API and local inference gateway.

- In scope: HTTP/OpenAI compatibility versus gRPC, local identity, encryption where applicable, positive and failure tests, and Codex executing local checks on the actual Windows/WSL2 host.
- Out of scope: GKE-to-local network connectivity.
- Dependencies: DEI-3 local component boundaries. Verify Codex's actual host and WSL2 access before DEI-4 local runtime checks.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Compare local HTTP/OpenAI-compatible and gRPC options across the Windows host to WSL2 boundary, and record one versioned, authenticated API-to-gateway transport decision with bind addresses and exposure limits. | review_check | explicit: DEI-4, DEI-18; inferred: PM WSL2 review |
| AC-02 | Complete one authenticated local API-to-gateway request across the chosen host/WSL2 topology with a lightweight stub and record latency and effective path. | runtime_check | explicit: DEI-4, DEI-19; inferred: PM WSL2 review |
| AC-03 | Reject invalid identity and prove the inference runtime is not directly exposed through the chosen local topology. | runtime_check | explicit: DEI-4, DEI-19 |
| AC-04 | Observe local timeout, connection loss and recovery and record typed errors and chosen transport in the ADR. | runtime_check | explicit: DEI-4, DEI-20 |
| AC-05 | Codex proves direct access from the existing CDKE working copy to the actual Windows/WSL2 host and RTX 5090 before local runtime checks. Record the repository and active branch, exact code/input digest, Windows GPU inventory, WSL2 distribution/kernel, WSL2 GPU identity and driver access, Docker daemon access, command/observer/UTC/exit code and a sanitized host-probe result. A wrong repository, unexpected branch, unavailable RTX 5090 or failed WSL2/Docker access must stop dependent runtime checks. Execute checked-in scripts locally with the host's scoped command controls; never fetch or execute an arbitrary remote ref, expose model credentials in logs, or require Katherine to run the checks. A GitHub self-hosted runner and default-branch dispatcher are not required for this local execution path. | runtime_check | explicit: user 2026-11-26 executor amendment; DEI-4, DEI-19 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Missing identity | Gateway rejects request | AC-03 |
| Gateway process stopped | API observes bounded timeout and typed unavailability | AC-04 |
| Process restarted | Subsequent request succeeds without exposing runtime | AC-02, AC-04 |
| Codex cannot reach WSL2, Docker or the RTX 5090 | Stop dependent runtime checks and report the observed host access failure; do not delegate commands to Katherine | AC-05 |
| Wrong repository, branch or code/input digest | Local preflight refuses the check before model or state access | AC-05 |
| Host probe prints a credential or private path | Reject and sanitize the evidence; do not publish the raw output | AC-05 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-18 | In scope | AC-01 |
| DEI-19 | In scope | AC-02, AC-03, AC-05 |
| DEI-20 | In scope | AC-04 |

## Approval and change control

- Canonical repository: cdke-models-api-service.
- Common implementation PLAN: ../DEI-2/PLAN.md.
- Prior implementation approval applied to the 2026-11-26 frozen bundle. This material executor amendment requires renewed approval of this SPEC and the common PLAN before the changed AC-05 is implemented.
- The user's 2026-11-26 instruction authorizes preparing the Codex-local amendment; it does not itself publish code, run a GitHub dispatcher, provision cloud resources or close a tracker item.
- Material changes to scope, ACs, checks or dependencies require renewed review.
- Retired AC IDs: none.

## Risks and open decisions

- Actual transport and runtime choices must be resolved at their named train gates; changes to this proposed contract return to planning.
- No implementation, QA, CI or runtime outcome is claimed by this SPEC.
