# DEI-8: Hybrid PostgreSQL retrieval and evidence sufficiency

Status: proposed; approval pending.
Source: Jira DEI-8 and listed subtasks, read 2026-11-26.
Installed Alexandria baseline: 0.1.0-dev.0.

## Purpose and scope

Combine semantic and text retrieval while preserving sources for citations.

- In scope: Local pgvector, PostgreSQL full-text search, RRF, sufficiency and provenance.
- Out of scope: A separate search engine and cloud database deployment.
- Dependencies: DEI-7 indexed corpus and development questions.

## Acceptance criteria

This SPEC is the sole editable acceptance contract for this story.

| ID | Behavior / contract / criterion | Validation kind | Source |
|---|---|---|---|
| AC-01 | Pin `intfloat/multilingual-e5-small` to an exact revision for both query and passage embeddings, apply its required input prefixes and normalized-vector similarity consistently, retrieve with pgvector and PostgreSQL full-text search, fuse ranked candidates with RRF, and return source identity and scores. Keep retrieval fixed across both models and corpus comparisons. | automated_test | explicit: DEI-8, DEI-34; inferred: proposal embedding model and PM review |
| AC-02 | Calibrate and freeze an evidence-sufficiency decision using only development queries, with separate insufficient-evidence and operational-error outcomes. | automated_test | explicit: DEI-8, DEI-35 |
| AC-03 | Ensure every generated citation can be checked against a retrieved source and its corpus version. | automated_test | explicit: DEI-8, DEI-35 |

## Edge cases and boundaries

| Case | Expected behavior | Related AC or constraint |
|---|---|---|
| Vector and text rankings disagree | Deterministic RRF order remains reproducible | AC-01 |
| No candidate passes sufficiency | Return insufficient evidence, not a fabricated citation | AC-02, AC-03 |
| Database unavailable | Classify as infrastructure error rather than abstention | AC-02 |

## Related work and decisions

| Work item | Classification | Reference / reason |
|---|---|---|
| DEI-34 | In scope | AC-01 |
| DEI-35 | In scope | AC-02, AC-03 |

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
