"""DEI-5 AC-04: E5 prefixes, normalization, identity and stable response."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.api import create_app
from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.inference.embeddings import mean_pool


MANIFEST = json.loads((Path(__file__).resolve().parents[2] / "models" / "embedding-manifest.yaml").read_text())
MODEL = {"id": "Qwen/Qwen3-14B-AWQ", "served_model_name": "qwen3-14b-awq",
         "revision": "fixed", "files": {"model.safetensors": {"sha256": "fixed-sha"}}}


def test_e5_query_and_passage_prefixes_and_unit_norm() -> None:
    seen: list[list[str]] = []

    def encode(texts: list[str]) -> list[list[float]]:
        seen.append(texts)
        return [[3.0, 4.0] + [0.0] * 382 for _ in texts]

    profile = EmbeddingProfile(MANIFEST["models"][0], device="cpu", encode=encode)
    query = profile.embed(["¿Cuántos?"], input_type="query")
    passage = profile.embed(["Datos públicos"], input_type="passage")
    assert seen == [["query: ¿Cuántos?"], ["passage: Datos públicos"]]
    assert query["data"][0]["embedding"][:2] == [0.6, 0.8]
    assert len(query["data"][0]["embedding"]) == 384
    assert passage["model"] == "multilingual-e5-small"
    assert passage["cdke"] == {"revision": "614241f622f53c4eeff9890bdc4f31cfecc418b3", "device": "cpu"}


def test_embedding_profile_can_select_cuda_without_changing_schema() -> None:
    profile = EmbeddingProfile(MANIFEST["models"][0], device="cuda",
                               encode=lambda texts: [[1.0] + [0.0] * 383 for _ in texts])
    response = profile.embed(["datos"], input_type="query")
    assert response["data"][0]["object"] == "embedding"
    assert len(response["data"][0]["embedding"]) == 384
    assert response["cdke"]["device"] == "cuda"


def test_embedding_gateway_response_and_invalid_profile() -> None:
    profile = EmbeddingProfile(MANIFEST["models"][0], device="cpu",
                               encode=lambda texts: [[1.0] + [0.0] * 383 for _ in texts])
    client = TestClient(create_app(
        MODEL, runtime_url="http://runtime:8000", token="test-only-secret",
        runtime_version="vllm-0.32.0", transport=httpx.MockTransport(lambda _: httpx.Response(200, json={})),
        embedding_profile=profile,
    ))
    headers = {"Authorization": "Bearer test-only-secret"}
    good = client.post("/v1/embeddings", json={"model": "multilingual-e5-small", "input": ["hola"],
                                               "input_type": "query"}, headers=headers)
    assert good.status_code == 200
    assert good.json()["data"][0]["object"] == "embedding"
    assert good.json()["data"][0]["embedding"][0] == 1.0
    bad = client.post("/v1/embeddings", json={"model": "multilingual-e5-small", "input": ["hola"],
                                              "input_type": "other"}, headers=headers)
    assert bad.status_code == 422


def test_mean_pool_excludes_padding_tokens() -> None:
    import torch

    hidden = torch.tensor([[[2.0, 0.0], [0.0, 4.0], [100.0, 100.0]]])
    mask = torch.tensor([[1, 1, 0]])
    assert mean_pool(hidden, mask).tolist() == [[1.0, 2.0]]


def test_e5_loader_rejects_wrong_pinned_weight_before_model_import(tmp_path: Path) -> None:
    import pytest

    record = dict(MANIFEST["models"][0])
    record["files"] = {"model.safetensors": {"size": 5, "sha256": "0" * 64}}
    (tmp_path / "model.safetensors").write_bytes(b"wrong")
    with pytest.raises(ValueError, match="SHA-256"):
        E5Encoder(tmp_path, record, device="cpu")
