"""DEI-7: retained source snapshots remain reproducible and fail closed on drift."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.snapshot import build_snapshot
from cdke.corpus.ckan import SourceUnavailable


CATALOG = [{"id": "fixed-id", "name": "dataset-a", "title": "Dataset A"}]
CATALOG_BYTES = (json.dumps(CATALOG, sort_keys=True) + "\n").encode()


class FakeClient:
    def __init__(self, *, changed: bool = False, unavailable: bool = False):
        self.changed = changed
        self.unavailable = unavailable

    def fetch(self, name: str) -> dict[str, object]:
        if self.unavailable:
            raise SourceUnavailable("synthetic timeout")
        snapshot = {"id": "fixed-id", "name": name, "title": "Dataset A",
                    "license_id": "Creative Commons Attribution 4.0",
                    "metadata_modified": "2026-11-22T09:03:01Z",
                    "notes": "changed" if self.changed else "original"}
        return {"source_id": "fixed-id", "source_name": name,
                "source_url": "https://datos.gob.ar/api/3/action/package_show?id=dataset-a",
                "license_id": snapshot["license_id"], "license_title": snapshot["license_id"],
                "metadata_modified": snapshot["metadata_modified"],
                "retrieved_at_utc": "2026-11-26T00:00:00Z", "snapshot": snapshot,
                "source_sha256": hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest(),
                "eligible": True, "exclusion_reason": None}


def test_snapshot_manifest_retains_source_bytes_and_is_idempotent(tmp_path: Path) -> None:
    first = build_snapshot(CATALOG_BYTES, FakeClient(), root=tmp_path, snapshot_id="test-001")
    assert first["complete"] is True
    assert first["catalog_sha256"] == hashlib.sha256(CATALOG_BYTES).hexdigest()
    assert first["eligible_count"] == 1
    record = first["sources"][0]
    source_file = tmp_path / "test-001" / record["relative_path"]
    assert source_file.is_file()
    original_bytes = source_file.read_bytes()
    assert record["file_sha256"] == hashlib.sha256(original_bytes).hexdigest()
    second = build_snapshot(CATALOG_BYTES, FakeClient(), root=tmp_path, snapshot_id="test-001")
    assert first == second
    assert source_file.read_bytes() == original_bytes
    with pytest.raises(ValueError, match="drift"):
        build_snapshot(CATALOG_BYTES, FakeClient(changed=True), root=tmp_path, snapshot_id="test-001")


def test_failed_source_is_recorded_as_failure_not_a_gap(tmp_path: Path) -> None:
    result = build_snapshot(CATALOG_BYTES, FakeClient(unavailable=True), root=tmp_path, snapshot_id="test-002")
    assert result["complete"] is False
    assert result["sources"] == []
    assert result["failures"] == [{"name": "dataset-a", "error": "source_unavailable"}]
