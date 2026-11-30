"""Check the mounted model and CUDA identity before starting vLLM."""

import json
import os
from hashlib import sha256
from pathlib import Path
import sys

from fetch_models import verify_complete_model


def verify_profile(model_root: Path, manifest: Path, model_id: str, alias: str,
                   expected_manifest_digest: str | None = None) -> None:
    data = manifest.read_bytes()
    if expected_manifest_digest is not None and sha256(data).hexdigest() != expected_manifest_digest:
        raise ValueError("Runtime manifest digest differs from the pinned gateway manifest")
    records = json.loads(data)["models"]
    selected = [record for record in records if record.get("id") == model_id]
    if len(selected) != 1 or selected[0].get("served_model_name") != alias:
        raise ValueError("Runtime alias differs from the pinned model")
    verify_complete_model(selected[0], model_root)


def main() -> None:
    from importlib.metadata import version
    import torch

    arguments = sys.argv[1:]
    if not arguments or arguments[0] != "/model":
        raise SystemExit("Runtime must use the read-only model mount")
    alias = arguments[arguments.index("--served-model-name") + 1]
    if torch.cuda.device_count() != 1 or torch.cuda.get_device_name(0) != "NVIDIA GeForce RTX 5090":
        raise SystemExit("The runtime requires one visible CUDA device, the RTX 5090")
    if (version("vllm"), torch.__version__, torch.version.cuda) != ("0.32.0", "2.13.0+cu130", "13.0"):
        raise SystemExit("Runtime versions differ from the lock")
    verify_profile(Path("/model"), Path("/opt/cdke/manifest.yaml"), os.environ["MODEL_ID"], alias,
                   os.environ["MODEL_MANIFEST_SHA256"])
    print("Complete mounted model profile verified against the pinned manifest", flush=True)
    os.execvp("vllm", ["vllm", "serve", *arguments])


if __name__ == "__main__":
    main()
