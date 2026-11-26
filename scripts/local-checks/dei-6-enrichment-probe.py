"""Observe one live CKAN enrichment and one reevaluation on a development case."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main():
    development = json.loads(Path("/repo/evaluation/datasets/development.json").read_text())
    item = next(row for row in development if row["id"] == "D02")
    body = {"question": item["question"], "corpus_version": "v0",
            "model": "qwen3-14b-awq", "evaluation_mode": False}
    request = Request("http://cdke-dei6-api:8081/predict", data=json.dumps(body).encode("utf-8"),
                      headers={"Content-Type": "application/json", "X-Request-ID": "dei6-d02"})
    try:
        with urlopen(request, timeout=180) as response:
            status, result = response.status, json.load(response)
    except HTTPError as exc:
        status, result = exc.code, json.load(exc)
    report = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "query_id": "D02", "http_status": status, "result": result}
    print(json.dumps(report, indent=2, sort_keys=True))
    if (status != 200 or result.get("outcome") != "answered"
            or not result.get("gap_id") or not result.get("citations")
            or not result["citations"][0]["corpus_version"].startswith("v0-gap-")
            or result["citations"][0]["source_id"] != item["source_id"]
            or item["expected_answer"] not in (result.get("answer") or "")):
        raise RuntimeError("Live gap resolution or citation failed")


if __name__ == "__main__":
    main()
