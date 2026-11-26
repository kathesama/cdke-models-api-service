"""DEI-5 AC-05: bounded inference admission under concurrent requests."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cdke.inference.queue import AdmissionController, QueueFull


def test_admission_limits_running_and_waiting_requests() -> None:
    async def scenario() -> None:
        queue = AdmissionController(max_running=1, max_waiting=1, wait_timeout_s=1.0)
        first_entered = asyncio.Event()
        release_first = asyncio.Event()
        second_entered = asyncio.Event()

        async def first() -> None:
            async with queue.admit():
                first_entered.set()
                await release_first.wait()

        async def second() -> None:
            async with queue.admit():
                second_entered.set()

        task1 = asyncio.create_task(first())
        await first_entered.wait()
        task2 = asyncio.create_task(second())
        await asyncio.sleep(0)
        assert queue.snapshot()["queued"] == 1
        with pytest.raises(QueueFull):
            async with queue.admit():
                pass
        assert not second_entered.is_set()
        release_first.set()
        await asyncio.gather(task1, task2)
        assert second_entered.is_set()
        assert queue.snapshot() == {"inflight": 0, "queued": 0, "rejected": 1, "timeouts": 0}

    asyncio.run(scenario())


def test_wait_timeout_releases_queue_slot_for_recovery() -> None:
    async def scenario() -> None:
        queue = AdmissionController(max_running=1, max_waiting=1, wait_timeout_s=0.01)
        async with queue.admit():
            with pytest.raises(TimeoutError):
                async with queue.admit():
                    pass
        assert queue.snapshot() == {"inflight": 0, "queued": 0, "rejected": 0, "timeouts": 1}
        async with queue.admit():
            assert queue.snapshot()["inflight"] == 1

    asyncio.run(scenario())
