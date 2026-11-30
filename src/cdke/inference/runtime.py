"""Observed vLLM availability counters for the local inference boundary."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RuntimeTelemetry:
    failures_total: int = 0
    recoveries_total: int = 0
    timeouts_total: int = 0
    cancellations_total: int = 0
    queue_wait_seconds_count: int = 0
    queue_wait_seconds_sum: float = 0.0
    generation_duration_seconds_count: int = 0
    generation_duration_seconds_sum: float = 0.0
    prompt_tokens_total: int = 0
    completion_tokens_total: int = 0
    available: bool = False
    _observed: bool = False

    def failure(self, *, timeout: bool = False) -> None:
        self.failures_total += 1
        self.timeouts_total += int(timeout)
        self.available = False
        self._observed = True

    def queued(self, waited: float) -> None:
        self.queue_wait_seconds_count += 1
        self.queue_wait_seconds_sum += waited

    def success(self, elapsed: float, prompt_tokens: int, completion_tokens: int) -> None:
        if self._observed and not self.available:
            self.recoveries_total += 1
        self.available = True
        self._observed = True
        self.generation_duration_seconds_count += 1
        self.generation_duration_seconds_sum += elapsed
        self.prompt_tokens_total += prompt_tokens
        self.completion_tokens_total += completion_tokens

    def metrics(self) -> str:
        counters = {
            "runtime_failures_total": self.failures_total,
            "runtime_recoveries_total": self.recoveries_total,
            "runtime_timeouts_total": self.timeouts_total,
            "cancellations_total": self.cancellations_total,
            "prompt_tokens_total": self.prompt_tokens_total,
            "completion_tokens_total": self.completion_tokens_total,
        }
        output = f"# TYPE cdke_gateway_runtime_available gauge\ncdke_gateway_runtime_available {int(self.available)}\n"
        for key, value in counters.items():
            output += f"# TYPE cdke_gateway_{key} counter\ncdke_gateway_{key} {value}\n"
        for key, count, total in (
            ("queue_wait_seconds", self.queue_wait_seconds_count, self.queue_wait_seconds_sum),
            ("generation_duration_seconds", self.generation_duration_seconds_count, self.generation_duration_seconds_sum),
        ):
            output += (f"# TYPE cdke_gateway_{key} summary\ncdke_gateway_{key}_count {count}\n"
                       f"cdke_gateway_{key}_sum {total}\n")
        return output
