"""Prepare normalized pinned E5 passages for pgvector."""

from __future__ import annotations

from cdke.inference.embeddings import EmbeddingProfile


PINNED_MODEL_ID = "intfloat/multilingual-e5-small"
PINNED_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"


def build_update_batch(records: list[tuple[str, str]], profile: EmbeddingProfile) -> list[tuple[str, str]]:
    if (profile.model["id"] != PINNED_MODEL_ID or profile.model["revision"] != PINNED_REVISION
            or profile.model["dimensions"] != 384):
        raise ValueError("Embedding profile differs from pinned E5-small identity")
    if not records:
        return []
    if len(records) > 32 or len({record_id for record_id, _ in records}) != len(records):
        raise ValueError("Passage batch is too large or has duplicate IDs")
    if any(not record_id or not content.strip() for record_id, content in records):
        raise ValueError("Passage record is incomplete")
    result = profile.embed([content for _, content in records], input_type="passage")
    return [(record_id, "[" + ",".join(str(value) for value in item["embedding"]) + "]")
            for (record_id, _), item in zip(records, result["data"], strict=True)]
