"""Probe real CKAN gap resolution and PostgreSQL state using development only."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import psycopg

from cdke.corpus.ckan import CkanClient
from cdke.corpus.enrichment import enrich_gap
from cdke.corpus.gaps import PostgresGapStore


ROOT = Path("/repo")


def main() -> int:
    seal = json.loads((ROOT / "evaluation/datasets/seal.json").read_text(encoding="utf-8"))
    development_bytes = (ROOT / "evaluation/datasets/development.json").read_bytes()
    development_sha = hashlib.sha256(development_bytes).hexdigest()
    if development_sha != seal["files_sha256"]["development.json"]:
        raise RuntimeError("Development questions differ from the seal")
    development = json.loads(development_bytes)
    question = next(row for row in development if row["answerable"])
    source_name = parse_qs(urlparse(question["source_url"]).query)["id"][0]
    catalog = json.loads((ROOT / "evaluation/datasets/catalog.json").read_text(encoding="utf-8"))
    if source_name not in {row["name"] for row in catalog}:
        raise RuntimeError("Development source is absent from the frozen catalog")
    password = Path("/run/secrets/postgres_password").read_text(encoding="utf-8").strip()
    with psycopg.connect(host="cdke-local-db-1", dbname="cdke", user="cdke",
                         password=password, connect_timeout=10, autocommit=True) as connection:
        store = PostgresGapStore(connection)
        source = CkanClient(catalog)
        inputs = {"question": question["question"], "source_name": source_name,
                  "source_field": question["source_field"], "corpus_version": "v0",
                  "source_client": source, "gap_store": store}
        resolved = enrich_gap(**inputs)
        repeated = enrich_gap(**inputs)
        if resolved["outcome"] not in {"resolved", "already_resolved"} or repeated["outcome"] != "already_resolved":
            raise RuntimeError("Development gap did not resolve idempotently")
        version = "v0-gap-" + hashlib.sha256(" ".join(question["question"].casefold().split()).encode()).hexdigest()[:12]
        row = connection.execute("SELECT status,source_id,evidence_hash FROM knowledge_gaps WHERE id=%s",
                                 (resolved["gap_id"],)).fetchone()
        count = connection.execute("SELECT count(*) FROM corpus_records WHERE corpus_version=%s",
                                   (version,)).fetchone()[0]
        if row[0] != "resolved" or row[1] != question["source_id"] or count != 1:
            raise RuntimeError("Resolved gap or bounded corpus delta differs from source")

        absent_inputs = {**inputs, "question": "DEI-7 development absent source probe 2026-11-26",
                         "source_name": "no-such-frozen-catalog-entry-2026"}
        absent = enrich_gap(**absent_inputs)
        absent_again = enrich_gap(**absent_inputs)
        if absent["outcome"] not in {"abstained", "already_abstained"} or absent_again["outcome"] != "already_abstained":
            raise RuntimeError("Absent authorized source did not abstain idempotently")

        def synthetic_timeout(_url: str, _timeout_s: float) -> bytes:
            raise TimeoutError("synthetic CKAN outage")

        outage_inputs = {**inputs, "question": "DEI-7 development CKAN outage probe 2026-11-26",
                         "source_client": CkanClient(catalog, fetch_bytes=synthetic_timeout)}
        outage = enrich_gap(**outage_inputs)
        outage_status = connection.execute("SELECT status FROM knowledge_gaps WHERE id=%s",
                                           (outage["gap_id"],)).fetchone()[0]
        failure_events = connection.execute(
            "SELECT count(*) FROM request_events WHERE question_hash=(SELECT question_hash FROM knowledge_gaps WHERE id=%s) "
            "AND outcome='source_failure' AND error_type='ckan_unavailable'",
            (outage["gap_id"],),
        ).fetchone()[0]
        if outage["outcome"] != "source_failure" or outage_status != "open" or failure_events < 1:
            raise RuntimeError("CKAN outage was mixed with a resolved/abstained gap")
    report = {
        "observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
        "development_sha256": development_sha, "live_ckan_read": True,
        "resolved_status": row[0], "resolved_source_id": row[1],
        "resolved_evidence_hash": row[2], "bounded_delta_version": version,
        "delta_records": count, "repeat_outcome": repeated["outcome"],
        "absent_outcome": absent["outcome"], "absent_repeat_outcome": absent_again["outcome"],
        "outage_outcome": outage["outcome"], "outage_gap_status": outage_status,
        "source_failure_events": failure_events,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
