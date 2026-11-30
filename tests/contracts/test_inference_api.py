"""Contract for the generation-only, non-streaming gateway."""

from __future__ import annotations

from pathlib import Path
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.api import create_app


CHAT = "/v1/chat/completions"
MODEL = {
    "id": "example/model",
    "served_model_name": "example",
    "revision": "a" * 40,
    "files": {"model.safetensors": {"sha256": "b" * 64}},
}
AUTH = {"Authorization": "Bearer fixture-token"}
PAYLOAD = {
    "model": "example",
    "messages": [{"role": "user", "content": "Synthetic prompt"}],
    "max_tokens": 20,
}


def fixture_client(*, token_count=20, runtime_status=200):
    requests = []

    def upstream(request):
        requests.append(request)
        if request.url.path == "/tokenize":
            return httpx.Response(200, json={"count": token_count, "max_model_len": 4096})
        assert request.url.path == CHAT
        if runtime_status == 504:
            raise httpx.ReadTimeout("fixture timeout", request=request)
        if runtime_status != 200:
            return httpx.Response(runtime_status, json={"error": "fixture error"})
        return httpx.Response(200, json={
            "id": "chatcmpl-fixture",
            "object": "chat.completion",
            "created": 1,
            "model": "example",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "Ok"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": token_count, "completion_tokens": 1, "total_tokens": token_count + 1},
        })

    app = create_app(
        MODEL, runtime_url="http://runtime:8000", token="fixture-token",
        runtime_version="vllm-fixture", transport=httpx.MockTransport(upstream),
    )
    return TestClient(app), requests


def test_only_the_four_approved_operations_are_present():
    client, upstream = fixture_client()
    paths = client.app.openapi()["paths"]
    assert {(verb, path) for path, operations in paths.items() for verb in operations} == {
        ("post", CHAT), ("get", "/v1/models"), ("get", "/healthz"), ("get", "/metrics")
    }
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404
    assert client.post("/v1/embeddings", headers=AUTH, json={}).status_code == 404
    assert client.post("/v1/completions", headers=AUTH, json={}).status_code == 404
    assert client.get(CHAT, headers=AUTH).status_code == 405
    assert client.get("/healthz").status_code == 200
    assert client.get("/metrics").headers["content-type"].startswith("text/plain")
    assert upstream == []


@pytest.mark.parametrize("stream", [None, False])
def test_json_completion_preserves_effective_identity_and_usage(stream):
    client, upstream = fixture_client()
    payload = dict(PAYLOAD)
    if stream is not None:
        payload["stream"] = stream
    response = client.post(CHAT, headers={
        **AUTH, "X-Request-ID": "fixture-42", "CF-Access-Client-Secret": "synthetic-access-value"
    }, json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    data = response.json()
    assert data["cdke"]["request_id"] == "fixture-42"
    assert data["cdke"]["model_revision"] == MODEL["revision"]
    assert len(data["cdke"]["artifact_sha256"]) == 64
    assert data["cdke"]["runtime"] == "vllm-fixture"
    assert data["usage"]["completion_tokens"] == 1
    assert [request.url.path for request in upstream] == ["/tokenize", CHAT]
    for request in upstream:
        assert request.headers["x-request-id"] == "fixture-42"
        assert "authorization" not in request.headers
        assert "cf-access-client-secret" not in request.headers


def test_stream_true_is_rejected_before_any_runtime_call():
    client, upstream = fixture_client()
    response = client.post(CHAT, headers=AUTH, json={**PAYLOAD, "stream": True})
    assert response.status_code == 400
    assert response.headers["content-type"] == "application/json"
    assert response.json()["error"]["code"] == "unsupported_streaming"
    assert upstream == []


def test_authentication_precedes_parsing_and_applies_to_model_discovery():
    client, upstream = fixture_client()
    assert client.post(CHAT, content=b"{", headers={"Content-Type": "application/json"}).status_code == 401
    assert client.get("/v1/models", headers={"Authorization": "Bearer incorrect"}).status_code == 401
    response = client.get("/v1/models", headers=AUTH)
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["data"]] == ["example"]
    assert upstream == []


@pytest.mark.parametrize(
    ("patch", "status", "code"),
    [
        ({"model": "other"}, 400, "unknown_model"),
        ({"tools": []}, 422, "invalid_request"),
        ({"messages": []}, 422, "invalid_request"),
        ({"stream": "true"}, 422, "invalid_request"),
        ({"max_tokens": 4096}, 400, "token_budget_exceeded"),
    ],
)
def test_invalid_requests_are_typed_and_never_reach_runtime(patch, status, code):
    client, upstream = fixture_client()
    response = client.post(CHAT, headers=AUTH, json={**PAYLOAD, **patch})
    assert (response.status_code, response.json()["error"]["code"]) == (status, code)
    assert upstream == []


def test_actual_body_size_is_bounded_even_without_content_length():
    client, upstream = fixture_client()
    response = client.post(CHAT, headers={**AUTH, "Content-Type": "application/json"},
                           content=iter([b" " * 32768, b" " * 32769]))
    assert (response.status_code, response.json()["error"]["code"]) == (413, "request_too_large")
    assert upstream == []


@pytest.mark.parametrize("token_count, status", [(4076, 200), (4077, 400)])
def test_context_limit_includes_the_reserved_output(token_count, status):
    client, upstream = fixture_client(token_count=token_count)
    response = client.post(CHAT, headers=AUTH, json=PAYLOAD)
    assert response.status_code == status
    if status == 400:
        assert response.json()["error"]["code"] == "token_budget_exceeded"
        assert [request.url.path for request in upstream] == ["/tokenize"]


@pytest.mark.parametrize(
    ("runtime_status", "status", "code"),
    [(429, 429, "runtime_capacity"), (503, 503, "runtime_unavailable"), (504, 504, "runtime_timeout")],
)
def test_runtime_errors_map_to_typed_gateway_errors(runtime_status, status, code):
    client, upstream = fixture_client(runtime_status=runtime_status)
    response = client.post(CHAT, headers=AUTH, json=PAYLOAD)
    assert (response.status_code, response.json()["error"]["code"]) == (status, code)
    assert [request.url.path for request in upstream] == ["/tokenize", CHAT]
    if status == 429:
        assert response.headers["retry-after"] == "1"
