"""Reject incomplete generation and inconsistent gateway selections."""

import json
from pathlib import Path
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))
from cdke.inference.api import create_app
from cdke.inference.server import load_settings


MODEL = {"id": "example/model", "served_model_name": "pinned", "revision": "a" * 40,
         "files": {"model.safetensors": {"sha256": "b" * 64}}}


@pytest.mark.parametrize(("content", "finish_reason"), [("truncated", "length"), (None, "stop"), (" ", "stop")])
def test_incomplete_runtime_result_is_distinct_from_valid_generation(content, finish_reason):
    def upstream(request):
        if request.url.path == "/tokenize":
            return httpx.Response(200, json={"count": 10, "max_model_len": 4096})
        return httpx.Response(200, json={
            "id": "fixture", "object": "chat.completion", "created": 1, "model": "pinned",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content},
                         "finish_reason": finish_reason}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 8, "total_tokens": 18},
        })

    app = create_app(MODEL, runtime_url="http://runtime:8000", token="fixture",
                     runtime_version="fixture", transport=httpx.MockTransport(upstream))
    with TestClient(app) as client:
        response = client.post("/v1/chat/completions", headers={"Authorization": "Bearer fixture"}, json={
            "model": "pinned", "messages": [{"role": "user", "content": "Example"}], "max_tokens": 8,
        })
        assert (response.status_code, response.json()["error"]["code"]) == (502, "incomplete_runtime_response")
        values = client.get("/metrics").text
        assert "cdke_gateway_generation_duration_seconds_count 0" in values
        assert "cdke_gateway_completion_tokens_total 0" in values


def test_compose_alias_must_match_the_selected_profile(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"models": [MODEL]}), encoding="utf-8")
    secret = tmp_path / "gateway.token"
    secret.write_text("synthetic-fixture-secret", encoding="ascii")
    env = {"GATEWAY_TOKEN_FILE": str(secret), "MODEL_ID": MODEL["id"], "MODEL_ALIAS": "different",
           "RUNTIME_URL": "http://runtime:8000", "RUNTIME_VERSION": "fixture"}
    with pytest.raises(ValueError, match="alias differs"):
        load_settings(env, generation_manifest=manifest)
    assert load_settings({**env, "MODEL_ALIAS": MODEL["served_model_name"]},
                         generation_manifest=manifest)["model"] == MODEL
