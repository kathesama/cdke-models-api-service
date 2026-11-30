"""Measure the DEI-59 local capacity and restore a dedicated vLLM fixture."""

import argparse
import asyncio
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import time

import httpx
from fastapi.testclient import TestClient

from measure_local_gateway import ROOT, command, ready, run
from probe_gateway_context import blob, development_cases
from benchmark_vllm import percentile
from cdke.inference.queue import AdmissionController


CHAT = "/v1/chat/completions"
HEADERS = {"Authorization": "Bearer fixture-token"}
PROFILES = [(1, 1, .5), (1, 4, 6), (2, 1, .5), (2, 4, 6)]
OFFERED = (1, 2, 5, 10)
UPSTREAM_TIMEOUT = 32
TOTAL_TIMEOUT = 45
MAX_TOKENS = 192


def prompts(corpus_root):
    settings = development_cases(corpus_root)
    system = blob("prompts/answer-v1.txt").decode().strip()
    output = []
    for corpus, (_digest, cases) in settings.items():
        ordered = sorted(cases, key=lambda item: (len(item[2]), item[0]))
        for index in (0, len(ordered) // 2, len(ordered) - 1):
            key, question, evidence = ordered[index]
            output.append((corpus, key, [
                {"role": "system", "content": system},
                {"role": "user", "content": f"/no_think\nQuestion: {question}\nEvidence: {evidence}"},
            ]))
    return output


def sample(client, payload):
    start = time.perf_counter()
    response = client.post(CHAT, json=payload)
    data = response.json()
    if response.status_code == 200 and data["model"] != payload["model"]:
        raise RuntimeError("Model changed during calibration")
    return {"http": response.status_code, "code": data.get("error", {}).get("code"),
            "elapsed_s": time.perf_counter() - start}


def metric(text, name):
    found = re.findall(rf"^{re.escape(name)}(?:\{{[^\n]*\}})? ([0-9.eE+-]+)$", text, re.M)
    return sum(float(number) for number in found)


def gpu_disconnect(app, admission, base, payload):
    async def check():
        sent = False
        observed_running = False

        async def receive():
            nonlocal sent, observed_running
            if not sent:
                sent = True
                return {"type": "http.request", "body": json.dumps(payload).encode(), "more_body": False}
            async with httpx.AsyncClient(base_url=base, trust_env=False, timeout=2) as metrics:
                async with asyncio.timeout(15):
                    while admission.snapshot()["inflight"] != 1 or not metric(
                        (await metrics.get("/metrics")).text, "vllm:num_requests_running"
                    ):
                        await asyncio.sleep(.04)
            observed_running = True
            return {"type": "http.disconnect"}

        async def send(_message):
            pass

        scope = {"type": "http", "method": "POST", "path": CHAT, "raw_path": CHAT.encode(),
                 "http_version": "1.1", "scheme": "http", "query_string": b"", "headers": [
                     (b"authorization", b"Bearer fixture-token"), (b"content-type", b"application/json")
                 ], "client": ("127.0.0.1", 1), "server": ("127.0.0.1", 80)}
        await asyncio.wait_for(app(scope, receive, send), 18)
        if not observed_running or admission.snapshot()["inflight"]:
            raise RuntimeError("GPU cancellation or released slot was not observed")
        async with httpx.AsyncClient(base_url=base, trust_env=False, timeout=2) as metrics:
            async with asyncio.timeout(8):
                while metric((await metrics.get("/metrics")).text, "vllm:num_requests_running"):
                    await asyncio.sleep(.1)
        return {"disconnected_while_vllm_running": True, "gateway_slots_after": 0, "vllm_running_after": 0}

    return asyncio.run(check())


def exercise(base, gateway, model, memory, container, cases, restart, checkpoint):
    def body(index):
        return {"model": model["served_model_name"], "messages": cases[index % len(cases)][2],
                "temperature": 0, "max_tokens": MAX_TOKENS}

    # The initial request can compile kernels specific to the development prompt.
    # Give warmup its own budget, then enforce the selected budget on every measured wave.
    warmup = []
    with TestClient(gateway(AdmissionController(1, 0, 1), timeout_s=100), headers=HEADERS) as client:
        for index in (0, len(cases) - 1):
            result = sample(client, body(index))
            if result["http"] != 200 and result["code"] != "incomplete_runtime_response":
                raise RuntimeError(f"Development warmup failed: {result}")
            warmup.append(result["elapsed_s"])
    print(f"Development warmup complete in {sum(warmup):.2f}s", flush=True)

    rows = []
    for running, waiting, wait in PROFILES:
        queue = AdmissionController(running, waiting, wait)
        app = gateway(queue, upstream_timeout_s=UPSTREAM_TIMEOUT, timeout_s=TOTAL_TIMEOUT)
        with TestClient(app, headers=HEADERS) as client:
            for offered in OFFERED:
                before = client.get("/metrics").text
                start = time.perf_counter()
                with ThreadPoolExecutor(max_workers=offered) as pool:
                    measured = list(pool.map(lambda index: sample(client, body(index)), range(offered)))
                elapsed = time.perf_counter() - start
                after = client.get("/metrics").text
                valid = [row["elapsed_s"] for row in measured if row["http"] == 200]
                labels = Counter(str(row["http"]) for row in measured)
                unexpected = [row for row in measured if row["http"] not in (200, 429, 504)
                              and row["code"] != "incomplete_runtime_response"]
                if unexpected:
                    raise RuntimeError(f"Unexpected capacity observation for {offered}: {measured}")
                waits = [metric(after, f"cdke_gateway_queue_wait_seconds_{end}") -
                         metric(before, f"cdke_gateway_queue_wait_seconds_{end}") for end in ("sum", "count")]
                rows.append({
                    "active": running, "waiting": waiting, "queue_wait_s": wait, "offered": offered,
                    "http_counts": dict(labels), "valid_p50_s": percentile(valid, .5) if valid else None,
                    "valid_p95_s": percentile(valid, .95) if valid else None, "valid_requests_per_s": len(valid) / elapsed,
                    "observed_queue_wait_mean_s": waits[0] / waits[1] if waits[1] else None,
                    "vram_mib_sample_after_wave": memory(), "samples": measured,
                })
                print(f"slots={running} queue={waiting} offered={offered}: {dict(labels)}", flush=True)

    report = {
        "max_tokens": MAX_TOKENS, "upstream_timeout_s": UPSTREAM_TIMEOUT, "total_timeout_s": TOTAL_TIMEOUT,
        "development_cases": [[corpus, key] for corpus, key, _ in cases],
        "waves": rows,
        "unmeasured_warmup_s": warmup,
    }
    checkpoint.write_bytes((json.dumps(report, indent=2) + "\n").encode())
    cancellation_queue = AdmissionController(1, 0, 1)
    report["cancellation"] = gpu_disconnect(gateway(cancellation_queue), cancellation_queue, base, body(5))
    if restart:
        with TestClient(gateway(AdmissionController(1, 1, 2)), headers=HEADERS) as client:
            command("docker", "stop", "-t", "10", container)
            outage = sample(client, body(0))
            if outage["http"] != 503 or outage["code"] != "runtime_unavailable":
                raise RuntimeError(f"Unexpected runtime outage observation: {outage}")
            if client.get("/healthz").status_code != 200 or client.get("/healthz?ready=true").status_code != 503:
                raise RuntimeError("Process and runtime health were not distinguished")
            print("Typed outage observed. Restarting dedicated runtime.", flush=True)
            command("docker", "start", container)
            if ready(container) != base:
                raise RuntimeError("Runtime endpoint changed during restart")
            restored = sample(client, body(0))
            if restored["http"] != 200 or client.get("/healthz?ready=true").status_code != 200:
                raise RuntimeError(f"Runtime recovered without valid generation: {restored}")
            report["restart"] = {"outage": outage, "restored": restored}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument("--corpus-root", type=Path, required=True)
    parser.add_argument("--receipt-dir", type=Path, required=True)
    parser.add_argument("--model")
    args = parser.parse_args()
    raw = (ROOT / "models/manifest.yaml").read_bytes()
    lock = json.loads((ROOT / "ops/runtime-lock.yaml").read_bytes())
    assert sha256(raw).hexdigest() == lock["model_manifest_sha256"]
    cases = prompts(args.corpus_root)
    args.receipt_dir.mkdir(parents=True, exist_ok=True)
    models = [item for item in json.loads(raw)["models"] if args.model in (None, item["served_model_name"])]
    if not models:
        parser.error("Unknown served model alias")
    for model in models:
        alias = model["served_model_name"]
        target = args.receipt_dir / f"{alias}.json"
        if target.exists():
            parser.error("Receipt already exists")
        checkpoint = args.receipt_dir / f"{alias}-capacity.json"
        report = run(model, lock, args.model_root.resolve(strict=True),
                     lambda *values: exercise(*values, cases, restart=alias.startswith("gemma"), checkpoint=checkpoint))
        with target.open("x", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
