"""One bounded HTTPS request per timing case, with a public-safe result."""

import argparse
import http.client
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HOST = "cdke-spike-api.kathesama.ar"
ROUTE = "/v1/chat/completions"
BODY = json.dumps({
    "model": "cdke-spike-synthetic",
    "messages": [{"role": "user", "content": "Synthetic timeout fixture."}],
    "stream": False,
})


def classify(status):
    if status == 524:
        return "edge_read_timeout"
    return "unexpected_http_status"


def request(case, deadline):
    headers = {
        "Content-Type": "application/json",
        "CF-Access-Client-Id": os.environ["SPIKE_INFERENCE_ID"],
        "CF-Access-Client-Secret": os.environ["SPIKE_INFERENCE_SECRET"],
        "Authorization": "Bearer " + os.environ["SPIKE_GATEWAY_BEARER"],
        "X-Spike-Case": case,
    }
    conn = http.client.HTTPSConnection(HOST, timeout=deadline)
    start = time.monotonic()
    try:
        conn.request("POST", ROUTE, body=BODY, headers=headers)
        response = conn.getresponse()
        return {
            "classification": classify(response.status),
            "status": response.status,
            "cf_ray_present": bool(response.getheader("cf-ray")),
            "elapsed_ms": round((time.monotonic() - start) * 1000),
        }
    finally:
        conn.close()


def execute(case, deadline):
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), case, "--worker"]
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=deadline)
    except subprocess.TimeoutExpired:
        return {
            "classification": "client_deadline",
            "elapsed_ms": round((time.monotonic() - start) * 1000),
        }
    if proc.returncode:
        return {"classification": "transport_or_runner_error"}
    return json.loads(proc.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("client-deadline", "edge-524", "simulated-524"))
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args()
    case = options.case
    if case == "simulated-524":
        result = {"classification": classify(524), "status": 524, "simulated": True}
        ok = result["classification"] == "edge_read_timeout"
    else:
        deadline = 60 if case == "client-deadline" else 210
        if options.worker:
            try:
                result = request(case, deadline + 5)
            except (KeyError, OSError, http.client.HTTPException):
                return 1
            print(json.dumps(result))
            return 0
        result = execute(case, deadline)
        if case == "client-deadline":
            ok = result["classification"] == "client_deadline"
        else:
            elapsed = result.get("elapsed_ms")
            ok = (
                result.get("status") == 524 and result.get("cf_ray_present", False)
                and type(elapsed) is int and 60_000 < elapsed < 210_000
            )
            if ok:
                result["margin_above_60s_ms"] = elapsed - 60_000
    print(json.dumps({"case": case, **result, "passed": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
