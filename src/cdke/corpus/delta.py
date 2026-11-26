"""Embed a bounded, resolved gap delta for one retrieval reevaluation."""

from __future__ import annotations

import re

from cdke.retrieval.embeddings import build_update_batch


def index_gap_delta(connection, delta_version, profile):
    if not re.fullmatch(r"v[01]-gap-[0-9a-f]{12}", delta_version):
        raise ValueError("Invalid gap delta version")
    rows = connection.execute(
        "SELECT id,content,embedding IS NOT NULL FROM corpus_records "
        "WHERE corpus_version=%s LIMIT 2", (delta_version,),
    ).fetchall()
    if len(rows) != 1:
        raise RuntimeError("Gap delta must contain exactly one retained record")
    record_id, content, embedded = rows[0]
    if embedded:
        return 0
    vector = build_update_batch([(record_id, content)], profile)[0][1]
    with connection.transaction():
        connection.execute(
            "UPDATE corpus_records SET embedding=%s::vector "
            "WHERE corpus_version=%s AND id=%s AND embedding IS NULL",
            (vector, delta_version, record_id),
        )
    return 1
