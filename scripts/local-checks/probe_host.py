"""DEI-4 local host preflight. No model or secret access."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


APPROVED_BUNDLE_SHA256 = "c75457cae027371e8547c23fd78252f308199913b457fc77f530d4ae4d78aedb"
EXPECTED_BRANCH = "feat/DEI-2-local-cdke"
EXPECTED_REPOSITORY = "cdke-models-api-service"


class ProbeError(RuntimeError):
    """A required local execution condition was not met."""


def select_target_gpu(csv_output: str) -> dict[str, str]:
    """Select the single RTX 5090 from NVIDIA's CSV inventory."""
    targets = []
    for line in csv_output.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 4:
            raise ProbeError("Malformed NVIDIA GPU inventory")
        index, name, memory, driver = parts
        match = re.fullmatch(r"(\d+) MiB", memory)
        if not index.isdecimal() or not match or not re.fullmatch(r"\d+(?:\.\d+)+", driver):
            raise ProbeError("Malformed NVIDIA GPU inventory")
        if name == "NVIDIA GeForce RTX 5090":
            targets.append(
                {"index": index, "name": name, "memory_mib": match.group(1), "driver": driver}
            )
    if len(targets) != 1:
        raise ProbeError("Expected exactly one RTX 5090 in WSL2")
    return targets[0]


def validate_gpu_inventories(
    windows_csv: str, wsl_csv: str
) -> tuple[dict[str, str], dict[str, str]]:
    """Require the same 5090 identity and driver on both sides of WSL2."""
    windows_gpu = select_target_gpu(windows_csv)
    wsl_gpu = select_target_gpu(wsl_csv)
    if windows_gpu != wsl_gpu:
        raise ProbeError("WSL2 RTX 5090 does not match Windows inventory")
    return windows_gpu, wsl_gpu


def validate_context(
    repository: str,
    branch: str,
    bundle_sha256: str,
    kernel: str,
    docker_server: str,
) -> None:
    """Reject an unapproved repository or unavailable WSL2/Docker context."""
    if repository != EXPECTED_REPOSITORY:
        raise ProbeError("Unexpected repository")
    if branch != EXPECTED_BRANCH:
        raise ProbeError("Unexpected train branch")
    if bundle_sha256 != APPROVED_BUNDLE_SHA256:
        raise ProbeError("Approved SPEC/PLAN bundle changed")
    if "microsoft-standard-WSL2" not in kernel:
        raise ProbeError("Not running in the approved WSL2 context")
    if not re.fullmatch(r"\d+(?:\.\d+)+", docker_server):
        raise ProbeError("Docker server is unavailable")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def approved_bundle(root: Path) -> str:
    specs = sorted(root.glob("docs/sdd/changes/DEI-*/SPEC.md"))
    if len(specs) != 13:
        raise ProbeError("Expected thirteen member SPECs")
    inputs = specs + [
        root / "docs/sdd/changes/DEI-2/PLAN.md",
        root / "docs/evaluation/judge-protocol-codex-v2.md",
    ]
    lines = []
    for path in inputs:
        if not path.is_file() or path.is_symlink():
            raise ProbeError("Approved input is missing or linked")
        lines.append(f"{path.relative_to(root).as_posix()} {sha256_bytes(path.read_bytes())}\n")
    return sha256_bytes("".join(sorted(lines)).encode("utf-8"))


def run_checked(argv: list[str], *, cwd: Path) -> str:
    try:
        result = subprocess.run(
            argv, cwd=cwd, capture_output=True, text=True, timeout=20, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ProbeError(f"Required command unavailable: {argv[0]}") from exc
    if result.returncode != 0:
        raise ProbeError(f"Required command failed: {argv[0]} (exit {result.returncode})")
    return result.stdout.strip()


def docker_server_version(root: Path) -> tuple[str, str]:
    """Use native WSL integration or the existing Windows CLI via interop."""
    for command, label in (
        ("docker", "docker (WSL integration)"),
        ("docker.exe", "docker.exe (WSL interop)"),
    ):
        try:
            version = run_checked(
                [command, "version", "--format", "{{.Server.Version}}"], cwd=root
            )
        except ProbeError:
            continue
        if re.fullmatch(r"\d+(?:\.\d+)+", version):
            return version, label
    raise ProbeError("Docker server is unavailable from WSL2")


def working_tree_sha256(root: Path) -> str:
    """Hash nonignored files without printing their paths or contents."""
    result = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "-z"],
        cwd=root,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if result.returncode != 0:
        raise ProbeError("Cannot enumerate working-tree inputs")
    manifest = []
    resolved_root = root.resolve()
    for raw in sorted(set(result.stdout.split(b"\0")) - {b""}):
        relative = os.fsdecode(raw)
        path = root / relative
        if path.is_symlink():
            content = os.readlink(path).encode("utf-8", errors="surrogateescape")
        else:
            if not path.resolve().is_relative_to(resolved_root) or not path.is_file():
                raise ProbeError("Working-tree input is outside the repository or missing")
            content = path.read_bytes()
        manifest.append(raw + b" " + sha256_bytes(content).encode("ascii") + b"\n")
    return sha256_bytes(b"".join(manifest))


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    if not (root / ".git").is_dir():
        raise ProbeError("Expected the primary CDKE working copy")
    git_root = Path(run_checked(["git", "rev-parse", "--show-toplevel"], cwd=root)).resolve()
    if git_root != root:
        raise ProbeError("Probe is outside the CDKE working copy")
    branch = run_checked(["git", "branch", "--show-current"], cwd=root)
    head = run_checked(["git", "rev-parse", "HEAD"], cwd=root)
    bundle = approved_bundle(root)
    kernel = run_checked(["uname", "-r"], cwd=root)
    distro = os.environ.get("WSL_DISTRO_NAME", "")
    if distro != "Ubuntu":
        raise ProbeError("Unexpected WSL2 distribution")
    docker_server, docker_client = docker_server_version(root)
    validate_context(root.name, branch, bundle, kernel, docker_server)
    wsl_gpu_output = run_checked(
        [
            "nvidia-smi",
            "--query-gpu=index,name,memory.total,driver_version",
            "--format=csv,noheader",
        ],
        cwd=root,
    )
    windows_gpu_output = run_checked(
        [
            "nvidia-smi.exe",
            "--query-gpu=index,name,memory.total,driver_version",
            "--format=csv,noheader",
        ],
        cwd=root,
    )
    windows_gpu, wsl_gpu = validate_gpu_inventories(windows_gpu_output, wsl_gpu_output)
    evidence = {
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "command": "wsl -d Ubuntu --exec bash -lc 'cd <cdke-repository> && bash scripts/local-checks/probe-host.sh'",
        "repository": root.name,
        "branch": branch,
        "head": head,
        "approved_bundle_sha256": bundle,
        "working_tree_sha256": working_tree_sha256(root),
        "probe_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "wsl_distribution": distro,
        "wsl_kernel": kernel,
        "docker_server": docker_server,
        "docker_client": docker_client,
        "windows_gpu_inventory": windows_gpu_output.splitlines(),
        "windows_target_gpu": windows_gpu,
        "wsl_target_gpu": wsl_gpu,
        "exit_code": 0,
    }
    print(json.dumps(evidence, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ProbeError as exc:
        print(f"DEI-4 host preflight failed: {exc}", file=sys.stderr)
        sys.exit(1)
