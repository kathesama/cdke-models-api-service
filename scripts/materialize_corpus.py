"""Materialize frozen CKAN corpus v0/v1 from retained external metadata."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cdke.corpus.materialize import materialize_index


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-dir", type=Path, required=True)
    parser.add_argument("--version", choices=("v0", "v1"), required=True)
    args = parser.parse_args()
    source_manifest = ROOT / "corpus" / "manifests" / f"{args.snapshot_dir.name}.json"
    if source_manifest.read_bytes() != (args.snapshot_dir / "manifest.json").read_bytes():
        raise RuntimeError("Repository source manifest differs from external snapshot")
    development = None
    if args.version == "v1":
        development_file = ROOT / "evaluation" / "datasets" / "development.json"
        seal = json.loads((ROOT / "evaluation" / "datasets" / "seal.json").read_text(encoding="utf-8"))
        development_bytes = development_file.read_bytes()
        if hashlib.sha256(development_bytes).hexdigest() != seal["files_sha256"]["development.json"]:
            raise RuntimeError("Development questions differ from sealed DEI-36 split")
        development = json.loads(development_bytes)
        if len(development) != 24 or sum(bool(row["answerable"]) for row in development) != 16:
            raise RuntimeError("Unexpected development question split")
    result = materialize_index(source_manifest_path=source_manifest, snapshot_dir=args.snapshot_dir,
                               corpus_version=args.version, development_questions=development)
    retained = args.snapshot_dir / "indices" / f"{args.version}.manifest.json"
    repository = ROOT / "corpus" / "manifests" / f"{args.version}.json"
    if repository.exists() and repository.read_bytes() != retained.read_bytes():
        raise RuntimeError("Existing repository corpus manifest differs from retained bytes")
    repository.write_bytes(retained.read_bytes())
    print(json.dumps({key: result[key] for key in
                      ("corpus_version", "source_snapshot_id", "eligible_source_count", "record_count",
                       "index_sha256", "enrichment_fields")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
