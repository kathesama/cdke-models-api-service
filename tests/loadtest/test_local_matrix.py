"""DEI-14 AC-01: the local load contract covers every approved cell."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_matrix_is_complete_and_uses_only_development_questions() -> None:
    matrix = json.loads((ROOT / "loadtest/matrix.json").read_text(encoding="utf-8"))
    development = json.loads(
        (ROOT / "evaluation/datasets/development.json").read_text(encoding="utf-8")
    )
    final = json.loads((ROOT / "evaluation/datasets/final.json").read_text(encoding="utf-8"))

    cells = [(replicas, concurrency) for replicas in matrix["api_replicas"]
             for concurrency in matrix["concurrent_requests"]]
    assert cells == [(r, c) for r in (1, 2, 3) for c in (1, 2, 5, 10)]
    assert len(set(cells)) == 12
    assert matrix["request"]["question_id"] in {
        item["id"] for item in development if item["answerable"]
    }
    assert matrix["request"]["question_id"] not in {item["id"] for item in final}
    assert matrix["request"]["evaluation_mode"] is True
    assert matrix["request"]["corpus_version"] == "v1"
    assert matrix["proxy_url"] == "http://proxy:8080"


def test_k6_script_uses_the_matrix_and_single_proxy() -> None:
    source = (ROOT / "loadtest/local-k6.js").read_text(encoding="utf-8")
    assert "open('./matrix.json')" in source
    assert "open('../evaluation/datasets/development.json')" in source
    assert "evaluation/datasets/final.json" not in source
    assert "matrix.proxy_url" in source
    assert "CDKE_REPLICAS" in source and "CDKE_CONCURRENCY" in source
    assert "per-vu-iterations" in source
    assert "http.post(" in source
    assert "x-cdke-upstream" in source
    assert "classifyOutcome(response)" in source
    assert "{ status, outcome, upstream }" in source
    assert "console.log(JSON.stringify({" in source
    assert "request_id: requestId" in source
    assert "duration_ms:" in source
