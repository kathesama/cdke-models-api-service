"""Disposable DEI-4 transport spike; no model or persistent state."""

from __future__ import annotations

import hmac
import json
import os
import socket
import sys
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


MAX_BODY = 4096


def resolve_token(token_file: str, token_env: str) -> str:
    if token_file:
        try:
            token = Path(token_file).read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise ValueError("Required gateway identity file is unavailable") from exc
    else:
        token = token_env
    if not token:
        raise ValueError("Required gateway identity is missing")
    return token


def metrics_text(mode: str) -> str:
    if mode not in ("api", "gateway", "runtime"):
        raise ValueError("Unknown metrics role")
    return f'# HELP cdke_stub_up Disposable DEI-4/10 stub availability\n# TYPE cdke_stub_up gauge\ncdke_stub_up{{service="{mode}"}} 1\n'


def authorized(supplied: str, expected: str) -> bool:
    return bool(supplied and expected) and hmac.compare_digest(supplied, expected)


def classify_gateway_error(error: Exception) -> int:
    if isinstance(error, (TimeoutError, socket.timeout)):
        return 504
    if isinstance(error, (ConnectionError, OSError)):
        return 503
    raise TypeError("Unexpected gateway error")


class Handler(BaseHTTPRequestHandler):
    mode = ""
    token = ""
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        """The disposable spike must not log request metadata or credentials."""

    def send_json(self, status: int, payload: dict[str, object]) -> None:
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def send_text(self, status: int, data: str) -> None:
        encoded = data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def read_body(self) -> bytes | None:
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "invalid_length"})
            return None
        if size < 0 or size > MAX_BODY:
            self.send_json(413, {"error": "body_too_large"})
            return None
        return self.rfile.read(size)

    def do_GET(self) -> None:
        if self.path == "/healthz":
            self.send_json(200, {"status": "ok", "service": self.mode, "instance": socket.gethostname()})
        elif self.path == "/metrics":
            self.send_text(200, metrics_text(self.mode))
        else:
            self.send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if self.mode == "api":
            self.api_request()
        elif self.mode == "gateway":
            self.gateway_request()
        elif self.mode == "runtime":
            self.runtime_request()

    def api_request(self) -> None:
        if self.path not in ("/predict", "/probe/timeout"):
            self.send_json(404, {"error": "not_found"})
            return
        body = self.read_body()
        if body is None:
            return
        target = "/v1/delay" if self.path == "/probe/timeout" else "/v1/chat/completions"
        started = time.monotonic()
        connection = HTTPConnection("gateway", 8080, timeout=0.4)
        try:
            connection.request(
                "POST",
                target,
                body=body,
                headers={
                    "Authorization": "Bearer " + self.token,
                    "Content-Type": "application/json",
                    "X-Request-ID": "dei4-probe",
                },
            )
            response = connection.getresponse()
            data = response.read(MAX_BODY + 1)
            if len(data) > MAX_BODY:
                self.send_json(502, {"error": "oversized_gateway_reply"})
                return
            self.send_json(
                response.status,
                {"upstream": json.loads(data), "elapsed_ms": round((time.monotonic() - started) * 1000, 2), "instance": socket.gethostname()},
            )
        except (TimeoutError, ConnectionError, OSError) as exc:
            status = classify_gateway_error(exc)
            self.send_json(status, {"error": "gateway_timeout" if status == 504 else "gateway_unavailable"})
        finally:
            connection.close()

    def gateway_request(self) -> None:
        if self.path not in ("/v1/chat/completions", "/v1/delay"):
            self.send_json(404, {"error": "not_found"})
            return
        supplied = self.headers.get("Authorization", "")
        expected = "Bearer " + self.token
        if not authorized(supplied, expected):
            self.send_json(401, {"error": "unauthorized"})
            return
        body = self.read_body()
        if body is None:
            return
        if self.path == "/v1/delay":
            time.sleep(1)
            self.send_json(200, {"status": "late"})
            return
        connection = HTTPConnection("runtime", 8082, timeout=0.4)
        try:
            connection.request("POST", "/generate", body=body)
            response = connection.getresponse()
            data = response.read(MAX_BODY + 1)
            if len(data) > MAX_BODY:
                self.send_json(502, {"error": "oversized_runtime_reply"})
                return
            self.send_json(response.status, json.loads(data))
        except (TimeoutError, ConnectionError, OSError):
            self.send_json(503, {"error": "runtime_unavailable"})
        finally:
            connection.close()

    def runtime_request(self) -> None:
        if self.path != "/generate":
            self.send_json(404, {"error": "not_found"})
            return
        if self.read_body() is None:
            return
        self.send_json(200, {"id": "stub", "model": "stub", "choices": [{"message": {"content": "ok"}}]})


def serve(mode: str) -> None:
    if mode not in ("api", "gateway", "runtime"):
        raise ValueError("Unknown service role")
    token = resolve_token(
        os.environ.get("DEI4_TOKEN_FILE", ""), os.environ.get("DEI4_TOKEN", "")
    ) if mode in ("api", "gateway") else ""
    handler = type("RoleHandler", (Handler,), {"mode": mode, "token": token})
    port = {"api": 8081, "gateway": 8080, "runtime": 8082}[mode]
    ThreadingHTTPServer(("0.0.0.0", port), handler).serve_forever()


if __name__ == "__main__":
    serve(sys.argv[1])
