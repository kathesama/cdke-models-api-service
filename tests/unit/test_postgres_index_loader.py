"""DEI-7: PostgreSQL loader validates the index before any database write."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.corpus.postgres import build_copy_csv


ROW = {"id": "record-1", "corpus_version": "v0", "source_id": "source-1",
       "source_url": "https://datos.gob.ar/api/3/action/package_show?id=source-1",
       "source_hash": "a" * 64, "content_hash": "b" * 64,
       "content": "Dataset: título, público\nDescripción: abierta", "metadata": {"license_id": "CC BY 4.0"}}


def setup(tmp_path: Path) -> tuple[Path, dict[str, object]]:
    index = tmp_path / "v0.jsonl"
    index.write_text(json.dumps(ROW, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {"corpus_version": "v0", "record_count": 1,
                "index_sha256": hashlib.sha256(index.read_bytes()).hexdigest()}
    return index, manifest


def test_csv_preserves_unicode_newlines_and_json_metadata(tmp_path: Path) -> None:
    index, manifest = setup(tmp_path)
    output = tmp_path / "v0.csv"
    assert build_copy_csv(index, manifest, output) == 1
    with output.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.reader(stream))
    assert len(rows) == 1
    assert rows[0][0] == ROW["id"]
    assert rows[0][6] == ROW["content"]
    assert json.loads(rows[0][7]) == ROW["metadata"]
    assert build_copy_csv(index, manifest, output) == 1


def test_tamper_or_wrong_version_blocks_database_import(tmp_path: Path) -> None:
    index, manifest = setup(tmp_path)
    index.write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="hash"):
        build_copy_csv(index, manifest, tmp_path / "out.csv")
    index, manifest = setup(tmp_path)
    manifest["corpus_version"] = "v1"
    with pytest.raises(ValueError, match="version"):
        build_copy_csv(index, manifest, tmp_path / "out.csv")
