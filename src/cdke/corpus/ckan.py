"""Read-only metadata fetches from the frozen CKAN catalog."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Callable
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


BASE = "https://datos.gob.ar/api/3/action/package_show?"
SNAPSHOT_FIELDS = (
    "id", "name", "title", "private", "state", "license_id", "license_title",
    "metadata_modified", "dataset_publisher_name", "dataset_accrualPeriodicity", "notes",
)


class SourceUnavailable(RuntimeError):
    """CKAN failed; this is not evidence of a knowledge gap."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        raise SourceUnavailable("CKAN redirect is not authorized")


def read_ckan(url: str, timeout_s: float) -> bytes:
    if not url.startswith(BASE):
        raise ValueError("CKAN source URL is outside the authorized endpoint")
    opener = build_opener(NoRedirect())
    request = Request(url, headers={"User-Agent": "CDKE-source-snapshot/1.0"}, method="GET")
    with opener.open(request, timeout=timeout_s) as response:
        if response.status != 200:
            raise SourceUnavailable(f"CKAN HTTP {response.status}")
        raw = response.read(16 * 1024 * 1024 + 1)
    if len(raw) > 16 * 1024 * 1024:
        raise SourceUnavailable("CKAN metadata response exceeds 16 MiB")
    return raw


def canonical_bytes(record: dict[str, object]) -> bytes:
    return (json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


class CkanClient:
    def __init__(self, catalog: list[dict[str, str]], *,
                 fetch_bytes: Callable[[str, float], bytes] = read_ckan,
                 now: Callable[[], str] | None = None):
        if not catalog or len({row["name"] for row in catalog}) != len(catalog):
            raise ValueError("Frozen catalog is empty or has duplicate names")
        self.catalog = {row["name"]: row for row in catalog}
        self.fetch_bytes = fetch_bytes
        self.now = now or (lambda: datetime.now(timezone.utc).isoformat())

    def fetch(self, name: str) -> dict[str, object]:
        if name not in self.catalog:
            raise ValueError("Package name is outside the frozen catalog")
        catalog_row = self.catalog[name]
        url = BASE + urlencode({"id": name})
        try:
            raw = self.fetch_bytes(url, 30.0)
            payload = json.loads(raw)
        except (OSError, TimeoutError, ValueError, UnicodeError) as exc:
            raise SourceUnavailable("CKAN request or response failed") from exc
        if payload.get("success") is not True or not isinstance(payload.get("result"), dict):
            raise SourceUnavailable("CKAN response was unsuccessful")
        result = payload["result"]
        if (result.get("id"), result.get("name"), result.get("title")) != (
            catalog_row["id"], name, catalog_row["title"]
        ):
            raise SourceUnavailable("CKAN source identity changed from the frozen catalog")
        snapshot = {field: result.get(field) for field in SNAPSHOT_FIELDS}
        accepted = (snapshot["private"] is False and snapshot["state"] == "active" and
                    snapshot["license_id"] == "Creative Commons Attribution 4.0" and
                    bool(snapshot["metadata_modified"]))
        return {
            "source_id": result["id"], "source_name": name, "source_url": url,
            "license_id": snapshot["license_id"], "license_title": snapshot["license_title"],
            "metadata_modified": snapshot["metadata_modified"],
            "retrieved_at_utc": self.now(),
            "source_sha256": hashlib.sha256(canonical_bytes(snapshot)).hexdigest(),
            "snapshot": snapshot,
            "eligible": accepted,
            "exclusion_reason": None if accepted else "license_not_accepted" if snapshot["license_id"] != "Creative Commons Attribution 4.0" else "not_public_active_or_missing_time",
        }
