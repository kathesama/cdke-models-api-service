"""DEI-6: gateway timeout, circuit breaker and model identity."""

from __future__ import annotations

import sys
import json
import asyncio
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.gateway.client import GatewayClient, GatewayUnavailable, GatewayQueueFull, GatewayQueueTimeout


EVIDENCE = {"content": "Dataset: A. Publisher: Ministry"}
MODEL = {"id": "Qwen/Qwen3-14B-AWQ", "revision": "fixed-revision",
         "served_model_name": "qwen3-14b-awq", "files": {"weights": {"sha256": "a" * 64}}}


def test_timeout_opens_circuit_without_fallback_or_gap() -> None:
    calls = []

    def timeout(request):
        calls.append(request)
        raise httpx.ReadTimeout("synthetic timeout")

    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(timeout), failure_threshold=2)
    for _ in range(2):
        with pytest.raises(GatewayUnavailable):
            client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq", request_id="r1")
    with pytest.raises(GatewayUnavailable, match="circuit"):
        client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq", request_id="r1")
    assert len(calls) == 2


def test_valid_gateway_reply_has_pinned_identity_and_citation_marker() -> None:
    def reply(request):
        assert request.headers["authorization"] == "Bearer local-secret"
        assert request.headers["x-request-id"] == "r2"
        assert json.loads(request.content)["model"] == "qwen3-14b-awq"
        return httpx.Response(200, json={"model": "qwen3-14b-awq",
                                         "choices": [{"message": {"content": "Ministry [1]"}}],
                                         "usage": {"prompt_tokens": 20, "completion_tokens": 5},
                                         "cdke": {"model_id": MODEL["id"],
                                                  "model_revision": MODEL["revision"]}})

    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(reply))
    assert client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq",
                           request_id="r2") == "Ministry [1]"


def test_wrong_model_identity_fails_closed() -> None:
    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(lambda request: httpx.Response(
                               200, json={"model": "gemma", "choices": [{"message": {"content": "x [1]"}}],
                                          "cdke": {"model_id": MODEL["id"],
                                                   "model_revision": MODEL["revision"]}})))
    with pytest.raises(GatewayUnavailable):
        client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq", request_id="r3")


def test_empty_think_wrapper_is_removed_from_public_answer() -> None:
    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(lambda request: httpx.Response(
                               200, json={"model": "qwen3-14b-awq",
                                          "choices": [{"message": {"content": "<think>\n\n</think>\n\nMinistry [1]"}}],
                                          "cdke": {"model_id": MODEL["id"],
                                                   "model_revision": MODEL["revision"]}})))
    assert client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq",
                           request_id="r4") == "Ministry [1]"


def test_absolute_gateway_deadline_bounds_slow_response() -> None:
    async def slow(request):
        await asyncio.sleep(0.2)
        return httpx.Response(200, json={"model": "qwen3-14b-awq",
                                         "choices": [{"message": {"content": "late [1]"}}],
                                         "cdke": {"model_id": MODEL["id"],
                                                  "model_revision": MODEL["revision"]}})

    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(slow), timeout_s=0.03)
    started = __import__("time").monotonic()
    with pytest.raises(GatewayUnavailable):
        client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq", request_id="r5")
    assert __import__("time").monotonic() - started < 0.15


@pytest.mark.parametrize("status,code,expected", [
    (429, "queue_full", GatewayQueueFull),
    (504, "queue_timeout", GatewayQueueTimeout),
])
def test_gateway_saturation_is_typed_and_does_not_open_outage_circuit(status, code, expected) -> None:
    calls = 0

    def reply(request):
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(status, json={"error": {"code": code}})
        return httpx.Response(200, json={"model": "qwen3-14b-awq",
                                         "choices": [{"message": {"content": "Ministry [1]"}}],
                                         "cdke": {"model_id": MODEL["id"],
                                                  "model_revision": MODEL["revision"]}})

    client = GatewayClient("http://gateway:8080", "local-secret", {"qwen3-14b-awq": MODEL},
                           transport=httpx.MockTransport(reply), failure_threshold=1)
    with pytest.raises(expected):
        client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq", request_id="sat-1")
    assert client.generate(question="Who?", evidence=EVIDENCE, model="qwen3-14b-awq",
                           request_id="sat-2") == "Ministry [1]"
