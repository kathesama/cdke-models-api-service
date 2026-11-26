"""Exercise a development answer and absent-source abstention through the real local API."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def fetch(path, data=None, request_id=None):
    headers = {"Content-Type": "application/json"}
    if request_id:
        headers["X-Request-ID"] = request_id
    request = Request("http://cdke-dei6-api:8081" + path, data=data, headers=headers)
    try:
        with urlopen(request, timeout=180) as response:
            return response.status, response.read().decode("utf-8")
    except HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


def main():
    development = json.loads(Path("/repo/evaluation/datasets/development.json").read_text())
    checks = []
    for key in ("D17", "D01"):
        item = next(row for row in development if row["id"] == key)
        body = {"question": item["question"], "corpus_version": "v1",
                "model": "qwen3-14b-awq", "evaluation_mode": False}
        status, text = fetch("/predict", json.dumps(body).encode("utf-8"), "dei6-" + key.lower())
        payload = json.loads(text)
        checks.append({"query_id": key, "http_status": status,
                       "outcome": payload.get("outcome"), "request_id": payload.get("request_id"),
                       "answer": payload.get("answer"), "gap_id": payload.get("gap_id"),
                       "citations": payload.get("citations"), "error": payload.get("error")})
    metrics_status, metrics = fetch("/metrics")
    total = re.search(r"^cdke_api_requests_total ([0-9]+)$", metrics, re.MULTILINE)
    report = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "checks": checks, "metrics_status": metrics_status,
              "requests_total_present": bool(total and int(total.group(1)) >= 2)}
    print(json.dumps(report, indent=2, sort_keys=True))
    if (checks[0]["http_status"] != 200 or checks[0]["outcome"] != "abstained"
            or checks[1]["http_status"] != 200 or checks[1]["outcome"] != "answered"
            or not checks[1]["citations"] or
            checks[1]["citations"][0]["source_id"] != next(row for row in development if row["id"] == "D01")["source_id"]
            or "<think>" in (checks[1]["answer"] or "")
            or next(row for row in development if row["id"] == "D01")["expected_answer"] not in (checks[1]["answer"] or "")
            or metrics_status != 200 or not report["requests_total_present"]):
        raise RuntimeError("Real API probe failed one or more acceptance checks")


if __name__ == "__main__":
    main()
