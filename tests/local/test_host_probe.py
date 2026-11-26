"""Behavior checks for the DEI-4 host preflight."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "local-checks" / "probe_host.py"
SPEC = importlib.util.spec_from_file_location("probe_host", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
probe_host = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = probe_host
SPEC.loader.exec_module(probe_host)


def test_selects_5090_and_not_co_present_5060() -> None:
    rows = (
        "0, NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 617.14\n"
        "1, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n"
    )
    selected = probe_host.select_target_gpu(rows)
    assert selected["index"] == "1"
    assert selected["name"] == "NVIDIA GeForce RTX 5090"
    assert selected["memory_mib"] == "32607"


@pytest.mark.parametrize(
    "rows",
    [
        "0, NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 617.14\n",
        "0, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n"
        "1, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n",
        "malformed output",
    ],
)
def test_rejects_missing_ambiguous_or_malformed_gpu(rows: str) -> None:
    with pytest.raises(probe_host.ProbeError):
        probe_host.select_target_gpu(rows)


GOOD = (
    probe_host.EXPECTED_REPOSITORY,
    probe_host.EXPECTED_BRANCH,
    probe_host.APPROVED_BUNDLE_SHA256,
    "6.6.87.2-microsoft-standard-WSL2",
    "29.9.3",
)


def test_accepts_approved_local_context() -> None:
    probe_host.validate_context(*GOOD)


def test_uses_windows_docker_client_when_linux_stub_has_no_daemon(monkeypatch: pytest.MonkeyPatch) -> None:
    attempted = []

    def fake_run(argv: list[str], *, cwd: Path) -> str:
        attempted.append(argv[0])
        if argv[0] == "docker":
            raise probe_host.ProbeError("Required command failed: docker (exit 1)")
        return "29.9.3"

    monkeypatch.setattr(probe_host, "run_checked", fake_run)
    version, client = probe_host.docker_server_version(Path("/tmp"))
    assert (version, client) == ("29.9.3", "docker.exe (WSL interop)")
    assert attempted == ["docker", "docker.exe"]


def test_rejects_unavailable_docker_clients(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(argv: list[str], *, cwd: Path) -> str:
        raise probe_host.ProbeError("unavailable")

    monkeypatch.setattr(probe_host, "run_checked", fake_run)
    with pytest.raises(probe_host.ProbeError, match="Docker server is unavailable"):
        probe_host.docker_server_version(Path("/tmp"))


def test_compares_host_and_wsl_target_gpu() -> None:
    inventory = (
        "0, NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 617.14\n"
        "1, NVIDIA GeForce RTX 5090, 32607 MiB, 617.14\n"
    )
    host, wsl = probe_host.validate_gpu_inventories(inventory, inventory)
    assert host["name"] == wsl["name"] == "NVIDIA GeForce RTX 5090"
    with pytest.raises(probe_host.ProbeError, match="does not match"):
        probe_host.validate_gpu_inventories(
            inventory, "1, NVIDIA GeForce RTX 5090, 32607 MiB, 999.99\n"
        )


@pytest.mark.parametrize(
    "position,value",
    [
        (0, "other-repository"),
        (1, "main"),
        (2, "0" * 64),
        (3, "6.8.0-generic"),
        (4, ""),
    ],
)
def test_rejects_wrong_context(position: int, value: str) -> None:
    values = list(GOOD)
    values[position] = value
    with pytest.raises(probe_host.ProbeError):
        probe_host.validate_context(*values)
