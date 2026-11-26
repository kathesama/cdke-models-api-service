"""Populate local v0/v1 pgvector columns with the pinned E5 passage profile."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg
import torch

from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.retrieval.embeddings import build_update_batch


ROOT = Path("/repo")


def main() -> int:
    started = time.perf_counter()
    manifest_path = ROOT / "models/embedding-manifest.yaml"
    manifest_bytes = manifest_path.read_bytes()
    model = json.loads(manifest_bytes)["models"][0]
    gpu = torch.cuda.get_device_name(torch.cuda.current_device())
    if "RTX 5090" not in gpu:
        raise RuntimeError("Embedding index did not select the RTX 5090")
    encoder = E5Encoder(Path("/models/embeddings"), model, device="cuda")
    profile = EmbeddingProfile(model, device="cuda", encode=encoder)
    password = Path("/run/secrets/postgres_password").read_text(encoding="utf-8").strip()
    counts = {}
    with psycopg.connect(host="cdke-local-db-1", dbname="cdke", user="cdke",
                         password=password, connect_timeout=10, autocommit=True) as connection:
        for version in ("v0", "v1"):
            rows = connection.execute(
                "SELECT id, content FROM corpus_records WHERE corpus_version=%s AND embedding IS NULL ORDER BY id",
                (version,),
            ).fetchall()
            for offset in range(0, len(rows), 32):
                updates = build_update_batch(rows[offset:offset + 32], profile)
                with connection.transaction():
                    with connection.cursor() as cursor:
                        cursor.executemany(
                            "UPDATE corpus_records SET embedding=%s::vector WHERE id=%s AND embedding IS NULL",
                            [(vector, record_id) for record_id, vector in updates],
                        )
            total, populated, bad_dimensions = connection.execute(
                "SELECT count(*), count(embedding), "
                "count(*) FILTER (WHERE embedding IS NOT NULL AND vector_dims(embedding)<>384) "
                "FROM corpus_records WHERE corpus_version=%s",
                (version,),
            ).fetchone()
            if total < 1 or total != populated or bad_dimensions:
                raise RuntimeError(f"Incomplete E5 embedding index for {version}")
            counts[version] = {"records": total, "embedded": populated, "newly_embedded": len(rows)}
        sample = connection.execute(
            "SELECT embedding::text FROM corpus_records WHERE corpus_version='v0' ORDER BY id LIMIT 1"
        ).fetchone()[0]
    values = [float(item) for item in sample.strip("[]").split(",")]
    norm = sum(value * value for value in values) ** 0.5
    if len(values) != 384 or abs(norm - 1.0) > 1e-4:
        raise RuntimeError("Stored E5 vector is not 384-dimensional and normalized")
    report = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "model_id": model["id"], "revision": model["revision"],
              "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
              "weight_sha256": model["files"]["model.safetensors"]["sha256"],
              "device": "cuda", "gpu": gpu, "counts": counts,
              "sample_dimensions": len(values), "sample_norm": norm,
              "elapsed_s": round(time.perf_counter() - started, 3)}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
