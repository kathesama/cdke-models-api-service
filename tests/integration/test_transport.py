"""DEI-4 internal transport behavior before a live Docker spike."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "local-checks" / "dei4_stub.py"
SPEC = importlib.util.spec_from_file_location("dei4_stub", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
stub = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = stub
SPEC.loader.exec_module(stub)


def test_gateway_rejects_missing_and_invalid_identity() -> None:
    assert stub.authorized("", "expected") is False
    assert stub.authorized("wrong", "expected") is False
    assert stub.authorized("expected", "expected") is True


def test_api_maps_gateway_timeout_to_504() -> None:
    assert stub.classify_gateway_error(TimeoutError()) == 504


def test_api_maps_gateway_connection_loss_to_503() -> None:
    assert stub.classify_gateway_error(ConnectionError()) == 503


def test_reads_scoped_secret_file_and_rejects_missing_file(tmp_path: Path) -> None:
    secret_file = tmp_path / "gateway_token"
    secret_file.write_text("test-secret", encoding="utf-8")
    assert stub.resolve_token(str(secret_file), "") == "test-secret"
    with pytest.raises(ValueError):
        stub.resolve_token(str(tmp_path / "missing"), "")


def test_stub_metrics_identify_service_without_secret() -> None:
    metrics = stub.metrics_text("api")
    assert 'cdke_stub_up{service="api"} 1' in metrics
    assert "test-secret" not in metrics
