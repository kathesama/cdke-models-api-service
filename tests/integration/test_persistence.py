"""DEI-10 PostgreSQL/pgvector schema and idempotent migration checks."""

from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ROOT / "ops" / "compose" / "compose.yaml"


def query(sql: str) -> str:
    result = subprocess.run(
        [
            "docker", "compose", "--env-file", ".env", "-f", str(COMPOSE),
            "exec", "-T", "db", "psql", "-U", "cdke", "-d", "cdke", "-Atc", sql,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    return result.stdout.strip()


def test_versioned_vector_schema_is_present() -> None:
    assert query("SELECT extversion FROM pg_extension WHERE extname = 'vector'") == "0.8.7"
    assert query("SELECT to_regclass('public.corpus_records')") == "corpus_records"
    assert query("SELECT to_regclass('public.schema_migrations')") == "schema_migrations"
    assert query("SELECT version FROM schema_migrations ORDER BY version") == "1\n2"


def test_gap_request_and_evaluation_state_tables_are_present() -> None:
    for name in ("knowledge_gaps", "request_events", "evaluation_runs"):
        assert query(f"SELECT to_regclass('public.{name}')") == name
