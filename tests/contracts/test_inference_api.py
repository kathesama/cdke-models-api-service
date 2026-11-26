"""DEI-5 AC-01: authenticated generation keeps effective runtime identity."""

from __future__ import annotations

import httpx
import json
import hashlib
from contextlib import asynccontextmanager
from fastapi.testclient import TestClient
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.api import create_app
from cdke.inference.queue import AdmissionController, QueueFull


MODEL = {
    "id": "Qwen/Qwen3-14B-AWQ",
    "served_model_name": "qwen3-14b-awq",
    "revision": "fixed-revision",
    "files": {"model.safetensors": {"sha256": "fixed-sha256"}},
}


def test_chat_contract_auth_identity_and_openapi() -> None:
    forwarded: list[dict[str, object]] = []

    def upstream(request: httpx.Request) -> httpx.Response:
        forwarded.append(json.loads(request.content))
        return httpx.Response(200, json={
            "id": "cmpl-1", "object": "chat.completion", "model": "qwen3-14b-awq",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "hola"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 4, "completion_tokens": 2, "total_tokens": 6},
        })

    app = create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                     runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream))
    client = TestClient(app)
    body = {"model": "qwen3-14b-awq", "messages": [{"role": "user", "content": "hola"}], "max_tokens": 8}
    assert client.post("/v1/chat/completions", json=body).status_code == 401
    response = client.post("/v1/chat/completions", json=body,
                           headers={"Authorization": "Bearer test-only-secret", "X-Request-ID": "req-1"})
    assert response.status_code == 200
    assert response.json()["model"] == "qwen3-14b-awq"
    assert response.json()["cdke"]["model_revision"] == "fixed-revision"
    assert response.json()["cdke"]["weight_sha256"] == "fixed-sha256"
    assert response.json()["cdke"]["runtime"] == "vllm-0.32.0"
    assert response.json()["cdke"]["request_id"] == "req-1"
    assert forwarded == [body]
    spec = client.get("/openapi.json").json()
    assert spec["info"]["version"] == "1.0.0"
    assert "/v1/chat/completions" in spec["paths"]


def test_gateway_rejects_wrong_model_and_maps_runtime_timeout() -> None:
    def timeout(_request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("synthetic timeout")

    app = create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                     runtime_version="vllm-0.32.0", transport=httpx.MockTransport(timeout))
    client = TestClient(app)
    headers = {"Authorization": "Bearer test-only-secret"}
    body = {"model": "wrong", "messages": [{"role": "user", "content": "hola"}]}
    assert client.post("/v1/chat/completions", json=body, headers=headers).status_code == 400
    body["model"] = "qwen3-14b-awq"
    response = client.post("/v1/chat/completions", json=body, headers=headers)
    assert response.status_code == 504
    assert response.json()["error"]["code"] == "runtime_timeout"


