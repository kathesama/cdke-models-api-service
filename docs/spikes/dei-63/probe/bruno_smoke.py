"""Run the pinned Bruno collection against a synthetic loopback edge."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path

from bruno_receipt import safe_results

ROOT = Path(__file__).resolve().parents[1]
COLLECTION = ROOT.parents[2] / "bruno"
sys.path.insert(0, str(ROOT / "stub"))
from stub import make_handler

REGULAR = (
    "completion", "models", "health", "metrics", "bearer-missing",
    "bearer-invalid", "method-denied", "path-denied",
)
INPUTS = (
    "SPIKE_INFERENCE_ID", "SPIKE_INFERENCE_SECRET", "SPIKE_MONITOR_ID",
    "SPIKE_MONITOR_SECRET", "SPIKE_GATEWAY_BEARER", "SPIKE_INVALID_BEARER",
)
ORIGIN_DELAY = 75
LATE_EDGE_DELAY = 185


def smoke(bru_js, timing, missing_ray):
    markers = {key: f"dei63-local-fixture-{i}" for i, key in enumerate(INPUTS)}
    env = dict(os.environ, **markers)
    origin = make_handler(
        markers["SPIKE_GATEWAY_BEARER"], ORIGIN_DELAY if timing else 0,
        lambda _: None, time.sleep,
    )

    class EdgeFixture(origin):
        def end_headers(self):
            if not missing_ray:
                self.send_header("cf-ray", "synthetic-ray")
            super().end_headers()

        def reply(self, status, body, request_id=None):
            if timing and status == 200 and self.headers.get("X-Spike-Case") == "edge-524":
                time.sleep(LATE_EDGE_DELAY - ORIGIN_DELAY)
                status, body = 524, {"source": "synthetic loopback"}
            super().reply(status, body, request_id)

    with ThreadingHTTPServer(("127.0.0.1", 0), EdgeFixture) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            uri = f"http://127.0.0.1:{server.server_port}"
            def run(cases):
                with tempfile.TemporaryDirectory(prefix="dei63-bruno-smoke-") as temp:
                    raw = Path(temp) / "report.json"
                    cmd = [
                        "node", str(bru_js), "run", *[f"{name}.bru" for name in cases],
                        "--env-var", "mode=local-fixture",
                        "--env-var", f"base_url={uri}",
                        "--env-var", "model=cdke-spike-synthetic",
                        "--env-var", "metric_name=cdke_spike_up",
                        "--disable-cookies", "--noproxy", "--reporter-json", str(raw),
                        "--reporter-skip-all-headers", "--reporter-skip-body",
                    ]
                    process = subprocess.run(
                        cmd, cwd=COLLECTION, env=env, capture_output=True,
                        text=True, encoding="utf-8", timeout=225 if timing else 30,
                    )
                    source = raw.read_text(encoding="utf-8")
                    for marker in markers.values():
                        if any(marker in item for item in (source, process.stdout, process.stderr)):
                            raise RuntimeError("A synthetic secret marker reached the report or logs")
                    if "Synthetic Bruno fixture." in source:
                        raise RuntimeError("The report retained the request body")
                    results = list(safe_results(json.loads(source)))
                    if [row["case"] for row in results] != list(cases):
                        raise RuntimeError("Bruno evidence omitted or reordered cases")
                    return process.returncode, results

            if not timing:
                code, results = run(("health",) if missing_ray else REGULAR)
                if missing_ray:
                    assert code != 0 and not results[0]["cf_ray_asserted"] and not results[0]["passed"]
                else:
                    assert code == 0 and all(row["passed"] for row in results)
            else:
                with ThreadPoolExecutor(max_workers=2) as workers:
                    deadline = workers.submit(run, ("client-deadline",))
                    delayed = workers.submit(run, ("edge-524",))
                    deadline_code, [deadline_row] = deadline.result()
                    delayed_code, [delayed_row] = delayed.result()
                assert deadline_code != 0 and deadline_row["passed"]
                assert 59_000 <= deadline_row["elapsed_ms"] <= 65_000
                assert delayed_code == 0 and delayed_row["passed"] and delayed_row["status"] == 524
                assert 180_000 <= delayed_row["elapsed_ms"] < 210_000
                results = [deadline_row, delayed_row]
            return {"simulated": True, "expected_missing_ray_failure": missing_ray, "results": results}
        finally:
            server.shutdown()
            worker.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bru-js", type=Path, required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--timing", action="store_true")
    group.add_argument("--missing-ray", action="store_true")
    opts = parser.parse_args()
    print(json.dumps(smoke(opts.bru_js.resolve(strict=True), opts.timing, opts.missing_ray), indent=2))


if __name__ == "__main__":
    main()
