"""DEI-5 benchmark must retain actual streamed token timing and model identity."""

from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "benchmark_vllm.py"
SPEC = importlib.util.spec_from_file_location("benchmark_vllm", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
bench = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = bench
SPEC.loader.exec_module(bench)


def stream(events: list[dict[str, object]]) -> io.BytesIO:
    chunks = [b"data: " + json.dumps(item).encode() + b"\n\n" for item in events]
    return io.BytesIO(b"".join(chunks) + b"data: [DONE]\n\n")


def test_stream_requires_effective_model_and_usage() -> None:
    valid = [
        {"model": "qwen-fixed", "choices": [{"text": "hola"}]},
        {"model": "qwen-fixed", "choices": [], "usage": {"prompt_tokens": 12, "completion_tokens": 2}},
    ]
    result = bench.parse_stream(stream(valid), "qwen-fixed", clock=iter([1.0, 1.5, 2.0]).__next__)
    assert result["prompt_tokens"] == 12
    assert result["completion_tokens"] == 2
    assert result["time_to_first_token_s"] == 0.5
    assert result["decode_tokens_per_second"] == 2.0
    with pytest.raises(bench.BenchmarkError):
        bench.parse_stream(stream([{"model": "other", "choices": [{"text": "hola"}]}]), "qwen-fixed")
    with pytest.raises(bench.BenchmarkError):
        bench.parse_stream(stream(valid[:1]), "qwen-fixed")


def test_summary_requires_both_concurrency_levels_and_reports_quantiles() -> None:
    rows = [
        {"concurrency": 1, "time_to_first_token_s": 1.0, "end_to_end_s": 2.0, "decode_tokens_per_second": 20.0},
        {"concurrency": 1, "time_to_first_token_s": 2.0, "end_to_end_s": 3.0, "decode_tokens_per_second": 10.0},
        {"concurrency": 2, "time_to_first_token_s": 3.0, "end_to_end_s": 4.0, "decode_tokens_per_second": 5.0},
        {"concurrency": 2, "time_to_first_token_s": 4.0, "end_to_end_s": 5.0, "decode_tokens_per_second": 4.0},
    ]
    summary = bench.summarize(rows)
    assert summary["1"]["count"] == 2
    assert summary["1"]["latency_p50_s"] == 2.5
    assert summary["2"]["latency_p95_s"] > 4.0
    with pytest.raises(bench.BenchmarkError):
        bench.summarize(rows[:2])


def test_refuses_server_alias_for_another_manifest_model() -> None:
    row = {"id": "Qwen/Qwen3-14B-AWQ", "served_model_name": "qwen3-14b-awq"}
    bench.validate_served_identity(row, "qwen3-14b-awq")
    with pytest.raises(bench.BenchmarkError):
        bench.validate_served_identity(row, "gemma-3-12b-awq-int4")


def test_gateway_benchmark_requires_identity_headers_and_token(tmp_path: Path) -> None:
    token_file = tmp_path / "token"
    token_file.write_text("local-secret\n", encoding="utf-8")
    assert bench.request_headers(token_file)["Authorization"] == "Bearer local-secret"
    with pytest.raises(bench.BenchmarkError):
        bench.request_headers(tmp_path / "absent")
    expected = {"X-CDKE-Model-Revision": "rev", "X-CDKE-Artifact-SHA256": "digest",
                "X-CDKE-Runtime": "vllm-0.32.0"}
    bench.validate_gateway_headers(expected, expected)
    with pytest.raises(bench.BenchmarkError):
        bench.validate_gateway_headers({**expected, "X-CDKE-Artifact-SHA256": "wrong"}, expected)
