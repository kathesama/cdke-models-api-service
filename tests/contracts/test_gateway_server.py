"""Generation-only server configuration."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.server import load_settings


def test_settings_require_secret_and_exact_model(tmp_path):
    token_file = tmp_path / "gateway-token"
    token_file.write_text("synthetic-token", encoding="utf-8")
    model_file = tmp_path / "generation.json"
    model_file.write_text(json.dumps({"models": [{"id": "model-a"}, {"id": "model-b"}]}), encoding="utf-8")
    environment = {
        "GATEWAY_TOKEN_FILE": str(token_file), "MODEL_ID": "model-b",
        "RUNTIME_URL": "http://runtime:8000", "RUNTIME_VERSION": "fixture-runtime",
    }
    settings = load_settings(environment, generation_manifest=model_file)
    assert settings == {
        "model": {"id": "model-b"}, "token": "synthetic-token",
        "runtime_url": "http://runtime:8000", "runtime_version": "fixture-runtime",
    }
    with pytest.raises(ValueError, match="identity"):
        load_settings({**environment, "GATEWAY_TOKEN_FILE": ""}, generation_manifest=model_file)
    with pytest.raises(ValueError, match="not uniquely pinned"):
        load_settings({**environment, "MODEL_ID": "other"}, generation_manifest=model_file)
    with pytest.raises(ValueError, match="private runtime service"):
        load_settings({**environment, "RUNTIME_URL": "https://example.invalid"}, generation_manifest=model_file)
    with pytest.raises(ValueError, match="runtime version"):
        load_settings({**environment, "RUNTIME_VERSION": ""}, generation_manifest=model_file)
