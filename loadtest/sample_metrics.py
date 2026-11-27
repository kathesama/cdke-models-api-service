"""Sample private gateway and runtime metrics during a DEI-14 load cell."""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


URLS = {
    "gateway": "http://gateway:8080/metrics",
    "runtime": "http://runtime:8000/metrics",
}


def sample() -> dict[str, object]:
    result: dict[str, object] = {"utc": datetime.now(timezone.utc).isoformat()}
    for service, url in URLS.items():
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                lines = response.read(256_000).decode("utf-8").splitlines()
            metrics = {}
            for line in lines:
                if not line or line.startswith("#"):
                    continue
                name, _, value = line.partition(" ")
                if service == "gateway" and name.startswith("cdke_gateway_"):
                    metrics[name] = value
                elif service == "runtime" and (
                    name.startswith("vllm:num_requests_")
                    or name.startswith("vllm:request_queue_time_seconds")
                    or name.startswith("vllm:time_to_first_token_seconds")
                ):
                    metrics[name] = value
            result[service] = metrics
        except (OSError, UnicodeError, ValueError, urllib.error.HTTPError) as exc:
            result[service] = {"error_type": type(exc).__name__}
    return result


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: sample_metrics.py OUTPUT_JSONL")
    output = Path(sys.argv[1])
    with output.open("a", encoding="utf-8", buffering=1) as stream:
        while True:
            stream.write(json.dumps(sample(), sort_keys=True) + "\n")
            time.sleep(1)


if __name__ == "__main__":
    main()
