"""Versioned, domain-neutral OpenAI-compatible local inference gateway."""

from __future__ import annotations

import hmac
import hashlib
from typing import Any, Literal

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from cdke.inference.embeddings import EmbeddingProfile
from cdke.inference.queue import AdmissionController, QueueFull
from cdke.inference.runtime import RuntimeTelemetry


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[ChatMessage] = Field(min_length=1)
    max_tokens: int | None = Field(default=None, ge=1)
    temperature: float | None = Field(default=None, ge=0)
    stream: bool = False
    stream_options: dict[str, bool] | None = None
    ignore_eos: bool | None = None


class CompletionRequest(BaseModel):
    model: str
    prompt: str = Field(min_length=1)
    max_tokens: int | None = Field(default=None, ge=1)
    temperature: float | None = Field(default=None, ge=0)
    ignore_eos: bool | None = None
    stream: bool = False
    stream_options: dict[str, bool] | None = None


class EmbeddingRequest(BaseModel):
    model: str
    input: list[str] = Field(min_length=1, max_length=32)
    input_type: Literal["query", "passage"]


def error_response(status: int, code: str) -> JSONResponse:
    headers = {"Retry-After": "1"} if status == 429 else None
    return JSONResponse(status_code=status, content={"error": {"code": code, "type": "gateway_error"}},
                        headers=headers)


def artifact_digest(model: dict[str, Any]) -> str:
    lines = "".join(f"{name} {info['sha256']}\n" for name, info in sorted(model["files"].items()))
    return hashlib.sha256(lines.encode("ascii")).hexdigest()


