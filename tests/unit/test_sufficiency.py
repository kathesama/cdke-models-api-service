"""DEI-8: calibrated sufficiency separates evidence gaps from outages."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.retrieval.hybrid import RetrievalUnavailable
from cdke.retrieval.sufficiency import decide_sufficiency, extract_target


def candidate(*, title="Dataset A", content="Dataset: Dataset A. Publisher: Ministry",
              kind="dataset_publisher_name", score=0.85, version="v1"):
    return {"id": "record-1", "source_id": "source-1", "source_url": "https://datos.gob.ar/source-1",
            "source_hash": "a" * 64, "corpus_version": version, "content": content,
            "metadata": {"title": title, "kind": kind}, "vector_score": score,
            "text_score": 0.1, "rrf_score": 0.03}


def test_matching_dataset_field_and_threshold_pass() -> None:
    question = 'Which organization publishes the Portal dataset "Dataset A"?'
    result = decide_sufficiency(question, [candidate()], corpus_version="v1", threshold=0.8)
    assert result["status"] == "sufficient"
    assert result["source_id"] == "source-1"
    assert result["record_id"] == "record-1"


def test_absent_title_or_field_is_insufficient_even_with_high_similarity() -> None:
    question = 'Which organization publishes the Portal dataset "Dataset Missing"?'
    assert decide_sufficiency(question, [candidate(score=0.99)], corpus_version="v1",
                              threshold=0.8)["status"] == "insufficient_evidence"
    question = 'What license is declared for the Portal dataset "Dataset A"?'
    assert decide_sufficiency(question, [candidate(score=0.99)], corpus_version="v1",
                              threshold=0.8)["status"] == "insufficient_evidence"


def test_similarity_boundary_and_corpus_version_are_enforced() -> None:
    question = 'Which organization publishes the Portal dataset "Dataset A"?'
    assert decide_sufficiency(question, [candidate(score=0.799)], corpus_version="v1",
                              threshold=0.8)["status"] == "insufficient_evidence"
    with pytest.raises(ValueError, match="version"):
        decide_sufficiency(question, [candidate(version="v0")], corpus_version="v1", threshold=0.8)


def test_retrieval_error_propagates_without_becoming_abstention() -> None:
    def fetch():
        raise RetrievalUnavailable("synthetic outage")

    with pytest.raises(RetrievalUnavailable):
        decide_sufficiency('Which organization publishes "Dataset A"?', fetch(),
                           corpus_version="v1", threshold=0.8)


def test_target_parser_rejects_ambiguous_question() -> None:
    assert extract_target('Compare "Dataset A" and "Dataset B"') is None


def test_gap_delta_can_be_reevaluated_once_with_parent_evidence() -> None:
    question = 'Which organization publishes the Portal dataset "Dataset A"?'
    delta = candidate(version="v0-gap-123456789abc")
    result = decide_sufficiency(question, [delta], corpus_version="v0", threshold=0.8,
                                delta_version="v0-gap-123456789abc")
    assert result["status"] == "sufficient"
    assert result["corpus_version"] == "v0-gap-123456789abc"
