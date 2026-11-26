"""Backup CDKE PostgreSQL and restore into a fresh external test directory."""

from __future__ import annotations

import hashlib
import json
import secrets
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
IMAGE = "pgvector/pgvector@sha256:484e838076e04939d27d3e176e91c86eea96236126023be8d3059761122e579f"
COMPOSE = ["docker", "compose", "--env-file", ".env", "-f", "ops/compose/compose.yaml"]
FIXTURE = "dei10-restore-fixture"


def checked(argv: list[str], *, input_bytes: bytes | None = None) -> bytes:
    result = subprocess.run(
        argv, cwd=ROOT, input=input_bytes, capture_output=True, timeout=60, check=False
    )
    if result.returncode != 0:
        first_line = result.stderr.decode("utf-8", errors="replace").splitlines()
        detail = first_line[0][:180] if first_line else "no diagnostic"
        raise RuntimeError(f"{argv[0]} {argv[1]} failed with exit {result.returncode}: {detail}")
    return result.stdout


def persistence_root() -> Path:
    lines = (ROOT / ".env").read_text(encoding="utf-8").splitlines()
    values = dict(line.split("=", 1) for line in lines if line and not line.startswith("#") and "=" in line)
    root = Path(values["PERSISTENCE_ROOT"]).resolve()
    if not root.is_dir():
        raise RuntimeError("External persistence root is absent")
    return root


def query(container: str, sql: str) -> str:
    return checked([
        "docker", "exec", container, "psql", "-v", "ON_ERROR_STOP=1",
        "-U", "cdke", "-d", "cdke", "-Atc", sql,
    ]).decode("utf-8").strip()


def wait_ready(container: str) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        result = subprocess.run(
            ["docker", "exec", container, "psql", "-U", "cdke", "-d", "cdke", "-Atc", "SELECT 1"],
            cwd=ROOT, capture_output=True, timeout=10, check=False
        )
        if result.returncode == 0 and result.stdout.strip() == b"1":
            return
        time.sleep(0.25)
    raise RuntimeError("Fresh restore database did not become ready")


def main() -> int:
    root = persistence_root()
    cdke_root = (root / "cdke").resolve()
    if not cdke_root.is_relative_to(root):
        raise RuntimeError("CDKE persistence target is outside the configured root")
    secret_file = cdke_root / "secrets" / "postgres_password"
    backup_dir = cdke_root / "backups"
    if not secret_file.is_file() or not backup_dir.is_dir():
        raise RuntimeError("External secret or backup directory is absent")
    if query("cdke-local-db-1", "SELECT id FROM corpus_records WHERE id='dei10-restore-fixture'") != FIXTURE:
        raise RuntimeError("The source fixture is missing")
    archive = checked(COMPOSE + ["exec", "-T", "db", "pg_dump", "-U", "cdke", "-d", "cdke", "-Fc"])
    if len(archive) < 1024:
        raise RuntimeError("Backup archive is unexpectedly small")
    suffix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_name = f"cdke-dei10-{suffix}.dump"
    backup_file = backup_dir / backup_name
    with backup_file.open("xb") as stream:
        stream.write(archive)
    trial_name = "restore-check-" + secrets.token_hex(4)
    trial_dir = (cdke_root / trial_name).resolve()
    if not trial_dir.is_relative_to(cdke_root) or trial_dir.exists():
        raise RuntimeError("Unsafe or existing restore test directory")
    trial_dir.mkdir()
    container = "cdke-restore-" + secrets.token_hex(4)
    evidence: dict[str, object] = {
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "command": "python scripts/local-checks/dei10_backup_restore.py",
        "image": IMAGE,
        "backup_name": backup_name,
        "backup_bytes": len(archive),
        "backup_sha256": hashlib.sha256(archive).hexdigest(),
        "restore_directory_name": trial_name,
        "fixture_id": FIXTURE,
    }
    started = False
    try:
        checked([
            "docker", "run", "--rm", "-d", "--pull", "never", "--name", container,
            "-e", "POSTGRES_USER=cdke", "-e", "POSTGRES_DB=cdke",
            "-e", "POSTGRES_PASSWORD_FILE=/run/secrets/postgres_password",
            "-v", f"{trial_dir.as_posix()}:/var/lib/postgresql/data",
            "-v", f"{secret_file.as_posix()}:/run/secrets/postgres_password:ro",
            IMAGE,
        ])
        started = True
        wait_ready(container)
        checked([
            "docker", "exec", "-i", container, "pg_restore", "-U", "cdke", "-d", "cdke",
            "--exit-on-error", "--no-owner", "--no-privileges",
        ], input_bytes=archive)
        evidence["restored_fixture"] = query(
            container,
            "SELECT id || '|' || (metadata->>'test_fixture') FROM corpus_records "
            "WHERE id='dei10-restore-fixture'",
        )
        evidence["restored_vector_version"] = query(
            container, "SELECT extversion FROM pg_extension WHERE extname='vector'"
        )
        evidence["restored_schema_version"] = query(
            container, "SELECT version FROM schema_migrations ORDER BY version"
        )
        if (
            evidence["restored_fixture"] != FIXTURE + "|true"
            or evidence["restored_vector_version"] != "0.8.7"
            or evidence["restored_schema_version"] != "1\n2"
        ):
            raise RuntimeError("Restored data or schema differs from the source")
        evidence["status"] = "passed"
        evidence["exit_code"] = 0
        return 0
    finally:
        if started:
            try:
                checked(["docker", "stop", container])
                evidence["container_cleanup"] = "passed"
            except (OSError, RuntimeError, subprocess.TimeoutExpired):
                evidence["container_cleanup"] = "failed"
        print(json.dumps(evidence, sort_keys=True))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"DEI-10 restore check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
