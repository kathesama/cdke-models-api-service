"""Pinned E5 embedding profile independent of the generation model."""

from __future__ import annotations

import math
import hashlib
from pathlib import Path
from typing import Callable


def mean_pool(hidden, attention_mask):
    mask = attention_mask.unsqueeze(-1).to(dtype=hidden.dtype)
    return (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)


class E5Encoder:
    def __init__(self, folder: Path, record: dict[str, object], *, device: str):
        if device not in {"cpu", "cuda"}:
            raise ValueError("Embedding device must be cpu or cuda")
        folder = folder.resolve()
        for name, expected in record["files"].items():
            path = folder / name
            if not path.is_file() or path.is_symlink() or path.stat().st_size != expected["size"]:
                raise ValueError(f"Pinned E5 artifact is missing or wrong-sized: {name}")
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != expected["sha256"]:
                raise ValueError(f"Pinned E5 SHA-256 mismatch: {name}")

        import torch
        from transformers import AutoModel, AutoTokenizer

        if device == "cuda" and not torch.cuda.is_available():
            raise ValueError("CUDA embedding profile requested without a CUDA device")
        self.device = device
        self.max_tokens = int(record["max_tokens"])
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
        self._model = AutoModel.from_pretrained(
            folder, local_files_only=True, trust_remote_code=False, use_safetensors=True,
        ).to(device).eval()

    def __call__(self, texts: list[str]) -> list[list[float]]:
        batch = self._tokenizer(texts, max_length=self.max_tokens, padding=True,
                                truncation=True, return_tensors="pt")
        batch = {name: value.to(self.device) for name, value in batch.items()}
        with self._torch.inference_mode():
            output = self._model(**batch)
            vectors = mean_pool(output.last_hidden_state, batch["attention_mask"])
        return vectors.cpu().tolist()


class EmbeddingProfile:
    def __init__(self, model: dict[str, object], *, device: str,
                 encode: Callable[[list[str]], list[list[float]]]):
        if device not in {"cpu", "cuda"}:
            raise ValueError("Embedding device must be cpu or cuda")
        if not model.get("id") or not model.get("revision") or not model.get("served_model_name"):
            raise ValueError("Embedding identity is incomplete")
        if not isinstance(model.get("dimensions"), int) or model["dimensions"] < 1:
            raise ValueError("Embedding dimensions are missing")
        self.model = model
        self.device = device
        self.encode = encode

    def embed(self, inputs: list[str], *, input_type: str) -> dict[str, object]:
        if input_type not in {"query", "passage"}:
            raise ValueError("Embedding input type must be query or passage")
        if not inputs or len(inputs) > 32 or any(not isinstance(text, str) or not text.strip() for text in inputs):
            raise ValueError("Embedding input must be 1 to 32 nonempty texts")
        vectors = self.encode([f"{input_type}: {text}" for text in inputs])
        if len(vectors) != len(inputs):
            raise ValueError("Embedding encoder returned the wrong number of vectors")
        data = []
        for index, vector in enumerate(vectors):
            if len(vector) != self.model["dimensions"] or any(not math.isfinite(value) for value in vector):
                raise ValueError("Embedding encoder returned an invalid vector")
            norm = math.sqrt(sum(value * value for value in vector))
            if norm == 0:
                raise ValueError("Embedding encoder returned a zero vector")
            data.append({"object": "embedding", "index": index,
                         "embedding": [value / norm for value in vector]})
        return {
            "object": "list", "data": data, "model": self.model["served_model_name"],
            "cdke": {"revision": self.model["revision"], "device": self.device},
        }
