"""Load a hash-verified local corpus index into the existing PostgreSQL stack."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cdke.corpus.postgres import build_copy_csv


CONTAINER = "cdke-local-db-1"


def run(*args: str) -> str:
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    return result.stdout.strip()


def write_exact(path: Path, data: bytes) -> None:
    if path.exists() and path.read_bytes() != data:
        raise RuntimeError(f"Existing loader artifact differs: {path.name}")
    if not path.exists():
        path.write_bytes(data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-dir", type=Path, required=True)
    parser.add_argument("--version", choices=("v0", "v1"), required=True)
    args = parser.parse_args()
    snapshot_dir = args.snapshot_dir.resolve()
    manifest_path = ROOT / "corpus" / "manifests" / f"{args.version}.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest["source_snapshot_id"] != snapshot_dir.name or manifest["corpus_version"] != args.version:
        raise RuntimeError("Corpus manifest names another source snapshot or version")
    if manifest_bytes != (snapshot_dir / "indices" / f"{args.version}.manifest.json").read_bytes():
        raise RuntimeError("Repository corpus manifest differs from retained external manifest")
    index_path = snapshot_dir / manifest["relative_path"]
    csv_path = snapshot_dir / "indices" / f"{args.version}.csv"
    count = build_copy_csv(index_path, manifest, csv_path)
    if count != manifest["record_count"]:
        raise RuntimeError("CSV count differs from corpus manifest")
    container_csv = f"/tmp/cdke-{args.version}-{manifest['index_sha256'][:12]}.csv"
    container_sql = f"/tmp/cdke-{args.version}-{manifest['index_sha256'][:12]}.sql"
    sql = f"""BEGIN;
CREATE TEMP TABLE cdke_import (
    id text, corpus_version text, source_id text, source_url text,
    source_hash text, content_hash text, content text, metadata jsonb
);
COPY cdke_import FROM '{container_csv}' WITH (FORMAT csv);
DO $$ BEGIN
    IF (SELECT count(*) FROM cdke_import) <> {count} THEN
        RAISE EXCEPTION 'Import row count differs from verified index';
    END IF;
END $$;
INSERT INTO corpus_records (id, corpus_version, source_id, source_url, source_hash,
                            content_hash, content, metadata)
SELECT id, corpus_version, source_id, source_url, source_hash, content_hash, content, metadata
FROM cdke_import ON CONFLICT (id) DO NOTHING;
DO $$ BEGIN
    IF EXISTS (
        SELECT 1 FROM cdke_import i LEFT JOIN corpus_records c ON c.id = i.id
        WHERE c.id IS NULL OR c.corpus_version <> i.corpus_version
           OR c.source_hash <> i.source_hash OR c.content_hash <> i.content_hash
           OR c.content <> i.content OR c.metadata <> i.metadata
    ) THEN RAISE EXCEPTION 'Stored corpus row differs from verified index';
    END IF;
END $$;
COMMIT;
"""
    sql_path = snapshot_dir / "indices" / f"{args.version}-load.sql"
    write_exact(sql_path, sql.encode("utf-8"))
    inspect = json.loads(run("docker", "inspect", CONTAINER))[0]
    if inspect["State"]["Status"] != "running":
        raise RuntimeError("Local PostgreSQL container is not running")
    run("docker", "cp", str(csv_path), f"{CONTAINER}:{container_csv}")
    run("docker", "cp", str(sql_path), f"{CONTAINER}:{container_sql}")
    transaction_output = run("docker", "exec", CONTAINER, "psql", "-v", "ON_ERROR_STOP=1",
                             "-U", "cdke", "-d", "cdke", "-f", container_sql)
    observed = int(run("docker", "exec", CONTAINER, "psql", "-U", "cdke", "-d", "cdke",
                       "-tAc", f"SELECT count(*) FROM corpus_records WHERE corpus_version='{args.version}';"))
    if observed != count:
        raise RuntimeError("PostgreSQL version count differs from verified index")
    report = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "corpus_version": args.version, "source_snapshot_id": snapshot_dir.name,
              "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
              "index_sha256": manifest["index_sha256"], "expected_rows": count,
              "observed_rows": observed, "db_image_id": inspect["Image"],
              "transaction_committed": "COMMIT" in transaction_output}
    if not report["transaction_committed"]:
        raise RuntimeError("PostgreSQL transaction commit was not observed")
    evidence = ROOT / "docs" / "sdd" / "changes" / "DEI-2" / f"DEI-7-{args.version}-postgres.json"
    evidence.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"version": args.version, "rows": observed, "index_sha256": manifest["index_sha256"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
