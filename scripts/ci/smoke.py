"""No-weight, no-secret gateway and API packaging smoke for hosted CI."""

from __future__ import annotations

import json
import sys

import httpx
from fastapi.testclient import TestClient

from cdke.api.main import create_app as create_api
from cdke.inference.api import create_app as create_gateway


def gateway_smoke():
    model = {"id": "ci/example", "revision": "ci-pinned", "served_model_name": "ci-model",
             "files": {"fixture.safetensors": {"sha256": "a" * 64}}}

    def upstream(request):
        assert json.loads(request.content)["model"] == "ci-model"
        return httpx.Response(200, json={"model": "ci-model", "usage": {"prompt_tokens": 1,
            "completion_tokens": 1}, "choices": [{"message": {"content": "fixture [1]"}}]})

    app = create_gateway(model, runtime_url="http://runtime:8000", token="ci-only-token",
                         runtime_version="ci-fixture", transport=httpx.MockTransport(upstream))
    client = TestClient(app)
    assert client.get("/v1/models").status_code == 401
    headers = {"Authorization": "Bearer ci-only-token"}
    assert client.get("/v1/models", headers=headers).json()["data"][0]["id"] == "ci-model"
    response = client.post("/v1/chat/completions", headers=headers,
                           json={"model": "ci-model", "messages": [{"role": "user", "content": "fixture"}]})
    assert response.status_code == 200
    assert response.json()["cdke"]["runtime"] == "ci-fixture"
    assert "cdke_gateway_inflight 0" in client.get("/metrics").text


def api_smoke():
    def predict(**kwargs):
        return {"request_id": kwargs["request_id"], "outcome": "abstained", "answer": None,
                "citations": [], "gap_id": None, "corpus_version": kwargs["corpus_version"],
                "model": kwargs["model"], "degraded": False}

    client = TestClient(create_api(predict, max_inflight=1))
    assert client.get("/healthz").json() == {"status": "ok"}
    assert "/predict" in client.get("/openapi.json").json()["paths"]
    response = client.post("/predict", json={"question": "fixture", "corpus_version": "v1",
                                             "model": "qwen3-14b-awq", "evaluation_mode": True})
    assert response.status_code == 200
    assert response.json()["outcome"] == "abstained"
    assert "cdke_api_inflight 0" in client.get("/metrics").text


if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else ""
    if profile == "gateway":
        gateway_smoke()
    elif profile == "api":
        api_smoke()
    else:
        raise SystemExit("Use gateway or api smoke profile")
    print(json.dumps({"profile": profile, "smoke": "passed", "fixture_only": True}))
