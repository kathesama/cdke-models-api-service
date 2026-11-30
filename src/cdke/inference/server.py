"""Start the generation gateway on a private container network."""

from __future__ import annotations

import json
import logging
import os
from hashlib import sha256
from pathlib import Path
from typing import Mapping

from cdke.inference.api import create_app
from cdke.inference.queue import AdmissionController


def load_settings(environment: Mapping[str, str], *, generation_manifest: Path) -> dict[str, object]:
    token_file = environment.get("GATEWAY_TOKEN_FILE", "")
    try:
        token = Path(token_file).read_text(encoding="utf-8").strip() if token_file else ""
    except OSError as exc:
        raise ValueError("Gateway identity file is unavailable") from exc
    if not token:
        raise ValueError("Gateway identity is missing")
    manifest_bytes = generation_manifest.read_bytes()
    expected_manifest = environment.get("MODEL_MANIFEST_SHA256")
    if expected_manifest is not None and sha256(manifest_bytes).hexdigest() != expected_manifest:
        raise ValueError("Gateway manifest digest differs from the pinned runtime manifest")
    manifest = json.loads(manifest_bytes)
    model_id = environment.get("MODEL_ID", "")
    matches = [row for row in manifest["models"] if row.get("id") == model_id]
    if len(matches) != 1:
        raise ValueError("Gateway model is not uniquely pinned")
    alias = environment.get("MODEL_ALIAS")
    if alias is not None and alias != matches[0].get("served_model_name"):
        raise ValueError("Gateway alias differs from the pinned model")
    runtime_url = environment.get("RUNTIME_URL", "")
    if runtime_url != "http://runtime:8000":
        raise ValueError("Gateway runtime URL must use the private runtime service")
    runtime = environment.get("RUNTIME_VERSION", "")
    if not runtime:
        raise ValueError("Gateway runtime version is missing")
    return {"token": token, "model": matches[0], "runtime_url": runtime_url, "runtime_version": runtime}


def build_app():
    settings = load_settings(
        os.environ,
        generation_manifest=Path(os.environ.get("GENERATION_MANIFEST_FILE", "/app/models/manifest.yaml")),
    )
    per_consumer = os.environ.get("INFERENCE_MAX_PER_CONSUMER")
    upstream_timeout = os.environ.get("INFERENCE_UPSTREAM_TIMEOUT_S")
    queue = AdmissionController(
        max_running=int(os.environ.get("INFERENCE_MAX_RUNNING", "1")),
        max_waiting=int(os.environ.get("INFERENCE_MAX_WAITING", "1")),
        wait_timeout_s=float(os.environ.get("INFERENCE_WAIT_TIMEOUT_S", "30")),
        max_per_consumer=None if per_consumer is None else int(per_consumer),
    )
    return create_app(
        **settings, queue=queue,
        timeout_s=float(os.environ.get("INFERENCE_DEADLINE_S", "45")),
        upstream_timeout_s=None if upstream_timeout is None else float(upstream_timeout),
        context_limit=int(os.environ.get("INFERENCE_CONTEXT_LIMIT", "4096")),
    )


def main() -> None:
    import uvicorn

    logging.getLogger("cdke.inference.api").setLevel(logging.INFO)
    logging.basicConfig(level=logging.WARNING)
    uvicorn.run(build_app(), host="0.0.0.0", port=8080, access_log=False, workers=1)


if __name__ == "__main__":
    main()
