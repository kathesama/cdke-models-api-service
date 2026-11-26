"""Transactional PostgreSQL persistence for bounded CKAN knowledge gaps."""

from __future__ import annotations

import hashlib
import uuid

from psycopg.types.json import Jsonb


class PostgresGapStore:
    def __init__(self, connection):
        self.connection = connection

    def ensure_gap(self, question_hash: str, corpus_version: str) -> dict[str, object]:
        lock_key = int.from_bytes(hashlib.sha256(
            f"{question_hash}\n{corpus_version}".encode("ascii")).digest()[:8], "big", signed=True)
        with self.connection.transaction():
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(%s)", (lock_key,))
                cursor.execute(
                    "SELECT id, status, source_id, evidence_hash FROM knowledge_gaps "
                    "WHERE question_hash=%s AND corpus_version=%s ORDER BY created_at, id LIMIT 1",
                    (question_hash, corpus_version),
                )
                row = cursor.fetchone()
                if row is None:
                    cursor.execute(
                        "INSERT INTO knowledge_gaps (question_hash, corpus_version, status) "
                        "VALUES (%s,%s,'open') RETURNING id, status, source_id, evidence_hash",
                        (question_hash, corpus_version),
                    )
                    row = cursor.fetchone()
        return {"id": str(row[0]), "status": row[1],
                "source_id": row[2], "evidence_hash": row[3]}

    def resolve_with_record(self, gap_id: str, record: dict[str, object]) -> None:
        with self.connection.transaction():
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT status FROM knowledge_gaps WHERE id=%s FOR UPDATE", (gap_id,))
                row = cursor.fetchone()
                if row is None or row[0] != "open":
                    raise ValueError("Knowledge gap is no longer open")
                cursor.execute(
                    "INSERT INTO corpus_records "
                    "(id,corpus_version,source_id,source_url,source_hash,content_hash,content,metadata) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING",
                    (record["id"], record["corpus_version"], record["source_id"],
                     record["source_url"], record["source_hash"], record["content_hash"],
                     record["content"], Jsonb(record["metadata"])),
                )
                cursor.execute(
                    "UPDATE knowledge_gaps SET status='resolved',source_id=%s,evidence_hash=%s,"
                    "resolved_at=now() WHERE id=%s",
                    (record["source_id"], record["source_hash"], gap_id),
                )

    def abstain(self, gap_id: str) -> None:
        with self.connection.transaction():
            with self.connection.cursor() as cursor:
                cursor.execute("UPDATE knowledge_gaps SET status='abstained',resolved_at=now() "
                               "WHERE id=%s AND status='open'", (gap_id,))

    def record_source_failure(self, gap_id: str, source_name: str) -> None:
        with self.connection.transaction():
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT question_hash, corpus_version FROM knowledge_gaps WHERE id=%s", (gap_id,))
                gap = cursor.fetchone()
                if gap is None:
                    raise ValueError("Knowledge gap is unavailable")
                cursor.execute(
                    "INSERT INTO request_events "
                    "(request_id,question_hash,corpus_version,inference_profile,outcome,error_type) "
                    "VALUES (%s,%s,%s,%s,'source_failure','ckan_unavailable')",
                    ("ckan-source-failure:" + str(uuid.uuid4()), gap[0], gap[1],
                     "ckan:" + source_name),
                )
