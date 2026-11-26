"""DEI-10 disposable container GPU identity probe."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone


CUDA_IMAGE = "nvidia/cuda:12.8.1-base-ubuntu24.04"
TORCH_IMAGE = "pytorch/pytorch:2.9.1-cuda12.8-cudnn9-runtime"


class ProbeError(RuntimeError):
    """The container did not expose the intended CUDA device."""


def validate_inventory(rows: str) -> None:
    targets = [
        line for line in rows.splitlines()
        if len(line.split(",")) == 4 and line.split(",")[1].strip() == "NVIDIA GeForce RTX 5090"
    ]
    if len(targets) != 1:
        raise ProbeError("Expected exactly one RTX 5090 in the CUDA container")


def validate_selected_device(device: dict[str, object]) -> None:
    if device.get("count") != 1 or device.get("name") != "NVIDIA GeForce RTX 5090":
        raise ProbeError("PyTorch did not select only the RTX 5090")


def checked(argv: list[str]) -> str:
    result = subprocess.run(argv, capture_output=True, text=True, timeout=120, check=False)
    if result.returncode != 0:
        raise ProbeError(f"Container probe failed with exit {result.returncode}")
    return result.stdout.strip()


def main() -> int:
    if os.environ.get("WSL_DISTRO_NAME") != "Ubuntu":
        raise ProbeError("GPU probe must run inside Ubuntu WSL2")
    inventory = checked([
        "docker.exe", "run", "--rm", "--pull", "never", "--gpus", "all",
        CUDA_IMAGE, "nvidia-smi",
        "--query-gpu=index,name,memory.total,driver_version", "--format=csv,noheader",
    ])
    validate_inventory(inventory)
    selection = json.loads(checked([
        "docker.exe", "run", "--rm", "--pull", "never", "--gpus", "all",
        "-e", "CUDA_DEVICE_ORDER=PCI_BUS_ID", "-e", "CUDA_VISIBLE_DEVICES=1",
        TORCH_IMAGE, "python", "-c",
        "import json,torch; print(json.dumps({'count':torch.cuda.device_count(),"
        "'name':torch.cuda.get_device_name(0),'torch':torch.__version__,"
        "'cuda':torch.version.cuda}))",
    ]))
    validate_selected_device(selection)
    image_ids = {
        image: checked(["docker.exe", "image", "inspect", image, "--format", "{{.Id}}"])
        for image in (CUDA_IMAGE, TORCH_IMAGE)
    }
    print(json.dumps({
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "command": "wsl -d Ubuntu --exec bash -lc 'cd <cdke-repository> && python3 scripts/local-checks/dei10_gpu_probe.py'",
        "wsl_distribution": "Ubuntu",
        "container_inventory": inventory.splitlines(),
        "selection_env": {"CUDA_DEVICE_ORDER": "PCI_BUS_ID", "CUDA_VISIBLE_DEVICES": "1"},
        "selected_device": selection,
        "image_ids": image_ids,
        "exit_code": 0,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ProbeError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"DEI-10 GPU probe failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
