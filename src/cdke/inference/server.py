"""Start the pinned local inference gateway in a private container."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Mapping

from cdke.inference.api import create_app
from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.inference.queue import AdmissionController


def load_settings(
    environment: Mapping[str, str], *, generation_manifest: Path,
    embedding_manifest: Path,
) -> dict[str, object]:
    token_file = environment.get("GATEWAY_TOKEN_FILE", "")
    try:
        token = Path(token_file).read_text(encoding="utf-8").strip() if token_file else ""
    except OSError as exc:
        raise ValueError("Gateway identity file is unavailable") from exc
    if not token:
        raise ValueError("Gateway identity is missing")

    manifest = json.loads(generation_manifest.read_text(encoding="utf-8"))
    model_id = environment.get("MODEL_ID", "")
    matches = [row for row in manifest["models"] if row.get("id") == model_id]
    if len(matches) != 1:
        raise ValueError("Gateway model is not uniquely pinned")
    embedding = json.loads(embedding_manifest.read_text(encoding="utf-8"))["models"]
    if len(embedding) != 1 or embedding[0].get("id") != "intfloat/multilingual-e5-small":
        raise ValueError("Gateway embedding model is not uniquely pinned")
    device = environment.get("EMBEDDING_DEVICE", "cpu")
    if device not in {"cpu", "cuda"}:
        raise ValueError("Gateway embedding device must be cpu or cuda")
    runtime_url = environment.get("RUNTIME_URL", "")
    if runtime_url != "http://runtime:8000":
        raise ValueError("Gateway runtime URL must use the private runtime service")
    return {"token": token, "model": matches[0], "embedding": embedding[0],
            "embedding_device": device, "runtime_url": runtime_url}


def build_app():
    settings = load_settings(
        os.environ,
        generation_manifest=Path("/app/models/manifest.yaml"),
        embedding_manifest=Path("/app/models/embedding-manifest.yaml"),
    )
    device = settings["embedding_device"]
    encoder = E5Encoder(Path("/models/embeddings"), settings["embedding"], device=device)
    profile = EmbeddingProfile(settings["embedding"], device=device, encode=encoder)
    queue = AdmissionController(
        max_running=int(os.environ.get("INFERENCE_MAX_RUNNING", "1")),
        max_waiting=int(os.environ.get("INFERENCE_MAX_WAITING", "1")),
        wait_timeout_s=float(os.environ.get("INFERENCE_WAIT_TIMEOUT_S", "30")),
    )
    return create_app(
        settings["model"], runtime_url=settings["runtime_url"],
        token=settings["token"], runtime_version=os.environ.get("RUNTIME_VERSION", "vllm-0.32.0"),
        queue=queue, embedding_profile=profile,
    )


def main() -> None:
    import uvicorn

    uvicorn.run(build_app(), host="0.0.0.0", port=8080, access_log=False)


if __name__ == "__main__":
    main()
