"""Public local CDKE FastAPI contract with typed dependency failures."""

from __future__ import annotations

import threading
import uuid
from typing import Callable, Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
import psycopg
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from cdke.gateway.client import GatewayQueueFull, GatewayQueueTimeout, InvalidModelOutput
from cdke.orchestration.flow import BackendUnavailable
from cdke.retrieval.citations import CitationError
from cdke.retrieval.hybrid import RetrievalUnavailable


class PredictRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    corpus_version: Literal["v0", "v1"]
    model: Literal["qwen3-14b-awq", "gemma-3-12b-gptq-4b-128g"]
    evaluation_mode: bool = False


class PredictResponse(BaseModel):
    request_id: str
    outcome: Literal["answered", "abstained", "unresolved_gap"]
    answer: str | None
    citations: list[dict]
    gap_id: str | None
    corpus_version: str
    model: str
    degraded: bool = False


def _error(request_id: str, *, status: int, code: str, kind: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"request_id": request_id,
                        "error": {"code": code, "type": kind}})


def create_app(predict: Callable[..., dict], *, telemetry=None, open_gap_count=None,
               max_inflight: int = 8) -> FastAPI:
    if max_inflight < 1:
        raise ValueError("API inflight capacity must be positive")
    app = FastAPI(title="CDKE local application", version="1.0.0")
    lock = threading.Lock()
    counters = {"requests": 0, "inflight": 0, "unavailable": 0,
                "answered": 0, "abstained": 0, "unresolved_gap": 0,
                "model_output_errors": 0, "admission_rejected": 0,
                "inference_queue_full": 0, "inference_queue_timeout": 0}

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics() -> str:
        with lock:
            counts = counters.copy()
        gap_metric = ""
        if open_gap_count is not None:
            try:
                gaps = int(open_gap_count())
                if gaps < 0:
                    raise ValueError("Negative gap count")
                gap_metric = ("# TYPE cdke_open_gaps gauge\n"
                              f"cdke_open_gaps {gaps}\n"
                              "# TYPE cdke_gap_store_available gauge\ncdke_gap_store_available 1\n")
            except (psycopg.Error, OSError, RuntimeError, ValueError):
                gap_metric = ("# TYPE cdke_open_gaps gauge\ncdke_open_gaps NaN\n"
                              "# TYPE cdke_gap_store_available gauge\ncdke_gap_store_available 0\n")
        return ("# TYPE cdke_api_requests_total counter\n"
                f"cdke_api_requests_total {counts['requests']}\n"
                "# TYPE cdke_api_inflight gauge\n"
                f"cdke_api_inflight {counts['inflight']}\n"
                "# TYPE cdke_api_unavailable_total counter\n"
                f"cdke_api_unavailable_total {counts['unavailable']}\n"
                "# TYPE cdke_api_health gauge\ncdke_api_health 1\n"
                "# TYPE cdke_api_abstentions_total counter\n"
                f"cdke_api_abstentions_total {counts['abstained']}\n"
                "# TYPE cdke_api_unresolved_gaps_total counter\n"
                f"cdke_api_unresolved_gaps_total {counts['unresolved_gap']}\n"
                "# TYPE cdke_api_answered_total counter\n"
                f"cdke_api_answered_total {counts['answered']}\n"
                "# TYPE cdke_api_model_output_errors_total counter\n"
                f"cdke_api_model_output_errors_total {counts['model_output_errors']}\n"
                "# TYPE cdke_api_admission_rejected_total counter\n"
                f"cdke_api_admission_rejected_total {counts['admission_rejected']}\n"
                "# TYPE cdke_api_inference_queue_full_total counter\n"
                f"cdke_api_inference_queue_full_total {counts['inference_queue_full']}\n"
                "# TYPE cdke_api_inference_queue_timeout_total counter\n"
                f"cdke_api_inference_queue_timeout_total {counts['inference_queue_timeout']}\n"
                + gap_metric)

    @app.post("/predict", response_model=PredictResponse, responses={503: {"description": "Dependency unavailable"}})
    async def predict_route(body: PredictRequest, request: Request):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        if len(request_id) > 128 or any(ord(char) < 32 or ord(char) > 126 for char in request_id):
            return _error(request_id[:128], status=400, code="invalid_request_id", kind="validation")
        with lock:
            counters["requests"] += 1
            if counters["inflight"] >= max_inflight:
                counters["admission_rejected"] += 1
                admitted = False
            else:
                admitted = True
                counters["inflight"] += 1
        if not admitted:
            if telemetry is not None:
                telemetry.emit("admission_rejected", request_id=request_id, model=body.model,
                               corpus_version=body.corpus_version, outcome="api_capacity_full")
            return _error(request_id, status=429, code="api_capacity_full", kind="overload")
        if telemetry is not None:
            telemetry.emit("request_received", request_id=request_id, model=body.model,
                           corpus_version=body.corpus_version)
        try:
            result = await run_in_threadpool(predict, question=body.question,
                                             corpus_version=body.corpus_version,
                                             model=body.model, request_id=request_id,
                                             evaluation_mode=body.evaluation_mode)
            with lock:
                if result["outcome"] in {"answered", "abstained", "unresolved_gap"}:
                    counters[result["outcome"]] += 1
            return result
        except (GatewayQueueFull, GatewayQueueTimeout) as exc:
            code = ("inference_queue_full" if isinstance(exc, GatewayQueueFull)
                    else "inference_queue_timeout")
            with lock:
                counters[code] += 1
            if telemetry is not None:
                telemetry.emit("admission_rejected", request_id=request_id, model=body.model,
                               corpus_version=body.corpus_version, outcome=code)
            return _error(request_id, status=429 if isinstance(exc, GatewayQueueFull) else 504,
                          code=code, kind="overload")
        except (BackendUnavailable, RetrievalUnavailable, TimeoutError, OSError) as exc:
            with lock:
                counters["unavailable"] += 1
            if telemetry is not None:
                telemetry.emit("backend_failure", request_id=request_id, model=body.model,
                               corpus_version=body.corpus_version, error_type=type(exc).__name__)
            return _error(request_id, status=503, code="backend_unavailable", kind="infrastructure")
        except (CitationError, InvalidModelOutput) as exc:
            with lock:
                counters["model_output_errors"] += 1
            if telemetry is not None:
                telemetry.emit("response_error", request_id=request_id, model=body.model,
                               corpus_version=body.corpus_version, error_type=type(exc).__name__)
            return _error(request_id, status=502, code="invalid_model_output", kind="model_output")
        finally:
            with lock:
                counters["inflight"] -= 1

    return app
