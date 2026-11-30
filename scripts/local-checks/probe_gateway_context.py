"""Verify the candidate on a temporary pinned Docker fixture."""

from datetime import datetime, timezone
from hashlib import sha256
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[2]
SOURCE = "f9403c44176436d127f6b4afdb08d3036e380c19"
sys.path.insert(0, str(REPO / "src"))
from cdke.inference.api import create_app


def blob(path):
    return subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=REPO)


def docker(*args):
    p = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        detail = p.stderr.strip() or p.stdout.strip()
        raise RuntimeError(f"docker {args[0]} failed (exit {p.returncode}): {detail[:320]}")
    return p.stdout.strip()


def development_cases(storage):
    dev_bytes = blob("evaluation/datasets/development.json")
    development = json.loads(dev_bytes)
    export = {}
    for version in ("v0", "v1"):
        manifest = json.loads(blob(f"corpus/manifests/{version}.json"))
        expected_development = None if version == "v0" else sha256(dev_bytes).hexdigest()
        assert expected_development == manifest["development_sha256"]
        raw = (storage / manifest["relative_path"]).read_bytes()
        assert sha256(raw).hexdigest() == manifest["index_sha256"]
        rows = [json.loads(line) for line in raw.splitlines()]
        cases = []
        for query in development:
            matches = [row for row in rows if query["answerable"] and row["source_id"] == query["source_id"]]
            if matches:
                wider = max(matches, key=lambda row: (len(row["content"].encode("utf-8")), row["id"]))
                source = f"[1] {wider['source_url']} (record {wider['source_id']}, SHA-256 {wider['source_hash']})"
                cases.append((query["id"], query["question"], f"{wider['content']}\nCitation: {source}"))
        assert len(cases) == 16
        export[version] = (manifest["index_sha256"], cases)
    return export


def wait_ready(container):
    port = docker("port", container, "8000/tcp")
    assert port.startswith("127.0.0.1:")
    base = f"http://{port}"
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        try:
            response = httpx.get(f"{base}/health", timeout=2, trust_env=False)
            if response.status_code == 200:
                return base
        except httpx.RequestError:
            pass
        if docker("inspect", "--format", "{{.State.Running}}", container) != "true":
            raise RuntimeError("Pinned vLLM fixture exited before health")
        time.sleep(3)
    raise RuntimeError("Pinned vLLM fixture was not ready in 300 seconds")


def run(model, lock, cases, model_root):
    profile = lock["engine_configuration"]
    version = lock["packages"]["vllm"]
    model_folder = model_root / model["folder"]
    assert model_folder.is_dir()
    assert all((model_folder / name).is_file() for name in model["files"])
    image = lock["image"]["local_image_id"]
    image_tag = lock["image"]["local_tag"]
    assert docker("image", "inspect", "--format", "{{.Id}}", image_tag) == image
    name = f"cdke-dei57-fixture-{uuid4().hex[:10]}"
    print(f"Launching fixture for {model['served_model_name']}", flush=True)
    try:
        docker(
            "run", "-d", "--rm", "--pull", "never", "--name", name,
            "--gpus", "all", "--shm-size", "2g", "-p", "127.0.0.1::8000",
            "--mount", f"type=bind,src={model_folder},dst=/model,readonly",
            "-e", "HF_HUB_OFFLINE=1", "-e", "TRANSFORMERS_OFFLINE=1",
            "-e", "VLLM_DISABLE_COMPILE_CACHE=1",
            "-e", "CUDA_DEVICE_ORDER=PCI_BUS_ID", "-e",
            f"CUDA_VISIBLE_DEVICES={lock['host']['selection_environment']['CUDA_VISIBLE_DEVICES']}",
            image_tag, "/model", "--served-model-name", model["served_model_name"],
            "--max-model-len", str(profile["max_model_len"]),
            "--max-num-seqs", str(profile["max_num_seqs"]),
            "--gpu-memory-utilization", str(profile["gpu_memory_utilization"]),
            "--dtype", profile["dtype"], "--enforce-eager",
            "--safetensors-load-strategy", "prefetch",
        )
        base = wait_ready(name)
        gpu = docker("exec", name, "python3", "-c", "import torch; print(torch.cuda.get_device_name(0))")
        assert gpu == lock["host"]["gpu"], gpu
        print(f"Ready on {gpu}", flush=True)
        app = create_app(
            model, runtime_url=base, token="synthetic-fixture-token",
            runtime_version=f"vllm-{version}", timeout_s=45.0,
        )
        start = time.monotonic()
        response = TestClient(app).post(
            "/v1/chat/completions", headers={"Authorization": "Bearer synthetic-fixture-token"},
            json={
                "model": model["served_model_name"], "temperature": 0, "max_tokens": 192,
                "messages": [{"role": "user", "content": "Respond with exactly OK."}],
            },
        )
        elapsed_ms = round((time.monotonic() - start) * 1000)
        if response.status_code != 200:
            raise RuntimeError(f"Gateway smoke HTTP {response.status_code}: {response.json()['error']['code']}")
        result = response.json()
        assert result["cdke"]["model_revision"] == model["revision"]
        assert result["model"] == model["served_model_name"]
        prompt = blob("prompts/answer-v1.txt").decode().strip()
        output = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "model": result["cdke"],
            "gpu": gpu,
            "runtime_image": image,
            "execution_mode": "eager (contract fixture)",
            "smoke_http": response.status_code,
            "smoke_elapsed_ms": elapsed_ms,
            "smoke_usage": result["usage"],
            "context_limit": profile["max_model_len"],
            "output_reserve": 192,
            "development": {},
        }
        del output["model"]["request_id"]
        with httpx.Client(base_url=base, timeout=20, trust_env=False) as client:
            for corpus, (source_hash, samples) in cases.items():
                counts = {}
                for key, question, evidence in samples:
                    rendered = [
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": f"Question: {question}\nEvidence: {evidence}"},
                    ]
                    counted = client.post("/tokenize", json={
                        "model": model["served_model_name"], "messages": rendered, "add_generation_prompt": True,
                    })
                    if counted.status_code != 200:
                        raise RuntimeError(f"Tokenizer rejected {corpus} {key}: HTTP {counted.status_code}")
                    counts[key] = counted.json()["count"]
                output["development"][corpus] = {"index_sha256": source_hash, "input_tokens": counts}
                print(f"{corpus}: {len(counts)} development prompts, maximum {max(counts.values())} input tokens", flush=True)
        return output
    finally:
        subprocess.run(["docker", "stop", "-t", "10", name], capture_output=True, timeout=20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument("--corpus-root", type=Path, required=True)
    parser.add_argument("--receipt-dir", type=Path, required=True)
    parser.add_argument("--model", help="Run only this served model alias.")
    args = parser.parse_args()
    assert args.receipt_dir.is_dir(), args.receipt_dir
    lock = json.loads(blob("ops/runtime-lock.yaml"))
    cases = development_cases(args.corpus_root)
    manifest = json.loads(blob("models/manifest.yaml"))
    models = [m for m in manifest["models"] if args.model in (None, m["served_model_name"])]
    if not models:
        parser.error("Unknown served model alias")
    for model in models:
        receipt = args.receipt_dir / f"{model['served_model_name']}-smoke.json"
        if receipt.exists():
            parser.error("Receipt already exists. Choose a new receipt directory.")
        output = run(model, lock, cases, args.model_root.resolve(strict=True))
        with receipt.open("x", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(output, indent=2) + "\n")
        print(f"Verified {model['served_model_name']}", flush=True)


if __name__ == "__main__":
    main()
