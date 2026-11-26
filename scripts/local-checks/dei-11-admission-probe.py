"""Exercise one real API and bounded gateway against a delayed local runtime fixture."""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


API = os.environ.get("DEI11_API_URL", "http://cdke-dei11-api:8081")
GATEWAY = "http://cdke-dei11-gateway:8080"


def get(path):
    with urlopen(path, timeout=5) as response:
        return response.read().decode("utf-8")


def metric(name):
    for line in get(GATEWAY + "/metrics").splitlines():
        if line.startswith(name + " "):
            return int(float(line.split()[1]))
    raise ValueError("Missing gateway metric " + name)


def api_metric(name):
    for line in get(API + "/metrics").splitlines():
        if line.startswith(name + " "):
            return int(float(line.split()[1]))
    raise ValueError("Missing API metric " + name)


def wait_metric(name, expected, timeout_s=20):
    until = time.monotonic() + timeout_s
    while time.monotonic() < until:
        if metric(name) == expected:
            return
        time.sleep(0.05)
    raise TimeoutError(f"{name} did not reach {expected}")


def send(question, request_id):
    payload = json.dumps({"question": question, "corpus_version": "v1",
                          "model": "qwen3-14b-awq", "evaluation_mode": True}).encode("utf-8")
    request = Request(API + "/predict", data=payload,
                      headers={"Content-Type": "application/json", "X-Request-ID": request_id})
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        return exc.code, json.load(exc)


def main():
    question = next(row["question"] for row in json.loads(
        Path("/repo/evaluation/datasets/development.json").read_text()) if row["id"] == "D01")
    if len(sys.argv) > 1 and sys.argv[1] == "api":
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(send, question, "dei11-api-admitted")
            until = time.monotonic() + 20
            while api_metric("cdke_api_inflight") != 1:
                if time.monotonic() >= until:
                    raise TimeoutError("API in-flight gauge did not rise")
                time.sleep(0.05)
            second = send(question, "dei11-api-rejected")
            first_result = first.result(timeout=30)
        recovered = send(question, "dei11-api-recovered")
        result = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
                  "configuration": {"api_instances": 1, "api_workers_per_instance": 1,
                                    "api_max_inflight": 1, "gateway_running": 1,
                                    "gateway_waiting": 1},
                  "runtime": "delayed private fixture; no GPU inference claimed",
                  "status_codes": [first_result[0], second[0], recovered[0]],
                  "rejection_code": second[1].get("error", {}).get("code"),
                  "api_admission_rejected": api_metric("cdke_api_admission_rejected_total"),
                  "api_inflight_after": api_metric("cdke_api_inflight"),
                  "api_unavailable_after": api_metric("cdke_api_unavailable_total"),
                  "api_open_gaps_after": api_metric("cdke_open_gaps")}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if (result["status_codes"] != [200, 429, 200]
                or result["rejection_code"] != "api_capacity_full"
                or result["api_admission_rejected"] != 1
                or result["api_inflight_after"] != 0
                or result["api_unavailable_after"] != 0):
            raise RuntimeError("API admission or recovery differs")
        return
    before = get(API + "/metrics")
    with ThreadPoolExecutor(max_workers=3) as pool:
        first = pool.submit(send, question, "dei11-admitted")
        wait_metric("cdke_gateway_inflight", 1)
        second = pool.submit(send, question, "dei11-wait-timeout")
        wait_metric("cdke_gateway_queued", 1)
        third = send(question, "dei11-queue-full")
        second_result = second.result(timeout=30)
        first_result = first.result(timeout=30)
    recovered = send(question, "dei11-recovered")
    after = get(API + "/metrics")
    statuses = [first_result[0], second_result[0], third[0], recovered[0]]
    codes = [item[1].get("error", {}).get("code") for item in
             (first_result, second_result, third, recovered)]
    result = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "configuration": {"api_instances": 1, "api_workers_per_instance": 1,
                                "api_max_inflight": 3, "gateway_running": 1,
                                "gateway_waiting": 1, "gateway_wait_timeout_s": 2},
              "runtime": "delayed private fixture; no GPU inference claimed",
              "status_codes": statuses, "error_codes": codes,
              "gateway_rejected": metric("cdke_gateway_rejected"),
              "gateway_wait_timeouts": metric("cdke_gateway_timeouts"),
              "api_metrics_before": before, "api_metrics_after": after}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if statuses != [200, 504, 429, 200] or codes[1:3] != [
            "inference_queue_timeout", "inference_queue_full"]:
        raise RuntimeError("Admission, timeout, queue-full or recovery behavior differs")
    if metric("cdke_gateway_rejected") < 1 or metric("cdke_gateway_timeouts") < 1:
        raise RuntimeError("Gateway queue saturation counters did not increment")
    if "cdke_api_unavailable_total 0" not in after:
        raise RuntimeError("Saturation was misclassified as backend outage")


if __name__ == "__main__":
    main()
