"""DEI-8: generated citations must resolve to retrieved versioned evidence."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.retrieval.citations import CitationError, verify_citations


ROW = {"id": "record-a", "source_id": "source-a", "source_url": "https://datos.gob.ar/record-a",
       "source_hash": "a" * 64, "corpus_version": "v1",
       "content": "Dataset: A. Publisher: Ministry", "metadata": {"title": "A"}}


def cite(**changes):
    return {**{key: ROW[key] for key in ("id", "source_id", "source_url", "source_hash", "corpus_version")},
            "marker": "[1]", "quote": "Publisher: Ministry", **changes}


def test_retrieved_citation_and_quote_pass() -> None:
    verified = verify_citations("Ministry [1]", [cite()], [ROW], corpus_version="v1")
    assert verified[0]["source_hash"] == ROW["source_hash"]


@pytest.mark.parametrize("changes", [
    {"id": "invented"}, {"source_id": "invented"}, {"source_hash": "b" * 64},
    {"source_url": "https://other.example"}, {"corpus_version": "v0"},
    {"quote": "Publisher: Imaginary"},
])
def test_forged_or_wrong_version_citation_fails(changes) -> None:
    with pytest.raises(CitationError):
        verify_citations("Ministry [1]", [cite(**changes)], [ROW], corpus_version="v1")


def test_missing_marker_or_duplicate_citation_fails() -> None:
    with pytest.raises(CitationError):
        verify_citations("Ministry", [cite()], [ROW], corpus_version="v1")
    with pytest.raises(CitationError):
        verify_citations("Ministry [1]", [cite(), cite()], [ROW], corpus_version="v1")


def test_one_retrieved_gap_version_can_be_cited() -> None:
    version = "v0-gap-123456789abc"
    delta = {**ROW, "corpus_version": version}
    assert verify_citations("Ministry [1]", [cite(corpus_version=version)],
                            [delta], corpus_version=version)[0]["corpus_version"] == version
