# Frozen-input and scope receipt

Katherine Aguirre approved the existing HTTP/JSON package in chat on
2026-11-29 with the message “bueno, no. Dejalo como esta. Aprobado, empecemos a codear”.
The immediately preceding decision identified the package as the HTTP/JSON
version. The approved seven SPEC files and common PLAN have bundle SHA-256
`8eb4a06b23e5aae95a1346367096dfc36da10b1aaaffb8aaa4f577f8002a9321`.
Their review-draft headers are frozen inputs. The current approval and
execution phase are recorded in STATUS and CHANGELOG.

The working branch is based on
`9619752966f6389511ea3dc0616869a229aa6abd`. The immutable prototype remains
`f9403c44176436d127f6b4afdb08d3036e380c19`. The extraction inventory identifies
the historical source and intended disposition at each path. The Compose
receipt records preservation of the original PostgreSQL container.

DEI-57 AC-02 tests gateway-side route enumeration, authentication and
monitoring routes locally. The two Access identities, external routing and
network rejection are defined in the approved boundary and verified in
DEI-63 with a stub. DEI-57 AC-04 uses the pinned real fixture with the
development renderer. The shared evidence-selection rule was measured
locally. The real UNLu consumer verifies it at its integration gate.

## Original approval event and preservation check

The retained desktop conversation identifies the original approval as an
authenticated user message at 2026-11-29T22:16:51.876Z, message
`msg_01a22961-e7a4-73a1-8d33-8210c132b4b0`. The approved bundle digest was
recorded at execution start in the [change log](../CHANGELOG.md).

The read-only check `git rev-parse refs/heads/feat/DEI-2-local-cdke` returned
`f9403c44176436d127f6b4afdb08d3036e380c19`. The [final Compose receipt](DEI-60/complete-profile/compose-smoke.json)
compares the original PostgreSQL container identity and start time across
startup, credential rotation and rollback.
