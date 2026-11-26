"""DEI-6: local FastAPI contract and typed errors."""

from __future__ import annotations

import sys
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.api.main import create_app
from cdke.gateway.client import GatewayQueueFull, GatewayQueueTimeout
from cdke.orchestration.flow import BackendUnavailable
from cdke.retrieval.citations import CitationError
from cdke.telemetry import RequestTelemetry


BODY = {"question": 'Which organization publishes the Portal dataset "A"?',
        "corpus_version": "v1", "model": "qwen3-14b-awq", "evaluation_mode": True}


def test_predict_health_metrics_and_openapi_contract() -> None:
    seen = []

    def predict(**kwargs):
        seen.append(kwargs)
        return {"request_id": kwargs["request_id"], "outcome": "abstained", "answer": None,
                "citations": [], "gap_id": None, "corpus_version": "v1",
                "model": kwargs["model"], "degraded": False}

    client = TestClient(create_app(predict))
    response = client.post("/predict", json=BODY, headers={"X-Request-ID": "req-123"})
    assert response.status_code == 200
    assert response.json()["request_id"] == "req-123"
    assert seen[0]["evaluation_mode"] is True
    assert client.get("/healthz").json()["status"] == "ok"
    assert "cdke_api_requests_total" in client.get("/metrics").text
    paths = client.get("/openapi.json").json()["paths"]
    assert "/predict" in paths and "/healthz" in paths and "/metrics" in paths


def test_backend_outage_is_typed_503_and_no_fallback() -> None:
    def predict(**kwargs):
        raise BackendUnavailable("synthetic source outage")

    response = TestClient(create_app(predict)).post("/predict", json=BODY)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "backend_unavailable"
    assert response.json()["error"]["type"] == "infrastructure"


def test_invalid_model_or_request_id_rejected_before_predictor() -> None:
    client = TestClient(create_app(lambda **kwargs: None))
    assert client.post("/predict", json={**BODY, "model": "cpu-fallback"}).status_code == 422
    assert client.post("/predict", json=BODY, headers={"X-Request-ID": "a\ninvalid"}).status_code in {400, 422}


def test_invalid_model_citation_is_typed_model_output_error() -> None:
    def predict(**kwargs):
        raise CitationError("fabricated source")

    response = TestClient(create_app(predict)).post("/predict", json=BODY)
    assert response.status_code == 502
    assert response.json()["error"] == {"code": "invalid_model_output", "type": "model_output"}


def test_abstention_and_outage_metrics_keep_api_health_separate() -> None:
    lines = []
    telemetry = RequestTelemetry(sink=lines.append)
    def abstain(**kwargs):
        return {"request_id": kwargs["request_id"], "outcome": "abstained", "answer": None,
                "citations": [], "gap_id": None, "corpus_version": "v1",
                "model": kwargs["model"], "degraded": False}

    client = TestClient(create_app(abstain, telemetry=telemetry))
    assert client.post("/predict", json=BODY).status_code == 200
    metrics = client.get("/metrics").text
    assert "cdke_api_abstentions_total 1" in metrics
    assert "cdke_api_unavailable_total 0" in metrics
    assert "cdke_api_health 1" in metrics
    assert '"event":"request_received"' in lines[0]


def test_open_gap_gauge_comes_from_persistent_state() -> None:
    client = TestClient(create_app(lambda **kwargs: None, open_gap_count=lambda: 3))
    assert "cdke_open_gaps 3" in client.get("/metrics").text


def test_gateway_saturation_maps_to_declared_api_status_without_outage() -> None:
    for error, status, code in ((GatewayQueueFull(), 429, "inference_queue_full"),
                                (GatewayQueueTimeout(), 504, "inference_queue_timeout")):
        def saturated(**kwargs):
            raise error

        client = TestClient(create_app(saturated))
        response = client.post("/predict", json=BODY)
        assert response.status_code == status
        assert response.json()["error"]["code"] == code
        assert "cdke_api_unavailable_total 0" in client.get("/metrics").text


def test_api_admission_rejects_above_local_inflight_limit_and_recovers() -> None:
    entered = threading.Event()
    release = threading.Event()
    calls = []

    def predict(**kwargs):
        calls.append(kwargs["request_id"])
        if len(calls) == 1:
            entered.set()
            assert release.wait(timeout=5)
        return {"request_id": kwargs["request_id"], "outcome": "abstained", "answer": None,
                "citations": [], "gap_id": None, "corpus_version": "v1",
                "model": kwargs["model"], "degraded": False}

    client = TestClient(create_app(predict, max_inflight=1))
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(client.post, "/predict", json=BODY, headers={"X-Request-ID": "admit-1"})
        assert entered.wait(timeout=5)
        assert "cdke_api_inflight 1" in client.get("/metrics").text
        rejected = client.post("/predict", json=BODY, headers={"X-Request-ID": "admit-2"})
        assert rejected.status_code == 429
        assert rejected.json()["error"]["code"] == "api_capacity_full"
        assert "cdke_api_admission_rejected_total 1" in client.get("/metrics").text
        release.set()
        assert first.result(timeout=5).status_code == 200
    assert client.post("/predict", json=BODY, headers={"X-Request-ID": "admit-3"}).status_code == 200
    assert calls == ["admit-1", "admit-3"]
