# DEI-7: Traceable CKAN corpus and controlled enrichment

Status: proposed; approval pending.
Source: Jira DEI-7 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Create reproducible corpus versions from authorized public CKAN metadata.

- In scope: Local CKAN inventory, read-only ingestion, provenance, versioning and standalone gap enrichment.
- Out of scope: Cloud Storage, unbounded sources and final-question-driven v1 tuning.
- Dependencies: DEI-10 PostgreSQL schema, agreed development set and approved common PLAN.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Record the authorized CKAN source inventory and preserve source identifier, URL, license, timestamp and content hash in reproducible snapshots. | review_check | explicit: DEI-7, DEI-31 |
| AC-02 | Read CKAN without writes, normalize, chunk, deduplicate and index v0/v1 with manifests that permit rebuild and source tracing. | automated_test | explicit: DEI-7, DEI-32 |
| AC-03 | Persist a knowledge gap, query only authorized sources and create a bounded new corpus version with idempotent handling of repeated or empty results. | automated_test | explicit: DEI-7, DEI-33 |
| AC-04 | Use development questions rather than the sealed 25 final questions when constructing v1. | review_check | explicit: DEI-7 and DEI-9, DEI-36 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| CKAN has no matching record | Gap stays traceable without fabricating evidence | AC-03 |
| Repeated source record | No duplicate chunk or version drift | AC-02, AC-03 |
| CKAN timeout | Record source failure separately from a knowledge gap | AC-03 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-31 | In scope | AC-01 |
| DEI-32 | In scope | AC-02 |
| DEI-33 | In scope | AC-03 |
| DEI-36 | Cross-story planning dependency | AC-04; formal evaluation work remains DEI-9 |

## Approval and change control

- Canonical repository: cdke-models-api-service.
- Common implementation PLAN: ../DEI-2/PLAN.md.
- Implementation approval: pending review of this SPEC and the common PLAN.
- No branch, commit, push, PR, cloud provisioning or tracker transition is authorized by this draft.
- Material changes to scope, ACs, checks or dependencies require renewed review.
- Retired AC IDs: none.

## Risks and open decisions

- Actual transport and runtime choices must be resolved at their named train gates; changes to this proposed contract return to planning.
- No implementation, QA, CI or runtime outcome is claimed by this SPEC.
