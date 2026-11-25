# CDKE models API service agent instructions

## Project context

This repository is the reusable on-premise inference API for CDKE. Its current README names CPU embeddings, reranking, and GPU LLM generation through vLLM and gRPC. Inspect the actual code and task before choosing a stack, architecture, or checks; the repository is currently only a README.

## Temporary Alexandria source bootstrap

The maintainer-provided Alexandria v2.4.0 source directory on this workstation is D:/projects/diplomado/alexandria-sdd-2.4.0. This is a source snapshot, not an installed kit or automatic skill discovery. Before using Alexandria, verify that its content/standards/sdd-method.md and the requested content/skills/<name>/SKILL.md are readable. Resolve each skill's relative references from that source directory. If this directory is unavailable in another environment, report that gap before skills-dependent work; do not claim that a skill or CLI is installed.

For substantive SDD work, start with content/skills/agent-work-discipline/SKILL.md and the applicable standards: sdd-method.md, development.md, tdd-evidence.md, engineering-quality.md, change-identity.md, and the relevant backend/API standards. Load only task-relevant skills such as plan-ticket, select-engineering-rules, qa-ticket, and pr-code-review. Do not activate an entire rule-pack catalog by default.

## Work in this repository

Follow this repository's explicit task scope and preserve existing files and untracked work. Keep this project's SPEC, PLAN, CHANGELOG, STATUS, SELF-REVIEW, tests, and evidence here under docs/sdd/changes/<change-id>/ when an SDD change is started. Use SPEC as the sole editable acceptance contract and obtain the required approval of its actual SPEC and PLAN before implementation. Read-only questions and small investigations do not require new SDD artifacts.

Use the project's real build and test commands once they exist. Do not claim that Alexandria's source ZIP or its CLI validates this repository merely because the source files are present. Record actual checks and gaps. Treat commits, pushes, PRs, tracker updates, and publication as separately scoped actions.

This bootstrap reads Alexandria instructions deliberately. It does not create .alisd/, host skill links, hooks, an installer, or a runtime. Replace it with the approved ALISD-14 installation flow when that is available.
<!-- alisd:begin -->
<!-- alisd:end -->