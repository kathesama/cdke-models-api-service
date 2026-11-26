"""Wire the local CDKE application to pinned models and external state."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import psycopg

from cdke.api.main import create_app
from cdke.corpus.ckan import CkanClient
from cdke.corpus.delta import index_gap_delta
from cdke.corpus.enrichment import enrich_gap
from cdke.corpus.gaps import PostgresGapStore
from cdke.corpus.index import _normalize
from cdke.gateway.client import GatewayClient, GatewayQueueFull, GatewayQueueTimeout, InvalidModelOutput
from cdke.inference.embeddings import E5Encoder, EmbeddingProfile
from cdke.orchestration.flow import BackendUnavailable, run_flow
from cdke.orchestration.source import unambiguous_title_lookup
from cdke.retrieval.citations import CitationError
from cdke.retrieval.hybrid import PostgresHybridRetriever, RetrievalUnavailable
from cdke.retrieval.sufficiency import extract_field, extract_target
from cdke.telemetry import JsonlSink, RequestTelemetry


ROOT = Path("/app")


def build_app():
    models = json.loads((ROOT / "models/manifest.yaml").read_text(encoding="utf-8"))["models"]
    model_by_alias = {row["served_model_name"]: row for row in models}
    if set(model_by_alias) != {"qwen3-14b-awq", "gemma-3-12b-gptq-4b-128g"}:
        raise ValueError("Application model manifest differs from pinned pair")
    embedding_model = json.loads((ROOT / "models/embedding-manifest.yaml").read_text(
        encoding="utf-8"))["models"][0]
    embedding_profile = EmbeddingProfile(embedding_model, device="cpu", encode=E5Encoder(
        Path("/models/embeddings"), embedding_model, device="cpu"))
    catalog = json.loads((ROOT / "evaluation/catalog.json").read_text(encoding="utf-8"))
    source_client = CkanClient(catalog)
    names = unambiguous_title_lookup(catalog)
    policy = json.loads((ROOT / "evaluation/sufficiency-policy.json").read_text(encoding="utf-8"))
    if (policy["embedding_model_id"] != embedding_model["id"] or
            policy["embedding_revision"] != embedding_model["revision"]):
        raise ValueError("Sufficiency policy and E5 profile differ")
    gateway_token = Path(os.environ["GATEWAY_TOKEN_FILE"]).read_text(encoding="utf-8").strip()
    db_password = Path(os.environ["POSTGRES_PASSWORD_FILE"]).read_text(encoding="utf-8").strip()
    gateway = GatewayClient(os.environ.get("GATEWAY_URL", "http://gateway:8080"), gateway_token,
                            model_by_alias, prompt=(ROOT / "prompts/answer-v1.txt").read_text(
                                encoding="utf-8"))
    local_log = JsonlSink(os.environ["CDKE_LOG_FILE"]) if os.environ.get("CDKE_LOG_FILE") else None

    def emit_log(line):
        print(line, flush=True)
        if local_log is not None:
            try:
                local_log(line)
            except OSError:
                print('{"event":"telemetry_file_unavailable"}', flush=True)

    telemetry = RequestTelemetry(sink=emit_log)

    def predict(*, question, corpus_version, model, request_id, evaluation_mode):
        with psycopg.connect(host=os.environ.get("POSTGRES_HOST", "db"), dbname="cdke",
                             user="cdke", password=db_password, connect_timeout=5,
                             autocommit=True) as connection:
            retriever = PostgresHybridRetriever(connection, embedding_profile)
            gap_store = PostgresGapStore(connection)

            def enrich(*, question, corpus_version):
                target, field = extract_target(question), extract_field(question)
                if not target or not field:
                    normalized_question = _normalize(question).casefold()
                    question_hash = hashlib.sha256(normalized_question.encode("utf-8")).hexdigest()
                    gap = gap_store.ensure_gap(question_hash, corpus_version)
                    gap_store.abstain(gap["id"])
                    return {"outcome": "abstained", "gap_id": gap["id"]}
                source_name = names.get(target, target)
                return enrich_gap(question=question, source_name=source_name,
                                  source_field=field, corpus_version=corpus_version,
                                  source_client=source_client, gap_store=gap_store)

            question_hash = hashlib.sha256(_normalize(question).casefold().encode("utf-8")).hexdigest()
            try:
                result = run_flow(question, corpus_version=corpus_version, model=model,
                                  request_id=request_id, retriever=retriever,
                                  threshold=policy["similarity_threshold"], enrich=enrich,
                                  index_delta=lambda version: index_gap_delta(connection, version, embedding_profile),
                                  generate=gateway.generate, allow_enrichment=not evaluation_mode,
                                  telemetry=telemetry)
            except (BackendUnavailable, RetrievalUnavailable, InvalidModelOutput, CitationError,
                    GatewayQueueFull, GatewayQueueTimeout) as exc:
                outcome = ("invalid_model_output" if isinstance(exc, (InvalidModelOutput, CitationError))
                           else "overloaded" if isinstance(exc, (GatewayQueueFull, GatewayQueueTimeout))
                           else "infrastructure_failure")
                try:
                    connection.execute(
                        "INSERT INTO request_events "
                        "(request_id,question_hash,corpus_version,inference_profile,outcome,error_type) "
                        "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (request_id) DO NOTHING",
                        (request_id, question_hash, corpus_version, model, outcome, type(exc).__name__),
                    )
                except psycopg.Error:
                    pass  # Preserve the original dependency failure if PostgreSQL is unavailable.
                raise
            connection.execute(
                "INSERT INTO request_events (request_id,question_hash,corpus_version,inference_profile,outcome) "
                "VALUES (%s,%s,%s,%s,%s) ON CONFLICT (request_id) DO NOTHING",
                (request_id, question_hash, corpus_version, model, result["outcome"]),
            )
            return result

    def open_gap_count():
        with psycopg.connect(host=os.environ.get("POSTGRES_HOST", "db"), dbname="cdke",
                             user="cdke", password=db_password, connect_timeout=5) as connection:
            return connection.execute("SELECT count(*) FROM knowledge_gaps WHERE status='open'").fetchone()[0]

    return create_app(predict, telemetry=telemetry, open_gap_count=open_gap_count,
                      max_inflight=int(os.environ.get("API_MAX_INFLIGHT", "8")))


def main() -> None:
    import uvicorn

    uvicorn.run(build_app(), host="0.0.0.0", port=8081, access_log=False)


if __name__ == "__main__":
    main()
