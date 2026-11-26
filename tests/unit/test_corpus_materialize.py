"""DEI-7: corpus manifests bind exact retained sources and development fields."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.materialize import materialize_index
from cdke.corpus.ckan import canonical_bytes


def encoded(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def fixture(tmp_path: Path) -> tuple[Path, Path]:
    folder = tmp_path / "ckan-test"
    (folder / "sources").mkdir(parents=True)
    snapshot = {"id": "fixed-id", "name": "dataset-a", "title": "Dataset A",
                "notes": "Datos abiertos", "dataset_publisher_name": "Oficina de Datos",
                "dataset_accrualPeriodicity": "R/P1M", "license_title": "Creative Commons Attribution 4.0"}
    source = {"source_id": "fixed-id", "source_name": "dataset-a",
              "source_url": "https://datos.gob.ar/api/3/action/package_show?id=dataset-a",
              "source_sha256": hashlib.sha256(canonical_bytes(snapshot)).hexdigest(),
              "license_id": "Creative Commons Attribution 4.0", "license_title": "Creative Commons Attribution 4.0",
              "metadata_modified": "2026-11-22T09:03:01Z", "eligible": True,
              "exclusion_reason": None, "snapshot": snapshot}
    source_file = folder / "sources" / "fixed-id.json"
    source_file.write_bytes(encoded(source))
    manifest = {"schema_version": 1, "snapshot_id": "ckan-test", "catalog_sha256": "c" * 64,
                "catalog_count": 1, "source_count": 1, "eligible_count": 1,
                "failure_count": 0, "complete": True, "failures": [],
                "sources": [{"source_id": "fixed-id", "source_name": "dataset-a",
                             "relative_path": "sources/fixed-id.json",
                             "file_sha256": hashlib.sha256(source_file.read_bytes()).hexdigest(),
                             "source_sha256": source["source_sha256"], "eligible": True}]}
    manifest_path = folder / "manifest.json"
    manifest_path.write_bytes(encoded(manifest))
    return folder, manifest_path


def test_v0_v1_index_files_are_bound_to_snapshot_and_only_development_fields(tmp_path: Path) -> None:
    folder, manifest_path = fixture(tmp_path)
    dev = [{"answerable": True, "source_field": "dataset_publisher_name"}]
    v0 = materialize_index(source_manifest_path=manifest_path, snapshot_dir=folder,
                           corpus_version="v0")
    v1 = materialize_index(source_manifest_path=manifest_path, snapshot_dir=folder,
                           corpus_version="v1", development_questions=dev)
    assert v0["record_count"] == 1
    assert v1["record_count"] == 2
    assert v0["source_manifest_sha256"] == v1["source_manifest_sha256"] == hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    assert v1["enrichment_fields"] == ["dataset_publisher_name"]
    index = folder / v1["relative_path"]
    assert hashlib.sha256(index.read_bytes()).hexdigest() == v1["index_sha256"]
    assert materialize_index(source_manifest_path=manifest_path, snapshot_dir=folder,
                             corpus_version="v1", development_questions=dev) == v1


def test_changed_source_file_blocks_index_instead_of_silent_rebuild(tmp_path: Path) -> None:
    folder, manifest_path = fixture(tmp_path)
    (folder / "sources" / "fixed-id.json").write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="hash"):
        materialize_index(source_manifest_path=manifest_path, snapshot_dir=folder,
                          corpus_version="v0")
