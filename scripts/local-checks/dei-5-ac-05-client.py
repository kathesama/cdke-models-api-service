"""Probe real gateway admission and recovery from an isolated Docker client."""

from __future__ import annotations

import argparse
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path


def request(url: str, model: str, token: str, max_tokens: int) -> int:
    body = json.dumps({"model": model, "prompt": "Count from one upward.",
                       "max_tokens": max_tokens, "temperature": 0, "ignore_eos": True}).encode()
    req = urllib.request.Request(url + "/v1/completions", body,
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            payload = json.load(response)
            if payload.get("model") != model or "cdke" not in payload:
                raise RuntimeError("Successful response omitted pinned identity")
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code


def metrics(url: str) -> dict[str, float]:
    with urllib.request.urlopen(url + "/metrics", timeout=10) as response:
        raw = response.read().decode()
    return {name: float(value) for name, value in re.findall(r"^(cdke_gateway_\w+) (\d+(?:\.\d+)?)$", raw, re.M)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--token-file", type=Path, required=True)
    parser.add_argument("--phase", choices=("capacity", "outage", "recovery"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    token = args.token_file.read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("Gateway token is empty")
    if args.phase == "capacity":
        with ThreadPoolExecutor(max_workers=3) as pool:
            codes = list(pool.map(lambda _: request(args.url, args.model, token, 512), range(3)))
        if 200 not in codes or 429 not in codes:
            raise RuntimeError(f"Bounded admission was not observed: {codes}")
    else:
        codes = [request(args.url, args.model, token, 32)]
        expected = 200 if args.phase == "recovery" else 503
        if codes != [expected]:
            raise RuntimeError(f"Unexpected {args.phase} response: {codes}")
    observed = metrics(args.url)
    if args.phase == "capacity" and observed.get("cdke_gateway_rejected", 0) < 1:
        raise RuntimeError("Rejection counter was not incremented")
    if args.phase == "outage" and observed.get("cdke_gateway_runtime_failures_total", 0) < 1:
        raise RuntimeError("Outage was not recorded")
    if args.phase == "recovery" and observed.get("cdke_gateway_runtime_recoveries_total", 0) < 1:
        raise RuntimeError("Recovery was not recorded")
    result = {"observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
              "phase": args.phase, "status_codes": codes, "metrics": observed}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{args.phase}: statuses={codes} counters recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
