"""DEI-8: passage embeddings use the pinned E5 prefix and vector shape."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.embeddings import EmbeddingProfile
from cdke.retrieval.embeddings import build_update_batch


MODEL = json.loads((Path(__file__).resolve().parents[2] / "models/embedding-manifest.yaml").read_text())["models"][0]


def test_passage_batch_prefixes_normalizes_and_formats_384_dimensions() -> None:
    seen = []

    def encode(texts):
        seen.extend(texts)
        return [[3.0, 4.0] + [0.0] * 382 for _ in texts]

    profile = EmbeddingProfile(MODEL, device="cpu", encode=encode)
    updates = build_update_batch([("record-1", "Dataset: datos")], profile)
    assert seen == ["passage: Dataset: datos"]
    assert updates[0][0] == "record-1"
    vector = [float(value) for value in updates[0][1].strip("[]").split(",")]
    assert len(vector) == 384
    assert math.isclose(math.sqrt(sum(value * value for value in vector)), 1.0)
    assert vector[:2] == [0.6, 0.8]


def test_invalid_duplicate_or_empty_records_are_rejected() -> None:
    profile = EmbeddingProfile(MODEL, device="cpu", encode=lambda _: [[1.0] + [0.0] * 383])
    with pytest.raises(ValueError):
        build_update_batch([("same", "a"), ("same", "b")], profile)
    with pytest.raises(ValueError):
        build_update_batch([("record-1", "")], profile)
