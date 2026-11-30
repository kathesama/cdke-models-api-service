"""Bounded local inference admission."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from math import isfinite
from time import monotonic


class QueueFull(Exception):
    """The bounded wait queue has no free slot."""


class QueueWaitTimeout(TimeoutError):
    """The request did not get a slot before its queue deadline."""


class AdmissionController:
    def __init__(self, max_running: int, max_waiting: int, wait_timeout_s: float,
                 *, max_per_consumer: int | None = None):
        if max_running < 1 or max_waiting < 0 or not isfinite(wait_timeout_s) or wait_timeout_s <= 0:
            raise ValueError("Invalid inference capacity")
        total = max_running + max_waiting
        if max_per_consumer is not None and not 1 <= max_per_consumer <= total:
            raise ValueError("Invalid single-consumer capacity")
        self.max_running = max_running
        self.max_waiting = max_waiting
        self.wait_timeout_s = wait_timeout_s
        self.max_per_consumer = total if max_per_consumer is None else max_per_consumer
        self._condition = asyncio.Condition()
        self._inflight = 0
        self._queued = 0
        self._rejected = 0
        self._timeouts = 0

    def snapshot(self) -> dict[str, int]:
        return {
            "inflight": self._inflight,
            "queued": self._queued,
            "rejected": self._rejected,
            "timeouts": self._timeouts,
        }

    @asynccontextmanager
    async def admit(self):
        started = monotonic()
        async with self._condition:
            if self._inflight + self._queued >= self.max_per_consumer:
                self._rejected += 1
                raise QueueFull("Configured consumer capacity is full")
            if self._inflight < self.max_running and self._queued == 0:
                self._inflight += 1
            else:
                if self._queued >= self.max_waiting:
                    self._rejected += 1
                    raise QueueFull("Inference wait queue is full")
                self._queued += 1
                try:
                    await asyncio.wait_for(
                        self._condition.wait_for(lambda: self._inflight < self.max_running),
                        timeout=self.wait_timeout_s,
                    )
                    self._inflight += 1
                except TimeoutError as exc:
                    self._timeouts += 1
                    raise QueueWaitTimeout("Inference queue wait expired") from exc
                finally:
                    self._queued -= 1
                    self._condition.notify_all()
        try:
            yield monotonic() - started
        finally:
            async with self._condition:
                self._inflight -= 1
                self._condition.notify_all()
