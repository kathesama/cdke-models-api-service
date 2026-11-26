"""Smoke a versioned local API/gateway pair using development-only questions."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


def send(url, question, request_id):
    body = {"question": question, "corpus_version": "v1", "model": "qwen3-14b-awq",
            "evaluation_mode": True}
    request = Request(url + "/predict", data=json.dumps(body).encode("utf-8"),
                      headers={"Content-Type": "application/json", "X-Request-ID": request_id})
    with urlopen(request, timeout=30) as response:
        return response.status, json.load(response)


def main():
    phase = sys.argv[1]
    url = sys.argv[2].rstrip("/")
    questions = {row["id"]: row["question"] for row in json.loads(
        Path("/repo/evaluation/datasets/development.json").read_text())}
    answered_status, answered = send(url, questions["D01"], "dei13-" + phase + "-answer")
    abstained_status, abstained = send(url, questions["D17"], "dei13-" + phase + "-absent")
    result = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "phase": phase, "fixture_runtime": True,
              "answer_status": answered_status, "answer_outcome": answered.get("outcome"),
              "answer_text": answered.get("answer"), "citation_count": len(answered.get("citations", [])),
              "absent_status": abstained_status, "absent_outcome": abstained.get("outcome")}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if (answered_status != 200 or answered.get("outcome") != "answered"
            or answered.get("answer") != "Subsecretaría de Ambiente [1]"
            or len(answered.get("citations", [])) != 1
            or abstained_status != 200 or abstained.get("outcome") != "abstained"):
        raise RuntimeError("Package smoke failed")


if __name__ == "__main__":
    main()
