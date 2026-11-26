"""Measure direct-vLLM fixed-workload throughput on the approved local GPU."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO, Callable


REPOSITORY = Path(__file__).resolve().parents[1]
DEFAULT_WORKLOAD = REPOSITORY / "benchmarks" / "workload-v1.json"
DEFAULT_MANIFEST = REPOSITORY / "models" / "manifest.yaml"


class BenchmarkError(RuntimeError):
    """The benchmark did not produce a comparable measurement."""


def validate_served_identity(record: dict[str, object], served_name: str) -> None:
    if not served_name or served_name != record.get("served_model_name"):
        raise BenchmarkError("Served model alias differs from pinned manifest identity")


def request_headers(token_file: Path | None = None) -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if token_file is not None:
        try:
            token = token_file.read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise BenchmarkError("Gateway token file is unavailable") from exc
        if not token:
            raise BenchmarkError("Gateway token is empty")
        headers["Authorization"] = "Bearer " + token
    return headers


def validate_gateway_headers(actual: object, expected: dict[str, str]) -> None:
    if any(actual.get(name) != value for name, value in expected.items()):
        raise BenchmarkError("Gateway response identity differs from pinned model/runtime")


def parse_stream(
    stream: BinaryIO,
    expected_model: str,
    clock: Callable[[], float] | None = None,
    started_at: float | None = None,
) -> dict[str, float | int]:
    clock = clock or time.perf_counter
    started = clock() if started_at is None else started_at
    first_token: float | None = None
    usage: dict[str, int] | None = None
    done = False
    for raw_line in stream:
        line = raw_line.strip()
        if not line.startswith(b"data: "):
            continue
        data = line[6:]
        if data == b"[DONE]":
            done = True
            break
        event = json.loads(data)
        if event.get("model") != expected_model:
            raise BenchmarkError("Effective response model differs from requested model")
        for choice in event.get("choices") or []:
            content = choice.get("text") or (choice.get("delta") or {}).get("content")
            if content and first_token is None:
                first_token = clock()
        if event.get("usage"):
            usage = event["usage"]
    ended = clock()
    if not done or first_token is None or not usage:
        raise BenchmarkError("Streaming result lacks completion, first token or usage")
    prompt_tokens = usage.get("prompt_tokens")
    output_tokens = usage.get("completion_tokens")
    if not isinstance(prompt_tokens, int) or prompt_tokens < 1 or not isinstance(output_tokens, int) or output_tokens < 2:
        raise BenchmarkError("Invalid actual token counts")
    if ended <= first_token or first_token < started:
        raise BenchmarkError("Invalid streaming timing")
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": output_tokens,
        "time_to_first_token_s": first_token - started,
        "end_to_end_s": ended - started,
        "decode_tokens_per_second": (output_tokens - 1) / (ended - first_token),
    }


def percentile(values: list[float], proportion: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * proportion
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def summarize(rows: list[dict[str, float | int]]) -> dict[str, dict[str, float | int]]:
    result: dict[str, dict[str, float | int]] = {}
    for concurrency in (1, 2):
        group = [row for row in rows if row["concurrency"] == concurrency]
        if not group:
            raise BenchmarkError(f"No measurements at concurrency {concurrency}")
        latency = [float(row["end_to_end_s"]) for row in group]
        ttft = [float(row["time_to_first_token_s"]) for row in group]
        result[str(concurrency)] = {
            "count": len(group),
            "latency_p50_s": percentile(latency, 0.5),
            "latency_p95_s": percentile(latency, 0.95),
            "ttft_p50_s": percentile(ttft, 0.5),
            "ttft_p95_s": percentile(ttft, 0.95),
            "decode_tokens_per_second_mean": statistics.mean(float(row["decode_tokens_per_second"]) for row in group),
        }
    return result


def request_once(url: str, model: str, workload: dict[str, object],
                 headers: dict[str, str] | None = None,
                 expected_gateway_headers: dict[str, str] | None = None) -> dict[str, float | int]:
    body = json.dumps({
        "model": model,
        "prompt": workload["prompt"],
        "max_tokens": workload["max_tokens"],
        "temperature": workload["temperature"],
        "ignore_eos": workload["ignore_eos"],
        "stream": True,
        "stream_options": {"include_usage": True},
    }).encode("utf-8")
    request = urllib.request.Request(url.rstrip("/") + "/v1/completions", body, headers or request_headers())
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=180) as response:
        if expected_gateway_headers:
            validate_gateway_headers(response.headers, expected_gateway_headers)
        return parse_stream(response, model, started_at=started)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--served-model-name", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:18186")
    parser.add_argument("--gateway", action="store_true")
    parser.add_argument("--token-file", type=Path)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--workload", type=Path, default=DEFAULT_WORKLOAD)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    manifest_bytes = args.manifest.read_bytes()
    workload_bytes = args.workload.read_bytes()
    manifest = json.loads(manifest_bytes)
    workload = json.loads(workload_bytes)
    matches = [row for row in manifest["models"] if row["id"] == args.model_id]
    if len(matches) != 1:
        raise BenchmarkError("Model is absent or duplicated in manifest")
    validate_served_identity(matches[0], args.served_model_name)
    if args.gateway != (args.token_file is not None):
        raise BenchmarkError("Gateway benchmark requires both --gateway and --token-file")
    headers = request_headers(args.token_file)
    expected_gateway_headers = None
    if args.gateway:
        with urllib.request.urlopen(args.url.rstrip("/") + "/healthz", timeout=15) as response:
            health = json.load(response)
        if health.get("status") != "ok" or health.get("model") != args.served_model_name:
            raise BenchmarkError("Gateway health reports a different model")
        artifact_lines = "".join(
            f"{name} {info['sha256']}\n" for name, info in sorted(matches[0]["files"].items())
        )
        expected_gateway_headers = {
            "X-CDKE-Model-Revision": matches[0]["revision"],
            "X-CDKE-Artifact-SHA256": hashlib.sha256(artifact_lines.encode("ascii")).hexdigest(),
            "X-CDKE-Runtime": "vllm-0.32.0",
        }
    else:
        with urllib.request.urlopen(args.url.rstrip("/") + "/v1/models", timeout=15) as response:
            models = json.load(response)
        if args.served_model_name not in [row.get("id") for row in models.get("data", [])]:
            raise BenchmarkError("Served model identity differs from expected identity")

    warmup_batches = int(workload["warmup_batches"])
    measured_batches = int(workload["measured_batches"])
    if warmup_batches < 1 or measured_batches < 2:
        raise BenchmarkError("Workload needs warmup and repeated measured batches")
    rows: list[dict[str, float | int]] = []
    for concurrency in (1, 2):
        for batch in range(warmup_batches + measured_batches):
            with ThreadPoolExecutor(max_workers=concurrency) as executor:
                results = list(executor.map(
                    lambda _: request_once(args.url, args.served_model_name, workload,
                                           headers, expected_gateway_headers), range(concurrency)
                ))
            if batch >= warmup_batches:
                rows.extend({**result, "concurrency": concurrency} for result in results)
    report = {
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "model_id": args.model_id,
        "revision": matches[0]["revision"],
        "served_model_name": args.served_model_name,
        "endpoint": "gateway" if args.gateway else "direct_vllm",
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "workload_sha256": hashlib.sha256(workload_bytes).hexdigest(),
        "warmup_batches": warmup_batches,
        "measured_batches": measured_batches,
        "summary": summarize(rows),
        "measurements": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("model_id", "revision", "summary")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
