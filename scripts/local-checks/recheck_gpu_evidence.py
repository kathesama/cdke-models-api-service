"""Recheck context, benchmark and calibration with execution-time identities."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
import sys

import httpx

from measure_local_gateway import ROOT, benchmark, run
from benchmark_vllm import WORKLOAD
from calibrate_gateway import exercise, prompts
from probe_gateway_context import blob, development_cases
from fetch_models import verify_complete_model


ANCHOR = ROOT / "docs/sdd/changes/DEI-56/evidence"
INPUTS = (
    "models/manifest.yaml", "ops/runtime-lock.yaml", WORKLOAD.relative_to(ROOT).as_posix(),
    "scripts/fetch_models.py", "scripts/benchmark_vllm.py",
    "scripts/local-checks/measure_local_gateway.py", "scripts/local-checks/calibrate_gateway.py",
    "scripts/local-checks/probe_gateway_context.py", "scripts/local-checks/recheck_gpu_evidence.py",
    "src/cdke/inference/api.py", "src/cdke/inference/runtime.py", "src/cdke/inference/queue.py",
)


def now():
    return datetime.now(timezone.utc).isoformat()


def fingerprints():
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in INPUTS}


def context(base, model, cases):
    system = blob("prompts/answer-v1.txt").decode().strip()
    result = {}
    with httpx.Client(base_url=base, timeout=10, trust_env=False) as client:
        for corpus, (corpus_digest, rows) in cases.items():
            counts = {}
            for key, question, evidence in rows:
                assert "Citation: [1] " in evidence
                request = client.post("/tokenize", json={
                    "model": model["served_model_name"],
                    "messages": [{"role": "system", "content": system},
                                 {"role": "user", "content": f"Question: {question}\nEvidence: {evidence}"}],
                    "add_generation_prompt": True,
                })
                request.raise_for_status()
                payload = request.json()
                assert payload["count"] + 192 <= min(4096, payload["max_model_len"])
                counts[key] = payload["count"]
            result[corpus] = {"index_sha256": corpus_digest, "input_tokens": counts,
                              "max_input_tokens": max(counts.values())}
    return {"output_reserve": 192, "starting_context": 4096, "citation_in_prompt": True,
            "prompt_sha256": sha256(blob("prompts/answer-v1.txt")).hexdigest(), "versions": result}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(value, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument("--corpus-root", type=Path, required=True)
    parser.add_argument("--model")
    args = parser.parse_args()
    manifest_path = ROOT / "models/manifest.yaml"
    lock = json.loads((ROOT / "ops/runtime-lock.yaml").read_bytes())
    raw = manifest_path.read_bytes()
    assert sha256(raw).hexdigest() == lock["model_manifest_sha256"]
    models = [m for m in json.loads(raw)["models"] if args.model in (None, m["served_model_name"])]
    if not models:
        parser.error("Unknown served alias")
    corpus = development_cases(args.corpus_root)
    samples = prompts(args.corpus_root)
    for model in models:
        alias = model["served_model_name"]
        start = now()
        before = fingerprints()
        head = check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        files = verify_complete_model(model, args.model_root / model["folder"])
        print(f"Complete pinned profile verified for {alias}: {len(files)} files", flush=True)
        outputs = {}

        def check(base, gateway, record, memory, container):
            outputs[57] = context(base, record, corpus)
            print("Citation-bearing tokenizer checks passed", flush=True)
            outputs[58] = benchmark(base, gateway, record, memory)
            partial = ANCHOR / "DEI-59/rechecked" / f"{alias}-checkpoint.json"
            partial.parent.mkdir(parents=True, exist_ok=True)
            outputs[59] = exercise(base, gateway, record, memory, container, samples,
                                   restart=alias.startswith("gemma"), checkpoint=partial)
            return {"checked": sorted(outputs)}

        verified = run(model, lock, args.model_root.resolve(strict=True), check)
        if fingerprints() != before:
            raise RuntimeError("A benchmark input changed during execution")
        report = {
            "observer": "Codex", "started_utc": start, "ended_utc": now(), "exit": 0,
            "command": ["python", "-B", "scripts/local-checks/recheck_gpu_evidence.py",
                        "--model-root", "<external-model-store>", "--corpus-root", "<development-corpus-store>",
                        *([] if args.model is None else ["--model", args.model])],
            "base_revision": head, "source_files_sha256_at_start_and_end": before,
            "identity": {key: value for key, value in verified.items() if key != "results"},
            "verified_pinned_files": len(files), "python": sys.version.split()[0],
        }
        for member, outcome in outputs.items():
            write(ANCHOR / f"DEI-{member}/rechecked" / f"{alias}.json", {**report, "result": outcome})
        print(f"Source-bound GPU evidence written for {alias}", flush=True)


if __name__ == "__main__":
    main()
