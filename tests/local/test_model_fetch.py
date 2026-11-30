"""DEI-5 artifact downloads must keep the approved model identity."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "fetch_models.py"
SPEC = importlib.util.spec_from_file_location("fetch_models_fixture", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
fetch = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = fetch
SPEC.loader.exec_module(fetch)


def model_record() -> dict[str, object]:
    return {
        "id": "Qwen/Qwen3-14B-AWQ",
        "folder": "Qwen3-14B-AWQ",
        "revision": "a" * 40,
        "license": "apache-2.0",
        "files": {"model.safetensors": {"sha256": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824", "size": 5}},
    }


def test_rejects_unpinned_revision_or_unsafe_folder() -> None:
    row = model_record()
    row["revision"] = "main"
    with pytest.raises(fetch.ModelArtifactError):
        fetch.validate_record(row)
    row["revision"] = "a" * 40
    row["folder"] = "../outside"
    with pytest.raises(fetch.ModelArtifactError):
        fetch.validate_record(row)


def test_rejects_corrupt_or_missing_artifact(tmp_path: Path) -> None:
    row = model_record()
    target = tmp_path / "Qwen3-14B-AWQ"
    target.mkdir()
    with pytest.raises(fetch.ModelArtifactError):
        fetch.verify_files(row, target)
    (target / "model.safetensors").write_bytes(b"bad!!")
    with pytest.raises(fetch.ModelArtifactError):
        fetch.verify_files(row, target)
    (target / "model.safetensors").write_bytes(b"hello")
    assert fetch.verify_files(row, target) == {"model.safetensors": row["files"]["model.safetensors"]["sha256"]}


def test_refuses_changed_upstream_revision_or_license_before_download(tmp_path: Path) -> None:
    row = model_record()
    called = []

    def downloader(**kwargs: object) -> None:
        called.append(kwargs)

    with pytest.raises(fetch.ModelArtifactError):
        fetch.download_model(row, tmp_path, {"sha": "b" * 40, "license": "apache-2.0"}, downloader)
    with pytest.raises(fetch.ModelArtifactError):
        fetch.download_model(row, tmp_path, {"sha": "a" * 40, "license": "other"}, downloader)
    assert called == []


def test_download_uses_exact_revision_and_verifies_bytes(tmp_path: Path) -> None:
    row = model_record()
    called = []

    def downloader(**kwargs: object) -> None:
        called.append(kwargs)
        Path(kwargs["local_dir"]).mkdir()
        (Path(kwargs["local_dir"]) / "model.safetensors").write_bytes(b"hello")

    result = fetch.download_model(row, tmp_path, {"sha": "a" * 40, "license": "apache-2.0"}, downloader)
    assert called[0]["revision"] == "a" * 40
    assert called[0]["repo_id"] == "Qwen/Qwen3-14B-AWQ"
    assert result["model"] == "Qwen/Qwen3-14B-AWQ"
    assert result["files"] == {"model.safetensors": row["files"]["model.safetensors"]["sha256"]}


def test_offline_verify_uses_local_bytes_without_hub_request(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    row = model_record()
    manifest = tmp_path / "manifest.yaml"
    manifest.write_text(json.dumps({"models": [row]}), encoding="utf-8")
    target = tmp_path / row["folder"]
    target.mkdir()
    (target / "model.safetensors").write_bytes(b"hello")
    monkeypatch.setattr(sys, "argv", ["fetch_models.py", "--model", row["id"], "--root", str(tmp_path), "--manifest", str(manifest), "--verify-only"])
    assert fetch.main() == 0
    assert json.loads(capsys.readouterr().out)["files"]["model.safetensors"] == row["files"]["model.safetensors"]["sha256"]


def test_download_excludes_unneeded_pickle_weights(tmp_path: Path) -> None:
    row = model_record()
    row["exclude_patterns"] = ["*.bin", "*.bin.index.json"]
    called = []

    def downloader(**kwargs: object) -> None:
        called.append(kwargs)
        Path(kwargs["local_dir"]).mkdir()
        (Path(kwargs["local_dir"]) / "model.safetensors").write_bytes(b"hello")

    fetch.download_model(row, tmp_path, {"sha": "a" * 40, "license": "apache-2.0"}, downloader)
    assert called[0]["ignore_patterns"] == ["*.bin", "*.bin.index.json"]
