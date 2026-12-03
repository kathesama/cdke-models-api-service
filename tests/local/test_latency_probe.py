"""Exercise benchmark profiles without allocating a GPU."""

import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/local-checks"))
import measure_local_gateway as probe  # noqa: E402


@pytest.mark.parametrize(("option", "uses_graphs"), [(None, False), ("--cuda-graphs", True)])
def test_benchmark_selects_profile_without_changing_the_workload(monkeypatch, tmp_path, option, uses_graphs):
    model = "qwen3-14b-awq"
    receipt_dir = tmp_path / "evidence"
    args = ["measure_local_gateway.py", "--model-root", str(tmp_path),
            "--receipt-dir", str(receipt_dir), "--model", model]
    if option:
        args.append(option)
    monkeypatch.setattr(sys, "argv", args)
    calls = []

    def fake_run(profile, lock, model_root, exercise, *, cuda_graphs=False):
        assert profile["served_model_name"] == model
        assert model_root == tmp_path
        assert callable(exercise)
        assert lock["engine_configuration"]["max_model_len"] == 4096
        calls.append(cuda_graphs)
        return {"cuda_graphs_requested": cuda_graphs}

    monkeypatch.setattr(probe, "run", fake_run)
    probe.main()

    assert calls == [uses_graphs]
    assert json.loads((receipt_dir / f"{model}.json").read_bytes()) == {"cuda_graphs_requested": uses_graphs}
