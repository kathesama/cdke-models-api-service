"""One-pass CDKE query and enrichment flow."""

from __future__ import annotations

from cdke.retrieval.citations import verify_citations
from cdke.retrieval.sufficiency import decide_sufficiency


class BackendUnavailable(RuntimeError):
    """An external source or inference dependency is unavailable."""


def run_flow(question, *, corpus_version, model, request_id, retriever, threshold,
             enrich, index_delta, generate, allow_enrichment=True, telemetry=None):
    def emit(event, **fields):
        if telemetry is not None:
            telemetry.emit(event, request_id=request_id, model=model,
                           corpus_version=corpus_version, **fields)

    emit("retrieval_started")
    candidates = retriever.search(question, corpus_version=corpus_version, limit=20)
    decision = decide_sufficiency(question, candidates, corpus_version=corpus_version,
                                  threshold=threshold)
    emit("retrieval_completed", outcome=decision["status"])
    gap_id = None
    delta_version = None
    if decision["status"] == "insufficient_evidence":
        if not allow_enrichment:
            emit("response_abstained", outcome="frozen_corpus_insufficient")
            return {"request_id": request_id, "outcome": "abstained", "answer": None,
                    "citations": [], "gap_id": None, "corpus_version": corpus_version,
                    "model": model, "degraded": False}
        gap = enrich(question=question, corpus_version=corpus_version)
        gap_id = gap.get("gap_id")
        if gap_id:
            emit("gap_opened")
        emit("enrichment_completed", outcome=gap["outcome"])
        if gap["outcome"] == "source_failure":
            emit("backend_failure", error_type="SourceUnavailable")
            raise BackendUnavailable("Authorized source unavailable")
        if gap["outcome"] in {"abstained", "already_abstained"}:
            emit("response_abstained", outcome="source_absent_or_field_missing")
            return {"request_id": request_id, "outcome": "abstained", "answer": None,
                    "citations": [], "gap_id": gap_id, "corpus_version": corpus_version,
                    "model": model, "degraded": False}
        if gap["outcome"] not in {"resolved", "already_resolved"}:
            raise ValueError("Unrecognized enrichment result")
        delta_version = gap["corpus_version"]
        index_delta(delta_version)
        emit("retrieval_started")
        candidates = retriever.search(question, corpus_version=corpus_version,
                                      delta_version=delta_version, limit=20)
        decision = decide_sufficiency(question, candidates, corpus_version=corpus_version,
                                      delta_version=delta_version, threshold=threshold)
        emit("retrieval_completed", outcome=decision["status"])
        if decision["status"] == "insufficient_evidence":
            emit("response_unresolved_gap", outcome="insufficient_evidence")
            return {"request_id": request_id, "outcome": "unresolved_gap", "answer": None,
                    "citations": [], "gap_id": gap_id, "corpus_version": delta_version,
                    "model": model, "degraded": False}
    evidence = next(row for row in candidates if row["id"] == decision["record_id"])
    answer = generate(question=question, evidence=evidence, model=model, request_id=request_id)
    citation = {key: evidence[key] for key in
                ("id", "source_id", "source_url", "source_hash", "corpus_version")}
    citation.update(marker="[1]", quote=evidence["content"])
    verify_citations(answer, [citation], candidates, corpus_version=evidence["corpus_version"])
    emit("response_answered", outcome="answered")
    return {"request_id": request_id, "outcome": "answered", "answer": answer,
            "citations": [citation], "gap_id": gap_id,
            "corpus_version": delta_version or corpus_version,
            "model": model, "degraded": False}
