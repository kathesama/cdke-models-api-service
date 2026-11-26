"""Check frozen evaluation routing and controlled gateway failure on development cases."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def send(item, *, version, request_id):
    body = {"question": item["question"], "corpus_version": version,
            "model": "qwen3-14b-awq", "evaluation_mode": True}
    request = Request("http://cdke-dei6-api:8081/predict", data=json.dumps(body).encode("utf-8"),
                      headers={"Content-Type": "application/json", "X-Request-ID": request_id})
    try:
        with urlopen(request, timeout=180) as response:
            return {"status": response.status, "body": json.load(response)}
    except HTTPError as exc:
        return {"status": exc.code, "body": json.load(exc)}


def main():
    mode = sys.argv[1]
    development = json.loads(Path("/repo/evaluation/datasets/development.json").read_text())
    by_id = {row["id"]: row for row in development}
    if mode == "eval":
        checks = {"D02_v0": send(by_id["D02"], version="v0", request_id="dei6-eval-d02"),
                  "D01_v1": send(by_id["D01"], version="v1", request_id="dei6-eval-d01")}
        valid = (checks["D02_v0"]["status"] == 200
                 and checks["D02_v0"]["body"]["outcome"] == "abstained"
                 and checks["D02_v0"]["body"]["gap_id"] is None
                 and checks["D01_v1"]["status"] == 200
                 and checks["D01_v1"]["body"]["outcome"] == "answered")
    elif mode == "outage":
        checks = {"D01_v1": send(by_id["D01"], version="v1", request_id="dei6-outage-d01")}
        valid = (checks["D01_v1"]["status"] == 503 and
                 checks["D01_v1"]["body"]["error"]["type"] == "infrastructure")
    else:
        raise ValueError("Choose eval or outage")
    print(json.dumps({"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
                      "mode": mode, "checks": checks, "valid": valid}, indent=2, sort_keys=True))
    if not valid:
        raise RuntimeError("Evaluation or outage behavior failed")


if __name__ == "__main__":
    main()
