"""Validate final gateway measurements against each direct-vLLM baseline."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "sdd" / "changes" / "DEI-2"
MANIFEST_HASH = hashlib.sha256((ROOT / "models" / "manifest.yaml").read_bytes()).hexdigest()
WORKLOAD_HASH = hashlib.sha256((ROOT / "benchmarks" / "workload-v1.json").read_bytes()).hexdigest()


@pytest.mark.parametrize("slug", ("qwen-final", "gemma-gptq-final"))
def test_final_gateway_has_matching_identity_and_thirty_valid_measurements(slug: str) -> None:
    direct = json.loads((EVIDENCE / f"DEI-5-{slug}-direct-benchmark.json").read_text())
    gateway = json.loads((EVIDENCE / f"DEI-5-{slug}-gateway-benchmark.json").read_text())
    pair = json.loads((EVIDENCE / f"DEI-5-{slug}-direct-vs-gateway.json").read_text())
    assert gateway["endpoint"] == "gateway"
    assert (gateway["model_id"], gateway["revision"], gateway["served_model_name"]) == (
        direct["model_id"], direct["revision"], direct["served_model_name"])
    assert gateway["manifest_sha256"] == direct["manifest_sha256"] == pair["manifest_sha256"] == MANIFEST_HASH
    assert gateway["workload_sha256"] == direct["workload_sha256"] == pair["workload_sha256"] == WORKLOAD_HASH
    assert len(gateway["measurements"]) == len(direct["measurements"]) == 30
    assert {level: sum(row["concurrency"] == level for row in gateway["measurements"])
            for level in (1, 2)} == {1: 10, 2: 20}
    assert all(row["prompt_tokens"] > 0 and row["completion_tokens"] > 1 and
               row["time_to_first_token_s"] > 0 and row["decode_tokens_per_second"] > 0
               for row in gateway["measurements"])
    assert pair["gateway_port_published"] is False
    assert pair["gateway_image_id"].startswith("sha256:")
    assert pair["runtime_image_id"].startswith("sha256:")


def test_both_gateway_cells_use_the_same_final_image() -> None:
    ids = {
        json.loads((EVIDENCE / f"DEI-5-{slug}-direct-vs-gateway.json").read_text())["gateway_image_id"]
        for slug in ("qwen-final", "gemma-gptq-final")
    }
    assert len(ids) == 1
