"""Retain versioned CKAN metadata snapshots outside the repository."""

from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cdke.corpus.ckan import SourceUnavailable


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _store_unchanged_or_new(path: Path, data: bytes) -> bytes:
    if path.exists():
        existing = path.read_bytes()
        old = json.loads(existing)
        new = json.loads(data)
        if old.get("source_sha256") != new.get("source_sha256"):
            raise ValueError(f"Source drift within one snapshot: {path.name}")
        return existing
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)
    return data


def build_snapshot(catalog_bytes: bytes, client, *, root: Path, snapshot_id: str,
                   workers: int = 4) -> dict[str, object]:
    if not 1 <= workers <= 8:
        raise ValueError("CKAN fetch concurrency must be between 1 and 8")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", snapshot_id):
        raise ValueError("Invalid snapshot id")
    root = root.resolve()
    target = (root / snapshot_id).resolve()
    if not target.is_relative_to(root):
        raise ValueError("Snapshot path escapes the configured persistence root")
    catalog = json.loads(catalog_bytes)
    if not isinstance(catalog, list) or not catalog:
        raise ValueError("Frozen catalog is empty or invalid")
    if len({row["name"] for row in catalog}) != len(catalog):
        raise ValueError("Frozen catalog contains duplicate names")
    target.mkdir(parents=True, exist_ok=True)
    sources: list[dict[str, object]] = []
    failures: list[dict[str, str]] = []
    def fetch_row(row: dict[str, str]):
        try:
            return row, client.fetch(row["name"]), None
        except SourceUnavailable:
            return row, None, "source_unavailable"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        observations = list(pool.map(fetch_row, sorted(catalog, key=lambda item: item["name"])))
    for row, record, failure in observations:
        if failure:
            failures.append({"name": row["name"], "error": "source_unavailable"})
            continue
        source_id = str(record["source_id"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+", source_id):
            raise ValueError("CKAN source id is unsafe for a snapshot filename")
        relative_path = f"sources/{source_id}.json"
        source_file = target / relative_path
        stored = _store_unchanged_or_new(source_file, _json_bytes(record))
        retained = json.loads(stored)
        sources.append({
            "source_id": source_id, "source_name": row["name"],
            "source_url": retained["source_url"],
            "license_id": retained["license_id"],
            "metadata_modified": retained["metadata_modified"],
            "source_sha256": retained["source_sha256"],
            "file_sha256": _sha256(stored),
            "relative_path": relative_path,
            "eligible": retained["eligible"],
            "exclusion_reason": retained["exclusion_reason"],
        })
    manifest = {
        "schema_version": 1, "snapshot_id": snapshot_id,
        "catalog_sha256": _sha256(catalog_bytes), "catalog_count": len(catalog),
        "source_count": len(sources),
        "eligible_count": sum(row["eligible"] for row in sources),
        "failure_count": len(failures), "complete": not failures,
        "sources": sources, "failures": failures,
    }
    manifest_file = target / "manifest.json"
    data = _json_bytes(manifest)
    temporary = manifest_file.with_suffix(".json.tmp")
    temporary.write_bytes(data)
    temporary.replace(manifest_file)
    return manifest
