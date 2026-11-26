"""DEI-6: a resolved CKAN delta is embedded before one reevaluation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.embeddings import EmbeddingProfile
from cdke.corpus.delta import index_gap_delta


def test_only_one_exact_gap_delta_is_indexed_and_repeat_is_idempotent() -> None:
    model = json.loads((Path(__file__).resolve().parents[2] / "models/embedding-manifest.yaml").read_text())["models"][0]
    seen = []
    profile = EmbeddingProfile(model, device="cpu", encode=lambda texts: seen.extend(texts) or [[1.0] + [0.0] * 383])

    class FakeConnection:
        def __init__(self):
            self.embedded = False

        def execute(self, sql, params):
            if sql.startswith("SELECT"):
                return self
            if sql.startswith("UPDATE"):
                assert params[1] == "v0-gap-123456789abc"
                self.embedded = True
                return self
            raise AssertionError(sql)

        def fetchall(self):
            return [("record-1", "Dataset: A. Publisher: Ministry", self.embedded)]

        def transaction(self):
            from contextlib import nullcontext
            return nullcontext()

    connection = FakeConnection()
    assert index_gap_delta(connection, "v0-gap-123456789abc", profile) == 1
    assert seen == ["passage: Dataset: A. Publisher: Ministry"]
    assert index_gap_delta(connection, "v0-gap-123456789abc", profile) == 0
