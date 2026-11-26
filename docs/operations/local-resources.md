# DEI-10 local resource and state inventory

Observed 2026-11-26 by Codex on the approved local CDKE host. The GPU
container result is retained in
`../sdd/changes/DEI-2/DEI-10-gpu-probe.json`; the earlier Windows/WSL2
identity result is in `../sdd/changes/DEI-2/DEI-4-host-probe.json`.

| Resource | Observed value | Use or limit |
|---|---|---|
| CPU | AMD Ryzen 9 5900XT, 16 cores, 32 logical processors | Local API, database and benchmark host |
| RAM | 127.89 GiB visible to Windows | Docker/WSL2 allocation must be measured, not assumed equal |
| GPU target | RTX 5090, 32607 MiB, Windows driver 617.14 | vLLM target after runtime lock |
| Co-present GPU | RTX 5060 Ti, 16311 MiB | Do not silently run CDKE inference here |
| D: disk | 3726.01 GiB total, 2460.39 GiB free at inventory time | External model and persistence roots |
| WSL2 | Ubuntu, kernel 6.6.87.2-microsoft-standard-WSL2 | Linux container host |
| Docker | Desktop server 29.9.3; Ubuntu reaches it through `docker.exe` interop | Native Linux Docker socket is not enabled in Ubuntu |
| CUDA toolkit on Ubuntu | `nvcc` not installed | Do not claim a host toolkit lock from this probe |
| CUDA in probe container | 12.8 runtime, PyTorch 2.9.1+cu128 | Probe image only; vLLM compatibility remains DEI-5 |

Docker GPU passthrough was observed with a disposable, locally available
`nvidia/cuda:12.8.1-base-ubuntu24.04` container. Its `nvidia-smi` listed
both GPUs. In the locally available
`pytorch/pytorch:2.9.1-cuda12.8-cudnn9-runtime` container, default CUDA
enumeration listed the 5090 before the 5060 Ti, unlike the host's
`nvidia-smi` index order. `--gpus device=1` alone still listed both devices
in this WSL2 configuration. With `CUDA_DEVICE_ORDER=PCI_BUS_ID` and
`CUDA_VISIBLE_DEVICES=1`, PyTorch reported exactly one device named RTX
5090. The real vLLM process must repeat the identity check with its pinned
runtime before loading model weights; numeric index alone is unsafe.

## External state contract

`MODEL_STORE_DIR` points to the user-selected external weights root and
`PERSISTENCE_ROOT` points to the separate external state root. Both actual
directories existed at inventory time. The local values belong in ignored
`.env`, while `.env.example` records the portable variable names. The
container mount targets will be read-only `/models` for weights and scoped
paths under `/var/lib/cdke` for mutable state. No model weights, database
files, backups or credentials belong in Git or image layers. The
Hugging Face credential path and value are not recorded here or in probe
output. DEI-10 AC-02/03/04 must verify the actual mount, backup, secret and
restart behavior before this inventory becomes an operational stack claim.
