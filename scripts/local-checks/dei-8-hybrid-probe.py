"""Exercise pinned E5 and PostgreSQL hybrid retrieval against development questions."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import psycopg

from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.retrieval.hybrid import PostgresHybridRetriever


ROOT = Path("/repo")


def main() -> None:
    model = json.loads((ROOT / "models/embedding-manifest.yaml").read_text())["models"][0]
    profile = EmbeddingProfile(model, device="cpu", encode=E5Encoder(
        Path("/models/multilingual-e5-small"), model, device="cpu"))
    dev = json.loads((ROOT / "evaluation/datasets/development.json").read_text())
    selected = [next(item for item in dev if item["id"] == key) for key in ("D01", "D02", "D03")]
    password = Path("/run/secrets/postgres_password").read_text(encoding="utf-8").strip()
    results = []
    with psycopg.connect(host="cdke-local-db-1", dbname="cdke", user="cdke",
                         password=password, connect_timeout=10) as connection:
        retriever = PostgresHybridRetriever(connection, profile)
        for item in selected:
            for version in ("v0", "v1"):
                candidates = retriever.search(item["question"], corpus_version=version, limit=20)
                if not candidates or any(row["corpus_version"] != version or not row["source_id"]
                                         or not row["source_hash"] or not row["source_url"]
                                         for row in candidates):
                    raise RuntimeError("Hybrid retrieval failed provenance or version check")
                results.append({"query_id": item["id"], "corpus_version": version,
                                "candidate_count": len(candidates),
                                "expected_source_rank": next((rank for rank, row in enumerate(candidates, 1)
                                                              if row["source_id"] == item["source_id"]), None),
                                "top": [{"record_id": row["id"], "source_id": row["source_id"],
                                         "vector_rank": row["vector_rank"], "text_rank": row["text_rank"],
                                         "vector_score": row["vector_score"], "text_score": row["text_score"],
                                         "rrf_score": row["rrf_score"]} for row in candidates[:3]]})
    print(json.dumps({"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
                      "model_id": model["id"], "revision": model["revision"],
                      "results": results}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
