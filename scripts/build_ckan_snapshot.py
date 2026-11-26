"""Build a bounded read-only CKAN metadata snapshot from the sealed catalog."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cdke.corpus.ckan import CkanClient
from cdke.corpus.snapshot import build_snapshot


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-id", required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    catalog_bytes = (ROOT / "evaluation" / "datasets" / "catalog.json").read_bytes()
    seal = json.loads((ROOT / "evaluation" / "datasets" / "seal.json").read_text(encoding="utf-8"))
    if hashlib.sha256(catalog_bytes).hexdigest() != seal["files_sha256"]["catalog.json"]:
        raise RuntimeError("Frozen catalog hash differs from DEI-36 seal")
    catalog = json.loads(catalog_bytes)
    if len(catalog) != seal["catalog_count"]:
        raise RuntimeError("Frozen catalog count differs from DEI-36 seal")
    manifest = build_snapshot(catalog_bytes, CkanClient(catalog), root=args.root,
                              snapshot_id=args.snapshot_id, workers=args.workers)
    print(json.dumps({key: manifest[key] for key in
                      ("snapshot_id", "catalog_count", "source_count", "eligible_count", "failure_count", "complete")},
                     sort_keys=True))
    if not manifest["complete"]:
        raise RuntimeError("CKAN snapshot has source failures; retained external manifest is incomplete")
    source_manifest = args.root / args.snapshot_id / "manifest.json"
    repository_manifest = ROOT / "corpus" / "manifests" / f"{args.snapshot_id}.json"
    if repository_manifest.exists() and repository_manifest.read_bytes() != source_manifest.read_bytes():
        raise RuntimeError("Repository snapshot manifest differs from the retained source snapshot")
    repository_manifest.write_bytes(source_manifest.read_bytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
