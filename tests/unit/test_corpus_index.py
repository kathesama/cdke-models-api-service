"""DEI-7: deterministic v0/v1 records without evaluation-source selection."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.index import build_records, chunk_text, enrichment_fields_from_development


SOURCE = {
    "source_id": "fixed-id", "source_name": "dataset-a",
    "source_url": "https://datos.gob.ar/api/3/action/package_show?id=dataset-a",
    "source_sha256": "a" * 64, "license_id": "Creative Commons Attribution 4.0",
    "license_title": "Creative Commons Attribution 4.0",
    "metadata_modified": "2026-11-22T09:03:01Z", "eligible": True,
    "snapshot": {
        "id": "fixed-id", "name": "dataset-a", "title": "Dataset A",
        "notes": "Descripción   abierta", "dataset_publisher_name": "Oficina de Datos",
        "dataset_accrualPeriodicity": "R/P1M",
        "license_title": "Creative Commons Attribution 4.0",
    },
}


def test_normalized_chunks_have_bounded_overlap_and_no_empty_values() -> None:
    assert chunk_text("  uno  dos\n tres   cuatro cinco seis ", max_words=3, overlap_words=1) == [
        "uno dos tres", "tres cuatro cinco", "cinco seis"]
    with pytest.raises(ValueError):
        chunk_text("texto", max_words=2, overlap_words=2)


def test_v0_and_development_driven_v1_are_deterministic_and_source_traced() -> None:
    dev = [{"answerable": True, "source_field": "dataset_publisher_name"},
           {"answerable": True, "source_field": "license_title"},
           {"answerable": False, "source_field": None}]
    fields = enrichment_fields_from_development(dev)
    assert fields == ("dataset_publisher_name", "license_title")
    v0 = build_records([SOURCE, SOURCE], corpus_version="v0")
    v1 = build_records([SOURCE, SOURCE], corpus_version="v1", enrichment_fields=fields)
    assert v0 == build_records([SOURCE], corpus_version="v0")
    assert v1 == build_records([SOURCE], corpus_version="v1", enrichment_fields=fields)
    assert len(v0) == 1
    assert len(v1) == 3
    assert "Oficina de Datos" not in v0[0]["content"]
    assert any("Oficina de Datos" in row["content"] for row in v1)
    assert {row["source_id"] for row in v1} == {"fixed-id"}
    assert {row["source_hash"] for row in v1} == {"a" * 64}
    assert len({row["id"] for row in v1}) == 3
    assert all(row["source_url"] == SOURCE["source_url"] for row in v1)
    assert all(row["metadata"]["license_id"] == SOURCE["license_id"] for row in v1)


def test_unknown_development_field_and_unlicensed_source_are_excluded() -> None:
    with pytest.raises(ValueError, match="field"):
        enrichment_fields_from_development([{"answerable": True, "source_field": "expected_answer"}])
    assert build_records([{**SOURCE, "eligible": False}], corpus_version="v0") == []
