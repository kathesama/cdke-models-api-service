"""DEI-7: gap enrichment is bounded, idempotent and separates CKAN failure."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.enrichment import enrich_gap
from cdke.corpus.ckan import SourceUnavailable


SOURCE = {"source_id": "fixed-id", "source_name": "dataset-a",
          "source_url": "https://datos.gob.ar/api/3/action/package_show?id=dataset-a",
          "source_sha256": "a" * 64, "eligible": True,
          "license_id": "Creative Commons Attribution 4.0",
          "metadata_modified": "2026-11-22T09:03:01Z",
          "snapshot": {"title": "Dataset A", "dataset_publisher_name": "Oficina de Datos"}}


class FakeStore:
    def __init__(self):
        self.gaps: dict[tuple[str, str], dict] = {}
        self.records: list[dict] = []
        self.source_failures: list[tuple[str, str]] = []

    def ensure_gap(self, question_hash: str, corpus_version: str) -> dict:
        return self.gaps.setdefault((question_hash, corpus_version),
                                    {"id": "gap-1", "status": "open", "source_id": None})

    def resolve_with_record(self, gap_id: str, record: dict) -> None:
        self.records.append(record)
        next(iter(self.gaps.values())).update(status="resolved", source_id=record["source_id"])

    def abstain(self, gap_id: str) -> None:
        next(iter(self.gaps.values()))["status"] = "abstained"

    def record_source_failure(self, gap_id: str, source_name: str) -> None:
        self.source_failures.append((gap_id, source_name))


class FakeSource:
    def __init__(self, result=SOURCE):
        self.result = result
        self.calls = 0

    def fetch(self, name: str) -> dict:
        self.calls += 1
        if isinstance(self.result, Exception):
            raise self.result
        if name != "dataset-a":
            raise ValueError("outside frozen catalog")
        return self.result


def run(source, store, *, field="dataset_publisher_name", name="dataset-a"):
    return enrich_gap(question="¿Quién publica Dataset A?", source_name=name,
                      source_field=field, corpus_version="v0", source_client=source,
                      gap_store=store)


def test_one_authorized_record_resolves_gap_and_repeat_is_idempotent() -> None:
    source, store = FakeSource(), FakeStore()
    first = run(source, store)
    second = run(source, store)
    assert first["outcome"] == "resolved"
    assert second["outcome"] == "already_resolved"
    assert second["corpus_version"] == first["corpus_version"]
    assert source.calls == 1
    assert len(store.records) == 1
    record = store.records[0]
    assert record["source_id"] == "fixed-id"
    assert record["corpus_version"].startswith("v0-gap-")
    assert record["metadata"]["parent_version"] == "v0"
    assert record["metadata"]["title"] == "Dataset A"
    assert record["metadata"]["kind"] == "dataset_publisher_name"
    assert "Oficina de Datos" in record["content"]
    assert len(record["content"]) < 1000


def test_empty_authorized_result_abstains_without_fabricating_evidence() -> None:
    source, store = FakeSource({**SOURCE, "snapshot": {"title": "Dataset A"}}), FakeStore()
    assert run(source, store)["outcome"] == "abstained"
    assert run(source, store)["outcome"] == "already_abstained"
    assert not store.records


def test_ckan_failure_is_recorded_separately_and_gap_remains_open() -> None:
    source, store = FakeSource(SourceUnavailable("timeout")), FakeStore()
    assert run(source, store)["outcome"] == "source_failure"
    assert next(iter(store.gaps.values()))["status"] == "open"
    assert store.source_failures == [("gap-1", "dataset-a")]
    assert not store.records


def test_outside_catalog_abstains_without_network_expansion() -> None:
    source, store = FakeSource(), FakeStore()
    assert run(source, store, name="absent-title")["outcome"] == "abstained"
    assert not store.records
