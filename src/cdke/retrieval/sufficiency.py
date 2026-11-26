"""Conservative, model-independent sufficiency for Portal metadata questions."""

from __future__ import annotations

import re
import unicodedata

from cdke.corpus.index import FIELD_LABELS


def _normalized(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def extract_target(question: str) -> str | None:
    """Require one explicitly named dataset; never infer an absent source."""
    titles = re.findall(r'["“]([^"”]+)["”]', question)
    return _normalized(titles[0]) if len(titles) == 1 and titles[0].strip() else None


def extract_field(question: str) -> str | None:
    text = _normalized(question)
    hints = {
        "dataset_publisher_name": ("publishes", "publisher", "publica", "publicador"),
        "dataset_accrualPeriodicity": ("periodicity", "frecuencia", "periodicidad"),
        "license_title": ("license", "licencia"),
    }
    matches = [field for field, words in hints.items() if any(word in text for word in words)]
    return matches[0] if len(matches) == 1 else None


def decide_sufficiency(question: str, candidates: list[dict], *, corpus_version: str,
                       threshold: float, delta_version: str | None = None) -> dict:
    """Gate the supplied retrieval results; let operational exceptions propagate."""
    if corpus_version not in {"v0", "v1"} or not 0 <= threshold <= 1:
        raise ValueError("Invalid corpus version or similarity threshold")
    if delta_version is not None and not re.fullmatch(
            re.escape(corpus_version) + r"-gap-[0-9a-f]{12}", delta_version):
        raise ValueError("Delta version differs from requested version")
    allowed_versions = {corpus_version} if delta_version is None else {corpus_version, delta_version}
    if any(row.get("corpus_version") not in allowed_versions for row in candidates):
        raise ValueError("Candidate corpus version differs from requested version")
    target, field = extract_target(question), extract_field(question)
    if not target or not field:
        return {"status": "insufficient_evidence", "reason": "unresolved_question_target"}
    label = FIELD_LABELS[field] + ":"
    for row in candidates:
        if (_normalized(row["metadata"].get("title", "")) == target
                and label in row["content"]
                and row.get("vector_score") is not None
                and row["vector_score"] >= threshold):
            return {"status": "sufficient", "source_id": row["source_id"],
                    "record_id": row["id"], "corpus_version": row["corpus_version"],
                    "field": field, "vector_score": row["vector_score"]}
    return {"status": "insufficient_evidence", "reason": "no_supported_field_evidence"}
