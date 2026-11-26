# Local CDKE stack at DEI-10

This stack runs disposable DEI-4 API/gateway/runtime stubs, PostgreSQL 16
with pgvector 0.8.7, one Nginx entrypoint and Prometheus on Docker
Desktop's WSL2 backend. It does not serve model weights yet. The real
gateway replaces the stub in DEI-5.

Versioned migrations `001_initial.sql` and `002_cdke_state.sql` create
the corpus, knowledge-gap, request-event and evaluation-run tables. The
current clean restore proof recovered both migration versions.

## Local configuration

- Put existing external directories in ignored `.env` using
  `MODEL_STORE_DIR` and `PERSISTENCE_ROOT` from `.env.example`.
- Keep PostgreSQL and gateway token files below the external
  `PERSISTENCE_ROOT/cdke/secrets` directory. That directory must be
  restricted to the local operator, SYSTEM and administrators. Do not
  commit, echo or copy token contents into images.
- Database data and Prometheus data live under `PERSISTENCE_ROOT/cdke`.
  A clean restore test directory and a verified backup are retained there.

From the repository root on this Windows host:

```powershell
docker compose --env-file .env -f ops/compose/compose.yaml config --quiet
docker compose --env-file .env -f ops/compose/compose.yaml up -d --no-build --pull never --scale api=1
docker compose --env-file .env -f ops/compose/compose.yaml ps
```

The sole host-published endpoint is `http://127.0.0.1:18185` through
Nginx. API, gateway, runtime, PostgreSQL and Prometheus have no published
host ports. For the stub, `/healthz`, `/predict` and `/metrics` are
available through that entrypoint. Their responses are test fixtures, not
CDKE application results.

Run the checked-in probes from the repository root:

```powershell
python scripts/local-checks/dei10_stack_probe.py
python scripts/local-checks/dei10_backup_restore.py
wsl -d Ubuntu --exec bash -lc 'cd /mnt/d/projects/ia/cdke-models-api-service && python3 scripts/local-checks/dei10_gpu_probe.py'
```

The stack probe validates the approved branch/bundle first and tests
1/2/3 API replicas, private port exposure, secret scope, Prometheus scrape
and restart persistence. The backup script creates a new archive and a
separate fresh restore directory; it never replaces the live database.
Recorded outputs are under `docs/sdd/changes/DEI-2/`.

To stop the containers while retaining external data:

```powershell
docker compose --env-file .env -f ops/compose/compose.yaml down
```

DEI-5 must repeat GPU identity with its pinned vLLM runtime. Container
`nvidia-smi` alone is insufficient to select the target: this host needs
`CUDA_DEVICE_ORDER=PCI_BUS_ID` plus the observed selector and an effective
runtime device-name check before loading weights. DEI-6 must enforce an
end-to-end API deadline because a stopped gateway took about four seconds
to resolve in the DEI-4 stub spike.
