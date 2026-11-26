"""DEI-8: deterministic RRF keeps identity and separates database failure."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.embeddings import EmbeddingProfile
from cdke.retrieval.hybrid import PostgresHybridRetriever, RetrievalUnavailable, fuse_rankings


def row(record_id: str, source_id: str) -> dict:
    return {"id": record_id, "source_id": source_id,
            "source_url": "https://datos.gob.ar/api/3/action/package_show?id=" + source_id,
            "source_hash": "a" * 64, "corpus_version": "v1", "content": "Dataset metadata",
            "metadata": {"title": source_id}}


def test_rrf_disagreement_is_deterministic_and_preserves_provenance() -> None:
    vector = [{**row("b", "b-source"), "vector_score": 0.9},
              {**row("a", "a-source"), "vector_score": 0.8}]
    lexical = [{**row("a", "a-source"), "text_score": 0.7},
               {**row("b", "b-source"), "text_score": 0.6}]
    first = fuse_rankings(vector, lexical, limit=2)
    assert first == fuse_rankings(vector, lexical, limit=2)
    assert [candidate["id"] for candidate in first] == ["a", "b"]
    assert first[0]["vector_rank"] == 2
    assert first[0]["text_rank"] == 1
    assert first[0]["source_id"] == "a-source"
    assert first[0]["source_url"].startswith("https://datos.gob.ar/")
    assert first[0]["rrf_score"] > 0


def test_query_uses_e5_query_prefix_and_fixed_version() -> None:
    model = json.loads((Path(__file__).resolve().parents[2] / "models/embedding-manifest.yaml").read_text())["models"][0]
    seen = []
    profile = EmbeddingProfile(model, device="cpu", encode=lambda texts: seen.extend(texts) or [[1.0] + [0.0] * 383])

    class FakeConnection:
        def __init__(self):
            self.calls = []

        def execute(self, sql, params):
            self.calls.append((sql, params))
            return self

        def fetchall(self):
            return []

    connection = FakeConnection()
    results = PostgresHybridRetriever(connection, profile).search("¿Quién publica Dataset A?", corpus_version="v1")
    assert results == []
    assert seen == ["query: ¿Quién publica Dataset A?"]
    assert len(connection.calls) == 2
    assert all("v1" in params for _, params in connection.calls)
    assert any("<=>" in sql for sql, _ in connection.calls)
    assert any("tsquery" in sql for sql, _ in connection.calls)


def test_database_error_is_operational_not_insufficient_evidence() -> None:
    model = json.loads((Path(__file__).resolve().parents[2] / "models/embedding-manifest.yaml").read_text())["models"][0]
    profile = EmbeddingProfile(model, device="cpu", encode=lambda _: [[1.0] + [0.0] * 383])

    class BrokenConnection:
        def execute(self, _sql, _params):
            raise OSError("synthetic database outage")

    with pytest.raises(RetrievalUnavailable):
        PostgresHybridRetriever(BrokenConnection(), profile).search("Dataset A", corpus_version="v0")


def test_delta_search_includes_parent_and_only_requested_gap_version() -> None:
    model = json.loads((Path(__file__).resolve().parents[2] / "models/embedding-manifest.yaml").read_text())["models"][0]
    profile = EmbeddingProfile(model, device="cpu", encode=lambda _: [[1.0] + [0.0] * 383])

    class FakeConnection:
        def __init__(self):
            self.calls = []

        def execute(self, sql, params):
            self.calls.append((sql, params))
            return self

        def fetchall(self):
            return []

    connection = FakeConnection()
    PostgresHybridRetriever(connection, profile).search(
        "Dataset A", corpus_version="v0", delta_version="v0-gap-123456789abc")
    assert len(connection.calls) == 2
    assert all("v0-gap-123456789abc" in params and "v0" in params for _, params in connection.calls)
    with pytest.raises(ValueError):
        PostgresHybridRetriever(connection, profile).search(
            "Dataset A", corpus_version="v0", delta_version="v1-gap-123456789abc")
