"""Record a real, offline CPU or RTX 5090 probe of the pinned E5 profile."""

from __future__ import annotations

import hashlib
import argparse
import json
import math
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "src"))

from cdke.inference.embeddings import E5Encoder, EmbeddingProfile


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = parser.parse_args()
    manifest_path = REPOSITORY / "models" / "embedding-manifest.yaml"
    manifest_bytes = manifest_path.read_bytes()
    record = json.loads(manifest_bytes)["models"][0]
    model_folder = Path("D:/models/diplomado") / record["folder"]
    encoder = E5Encoder(model_folder, record, device=args.device)
    profile = EmbeddingProfile(record, device=args.device, encode=encoder)
    query = profile.embed(["datos abiertos"], input_type="query")["data"][0]["embedding"]
    passage = profile.embed(["Portal de datos abiertos"], input_type="passage")["data"][0]["embedding"]
    query_norm = math.sqrt(sum(value * value for value in query))
    passage_norm = math.sqrt(sum(value * value for value in passage))
    if len(query) != record["dimensions"] or abs(query_norm - 1) > 1e-5 or abs(passage_norm - 1) > 1e-5:
        raise RuntimeError("E5 dimensions or normalization differ from the pinned profile")
    report = {
        "observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
        "model_id": record["id"], "revision": record["revision"],
        "weight_sha256": record["files"]["model.safetensors"]["sha256"],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "device": args.device, "dimensions": len(query),
        "query_norm": query_norm, "passage_norm": passage_norm,
        "query_passage_cosine": sum(a * b for a, b in zip(query, passage)),
        "torch": version("torch"), "transformers": version("transformers"),
        "local_files_only": True, "weight_integrity_checked": True,
    }
    if args.device == "cuda":
        import torch
        gpu = torch.cuda.get_device_name(torch.cuda.current_device())
        if "RTX 5090" not in gpu:
            raise RuntimeError("CUDA embedding probe did not select the RTX 5090")
        report["gpu"] = gpu
    output = REPOSITORY / "docs" / "sdd" / "changes" / "DEI-2" / f"DEI-5-e5-{args.device}-probe.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("model_id", "dimensions", "device", "query_norm", "passage_norm")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
