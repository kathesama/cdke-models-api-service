"""DEI-12: correlated telemetry omits request text and credentials."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.telemetry import JsonlSink, RequestTelemetry


def test_events_are_correlated_and_only_allowlisted_fields_are_logged() -> None:
    lines = []
    telemetry = RequestTelemetry(sink=lines.append)
    telemetry.emit("request_received", request_id="Bearer super-secret", model="qwen3-14b-awq",
                   corpus_version="v1", question="private question", authorization="Bearer super-secret")
    telemetry.emit("retrieval_completed", request_id="Bearer super-secret", model="qwen3-14b-awq",
                   corpus_version="v1", outcome="sufficient")
    assert len(lines) == 2
    assert "super-secret" not in "".join(lines)
    first, second = map(json.loads, lines)
    assert first["request_id_hash"] == second["request_id_hash"]
    assert first["event"] == "request_received"
    assert "question" not in first and "authorization" not in first


def test_unknown_error_detail_is_not_emitted() -> None:
    lines = []
    telemetry = RequestTelemetry(sink=lines.append)
    telemetry.emit("backend_failure", request_id="r1", error_type="Bearer private-token")
    assert "private-token" not in lines[0]
    assert json.loads(lines[0])["error_type"] == "unknown_error"


def test_sanitized_events_are_appended_to_local_log_for_loki(tmp_path) -> None:
    path = tmp_path / "api.jsonl"
    telemetry = RequestTelemetry(sink=JsonlSink(path))
    telemetry.emit("request_received", request_id="Bearer private-token", question="secret")
    assert "private-token" not in path.read_text()
    assert json.loads(path.read_text().strip())["event"] == "request_received"
