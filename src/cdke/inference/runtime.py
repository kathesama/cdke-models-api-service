"""Observed vLLM availability counters for the local inference boundary."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RuntimeTelemetry:
    failures_total: int = 0
    recoveries_total: int = 0
    available: bool = False
    _observed: bool = False

    def failure(self) -> None:
        self.failures_total += 1
        self.available = False
        self._observed = True

    def success(self) -> None:
        if self._observed and not self.available:
            self.recoveries_total += 1
        self.available = True
        self._observed = True

    def metrics(self) -> str:
        return (
            "# TYPE cdke_gateway_runtime_failures_total counter\n"
            f"cdke_gateway_runtime_failures_total {self.failures_total}\n"
            "# TYPE cdke_gateway_runtime_recoveries_total counter\n"
            f"cdke_gateway_runtime_recoveries_total {self.recoveries_total}\n"
            "# TYPE cdke_gateway_runtime_available gauge\n"
            f"cdke_gateway_runtime_available {int(self.available)}\n"
        )
