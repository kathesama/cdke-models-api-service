"""Reject a GPU probe that silently selects the co-present 5060 Ti."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "local-checks" / "dei10_gpu_probe.py"
SPEC = importlib.util.spec_from_file_location("dei10_gpu_probe", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
probe = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = probe
SPEC.loader.exec_module(probe)


GOOD_ROWS = (
    "0, NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 617.14\n"
    "1, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n"
)


def test_requires_exactly_one_5090_in_container_inventory() -> None:
    probe.validate_inventory(GOOD_ROWS)
    with pytest.raises(probe.ProbeError):
        probe.validate_inventory("0, NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 617.14\n")
    with pytest.raises(probe.ProbeError):
        probe.validate_inventory(GOOD_ROWS + "2, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n")


def test_rejects_wrong_selected_cuda_device() -> None:
    probe.validate_selected_device({"count": 1, "name": "NVIDIA GeForce RTX 5090"})
    with pytest.raises(probe.ProbeError):
        probe.validate_selected_device({"count": 1, "name": "NVIDIA GeForce RTX 5060 Ti"})
    with pytest.raises(probe.ProbeError):
        probe.validate_selected_device({"count": 2, "name": "NVIDIA GeForce RTX 5090"})
