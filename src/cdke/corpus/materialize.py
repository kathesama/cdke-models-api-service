"""Write reproducible v0/v1 CKAN index files outside Git."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from cdke.corpus.ckan import canonical_bytes
from cdke.corpus.index import build_records, enrichment_fields_from_development


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _write_exact(path: Path, data: bytes) -> None:
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Existing corpus artifact differs: {path.name}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def materialize_index(*, source_manifest_path, snapshot_dir, corpus_version,
                      development_questions=None):
    if corpus_version not in {"v0", "v1"}:
        raise ValueError("Unknown corpus version")
    if corpus_version == "v1" and development_questions is None:
        raise ValueError("v1 requires the development questions")
    if corpus_version == "v0" and development_questions is not None:
        raise ValueError("v0 must not use development questions")
    snapshot_dir = Path(snapshot_dir).resolve()
    manifest_bytes = Path(source_manifest_path).read_bytes()
    source_manifest = json.loads(manifest_bytes)
    if not source_manifest.get("complete") or source_manifest.get("failure_count") != 0:
        raise ValueError("Source snapshot is incomplete")
    if source_manifest.get("source_count") != len(source_manifest.get("sources", [])):
        raise ValueError("Source manifest count mismatch")
    if source_manifest.get("snapshot_id") != snapshot_dir.name:
        raise ValueError("Source manifest names a different snapshot directory")
    sources = []
    for entry in source_manifest["sources"]:
        path = (snapshot_dir / entry["relative_path"]).resolve()
        if not path.is_relative_to(snapshot_dir):
            raise ValueError("Source file escapes snapshot directory")
        data = path.read_bytes()
        if _sha256(data) != entry["file_sha256"]:
            raise ValueError("Retained source file hash mismatch")
        record = json.loads(data)
        if (record["source_id"], record["source_name"], record["source_sha256"]) != (
            entry["source_id"], entry["source_name"], entry["source_sha256"]
        ) or _sha256(canonical_bytes(record["snapshot"])) != entry["source_sha256"]:
            raise ValueError("Retained CKAN source hash or identity mismatch")
        sources.append(record)
    fields = (enrichment_fields_from_development(development_questions)
              if corpus_version == "v1" else ())
    if corpus_version == "v1" and not fields:
        raise ValueError("No development-driven enrichment fields")
    records = build_records(sources, corpus_version=corpus_version, enrichment_fields=fields)
    index_bytes = b"".join(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                      separators=(",", ":")).encode("utf-8") + b"\n" for row in records)
    relative_path = f"indices/{corpus_version}.jsonl"
    _write_exact(snapshot_dir / relative_path, index_bytes)
    development_sha = (_sha256(_json_bytes(development_questions))
                       if development_questions is not None else None)
    result = {
        "schema_version": 1, "corpus_version": corpus_version,
        "source_snapshot_id": source_manifest["snapshot_id"],
        "source_manifest_sha256": _sha256(manifest_bytes),
        "catalog_sha256": source_manifest["catalog_sha256"],
        "eligible_source_count": source_manifest["eligible_count"],
        "record_count": len(records), "relative_path": relative_path,
        "index_sha256": _sha256(index_bytes),
        "normalization_version": 1,
        "enrichment_fields": list(fields),
        "development_sha256": development_sha,
    }
    _write_exact(snapshot_dir / "indices" / f"{corpus_version}.manifest.json", _json_bytes(result))
    return result
