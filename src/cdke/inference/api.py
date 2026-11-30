"""Versioned HTTP/JSON boundary for the private vLLM runtime."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import logging
import math
from time import monotonic
from typing import Annotated, Any, Literal
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.exceptions import HTTPException

from cdke.inference.queue import AdmissionController, QueueFull, QueueWaitTimeout
from cdke.inference.runtime import RuntimeTelemetry


CHAT_PATH = "/v1/chat/completions"
MODELS_PATH = "/v1/models"
MAX_BODY_BYTES = 64 * 1024
INITIAL_CONTEXT = 4096
DEFAULT_MAX_TOKENS = 192
TokenCount = Annotated[int, Field(strict=True, ge=0)]
bearer = HTTPBearer(auto_error=False)
logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str = Field(min_length=1)
    messages: list[ChatMessage] = Field(min_length=1)
    max_tokens: int = Field(default=DEFAULT_MAX_TOKENS, strict=True, ge=1)
    temperature: float | None = Field(default=None, strict=True, ge=0, le=2)
    stream: bool = Field(default=False, strict=True)


class ArtifactIdentity(BaseModel):
    model_id: str
    model_revision: str
    weight_sha256: str
    artifact_sha256: str
    runtime: str


class GenerationIdentity(ArtifactIdentity):
    request_id: str


class TokenUsage(BaseModel):
    prompt_tokens: TokenCount
    completion_tokens: TokenCount
    total_tokens: TokenCount


class AssistantMessage(BaseModel):
    role: Literal["assistant"]
    content: str | None


class CompletionChoice(BaseModel):
    index: TokenCount
    message: AssistantMessage
    finish_reason: str = Field(min_length=1)


class RuntimeCompletion(BaseModel):
    id: str
    object: Literal["chat.completion"]
    created: TokenCount
    model: str
    choices: list[CompletionChoice] = Field(min_length=1)
    usage: TokenUsage


class ChatCompletion(RuntimeCompletion):
    cdke: GenerationIdentity


class ActiveModel(BaseModel):
    id: str
    object: Literal["model"] = "model"
    owned_by: Literal["local"] = "local"
    cdke: ArtifactIdentity


class ModelList(BaseModel):
    object: Literal["list"] = "list"
    data: list[ActiveModel]


class GatewayErrorDetail(BaseModel):
    code: str
    type: Literal["gateway_error"] = "gateway_error"


class GatewayError(BaseModel):
    error: GatewayErrorDetail


class HealthReport(BaseModel):
    status: Literal["ok"]
    model: str
    runtime_ready: bool | None = None


class Tokenization(BaseModel):
    count: TokenCount
    max_model_len: Annotated[int, Field(strict=True, gt=0)]


def error_response(status: int, code: str) -> JSONResponse:
    headers = {"Retry-After": "1"} if status == 429 else None
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "type": "gateway_error"}},
        headers=headers,
    )


def artifact_digest(model: dict[str, Any]) -> str:
    lines = "".join(f"{name} {info['sha256']}\n" for name, info in sorted(model["files"].items()))
    return hashlib.sha256(lines.encode("ascii")).hexdigest()


def runtime_response_error(response: httpx.Response, telemetry: RuntimeTelemetry) -> JSONResponse | None:
    if response.status_code == 200:
        return None
    if response.status_code == 429:
        return error_response(429, "runtime_capacity")
    telemetry.failure(timeout=response.status_code == 504)
    if response.status_code == 504:
        return error_response(504, "runtime_timeout")
    if response.status_code >= 500:
        return error_response(503, "runtime_unavailable")
    return error_response(502, "runtime_rejected_request")


def create_app(
    model: dict[str, Any], *, runtime_url: str, token: str, runtime_version: str,
    transport: httpx.AsyncBaseTransport | None = None, timeout_s: float = 45.0,
    upstream_timeout_s: float | None = None,
    queue: AdmissionController | None = None, context_limit: int = INITIAL_CONTEXT,
) -> FastAPI:
    required_identity = ("id", "served_model_name", "revision", "files")
    if not token or not runtime_version or not all(model.get(key) for key in required_identity):
        raise ValueError("Gateway requires a token and pinned model identity")
    if not runtime_url.startswith(("http://", "https://")):
        raise ValueError("Runtime URL must be HTTP(S)")
    if not math.isfinite(timeout_s) or timeout_s <= 0 or context_limit <= 1:
        raise ValueError("Invalid timeout or context limit")
    upstream_limit = timeout_s if upstream_timeout_s is None else upstream_timeout_s
    if not math.isfinite(upstream_limit) or not 0 < upstream_limit <= timeout_s:
        raise ValueError("Upstream timeout must fit within total deadline")

    app = FastAPI(
        title="CDKE local generation gateway", version="1.0.0",
        docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False,
    )
    admission = queue or AdmissionController(max_running=1, max_waiting=1, wait_timeout_s=30.0)
    telemetry = RuntimeTelemetry()
    served_model = model["served_model_name"]
    origin = runtime_url.rstrip("/")
    credential = f"Bearer {token}".encode()
    identity = ArtifactIdentity(
        model_id=model["id"], model_revision=model["revision"],
        weight_sha256=next(iter(model["files"].values()))["sha256"],
        artifact_sha256=artifact_digest(model), runtime=runtime_version,
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, _error: RequestValidationError) -> JSONResponse:
        return error_response(422, "invalid_request")

    @app.exception_handler(HTTPException)
    async def route_error(_request: Request, error: HTTPException) -> JSONResponse:
        code = {404: "route_not_found", 405: "method_not_allowed"}.get(error.status_code, "http_error")
        response = error_response(error.status_code, code)
        if error.headers:
            response.headers.update(error.headers)
        return response

    @app.middleware("http")
    async def authenticate_and_bound_body(request: Request, call_next):
        operation = (request.method, request.url.path)
        if operation not in {("POST", CHAT_PATH), ("GET", MODELS_PATH)}:
            return await call_next(request)
        supplied = request.headers.get("authorization", "").encode()
        if not hmac.compare_digest(supplied, credential):
            return error_response(401, "unauthorized")
        if operation[0] == "GET":
            return await call_next(request)
        media_type = request.headers.get("content-type", "").partition(";")[0].strip().lower()
        if media_type != "application/json":
            return error_response(415, "unsupported_media_type")
        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                size = int(content_length)
            except ValueError:
                return error_response(400, "invalid_content_length")
            if size < 0:
                return error_response(400, "invalid_content_length")
            if size > MAX_BODY_BYTES:
                return error_response(413, "request_too_large")
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                return error_response(413, "request_too_large")
            body.extend(chunk)
        # Starlette's cached request replays this bounded body to FastAPI.
        request._body = bytes(body)
        return await call_next(request)

    @app.get("/healthz", response_model=HealthReport, response_model_exclude_none=True,
             responses={422: {"model": GatewayError}, 503: {"model": GatewayError}})
    async def healthz(ready: bool = False) -> dict[str, str | bool] | JSONResponse:
        health = {"status": "ok", "model": served_model}
        if not ready:
            return health
        try:
            async with asyncio.timeout(1), httpx.AsyncClient(transport=transport, trust_env=False) as client:
                runtime_health = await client.get(f"{origin}/health")
        except (TimeoutError, httpx.RequestError):
            return error_response(503, "runtime_unavailable")
        if runtime_health.status_code != 200:
            return error_response(503, "runtime_unavailable")
        return {**health, "runtime_ready": True}

    @app.get(
        MODELS_PATH, dependencies=[Depends(bearer)],
        responses={401: {"model": GatewayError}},
    )
    async def models() -> ModelList:
        return ModelList(data=[ActiveModel(id=served_model, cdke=identity)])

    @app.get("/metrics", response_class=PlainTextResponse)
    async def metrics() -> str:
        return "".join(
            f"# TYPE cdke_gateway_{key} {'counter' if key in {'rejected', 'timeouts'} else 'gauge'}\n"
            f"cdke_gateway_{key} {value}\n"
            for key, value in admission.snapshot().items()
        ) + telemetry.metrics()

    @app.post(
        CHAT_PATH, response_model=ChatCompletion, dependencies=[Depends(bearer)],
        responses={
            200: {"headers": {"X-Request-ID": {"schema": {"type": "string"}}}},
            **{code: {"model": GatewayError} for code in (400, 401, 413, 415, 422, 429, 502, 503, 504)},
        },
    )
    async def chat(body: ChatRequest, request: Request) -> JSONResponse:
        if body.stream:
            return error_response(400, "unsupported_streaming")
        if body.model != served_model:
            return error_response(400, "unknown_model")
        if body.max_tokens >= context_limit:
            return error_response(400, "token_budget_exceeded")
        request_id = request.headers.get("x-request-id") or uuid4().hex
        if len(request_id) > 128 or any(ord(char) < 33 or ord(char) > 126 for char in request_id):
            return error_response(400, "invalid_request_id")

        async def disconnected():
            while (await request.receive())["type"] != "http.disconnect":
                pass

        generation = asyncio.create_task(generate(body, request_id))
        watcher = asyncio.create_task(disconnected())
        try:
            completed, _ = await asyncio.wait((generation, watcher), return_when=asyncio.FIRST_COMPLETED)
            if generation in completed:
                response = generation.result()
            else:
                telemetry.cancellations_total += 1
                response = error_response(499, "client_disconnected")
        finally:
            for task in (generation, watcher):
                task.cancel()
            await asyncio.gather(generation, watcher, return_exceptions=True)
        logger.info("generation request_id_sha256=%s status=%s",
                    hashlib.sha256(request_id.encode()).hexdigest(), response.status_code)
        response.headers["X-Request-ID"] = request_id
        return response

    async def generate(body: ChatRequest, request_id: str) -> JSONResponse:
        start = monotonic()
        payload = body.model_dump(exclude_none=True)
        tokenization = {"model": served_model, "messages": payload["messages"], "add_generation_prompt": True}
        headers = {"X-Request-ID": request_id}
        try:
            async with asyncio.timeout(timeout_s), admission.admit() as waited:
                telemetry.queued(waited)
                async with asyncio.timeout(upstream_limit), httpx.AsyncClient(
                    transport=transport, timeout=upstream_limit, trust_env=False
                ) as client:
                    counted = await client.post(f"{origin}/tokenize", json=tokenization, headers=headers)
                    if counted.status_code in (400, 422):
                        return error_response(400, "invalid_prompt")
                    if problem := runtime_response_error(counted, telemetry):
                        return problem
                    tokens = Tokenization.model_validate_json(counted.content)
                    if tokens.count + body.max_tokens > min(context_limit, tokens.max_model_len):
                        return error_response(400, "token_budget_exceeded")
                    result = await client.post(f"{origin}{CHAT_PATH}", json=payload, headers=headers)
        except QueueFull:
            return error_response(429, "queue_full")
        except QueueWaitTimeout:
            return error_response(504, "queue_timeout")
        except (httpx.TimeoutException, TimeoutError):
            telemetry.failure(timeout=True)
            return error_response(504, "runtime_timeout")
        except httpx.RequestError:
            telemetry.failure()
            return error_response(503, "runtime_unavailable")
        except ValidationError:
            telemetry.failure()
            return error_response(502, "invalid_tokenizer_response")

        if problem := runtime_response_error(result, telemetry):
            return problem
        try:
            payload = result.json()
            parsed = RuntimeCompletion.model_validate(payload)
        except ValueError:
            telemetry.failure()
            return error_response(502, "invalid_runtime_response")
        if parsed.model != served_model:
            telemetry.failure()
            return error_response(502, "invalid_runtime_identity")
        if any(choice.finish_reason != "stop" or not (choice.message.content or "").strip()
               for choice in parsed.choices):
            telemetry.failure()
            return error_response(502, "incomplete_runtime_response")
        telemetry.success(monotonic() - start, parsed.usage.prompt_tokens, parsed.usage.completion_tokens)
        payload["cdke"] = {"request_id": request_id, **identity.model_dump()}
        return JSONResponse(content=payload)

    return app
