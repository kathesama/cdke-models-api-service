"""pgvector plus PostgreSQL text search fused by reciprocal rank."""

from __future__ import annotations

import re

import psycopg

from cdke.retrieval.embeddings import PINNED_MODEL_ID, PINNED_REVISION


class RetrievalUnavailable(RuntimeError):
    """The retrieval store failed; this is not insufficient evidence."""


def fuse_rankings(vector_rows, text_rows, *, limit=5, rrf_k=60):
    if limit < 1 or rrf_k < 1:
        raise ValueError("Invalid retrieval rank bounds")
    merged = {}
    for kind, rows in (("vector", vector_rows), ("text", text_rows)):
        for rank, row in enumerate(rows, 1):
            record_id = row["id"]
            candidate = merged.get(record_id)
            if candidate is None:
                candidate = {key: row[key] for key in
                             ("id", "source_id", "source_url", "source_hash", "corpus_version", "content", "metadata")}
                candidate.update(vector_rank=None, text_rank=None, vector_score=None,
                                 text_score=None, rrf_score=0.0)
                merged[record_id] = candidate
            elif any(candidate[key] != row[key] for key in
                     ("source_id", "source_url", "source_hash", "corpus_version")):
                raise ValueError("Rankings disagree on source provenance")
            candidate[f"{kind}_rank"] = rank
            candidate[f"{kind}_score"] = row[f"{kind}_score"]
            candidate["rrf_score"] += 1.0 / (rrf_k + rank)
    return sorted(merged.values(), key=lambda row: (-row["rrf_score"], row["id"]))[:limit]


def _as_dicts(result, columns):
    rows = result.fetchall()
    return [row if isinstance(row, dict) else dict(zip(columns, row, strict=True)) for row in rows]


class PostgresHybridRetriever:
    def __init__(self, connection, profile):
        self.connection = connection
        self.profile = profile

    def search(self, question, *, corpus_version, limit=5, delta_version=None):
        if corpus_version not in {"v0", "v1"} or not 1 <= limit <= 20:
            raise ValueError("Unsupported corpus version or result limit")
        if delta_version is not None and not re.fullmatch(
                re.escape(corpus_version) + r"-gap-[0-9a-f]{12}", delta_version):
            raise ValueError("Delta version does not belong to requested parent")
        if (self.profile.model["id"] != PINNED_MODEL_ID or
                self.profile.model["revision"] != PINNED_REVISION):
            raise ValueError("Query profile differs from pinned E5-small")
        query = self.profile.embed([question], input_type="query")["data"][0]["embedding"]
        vector = "[" + ",".join(str(value) for value in query) + "]"
        candidate_limit = min(limit * 4, 80)
        common = "id,source_id,source_url,source_hash,corpus_version,content,metadata"
        version_where = "corpus_version=%s" if delta_version is None else "corpus_version IN (%s,%s)"
        versions = (corpus_version,) if delta_version is None else (corpus_version, delta_version)
        try:
            vector_result = self.connection.execute(
                f"SELECT {common}, 1-(embedding <=> %s::vector) AS vector_score "
                f"FROM corpus_records WHERE {version_where} AND embedding IS NOT NULL "
                "ORDER BY embedding <=> %s::vector, id LIMIT %s",
                (vector, *versions, vector, candidate_limit),
            )
            vector_rows = _as_dicts(vector_result, (
                "id", "source_id", "source_url", "source_hash", "corpus_version",
                "content", "metadata", "vector_score"))
            text_result = self.connection.execute(
                f"SELECT {common}, ts_rank_cd(lexical, websearch_to_tsquery('spanish', %s)) AS text_score "
                f"FROM corpus_records WHERE {version_where} "
                "AND lexical @@ websearch_to_tsquery('spanish', %s) "
                "ORDER BY text_score DESC, id LIMIT %s",
                (question, *versions, question, candidate_limit),
            )
            text_rows = _as_dicts(text_result, (
                "id", "source_id", "source_url", "source_hash", "corpus_version",
                "content", "metadata", "text_score"))
        except (psycopg.Error, OSError) as exc:
            raise RetrievalUnavailable("PostgreSQL retrieval failed") from exc
        return fuse_rankings(vector_rows, text_rows, limit=limit)
