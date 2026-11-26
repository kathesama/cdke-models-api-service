"""DEI-7: read-only CKAN provenance and deterministic source snapshots."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.ckan import CkanClient, SourceUnavailable


CATALOG = [{"id": "fixed-id", "name": "dataset-a", "title": "Dataset A"}]


def source_response(*, license_id: str = "Creative Commons Attribution 4.0") -> bytes:
    return json.dumps({"success": True, "result": {
        "id": "fixed-id", "name": "dataset-a", "title": "Dataset A",
        "private": False, "state": "active", "license_id": license_id,
        "license_title": license_id, "metadata_modified": "2026-11-22T09:03:01.276871",
        "dataset_publisher_name": "Oficina de Datos",
        "dataset_accrualPeriodicity": "R/P1M", "notes": "Datos públicos.",
        "resources": [{"url": "https://other.example/data.csv"}],
    }}).encode()


def test_pinned_package_show_retains_reproducible_provenance_without_resources() -> None:
    urls: list[str] = []

    def fetch_bytes(url: str, timeout_s: float) -> bytes:
        urls.append(url)
        assert timeout_s <= 30
        return source_response()

    client = CkanClient(CATALOG, fetch_bytes=fetch_bytes, now=lambda: "2026-11-26T00:00:00Z")
    first = client.fetch("dataset-a")
    second = client.fetch("dataset-a")
    assert urls == ["https://datos.gob.ar/api/3/action/package_show?id=dataset-a"] * 2
    assert first == second
    assert first["source_id"] == "fixed-id"
    assert first["source_url"] == urls[0]
    assert first["metadata_modified"] == "2026-11-22T09:03:01.276871"
    assert first["license_id"] == "Creative Commons Attribution 4.0"
    assert first["eligible"] is True
    assert len(first["source_sha256"]) == 64
    assert "resources" not in first["snapshot"]
    assert first["snapshot"]["dataset_publisher_name"] == "Oficina de Datos"


def test_unknown_or_changed_source_never_expands_the_frozen_catalog() -> None:
    calls: list[str] = []

    def fetch_bytes(url: str, _timeout_s: float) -> bytes:
        calls.append(url)
        return source_response().replace(b"fixed-id", b"other-id")

    client = CkanClient(CATALOG, fetch_bytes=fetch_bytes, now=lambda: "fixed-time")
    with pytest.raises(ValueError, match="catalog"):
        client.fetch("outside-catalog")
    assert not calls
    with pytest.raises(SourceUnavailable, match="identity"):
        client.fetch("dataset-a")


def test_ckan_timeout_is_source_failure_not_an_absent_answer() -> None:
    def timeout(_url: str, _timeout_s: float) -> bytes:
        raise TimeoutError("synthetic timeout")

    client = CkanClient(CATALOG, fetch_bytes=timeout, now=lambda: "fixed-time")
    with pytest.raises(SourceUnavailable, match="request"):
        client.fetch("dataset-a")


def test_non_open_license_is_recorded_as_excluded() -> None:
    client = CkanClient(CATALOG, fetch_bytes=lambda *_: source_response(license_id="unknown"),
                        now=lambda: "fixed-time")
    result = client.fetch("dataset-a")
    assert result["eligible"] is False
    assert result["exclusion_reason"] == "license_not_accepted"
    assert result["license_id"] == "unknown"
