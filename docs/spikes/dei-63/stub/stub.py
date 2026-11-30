"""CPU-only contract fixture. Never use it as the production gateway."""

import hmac
import json
import os
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
from uuid import uuid4

MODEL = "cdke-spike-synthetic"
IDENTITY = {
    "model_id": MODEL,
    "model_revision": "fixture-v1",
    "weight_sha256": "0" * 64,
    "artifact_sha256": "0" * 64,
    "runtime": "synthetic-cpu",
}
ROUTES = {
    "/healthz": "GET",
    "/metrics": "GET",
    "/v1/models": "GET",
    "/v1/chat/completions": "POST",
}
INFERENCE = {"/v1/models", "/v1/chat/completions"}
MAX_BODY = 8192
CASE_ID = re.compile(r"[a-z0-9-]{1,64}")
METRICS = (
    "# HELP cdke_spike_up Synthetic origin health.\n"
    "# TYPE cdke_spike_up gauge\n"
    "cdke_spike_up 1\n"
)


def valid_chat(value):
    if not isinstance(value, dict) or value.keys() - {
        "model", "messages", "max_tokens", "stream", "temperature"
    }:
        return False
    messages = value.get("messages")
    maximum = value.get("max_tokens", 192)
    temperature = value.get("temperature")
    return (
        isinstance(value.get("model"), str) and bool(value["model"])
        and isinstance(messages, list) and bool(messages)
        and all(
            isinstance(item, dict) and item.keys() == {"role", "content"}
            and item["role"] in ("system", "user", "assistant")
            and isinstance(item["content"], str) and bool(item["content"])
            for item in messages
        )
        and type(maximum) is int and maximum > 0
        and type(value.get("stream", False)) is bool
        and (temperature is None or (type(temperature) in (int, float) and 0 <= temperature <= 2))
    )


def make_handler(bearer, delay, observe, sleep):
    expected = f"Bearer {bearer}".encode()

    class Origin(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()

        def log_message(self, *_args):
            pass

        def reply(self, status, body, request_id=None):
            is_text = isinstance(body, str)
            encoded = (body if is_text else json.dumps(body)).encode()
            self.send_response(status)
            mime = "text/plain; version=0.0.4; charset=utf-8" if is_text else "application/json"
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(encoded)))
            if request_id:
                self.send_header("X-Request-ID", request_id)
            self.send_header("Connection", "close")
            self.close_connection = True
            try:
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(encoded)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def error(self, status, code):
            self.reply(status, {"error": {"type": "gateway_error", "code": code}})

        def event(self, stage, route):
            candidate = self.headers.get("X-Spike-Case", "")
            observe({
                "case": candidate if CASE_ID.fullmatch(candidate) else "unspecified",
                "stage": stage,
                "route": route if route in ROUTES else "unmatched",
            })

        def dispatch(self):
            raw_path = self.requestline.split()[1]
            route, _, query = raw_path.partition("?")
            self.event("received", route)
            if route not in ROUTES:
                self.event("denied", route)
                return self.error(404, "not_found")
            if ROUTES[route] != self.command:
                self.event("denied", route)
                return self.error(405, "method_not_allowed")
            if route in INFERENCE and not hmac.compare_digest(
                self.headers.get("Authorization", "").encode(), expected
            ):
                self.event("denied", route)
                return self.error(401, "unauthorized")
            if route == "/v1/chat/completions":
                return self.complete(route)
            if route == "/healthz":
                ready = parse_qs(query, keep_blank_values=True).get("ready", ["false"])[-1]
                if ready not in ("true", "false", "1", "0"):
                    self.event("denied", route)
                    return self.error(422, "invalid_request")
                response = {
                    "status": "ok", "model": MODEL,
                    "runtime_ready": True if ready in ("true", "1") else None,
                }
            elif route == "/metrics":
                response = METRICS
            else:
                response = {"object": "list", "data": [
                    {"id": MODEL, "object": "model", "owned_by": "local", "cdke": IDENTITY}
                ]}
            self.event("handled", route)
            self.reply(200, response)

        def complete(self, route):
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                length = -1
            error = None
            if self.headers.get_content_type() != "application/json":
                error = 415, "unsupported_media_type"
            elif length > MAX_BODY:
                # Drain only a bounded body so a normal 413 can reach the client.
                if length <= 2 * MAX_BODY and not self.headers.get("Transfer-Encoding"):
                    try:
                        self.rfile.read(length)
                    except TimeoutError:
                        pass
                error = 413, "request_too_large"
            elif length <= 0 or self.headers.get("Transfer-Encoding"):
                error = 422, "invalid_request"
            else:
                try:
                    payload = json.loads(self.rfile.read(length))
                except (ValueError, TimeoutError):
                    payload = None
                if not valid_chat(payload):
                    error = 422, "invalid_request"
                elif payload.get("stream"):
                    error = 400, "unsupported_streaming"
                elif payload["model"] != MODEL:
                    error = 422, "invalid_request"
            if error:
                self.event("denied", route)
                return self.error(*error)
            self.event("handled", route)
            sleep(delay)
            request_id = uuid4().hex
            self.reply(200, {
                "id": f"chatcmpl-{request_id}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": MODEL,
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": "Synthetic completion."},
                    "finish_reason": "stop",
                }],
                "usage": {"prompt_tokens": 4, "completion_tokens": 2, "total_tokens": 6},
                "cdke": dict(IDENTITY, request_id=request_id),
            }, request_id)

        do_GET = do_POST = do_HEAD = do_OPTIONS = do_PUT = do_PATCH = do_DELETE = dispatch

    return Origin


def main():
    bearer = Path(os.environ["SPIKE_BEARER_FILE"]).read_text(encoding="utf-8").strip()
    delay = int(os.environ.get("SPIKE_DELAY_SECONDS", "0"))
    if not bearer or delay not in (0, 75, 180):
        raise SystemExit("Invalid spike bearer or delay")
    handler = make_handler(
        bearer, delay, lambda event: print(json.dumps(event), flush=True), time.sleep
    )
    with ThreadingHTTPServer(("0.0.0.0", 8080), handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
