# DEI-63: Author planning review

## Scope and decision

Reviewed the revised plan against Katherine's local Bruno direction and DEI-63's transport and security requirements. The current scope is one protected public hostname, a synthetic origin and Bruno on the local host. Public DNS, hosts-file inspection, origin isolation and `cf-ray` attest the public path. Mobile data provides optional evidence from a second network. DEI-64 owns the later real-gateway and GKE evidence.

## Approval and execution review

| Scope | Planning review |
|---|---|
| AC-01 | Uses existing resources and records provider, local DNS, client-version and Bot Fight Mode prerequisites. |
| AC-02 through AC-04 | Covers isolated origin, per-route identities and audiences, four authorized operations and the denial matrix. |
| AC-05 | Separates the local client deadline, live and simulated 524, and dedicated connector failure/recovery. Bruno's documented per-request timeout is subject to local preflight, with Python available for timed cases. |
| AC-06 | Covers credential rotation, revocation, scoped teardown and read-back of the original Bot Fight Mode state. |
| AC-07 | Requires Bruno retrieval by exact CDKE commit and path, process-scoped credentials, publication-safe evidence and the measured timeout margin for DEI-64. |

Reviewed the repository correction to `cdke-models-api-service` against the merged gateway contract and local delivery skills. The shared Python ignore rules belong to the first spike commit. The seven criteria retain their runtime behavior, and AC-07 specifies the handoff reference and evidence exclusions. Runtime evidence and independent QA/CR follow implementation.
