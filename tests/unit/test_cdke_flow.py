"""DEI-6: one bounded gap enrichment and exactly one reevaluation."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.orchestration.flow import BackendUnavailable, run_flow
from cdke.telemetry import RequestTelemetry


QUESTION = 'Which organization publishes the Portal dataset "Dataset A"?'
ROW = {"id": "record-a", "source_id": "source-a", "source_url": "https://datos.gob.ar/a",
       "source_hash": "a" * 64, "corpus_version": "v0-gap-123456789abc",
       "content": "Dataset: Dataset A. Publisher: Ministry",
       "metadata": {"title": "Dataset A", "kind": "dataset_publisher_name"},
       "vector_score": 0.9, "text_score": 0.5, "rrf_score": 0.03}


class Retriever:
    def __init__(self, second=None):
        self.calls = []
        self.second = second or []

    def search(self, question, *, corpus_version, limit, delta_version=None):
        self.calls.append((question, corpus_version, limit, delta_version))
        return [] if len(self.calls) == 1 else self.second


def test_resolved_gap_is_reindexed_and_reevaluated_once() -> None:
    retriever = Retriever([ROW])
    calls = []
    result = run_flow(QUESTION, corpus_version="v0", model="qwen3-14b-awq", request_id="r1",
                      retriever=retriever, threshold=0.842,
                      enrich=lambda **kw: {"outcome": "resolved", "gap_id": "g1",
                                           "corpus_version": "v0-gap-123456789abc"},
                      index_delta=lambda version: calls.append(version),
                      generate=lambda **kw: "Ministry [1]")
    assert result["outcome"] == "answered"
    assert result["citations"][0]["corpus_version"] == "v0-gap-123456789abc"
    assert calls == ["v0-gap-123456789abc"]
    assert len(retriever.calls) == 2


def test_second_insufficiency_abstains_without_second_enrichment() -> None:
    retriever = Retriever()
    enrich_calls = []
    result = run_flow(QUESTION, corpus_version="v0", model="qwen3-14b-awq", request_id="r2",
                      retriever=retriever, threshold=0.842,
                      enrich=lambda **kw: enrich_calls.append(kw) or {"outcome": "resolved",
                            "gap_id": "g2", "corpus_version": "v0-gap-123456789abc"},
                      index_delta=lambda version: None, generate=lambda **kw: pytest.fail("must abstain"))
    assert result["outcome"] == "unresolved_gap"
    assert len(enrich_calls) == 1
    assert len(retriever.calls) == 2


def test_source_outage_is_infrastructure_failure_without_generation() -> None:
    with pytest.raises(BackendUnavailable):
        run_flow(QUESTION, corpus_version="v0", model="qwen3-14b-awq", request_id="r3",
                 retriever=Retriever(), threshold=0.842,
                 enrich=lambda **kw: {"outcome": "source_failure", "gap_id": "g3"},
                 index_delta=lambda version: None, generate=lambda **kw: pytest.fail("must not generate"))


def test_evaluation_mode_never_enriches_from_final_question() -> None:
    retriever = Retriever()
    result = run_flow(QUESTION, corpus_version="v0", model="qwen3-14b-awq", request_id="r4",
                      retriever=retriever, threshold=0.842, allow_enrichment=False,
                      enrich=lambda **kw: pytest.fail("final question must not enrich"),
                      index_delta=lambda version: pytest.fail("no delta"),
                      generate=lambda **kw: pytest.fail("no evidence"))
    assert result["outcome"] == "abstained"
    assert result["gap_id"] is None
    assert len(retriever.calls) == 1


def test_gap_flow_emits_correlated_retrieval_gap_and_response_events() -> None:
    lines = []
    telemetry = RequestTelemetry(sink=lines.append)
    run_flow(QUESTION, corpus_version="v0", model="qwen3-14b-awq", request_id="r5",
             retriever=Retriever([ROW]), threshold=0.842, telemetry=telemetry,
             enrich=lambda **kw: {"outcome": "resolved", "gap_id": "g5",
                                  "corpus_version": "v0-gap-123456789abc"},
             index_delta=lambda version: None, generate=lambda **kw: "Ministry [1]")
    events = [__import__("json").loads(line) for line in lines]
    assert {event["event"] for event in events} >= {
        "retrieval_started", "retrieval_completed", "gap_opened", "enrichment_completed", "response_answered"}
    assert len({event["request_id_hash"] for event in events}) == 1
