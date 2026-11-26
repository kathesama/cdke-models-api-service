"""Generate bounded development-only telemetry for local runtime checks."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def send(item, request_id):
    body = {"question": item["question"], "corpus_version": "v1",
            "model": "qwen3-14b-awq", "evaluation_mode": True}
    request = Request("http://cdke-api-real:8081/predict", data=json.dumps(body).encode("utf-8"),
                      headers={"Content-Type": "application/json", "X-Request-ID": request_id})
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        return exc.code, json.load(exc)


def main():
    mode = sys.argv[1]
    if mode not in {"one", "rest"}:
        raise ValueError("Choose one or rest")
    questions = json.loads(Path("/repo/evaluation/datasets/development.json").read_text())
    by_id = {row["id"]: row for row in questions}
    results = []
    indices = range(1) if mode == "one" else range(1, 4)
    for index in indices:
        status, result = send(by_id["D17"], f"dei12-abstain-{index}")
        results.append({"kind": "expected_abstention", "status": status,
                        "outcome": result.get("outcome"), "request_id": result.get("request_id")})
    if mode == "rest":
        status, result = send(by_id["D01"], "dei12-backend-outage")
        results.append({"kind": "gateway_outage", "status": status,
                        "error_type": result.get("error", {}).get("type"),
                        "request_id": result.get("request_id")})
    print(json.dumps({"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
                      "mode": mode, "results": results}, indent=2, sort_keys=True))
    if (any(row["status"] != 200 or row["outcome"] != "abstained" for row in results[:len(indices)])
            or (mode == "rest" and (results[-1]["status"] != 503
                                     or results[-1]["error_type"] != "infrastructure"))):
        raise RuntimeError("Controlled telemetry traffic did not match expected outcomes")


if __name__ == "__main__":
    main()
