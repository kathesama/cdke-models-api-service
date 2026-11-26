"""Calibrate the conservative evidence gate on sealed development items only."""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import psycopg

from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.retrieval.hybrid import PostgresHybridRetriever
from cdke.retrieval.sufficiency import decide_sufficiency


ROOT = Path("/repo")


def main() -> None:
    dev_path = ROOT / "evaluation/datasets/development.json"
    dev_bytes = dev_path.read_bytes()
    questions = json.loads(dev_bytes)
    if len(questions) != 24 or sum(not row["answerable"] for row in questions) != 8:
        raise RuntimeError("Development split differs from sealed 24/8 protocol")
    model = json.loads((ROOT / "models/embedding-manifest.yaml").read_text())["models"][0]
    profile = EmbeddingProfile(model, device="cpu", encode=E5Encoder(
        Path("/models/multilingual-e5-small"), model, device="cpu"))
    password = Path("/run/secrets/postgres_password").read_text(encoding="utf-8").strip()
    observations = []
    with psycopg.connect(host="cdke-local-db-1", dbname="cdke", user="cdke",
                         password=password, connect_timeout=10) as connection:
        retriever = PostgresHybridRetriever(connection, profile)
        for item in questions:
            for version in ("v0", "v1"):
                candidates = retriever.search(item["question"], corpus_version=version, limit=20)
                decision = decide_sufficiency(item["question"], candidates,
                                              corpus_version=version, threshold=0)
                observed = decision["status"] == "sufficient"
                if observed and decision["source_id"] != item.get("source_id"):
                    raise RuntimeError("Sufficiency accepted a different source")
                observations.append({"query_id": item["id"], "answerable": item["answerable"],
                                     "corpus_version": version, "supported": observed,
                                     "score": decision.get("vector_score"),
                                     "reason": decision.get("reason")})
    positives = [row["score"] for row in observations if row["corpus_version"] == "v1"
                 and row["answerable"] and row["supported"]]
    if len(positives) != 16 or any(row["supported"] for row in observations
                                    if not row["answerable"]):
        raise RuntimeError("Development pilot lacks full positive/negative evidence separation")
    threshold = math.floor((min(positives) - 0.01) * 1000) / 1000
    if not 0 <= threshold <= 1:
        raise RuntimeError("Invalid calibrated threshold")
    policy = {"decision": "exact_title_and_labeled_field_and_cosine",
              "similarity_threshold": threshold, "retrieval_limit": 20,
              "development_sha256": hashlib.sha256(dev_bytes).hexdigest(),
              "embedding_model_id": model["id"], "embedding_revision": model["revision"],
              "negative_count": 8, "positive_count": 16}
    report = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "policy": policy, "min_supported_similarity": min(positives),
              "max_supported_similarity": max(positives), "observations": observations}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
