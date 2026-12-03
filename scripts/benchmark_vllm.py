"""Compare matched direct and gateway JSON requests on a dedicated vLLM."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import re
import statistics
import time
from pathlib import Path

import httpx

from cdke.inference.api import artifact_digest
from cdke.inference.queue import AdmissionController


WORKLOAD = Path(__file__).resolve().parents[1] / "docs" / "benchmarks" / "workload-json-v1.json"
CHAT = "/v1/chat/completions"
METRICS = (
    "vllm:time_to_first_token_seconds",
    "vllm:request_decode_time_seconds",
)


def percentile(values, p):
    ordered = sorted(values)
    lower = int((len(ordered) - 1) * p)
    fraction = (len(ordered) - 1) * p - lower
    return ordered[lower] + fraction * (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower])


def engine_metrics(base):
    response = httpx.get(base + "/metrics", timeout=5, trust_env=False)
    response.raise_for_status()
    totals = {}
    for metric in METRICS:
        for suffix in ("_sum", "_count"):
            values = re.findall(
                rf"^{re.escape(metric + suffix)}(?:\{{[^\n]*\}})? ([0-9.eE+-]+)$",
                response.text, re.MULTILINE,
            )
            totals[metric + suffix] = sum(float(value) for value in values)
    return totals


def completion(client, path, model, payload, *, gateway=False):
    start = time.perf_counter()
    response = client.post(path, json=payload)
    elapsed = time.perf_counter() - start
    response.raise_for_status()
    data = response.json()
    if data["model"] != model["served_model_name"]:
        raise RuntimeError("Unexpected generation model")
    if gateway and (
        data["cdke"]["model_revision"] != model["revision"]
        or data["cdke"]["artifact_sha256"] != artifact_digest(model)
    ):
        raise RuntimeError("Unexpected gateway artifact identity")
    choice = data["choices"][0]
    if choice["finish_reason"] != "stop":
        raise RuntimeError("The workload did not return a complete answer")
    content = choice["message"].get("content") or ""
    visible = content.rsplit("</think>", 1)[-1].strip()
    if "<think>" in visible or not visible:
        raise RuntimeError("No visible completion for the synthetic workload")
    return {"latency_s": elapsed, **data["usage"]}, visible


def benchmark(base, app_factory, model, gpu_memory):
    from fastapi.testclient import TestClient

    raw = WORKLOAD.read_bytes()
    setup = json.loads(raw)
    report = {"workload": setup["id"], "workload_sha256": sha256(raw).hexdigest(), "groups": []}
    payload = {
        "model": model["served_model_name"],
        "messages": [{"role": "user", "content": setup["prompt"]}],
        "temperature": setup["temperature"], "max_tokens": setup["max_tokens"], "stream": False,
    }
    with httpx.Client(base_url=base, timeout=55, trust_env=False) as direct:
        for workers in setup["concurrency_levels"]:
            queue = AdmissionController(workers, 2, 10)
            with TestClient(app_factory(queue), headers={"Authorization": "Bearer fixture-token"}) as gateway:
                for label, client in (("direct", direct), ("gateway", gateway)):
                    rows = []
                    visible = []
                    vram = []
                    measure = setup["measured_batches"]
                    with ThreadPoolExecutor(max_workers=workers) as executor:
                        def batch():
                            return list(executor.map(
                                lambda _: completion(client, CHAT, model, payload, gateway=label == "gateway"),
                                range(workers),
                            ))

                        for _ in range(setup["warmup_batches"]):
                            batch()
                        before = engine_metrics(base)
                        for _ in range(measure):
                            for row, output in batch():
                                rows.append(row)
                                visible.append(output)
                            vram.append(gpu_memory())
                    after = engine_metrics(base)
                    delta = {key: after[key] - start for key, start in before.items()}
                    ttft, decode = METRICS
                    if any(delta[metric + "_count"] != len(rows) for metric in METRICS):
                        raise RuntimeError(f"vLLM histogram coverage is incomplete: {delta}")
                    counts = {}
                    for output in set(visible):
                        counted = direct.post("/tokenize", json={
                            "model": model["served_model_name"], "prompt": output, "add_special_tokens": False,
                        })
                        counted.raise_for_status()
                        counts[output] = counted.json()["count"]
                    for row, output in zip(rows, visible, strict=True):
                        row["visible_tokens"] = counts[output]
                    latencies = [row["latency_s"] for row in rows]
                    result = {
                        "endpoint": label, "concurrency": workers, "warmup_batches": setup["warmup_batches"],
                        "client_p50_s": statistics.median(latencies), "client_p95_s": percentile(latencies, .95),
                        "engine_ttft_mean_s": delta[ttft + "_sum"] / len(rows),
                        "engine_decode_tokens_per_second": sum(row["completion_tokens"] - 1 for row in rows)
                        / delta[decode + "_sum"],
                        "observed_max_vram_mib_between_batches": max(vram), "measurements": rows,
                    }
                    report["groups"].append(result)
                    print(f"{label} c={workers}: {len(rows)} valid, p50={result['client_p50_s']:.3f}s", flush=True)
    return report
