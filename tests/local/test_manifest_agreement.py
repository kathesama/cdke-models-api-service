"""Fail closed for non-weight profile drift and mismatched manifests."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.extend([str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "ops/runtime")])
from cdke.inference.server import load_settings
from fetch_models import ModelArtifactError
from serve_locked import verify_profile


def fixture(tmp_path):
    weight = b"synthetic-shard"
    weights = tmp_path / "weights"
    weights.mkdir()
    (weights / "model.safetensors").write_bytes(weight)
    tokenizer = b'{"type":"test"}'
    (weights / "tokenizer.json").write_bytes(tokenizer)
    manifest = tmp_path / "manifest.json"
    record = {
        "id": "example/model", "folder": "model", "served_model_name": "alias", "revision": "a" * 40,
        "license": "example",
        "files": {name: {"size": len(data), "sha256": sha256(data).hexdigest()}
                  for name, data in (("model.safetensors", weight), ("tokenizer.json", tokenizer))},
    }
    manifest.write_text(json.dumps({"models": [record]}), encoding="utf-8")
    return manifest, weights


def test_a_mismatched_manifest_is_rejected_by_gateway(tmp_path):
    manifest, _ = fixture(tmp_path)
    secret = tmp_path / "token"
    secret.write_text("synthetic-token", encoding="ascii")
    options = {"MODEL_ID": "example/model", "MODEL_ALIAS": "alias", "GATEWAY_TOKEN_FILE": str(secret),
               "RUNTIME_URL": "http://runtime:8000", "RUNTIME_VERSION": "test", "MODEL_MANIFEST_SHA256": "a" * 64}
    with pytest.raises(ValueError, match="manifest digest"):
        load_settings(options, generation_manifest=manifest)


def test_an_unlisted_loader_file_is_rejected(tmp_path):
    manifest, weights = fixture(tmp_path)
    (weights / "chat_template.jinja").write_text("unexpected", encoding="utf-8")
    with pytest.raises(ModelArtifactError, match="Unexpected model"):
        verify_profile(weights, manifest, "example/model", "alias")


def test_a_changed_pinned_tokenizer_is_rejected(tmp_path):
    manifest, weights = fixture(tmp_path)
    (weights / "tokenizer.json").write_bytes(b'{"type":"fake"}')
    with pytest.raises(ModelArtifactError, match="tokenizer.json"):
        verify_profile(weights, manifest, "example/model", "alias")


def test_a_mismatched_manifest_is_rejected_by_runtime(tmp_path):
    manifest, weights = fixture(tmp_path)
    with pytest.raises(ValueError, match="manifest digest"):
        verify_profile(weights, manifest, "example/model", "alias", "a" * 64)
