"""Ensure the mounted files match the profile selected by the package."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.extend([str(ROOT / "scripts"), str(ROOT / "ops/runtime")])
from fetch_models import ModelArtifactError
from serve_locked import verify_profile


def test_runtime_requires_matching_alias_and_reads_verified_mounted_shards(tmp_path):
    weights = tmp_path / "weights"
    weights.mkdir()
    shard = weights / "model.safetensors"
    raw = b"synthetic"
    shard.write_bytes(raw)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"models": [{
        "id": "example/model", "folder": "model", "served_model_name": "alias", "revision": "a" * 40,
        "license": "example", "files": {"model.safetensors": {"size": len(raw), "sha256": sha256(raw).hexdigest()}},
    }]}), encoding="utf-8")

    verify_profile(weights, manifest, "example/model", "alias")
    with pytest.raises(ValueError, match="alias differs"):
        verify_profile(weights, manifest, "example/model", "other")
    shard.write_bytes(b"untrusted")
    with pytest.raises(ModelArtifactError, match="hash mismatch"):
        verify_profile(weights, manifest, "example/model", "alias")
