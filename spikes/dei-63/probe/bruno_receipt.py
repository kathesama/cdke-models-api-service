"""Convert a Bruno CLI JSON report to a public-safe receipt."""

import argparse
import json
import math
import re
from pathlib import Path

CASE_ID = re.compile(r"[a-z0-9-]{1,64}")
TIMEOUT = re.compile(r"\btimeout of 60000ms exceeded\b", re.IGNORECASE)
EDGE_TEST = "Cloudflare edge supplied a Ray header"


def safe_results(report):
    for iteration in report:
        for row in iteration["results"]:
            case = row["name"]
            if not CASE_ID.fullmatch(case):
                raise ValueError("Unexpected case name")
            response = row.get("response") or {}
            status = response.get("status")
            duration = response.get("duration")
            tests = row.get("testResults", [])
            edge = any(t["description"] == EDGE_TEST and t["status"] == "pass" for t in tests)
            passed = row.get("status") == "pass" and edge
            result = {"case": case, "cf_ray_asserted": edge, "passed": passed}
            if type(status) is int and 100 <= status <= 599:
                result["status"] = status
            if "status" in result and type(duration) is int and duration >= 0:
                result["elapsed_ms"] = duration
            if case == "edge-524" and passed and status == 524:
                result["classification"] = "edge_read_timeout"
                if "elapsed_ms" in result:
                    result["margin_above_60s_ms"] = result["elapsed_ms"] - 60_000
            if case == "client-deadline" and status in (None, "error"):
                # Bruno emits an error placeholder instead of an HTTP status.
                result["passed"] = bool(TIMEOUT.search(str(row.get("error"))))
                if result["passed"]:
                    result["classification"] = "client_deadline"
                    elapsed = row.get("runDuration")
                    if type(elapsed) in (int, float) and 0 <= elapsed and math.isfinite(elapsed):
                        result["elapsed_ms"] = round(elapsed * 1_000)
            yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    options = parser.parse_args()
    try:
        results = list(safe_results(json.loads(options.report.read_text(encoding="utf-8"))))
    except (OSError, ValueError, TypeError, KeyError):
        parser.exit(1, "Invalid Bruno report\n")
    if not results:
        parser.exit(1, "Bruno report has no results\n")
    print(json.dumps({"results": results}, indent=2))
    return 0 if all(result["passed"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
