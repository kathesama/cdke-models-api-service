"""Convert a Bruno CLI JSON report to a public-safe receipt."""

import argparse
import json
import math
import re
from pathlib import Path

CASE_ID = re.compile(r"[a-z0-9-]{1,64}")
TIMEOUT = re.compile(r"\btimeout of 60000ms exceeded\b", re.IGNORECASE)
EDGE_TEST = "Cloudflare edge supplied a Ray header"
COLLECTION = Path(__file__).resolve().parents[4] / "bruno"


def safe_results(report):
    cases = {path.stem for path in COLLECTION.glob("*.bru") if path.name != "collection.bru"}
    for iteration in report:
        for row in iteration["results"]:
            case = row["name"]
            if not CASE_ID.fullmatch(case) or case not in cases:
                raise ValueError("Unexpected case name")
            response = row.get("response") or {}
            status = response.get("status")
            duration = response.get("duration")
            tests = row.get("testResults", [])
            passing_tests = {test["description"] for test in tests if test["status"] == "pass"}
            required_tests = {EDGE_TEST, f"Expected contract for {case}"}
            http_status = type(status) is int and 100 <= status <= 599
            passed = (
                http_status and row.get("status") == "pass"
                and required_tests <= passing_tests and all(test["status"] == "pass" for test in tests)
            )
            result = {"case": case, "cf_ray_asserted": EDGE_TEST in passing_tests, "passed": passed}
            if http_status:
                result["status"] = status
            if "status" in result and type(duration) is int and duration >= 0:
                result["elapsed_ms"] = duration
            if case == "edge-524":
                result["passed"] = (
                    passed and status == 524 and 60_000 < result.get("elapsed_ms", 0) < 210_000
                )
                if result["passed"]:
                    result["classification"] = "edge_read_timeout"
                    result["margin_above_60s_ms"] = result["elapsed_ms"] - 60_000
            if case == "client-deadline":
                # Bruno emits an error placeholder instead of an HTTP status.
                elapsed = row.get("runDuration")
                duration_valid = (
                    type(elapsed) in (int, float) and math.isfinite(elapsed) and 59 <= elapsed <= 65
                )
                result["passed"] = (
                    status in (None, "error") and duration_valid
                    and bool(TIMEOUT.search(str(row.get("error"))))
                )
                if result["passed"]:
                    result["classification"] = "client_deadline"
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
