# DEI-13 local CI and versioned rollback

`.github/workflows/local-ci.yml` uses two standard GitHub-hosted Linux jobs,
each capped at 20 minutes. The gateway job runs contract and queue tests; the
application job runs unit, API, corpus, retrieval and frozen-input tests.
Both build and smoke `ops/ci/Dockerfile` with isolated fixtures and no network
at container runtime. The CI image base is pinned by digest. These lightweight
images certify import, contract and package smoke, not RTX 5090 performance or
the production vLLM image. No CI job has a self-hosted runner, model mount,
local credential or GPU dispatch path.

Private-repository GitHub-hosted jobs consume the account's included compute
usage and may incur charges after its allowance. Record each successful job's
duration and current account-level monthly usage before any optional rerun.
When billing usage is unavailable, report that limit instead of guessing.

`scripts/local-checks/dei-13-rollback-wsl.sh` runs directly from Ubuntu WSL2
with Docker Desktop `docker.exe` interoperability, the approved CDKE working
copy, ignored `.env` and external model/persistence roots already configured.
The PowerShell script is an additional host check, not the WSL2 gate. The WSL2
script requires tagged candidate images `cdke-api:0.1.0` and
`cdke-gateway:0.1.0`, plus previously retained
`cdke-api:dei12-baseline` and `cdke-gateway:dei12-baseline`. The prior API
source was captured from the observed DEI-12 running image and retained only
under the external persistence root; the gateway image did not change between
those package versions. Keep both baseline image and source snapshot until the
rollback window closes. Never use an unverified tag as a rollback target.

The script checks all four image IDs, branch, HEAD, WSL2 kernel and source digest. It
starts the candidate API/gateway pair against the existing private database
and a delayed, private runtime fixture, smokes one answer and one abstention
from the development set, replaces the pair with the prior version, and
repeats those checks. It removes only its named temporary containers and
network. It does not replace the persistent production stack, open cloud
resources, execute final questions or claim GPU throughput. Artifacts are
`DEI-13-wsl-candidate-smoke.json`, `DEI-13-wsl-rollback-smoke.json` and
`DEI-13-wsl-package-rollback.json` in the train evidence directory. Run it
from the repository root with:

```powershell
wsl -d Ubuntu --exec bash -lc 'cd /mnt/d/projects/ia/cdke-models-api-service && bash scripts/local-checks/dei-13-rollback-wsl.sh'
```
