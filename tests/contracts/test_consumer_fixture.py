"""Exercise the HTTP behaviors consumed by the future UNLu client."""

from pathlib import Path
import sys

import httpx
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))
from cdke.inference.api import create_app


MODEL = {"id": "fixture/pinned", "served_model_name": "pinned", "revision": "a" * 40,
         "files": {"weights.safetensors": {"sha256": "b" * 64}}}
CHAT = "/v1/chat/completions"
BODY = {"model": "pinned", "messages": [{"role": "user", "content": "Synthetic"}], "max_tokens": 8}


def test_consumer_exercises_typed_failures_and_reuses_original_model_after_recovery():
    calls = []
    mode = "healthy"

    def upstream(request):
        calls.append(request.url.path)
        if mode == "outage":
            raise httpx.ConnectError("fixture unavailable", request=request)
        if request.url.path == "/health":
            return httpx.Response(200)
        if request.url.path == "/tokenize":
            return httpx.Response(200, json={"count": 13, "max_model_len": 4096})
        if mode == "timeout":
            raise httpx.ReadTimeout("fixture timeout", request=request)
        if mode == "saturated":
            return httpx.Response(429)
        return httpx.Response(200, json={
            "id": "completion", "object": "chat.completion", "created": 1, "model": "pinned",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 13, "completion_tokens": 1, "total_tokens": 14},
        })

    app = create_app(MODEL, runtime_url="http://stub:8000", token="fixture-bearer",
                     runtime_version="vllm-fixture", transport=httpx.MockTransport(upstream))
    headers = {"Authorization": "Bearer fixture-bearer", "X-Request-ID": "consumer-fixture"}
    with TestClient(app) as client:
        for bad in ({}, {"Authorization": "Bearer wrong"}):
            assert client.post(CHAT, headers=bad, json=BODY).status_code == 401
        assert calls == []
        discovered = client.get("/v1/models", headers=headers).json()["data"]
        assert [item["id"] for item in discovered] == ["pinned"]
        assert discovered[0]["cdke"]["model_revision"] == MODEL["revision"]
        good = client.post(CHAT, headers=headers, json=BODY)
        assert good.status_code == 200 and good.json()["usage"]["completion_tokens"] == 1
        for state, status, code in (
            ("saturated", 429, "runtime_capacity"),
            ("timeout", 504, "runtime_timeout"),
            ("outage", 503, "runtime_unavailable"),
        ):
            mode = state
            before = len(calls)
            response = client.post(CHAT, headers=headers, json=BODY)
            assert (response.status_code, response.json()["error"]["code"]) == (status, code)
            assert response.headers["X-Request-ID"] == "consumer-fixture"
            assert len(calls) - before == (1 if state == "outage" else 2)
            if state == "saturated":
                assert response.headers["Retry-After"] == "1"
        assert client.get("/healthz").status_code == 200
        assert client.get("/healthz?ready=true").status_code == 503
        mode = "healthy"
        recovered = client.post(CHAT, headers=headers, json=BODY)
        assert recovered.status_code == 200
        assert recovered.json()["cdke"] == good.json()["cdke"]
        assert client.get("/healthz?ready=true").json()["runtime_ready"] is True
        assert "cdke_gateway_runtime_recoveries_total 1" in client.get("/metrics").text