def test_full_queue_returns_429_without_calling_runtime_and_reports_saturation() -> None:
    calls = 0

    def upstream(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json={})

    class FullQueue:
        @asynccontextmanager
        async def admit(self):
            raise QueueFull("full")
            yield

        def snapshot(self) -> dict[str, int]:
            return {"inflight": 1, "queued": 1, "rejected": 1, "timeouts": 0}

    client = TestClient(create_app(
        MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
        runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream), queue=FullQueue(),
    ))
    response = client.post("/v1/chat/completions", json={
        "model": "qwen3-14b-awq", "messages": [{"role": "user", "content": "hola"}],
    }, headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "queue_full"
    assert calls == 0
    assert 'cdke_gateway_queued 1' in client.get("/metrics").text


def test_streaming_generation_preserves_sse_and_releases_capacity() -> None:
    event = {"id": "chunk-1", "object": "chat.completion.chunk", "model": "qwen3-14b-awq",
             "choices": [{"index": 0, "delta": {"content": "hola"}}]}
    events = b"data: " + json.dumps(event).encode() + b"\n\ndata: [DONE]\n\n"

    def upstream(request: httpx.Request) -> httpx.Response:
        assert json.loads(request.content)["stream"] is True
        return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, content=events)

    queue = AdmissionController(max_running=1, max_waiting=0, wait_timeout_s=1.0)
    client = TestClient(create_app(
        MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
        runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream), queue=queue,
    ))
    response = client.post("/v1/chat/completions", json={
        "model": "qwen3-14b-awq", "messages": [{"role": "user", "content": "hola"}],
        "stream": True, "stream_options": {"include_usage": True},
    }, headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["x-cdke-model-revision"] == "fixed-revision"
    assert response.headers["x-cdke-weight-sha256"] == "fixed-sha256"
    assert response.content == events
    assert queue.snapshot()["inflight"] == 0


def test_unauthenticated_malformed_body_is_rejected_before_parsing() -> None:
    client = TestClient(create_app(
        MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
        runtime_version="vllm-0.32.0", transport=httpx.MockTransport(lambda _: httpx.Response(200, json={})),
    ))
    response = client.post("/v1/chat/completions", content="{",
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_versioned_completion_stream_forwards_unchanged_workload() -> None:
    observed: list[dict[str, object]] = []
    event = {"model": "qwen3-14b-awq", "choices": [{"index": 0, "text": "hola"}]}
    events = b"data: " + json.dumps(event).encode() + b"\n\ndata: [DONE]\n\n"

    def upstream(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/completions"
        observed.append(json.loads(request.content))
        return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, content=events)

    client = TestClient(create_app(
        MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
        runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream),
    ))
    workload = {"model": "qwen3-14b-awq", "prompt": "Say hello", "max_tokens": 8,
                "temperature": 0, "ignore_eos": True, "stream": True,
                "stream_options": {"include_usage": True}}
    response = client.post("/v1/completions", json=workload,
                           headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 200
    assert response.content == events
    assert observed == [workload]
    assert response.headers["x-cdke-runtime"] == "vllm-0.32.0"
    assert "/v1/completions" in client.get("/openapi.json").json()["paths"]


def test_metadata_commits_to_every_weight_shard() -> None:
    record = dict(MODEL)
    record["files"] = {"b.safetensors": {"sha256": "bbb"},
                       "a.safetensors": {"sha256": "aaa"}}
    expected = hashlib.sha256(b"a.safetensors aaa\nb.safetensors bbb\n").hexdigest()

    def upstream(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"id": "cmpl-1", "model": "qwen3-14b-awq",
                                         "choices": [], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})

    client = TestClient(create_app(record, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream)))
    response = client.post("/v1/completions", json={"model": "qwen3-14b-awq", "prompt": "hola"},
                           headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 200
    assert response.json()["cdke"]["artifact_sha256"] == expected


def test_runtime_failure_and_recovery_are_visible_in_metrics() -> None:
    calls = 0

    def upstream(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise httpx.ReadTimeout("synthetic outage")
        return httpx.Response(200, json={"id": "cmpl-2", "model": "qwen3-14b-awq",
                                         "choices": [], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})

    client = TestClient(create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream)))
    headers = {"Authorization": "Bearer test-only-secret"}
    body = {"model": "qwen3-14b-awq", "prompt": "hola"}
    assert client.post("/v1/completions", json=body, headers=headers).status_code == 504
    assert client.post("/v1/completions", json=body, headers=headers).status_code == 200
    metrics = client.get("/metrics").text
    assert "cdke_gateway_runtime_failures_total 1" in metrics
    assert "cdke_gateway_runtime_recoveries_total 1" in metrics
    assert "cdke_gateway_runtime_available 1" in metrics


def test_malformed_runtime_payload_returns_typed_error() -> None:
    def upstream(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=["not-an-openai-response"])

    client = TestClient(create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0", transport=httpx.MockTransport(upstream)))
    response = client.post("/v1/completions", json={"model": "qwen3-14b-awq", "prompt": "hola"},
                           headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "invalid_runtime_response"


def test_model_listing_is_authenticated_and_reports_pinned_identity() -> None:
    client = TestClient(create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0"))
    assert client.get("/v1/models").status_code == 401
    response = client.get("/v1/models", headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 200
    assert response.json()["data"][0]["id"] == "qwen3-14b-awq"
    assert response.json()["data"][0]["cdke"]["model_revision"] == MODEL["revision"]


def test_generation_request_has_bounded_json_body_after_authentication() -> None:
    client = TestClient(create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0"))
    oversized = b'{' + b' ' * 65536 + b'}'
    assert client.post("/v1/completions", content=oversized).status_code == 401
    authorized = {"Authorization": "Bearer test-only-secret", "Content-Type": "application/json"}
    response = client.post("/v1/completions", content=oversized, headers=authorized)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "request_too_large"
    wrong_type = client.post("/v1/completions", content=b'{}', headers={
        "Authorization": "Bearer test-only-secret", "Content-Type": "text/plain"})
    assert wrong_type.status_code == 415


def test_queue_rejection_provides_bounded_retry_guidance() -> None:
    class FullQueue:
        def admit(self):
            from contextlib import asynccontextmanager

            @asynccontextmanager
            async def full():
                raise QueueFull("full")
                yield

            return full()

    client = TestClient(create_app(MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
                                   runtime_version="vllm-0.32.0", queue=FullQueue()))
    response = client.post("/v1/completions", json={"model": "qwen3-14b-awq", "prompt": "hola"},
                           headers={"Authorization": "Bearer test-only-secret"})
    assert response.status_code == 429
    assert response.headers["retry-after"] == "1"
