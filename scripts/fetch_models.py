"""Download and verify pinned local inference artifacts outside the repository."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
from pathlib import Path
from typing import Callable


REPOSITORY = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = REPOSITORY / "models" / "manifest.yaml"


class ModelArtifactError(RuntimeError):
    """A model identity or artifact failed validation."""


def validate_record(record: dict[str, object]) -> None:
    repo_id = record.get("id")
    folder = record.get("folder")
    revision = record.get("revision")
    files = record.get("files")
    if not isinstance(repo_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo_id):
        raise ModelArtifactError("Invalid repository identity")
    if not isinstance(folder, str) or folder in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", folder):
        raise ModelArtifactError("Invalid model folder")
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ModelArtifactError("Model revision must be a full commit SHA")
    if not isinstance(record.get("license"), str) or not record["license"]:
        raise ModelArtifactError("Model license is missing")
    if not isinstance(files, dict) or not files:
        raise ModelArtifactError("No artifact hashes declared")
    for name, expected in files.items():
        if not isinstance(name, str) or name in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            raise ModelArtifactError("Invalid artifact file name")
        if not isinstance(expected, dict) or not re.fullmatch(r"[0-9a-f]{64}", str(expected.get("sha256", ""))):
            raise ModelArtifactError("Invalid artifact digest")
        if not isinstance(expected.get("size"), int) or expected["size"] <= 0:
            raise ModelArtifactError("Invalid artifact size")
    excluded = record.get("exclude_patterns", [])
    if not isinstance(excluded, list) or not all(isinstance(pattern, str) and pattern for pattern in excluded):
        raise ModelArtifactError("Invalid exclusion patterns")
    if any(fnmatch.fnmatchcase(name, pattern) for name in files for pattern in excluded):
        raise ModelArtifactError("Required artifact is excluded")


def verify_files(record: dict[str, object], target: Path) -> dict[str, str]:
    validate_record(record)
    verified: dict[str, str] = {}
    for name, expected in record["files"].items():
        path = target / name
        if not path.is_file() or path.is_symlink() or path.stat().st_size != expected["size"]:
            raise ModelArtifactError(f"Missing or wrong-sized artifact: {name}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected["sha256"]:
            raise ModelArtifactError(f"Artifact hash mismatch: {name}")
        verified[name] = digest.hexdigest()
    return verified


def verify_complete_model(record: dict[str, object], target: Path) -> dict[str, str]:
    validate_record(record)
    for path in target.iterdir():
        if path.name == ".cache" and path.is_dir() and not path.is_symlink():
            continue
        if path.name not in record["files"]:
            raise ModelArtifactError(f"Unexpected model file: {path.name}")
    return verify_files(record, target)


def download_model(
    record: dict[str, object],
    model_root: Path,
    upstream: dict[str, object],
    downloader: Callable[..., object],
) -> dict[str, object]:
    validate_record(record)
    if upstream.get("sha") != record["revision"]:
        raise ModelArtifactError("Upstream revision differs from pinned revision")
    if upstream.get("license") != record["license"] or upstream.get("gated", False):
        raise ModelArtifactError("Upstream license or access state differs from review")
    root = model_root.resolve()
    if root == REPOSITORY or root.is_relative_to(REPOSITORY):
        raise ModelArtifactError("Model store must be outside the repository")
    target = root / record["folder"]
    if not target.resolve().is_relative_to(root):
        raise ModelArtifactError("Model folder escapes model store")
    download_options = {"repo_id": record["id"], "revision": record["revision"], "local_dir": str(target), "max_workers": 2}
    if record.get("exclude_patterns"):
        download_options["ignore_patterns"] = record["exclude_patterns"]
    downloader(**download_options)
    verified = verify_files(record, target)
    return {"model": record["id"], "revision": record["revision"], "files": verified}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Exact model repository ID from the manifest")
    parser.add_argument("--root", required=True, type=Path, help="External model storage root")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--verify-only", action="store_true", help="Verify local pinned files without a Hub request")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    matches = [row for row in manifest["models"] if row.get("id") == args.model]
    if len(matches) != 1:
        raise ModelArtifactError("Model is not uniquely listed in the approved manifest")
    record = matches[0]
    validate_record(record)
    if args.verify_only:
        root = args.root.resolve()
        if root == REPOSITORY or root.is_relative_to(REPOSITORY):
            raise ModelArtifactError("Model store must be outside the repository")
        target = root / record["folder"]
        if not target.resolve().is_relative_to(root):
            raise ModelArtifactError("Model folder escapes model store")
        print(json.dumps({"model": record["id"], "revision": record["revision"], "files": verify_complete_model(record, target)}, sort_keys=True))
        return 0
    from huggingface_hub import HfApi, snapshot_download

    info = HfApi().model_info(record["id"], revision=record["revision"])
    card = info.card_data or {}
    result = download_model(
        record, args.root,
        {"sha": info.sha, "license": card.get("license"), "gated": info.gated},
        snapshot_download,
    )
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
