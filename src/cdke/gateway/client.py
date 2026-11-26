"""Pinned inference client with timeouts and a bounded failure circuit."""

from __future__ import annotations

import asyncio
import threading
import time
import re

import httpx

from cdke.orchestration.flow import BackendUnavailable


class GatewayUnavailable(BackendUnavailable):
    """The fixed inference backend failed; no alternate model is used."""


class InvalidModelOutput(RuntimeError):
    """A model produced a response that cannot be shown as the final answer."""


class GatewayQueueFull(RuntimeError):
    """The gateway has rejected inference admission."""


class GatewayQueueTimeout(RuntimeError):
    """The gateway wait queue expired before inference started."""


class GatewayClient:
    def __init__(self, base_url, token, models, *, transport=None, failure_threshold=2,
                 timeout_s=90.0, cooldown_s=30.0, clock=time.monotonic, prompt=None):
        if not base_url.startswith(("http://", "https://")) or not token or not models:
            raise ValueError("Gateway configuration is incomplete")
        if failure_threshold < 1 or timeout_s <= 0 or cooldown_s <= 0:
            raise ValueError("Gateway circuit configuration is invalid")
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.models = models
        self.transport = transport
        self.failure_threshold = failure_threshold
        self.timeout_s = timeout_s
        self.cooldown_s = cooldown_s
        self.clock = clock
        self.prompt = prompt or ("Answer only from the supplied evidence. If it lacks the answer, say "
                                 "you cannot answer. Give a short answer with citation marker [1].")
        self._lock = threading.Lock()
        self._failures = 0
        self._open_until = 0.0
        self._probe_in_progress = False

    def _acquire(self):
        with self._lock:
            now = self.clock()
            if self._open_until > now:
                raise GatewayUnavailable("Gateway circuit open")
            if self._open_until and self._probe_in_progress:
                raise GatewayUnavailable("Gateway circuit probe in progress")
            if self._open_until:
                self._probe_in_progress = True

    def _success(self):
        with self._lock:
            self._failures = 0
            self._open_until = 0.0
            self._probe_in_progress = False

    def _release_probe(self):
        with self._lock:
            self._probe_in_progress = False

    def _failure(self):
        with self._lock:
            self._failures += 1
            self._probe_in_progress = False
            if self._failures >= self.failure_threshold:
                self._open_until = self.clock() + self.cooldown_s

    def generate(self, *, question, evidence, model, request_id):
        pinned = self.models.get(model)
        if pinned is None or pinned.get("served_model_name") != model:
            raise ValueError("Requested inference profile is not pinned")
        self._acquire()
        payload = {"model": model, "messages": [
            {"role": "system", "content": self.prompt},
            {"role": "user", "content": f"Question: {question}\nEvidence: {evidence['content']}"},
        ], "temperature": 0, "max_tokens": 192, "stream": False}

        async def request_with_deadline():
            async with httpx.AsyncClient(transport=self.transport, timeout=self.timeout_s) as client:
                return await asyncio.wait_for(
                    client.post(self.base_url + "/v1/chat/completions", json=payload,
                                headers={"Authorization": "Bearer " + self.token,
                                         "X-Request-ID": request_id}),
                    timeout=self.timeout_s,
                )

        try:
            response = asyncio.run(request_with_deadline())
            if response.status_code in {429, 504}:
                try:
                    code = response.json().get("error", {}).get("code")
                except (ValueError, AttributeError):
                    code = None
                if response.status_code == 429 and code == "queue_full":
                    self._release_probe()
                    raise GatewayQueueFull("Inference queue full")
                if response.status_code == 504 and code == "queue_timeout":
                    self._release_probe()
                    raise GatewayQueueTimeout("Inference queue wait timed out")
            if response.status_code != 200:
                raise GatewayUnavailable("Gateway returned unavailable or rejected the request")
            result = response.json()
            cdke = result.get("cdke", {})
            choices = result.get("choices", [])
            if (result.get("model") != model or cdke.get("model_id") != pinned["id"]
                    or cdke.get("model_revision") != pinned["revision"]
                    or not isinstance(choices, list) or len(choices) != 1
                    or not isinstance(choices[0].get("message", {}).get("content"), str)):
                raise GatewayUnavailable("Gateway model identity or response shape differs")
            content = choices[0]["message"]["content"].strip()
            if not content:
                raise GatewayUnavailable("Gateway returned an empty answer")
        except (TimeoutError, httpx.TimeoutException, httpx.RequestError,
                ValueError, KeyError, GatewayUnavailable) as exc:
            self._failure()
            raise GatewayUnavailable("Gateway unavailable or invalid") from exc
        content = re.sub(r"\A<think>\s*</think>\s*", "", content).strip()
        if "<think>" in content or "</think>" in content:
            self._failure()
            raise InvalidModelOutput("Nonempty reasoning trace in generated answer")
        self._success()
        return content
