"""DEI-59 admission, deadline, recovery, and disconnect checks."""

import asyncio
from hashlib import sha256
import json
import logging
from pathlib import Path
import sys

import httpx
import pytest

sys.path.append(str(Path(__file__).resolve().parents[2] / "src"))
from cdke.inference.api import create_app
from cdke.inference.queue import AdmissionController, QueueFull


PATH = "/v1/chat/completions"
HEADERS = {"Authorization": "Bearer synthetic-secret", "X-Request-ID": "synthetic-identity"}
BODY = {"model": "example", "messages": [{"role": "user", "content": "synthetic-private-prompt"}], "max_tokens": 16}
MODEL = {"id": "fixture/model", "served_model_name": "example", "revision": "a" * 40,
         "files": {"test.safetensors": {"sha256": "b" * 64}}}


def fixture_completion():
    return httpx.Response(200, json={
        "id": "fixture", "object": "chat.completion", "created": 1, "model": "example",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 16, "completion_tokens": 2, "total_tokens": 18},
    })


def app_for(upstream, **options):
    return create_app(
        MODEL, runtime_url="http://runtime:8000", token="synthetic-secret",
        runtime_version="fixture", transport=httpx.MockTransport(upstream), **options,
    )


def test_single_consumer_limit_and_waiter_cancellation():
    async def check():
        capacity = AdmissionController(1, 4, 2, max_per_consumer=2)

        async def queued():
            async with capacity.admit():
                pytest.fail("Cancelled waiter must not acquire a slot")

        async with capacity.admit():
            pending = asyncio.create_task(queued())
            await asyncio.sleep(0)
            assert capacity.snapshot()["queued"] == 1
            with pytest.raises(QueueFull):
                async with capacity.admit():
                    pytest.fail("Saturated credential must not acquire a slot")
            pending.cancel()
            with pytest.raises(asyncio.CancelledError):
                await pending
            assert capacity.snapshot()["queued"] == 0
        async with capacity.admit():
            assert capacity.snapshot()["inflight"] == 1
        assert capacity.snapshot()["inflight"] == 0

    asyncio.run(check())


def test_liveness_and_readiness_recover_and_metrics_do_not_leak(caplog):
    caplog.set_level(logging.INFO, logger="cdke.inference.api")
    running = False

    async def upstream(request):
        if not running:
            raise httpx.ConnectError("offline", request=request)
        if request.url.path == "/health":
            return httpx.Response(200)
        if request.url.path == "/tokenize":
            return httpx.Response(200, json={"count": 16, "max_model_len": 4096})
        return fixture_completion()

    async def check():
        nonlocal running
        app = app_for(upstream)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://gateway") as client:
            assert (await client.get("/healthz")).status_code == 200
            assert (await client.get("/healthz?ready=true")).status_code == 503
            failure = await client.post(PATH, json=BODY, headers=HEADERS)
            assert failure.json()["error"]["code"] == "runtime_unavailable"
            running = True
            assert (await client.get("/healthz?ready=true")).json()["runtime_ready"] is True
            assert (await client.post(PATH, json=BODY, headers=HEADERS)).status_code == 200
            metrics = (await client.get("/metrics")).text
            for sample in ("runtime_failures_total 1", "runtime_recoveries_total 1",
                           "completion_tokens_total 2", "prompt_tokens_total 16",
                           "generation_duration_seconds_count 1", "queue_wait_seconds_count 2"):
                assert sample in metrics
        assert sha256(b"synthetic-identity").hexdigest() in caplog.text
        assert "synthetic-private-prompt" not in caplog.text
        assert "synthetic-secret" not in caplog.text

    asyncio.run(check())


def test_queue_timeout_and_total_deadline_are_bounded_independently():
    async def upstream(request):
        if request.url.path == "/tokenize":
            return httpx.Response(200, json={"count": 16, "max_model_len": 4096})
        await asyncio.sleep(2)
        return fixture_completion()

    async def check():
        capacity = AdmissionController(1, 1, .02)
        app = app_for(upstream, queue=capacity, timeout_s=.1, upstream_timeout_s=.08)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://gateway") as client:
            async with capacity.admit():
                failed = await client.post(PATH, json=BODY, headers=HEADERS)
                assert (failed.status_code, failed.json()["error"]["code"]) == (504, "queue_timeout")
            slow = await client.post(PATH, json=BODY, headers=HEADERS)
            assert (slow.status_code, slow.json()["error"]["code"]) == (504, "runtime_timeout")
            assert capacity.snapshot()["inflight"] == 0
            assert capacity.snapshot()["queued"] == 0

    asyncio.run(check())


def test_client_disconnect_cancels_the_upstream_and_releases_the_slot():
    async def check():
        entered = asyncio.Event()
        cancelled = asyncio.Event()

        async def upstream(request):
            if request.url.path == "/tokenize":
                return httpx.Response(200, json={"count": 16, "max_model_len": 4096})
            entered.set()
            try:
                await asyncio.Future()
            finally:
                cancelled.set()

        capacity = AdmissionController(1, 1, .5)
        app = app_for(upstream, queue=capacity, timeout_s=2)
        sent = False

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": json.dumps(BODY).encode(), "more_body": False}
            await entered.wait()
            return {"type": "http.disconnect"}

        async def send(_message):
            pass

        scope = {"type": "http", "method": "POST", "path": PATH, "raw_path": PATH.encode(),
                 "http_version": "1.1", "scheme": "http", "query_string": b"", "headers": [
                     (b"authorization", b"Bearer synthetic-secret"), (b"content-type", b"application/json")
                 ], "client": ("127.0.0.1", 1), "server": ("127.0.0.1", 80)}
        await asyncio.wait_for(app(scope, receive, send), timeout=.8)
        assert cancelled.is_set()
        assert capacity.snapshot()["inflight"] == 0

    asyncio.run(check())
