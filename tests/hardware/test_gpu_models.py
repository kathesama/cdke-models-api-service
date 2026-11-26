"""Validate real RTX 5090 direct-vLLM reports against the frozen inputs."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "sdd" / "changes" / "DEI-2"
MANIFEST_BYTES = (ROOT / "models" / "manifest.yaml").read_bytes()
LOCK_BYTES = (ROOT / "ops" / "runtime-lock.yaml").read_bytes()
WORKLOAD_BYTES = (ROOT / "benchmarks" / "workload-v1.json").read_bytes()
MANIFEST = json.loads(MANIFEST_BYTES)
LOCK = json.loads(LOCK_BYTES)


@pytest.mark.parametrize("model_id,slug", [
    ("Qwen/Qwen3-14B-AWQ", "qwen-final"),
    ("ISTA-DASLab/gemma-3-12b-it-GPTQ-4b-128g", "gemma-gptq-final"),
])
def test_direct_report_is_attributable_and_has_actual_gpu_measurements(model_id: str, slug: str) -> None:
    model = next(row for row in MANIFEST["models"] if row["id"] == model_id)
    direct = json.loads((EVIDENCE / f"DEI-5-{slug}-direct-benchmark.json").read_text())
    runtime = json.loads((EVIDENCE / f"DEI-5-{slug}-runtime.json").read_text())
    with (EVIDENCE / f"DEI-5-{slug}-vram.csv").open(newline="") as stream:
        vram = list(csv.DictReader(stream))
    assert direct["model_id"] == runtime["model_id"] == model_id
    assert direct["revision"] == runtime["revision"] == model["revision"]
    assert direct["manifest_sha256"] == runtime["manifest_sha256"] == hashlib.sha256(MANIFEST_BYTES).hexdigest()
    assert direct["workload_sha256"] == runtime["workload_sha256"] == hashlib.sha256(WORKLOAD_BYTES).hexdigest()
    assert runtime["runtime_lock_sha256"] == hashlib.sha256(LOCK_BYTES).hexdigest()
    assert runtime["image_id"] == LOCK["image"]["local_image_id"]
    assert runtime["weight_sha256"] == {name: info["sha256"] for name, info in model["files"].items()}
    assert runtime["weights_external_read_only"] is True
    assert runtime["dtype"] == runtime["kv_cache_dtype"] == "bfloat16"
    assert runtime["command_validated"] is True
    assert len(direct["measurements"]) == 30
    assert {level: sum(row["concurrency"] == level for row in direct["measurements"])
            for level in (1, 2)} == {1: 10, 2: 20}
    assert all(row["prompt_tokens"] > 0 and row["completion_tokens"] > 1 and
               row["time_to_first_token_s"] > 0 and row["decode_tokens_per_second"] > 0
               for row in direct["measurements"])
    assert len(vram) >= 3
    assert all("RTX 5090" in row["gpu"] for row in vram)
    assert 0 < max(int(row["memory_used_mib"].strip()) for row in vram) < LOCK["host"]["gpu_memory_mib"]


def test_quantization_methods_are_explicitly_distinct() -> None:
    methods = LOCK["effective_weight_methods"]
    assert "AWQ 4-bit" in methods["Qwen/Qwen3-14B-AWQ"]
    assert "GPTQ symmetric 4-bit" in methods["ISTA-DASLab/gemma-3-12b-it-GPTQ-4b-128g"]
