"""Prepare verified CKAN corpus records for PostgreSQL COPY."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


FIELDS = ("id", "corpus_version", "source_id", "source_url", "source_hash",
          "content_hash", "content", "metadata")


def build_copy_csv(index_file, manifest, output_csv):
    index_file = Path(index_file)
    output_csv = Path(output_csv)
    data = index_file.read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest["index_sha256"]:
        raise ValueError("Corpus index hash mismatch")
    rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    if len(rows) != manifest["record_count"] or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Corpus index count or identities differ from manifest")
    if any(row.get("corpus_version") != manifest["corpus_version"] for row in rows):
        raise ValueError("Corpus index version differs from manifest")
    if any(not all(field in row for field in FIELDS) or not isinstance(row["metadata"], dict)
           or not row["source_url"].startswith("https://datos.gob.ar/api/3/action/package_show?id=")
           for row in rows):
        raise ValueError("Corpus row is missing required source provenance")
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_csv.with_suffix(output_csv.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        for row in rows:
            writer.writerow([json.dumps(row[field], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                             if field == "metadata" else row[field] for field in FIELDS])
    if output_csv.exists():
        if output_csv.read_bytes() != temporary.read_bytes():
            temporary.unlink()
            raise ValueError("Existing PostgreSQL import CSV differs from verified index")
        temporary.unlink()
    else:
        temporary.replace(output_csv)
    return len(rows)