def create_app(
    model: dict[str, Any], *, runtime_url: str, token: str,
    runtime_version: str, transport: httpx.AsyncBaseTransport | None = None,
    timeout_s: float = 180.0, queue: AdmissionController | None = None,
    embedding_profile: EmbeddingProfile | None = None,
) -> FastAPI:
    if not token or not model.get("served_model_name") or not model.get("revision") or not model.get("files"):
        raise ValueError("Gateway requires a token and pinned model identity")
    if not runtime_url.startswith("http://") and not runtime_url.startswith("https://"):
        raise ValueError("Runtime URL must be HTTP(S)")
    if timeout_s <= 0:
        raise ValueError("Runtime timeout must be positive")

    app = FastAPI(title="CDKE local inference gateway", version="1.0.0")
    admission = queue or AdmissionController(max_running=1, max_waiting=1, wait_timeout_s=30.0)
    telemetry = RuntimeTelemetry()
    model_digest = artifact_digest(model)

    @app.middleware("http")
    async def authenticate_generation(request: Request, call_next):
        if request.url.path.startswith("/v1/"):
            supplied = request.headers.get("authorization", "")
            if not hmac.compare_digest(supplied, "Bearer " + token):
                return error_response(401, "unauthorized")
            if request.method == "POST":
                if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
                    return error_response(415, "unsupported_media_type")
                length = request.headers.get("content-length")
                if length is not None:
                    try:
                        if int(length) > 65536:
                            return error_response(413, "request_too_large")
                    except ValueError:
                        return error_response(400, "invalid_content_length")
                chunks = []
                size = 0
                async for chunk in request.stream():
                    size += len(chunk)
                    if size > 65536:
                        return error_response(413, "request_too_large")
                    chunks.append(chunk)
                request._body = b"".join(chunks)
        return await call_next(request)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "model": str(model["served_model_name"])}

    @app.get("/v1/models")
    async def models() -> dict[str, object]:
        return {"object": "list", "data": [{
            "id": model["served_model_name"], "object": "model", "owned_by": "local",
            "cdke": {"model_id": model["id"], "model_revision": model["revision"],
                     "artifact_sha256": model_digest, "runtime": runtime_version},
        }]}

    @app.get("/metrics", response_class=PlainTextResponse)
    async def metrics() -> str:
        current = admission.snapshot()
        return "".join(
            f"# TYPE cdke_gateway_{key} {'counter' if key in {'rejected', 'timeouts'} else 'gauge'}\n"
            f"cdke_gateway_{key} {value}\n"
            for key, value in current.items()
        ) + telemetry.metrics()

    @app.post("/v1/embeddings", response_model=None)
    async def embeddings(body: EmbeddingRequest) -> dict[str, object] | JSONResponse:
        if embedding_profile is None:
            return error_response(503, "embedding_unavailable")
        if body.model != embedding_profile.model["served_model_name"]:
            return error_response(400, "unknown_embedding_model")
        try:
            return await run_in_threadpool(embedding_profile.embed, body.input, input_type=body.input_type)
        except ValueError:
            return error_response(422, "invalid_embedding_input")

    async def forward_generation(body: ChatRequest | CompletionRequest, request: Request, path: str):
        auth = request.headers.get("authorization", "")
        if not hmac.compare_digest(auth, "Bearer " + token):
            return error_response(401, "unauthorized")
        if body.model != model["served_model_name"]:
            return error_response(400, "unknown_model")
        request_id = request.headers.get("x-request-id", "")
        if len(request_id) > 128 or any(ord(char) < 32 or ord(char) > 126 for char in request_id):
            return error_response(400, "invalid_request_id")
        runtime_endpoint = runtime_url.rstrip("/") + path
        payload = body.model_dump(exclude_unset=True)
        upstream_headers = {"X-Request-ID": request_id} if request_id else {}
        if body.stream:
            lease = admission.admit()
            try:
                await lease.__aenter__()
            except QueueFull:
                return error_response(429, "queue_full")
            except TimeoutError:
                return error_response(504, "queue_timeout")
            client = httpx.AsyncClient(transport=transport, timeout=timeout_s)
            try:
                upstream = await client.send(
                    client.build_request("POST", runtime_endpoint, json=payload, headers=upstream_headers),
                    stream=True,
                )
            except (httpx.TimeoutException, httpx.RequestError) as exc:
                await client.aclose()
                await lease.__aexit__(None, None, None)
                telemetry.failure()
                return error_response(504 if isinstance(exc, httpx.TimeoutException) else 503,
                                      "runtime_timeout" if isinstance(exc, httpx.TimeoutException) else "runtime_unavailable")
            if upstream.status_code != 200:
                await upstream.aclose()
                await client.aclose()
                await lease.__aexit__(None, None, None)
                telemetry.failure()
                return error_response(503 if upstream.status_code >= 500 else 502,
                                      "runtime_unavailable" if upstream.status_code >= 500 else "runtime_rejected_request")

            async def stream_events():
                completed = False
                tail = b""
                try:
                    async for chunk in upstream.aiter_bytes():
                        completed = completed or b"data: [DONE]" in tail + chunk
                        tail = (tail + chunk)[-16:]
                        yield chunk
                finally:
                    if completed:
                        telemetry.success()
                    else:
                        telemetry.failure()
                    await upstream.aclose()
                    await client.aclose()
                    await lease.__aexit__(None, None, None)

            return StreamingResponse(stream_events(), media_type="text/event-stream", headers={
                "X-CDKE-Model-Revision": str(model["revision"]),
                "X-CDKE-Weight-SHA256": str(next(iter(model["files"].values()))["sha256"]),
                "X-CDKE-Artifact-SHA256": model_digest,
                "X-CDKE-Runtime": runtime_version,
                "X-Request-ID": request_id,
            })
        try:
            async with admission.admit():
                async with httpx.AsyncClient(transport=transport, timeout=timeout_s) as client:
                    response = await client.post(
                        runtime_endpoint,
                        json=payload,
                        headers=upstream_headers,
                    )
        except QueueFull:
            return error_response(429, "queue_full")
        except TimeoutError:
            return error_response(504, "queue_timeout")
        except httpx.TimeoutException:
            telemetry.failure()
            return error_response(504, "runtime_timeout")
        except httpx.RequestError:
            telemetry.failure()
            return error_response(503, "runtime_unavailable")
        if response.status_code >= 500:
            telemetry.failure()
            return error_response(503, "runtime_unavailable")
        if response.status_code != 200:
            telemetry.failure()
            return error_response(502, "runtime_rejected_request")
        try:
            result = response.json()
        except ValueError:
            telemetry.failure()
            return error_response(502, "invalid_runtime_response")
        if not isinstance(result, dict):
            telemetry.failure()
            return error_response(502, "invalid_runtime_response")
        if result.get("model") != model["served_model_name"] or not isinstance(result.get("usage"), dict):
            telemetry.failure()
            return error_response(502, "invalid_runtime_identity")
        telemetry.success()
        result["cdke"] = {
            "request_id": request_id,
            "model_id": model["id"],
            "model_revision": model["revision"],
            "weight_sha256": next(iter(model["files"].values()))["sha256"],
            "artifact_sha256": model_digest,
            "runtime": runtime_version,
        }
        return result

    @app.post("/v1/chat/completions", response_model=None)
    async def chat(body: ChatRequest, request: Request):
        return await forward_generation(body, request, "/v1/chat/completions")

    @app.post("/v1/completions", response_model=None)
    async def completions(body: CompletionRequest, request: Request):
        return await forward_generation(body, request, "/v1/completions")

    return app
