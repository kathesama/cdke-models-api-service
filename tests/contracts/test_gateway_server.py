"""DEI-5 gateway startup selects only pinned local artifacts and mounted identity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.server import load_settings


def test_settings_require_secret_and_exact_model_alias(tmp_path: Path) -> None:
    generation = tmp_path / "generation.json"
    embedding = tmp_path / "embedding.json"
    secret = tmp_path / "gateway_token"
    generation.write_text(json.dumps({"models": [{"id": "Qwen/Qwen3-14B-AWQ",
        "served_model_name": "qwen3-14b-awq", "revision": "pinned", "files": {"model.safetensors": {"sha256": "digest"}}}]}))
    embedding.write_text(json.dumps({"models": [{"id": "intfloat/multilingual-e5-small",
        "served_model_name": "multilingual-e5-small", "revision": "pinned", "dimensions": 384}]}))
    config = {"MODEL_ID": "Qwen/Qwen3-14B-AWQ", "RUNTIME_URL": "http://runtime:8000",
              "GATEWAY_TOKEN_FILE": str(secret), "EMBEDDING_DEVICE": "cpu"}
    with pytest.raises(ValueError, match="identity"):
        load_settings(config, generation_manifest=generation, embedding_manifest=embedding)
    secret.write_text("test-only-secret\n", encoding="utf-8")
    selected = load_settings(config, generation_manifest=generation, embedding_manifest=embedding)
    assert selected["model"]["served_model_name"] == "qwen3-14b-awq"
    assert selected["embedding"]["served_model_name"] == "multilingual-e5-small"
    assert selected["token"] == "test-only-secret"
    config["MODEL_ID"] = "unknown"
    with pytest.raises(ValueError, match="model"):
        load_settings(config, generation_manifest=generation, embedding_manifest=embedding)
