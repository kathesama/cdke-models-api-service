"""Allowlisted structured local CDKE request events."""

from __future__ import annotations

import hashlib
import json
import threading
from datetime import datetime, timezone
from pathlib import Path


EVENTS = {"request_received", "retrieval_started", "retrieval_completed",
          "gap_opened", "enrichment_completed", "backend_failure",
          "response_answered", "response_abstained", "response_unresolved_gap",
          "response_error", "admission_rejected"}
ERROR_TYPES = {"BackendUnavailable", "GatewayUnavailable", "RetrievalUnavailable",
               "SourceUnavailable", "CitationError", "InvalidModelOutput",
               "TimeoutError", "OSError"}


class JsonlSink:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def __call__(self, line):
        with self._lock:
            with self.path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(line + "\n")


class RequestTelemetry:
    def __init__(self, sink=print):
        self.sink = sink

    def emit(self, event, **fields):
        if event not in EVENTS:
            raise ValueError("Unknown telemetry event")
        request_id = str(fields.get("request_id", ""))
        record = {"utc": datetime.now(timezone.utc).isoformat(), "event": event,
                  "request_id_hash": hashlib.sha256(request_id.encode("utf-8")).hexdigest()[:20]}
        for key in ("model", "corpus_version", "outcome"):
            value = fields.get(key)
            if isinstance(value, str) and len(value) <= 80 and all(char.isalnum() or char in "_-:." for char in value):
                record[key] = value
        if "error_type" in fields:
            kind = fields["error_type"]
            record["error_type"] = kind if kind in ERROR_TYPES else "unknown_error"
        elapsed = fields.get("elapsed_ms")
        if isinstance(elapsed, (int, float)) and 0 <= elapsed < 3_600_000:
            record["elapsed_ms"] = round(elapsed, 3)
        self.sink(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
