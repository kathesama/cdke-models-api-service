import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer

from stub import MODEL, make_handler


class OriginContract(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.delays = []
        handler = make_handler("test-bearer", 75, self.events.append, self.delays.append)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def request(self, method, path, payload=None, bearer=None):
        headers = {"X-Spike-Case": "local-case"}
        if payload is not None:
            payload = json.dumps(payload)
            headers["Content-Type"] = "application/json"
        if bearer is not None:
            headers["Authorization"] = f"Bearer {bearer}"
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            conn.request(method, path, body=payload, headers=headers)
            response = conn.getresponse()
            content = response.read()
            if response.getheader("Content-Type", "").startswith("application/json"):
                content = json.loads(content)
            return response.status, content, response.getheader("X-Request-ID")
        finally:
            conn.close()

    def test_health_and_metrics_without_gateway_bearer(self):
        status, payload, _ = self.request("GET", "/healthz?ready=true")
        self.assertEqual(status, 200)
        self.assertEqual(payload, {"status": "ok", "model": MODEL, "runtime_ready": True})
        status, metrics, _ = self.request("GET", "/metrics")
        self.assertEqual(status, 200)
        self.assertIn(b"cdke_spike_up 1", metrics)
        self.assertEqual(self.delays, [])

    def test_inference_requires_bearer_before_invoking_handler(self):
        for bearer in (None, "wrong"):
            status, payload, _ = self.request("GET", "/v1/models", bearer=bearer)
            self.assertEqual(status, 401)
            self.assertEqual(payload["error"], {"type": "gateway_error", "code": "unauthorized"})
        self.assertEqual([e["stage"] for e in self.events], ["received", "denied"] * 2)

    def test_model_identity_and_completion(self):
        status, models, _ = self.request("GET", "/v1/models", bearer="test-bearer")
        self.assertEqual(status, 200)
        model = models["data"][0]
        self.assertEqual(model["id"], MODEL)
        self.assertEqual(model["object"], "model")
        self.assertEqual(len(model["cdke"]["artifact_sha256"]), 64)
        payload = {"model": MODEL, "messages": [{"role": "user", "content": "synthetic"}]}
        status, result, request_id = self.request(
            "POST", "/v1/chat/completions", payload, "test-bearer"
        )
        self.assertEqual(status, 200)
        self.assertEqual(result["object"], "chat.completion")
        self.assertEqual(result["model"], model["id"])
        self.assertEqual(result["cdke"], dict(model["cdke"], request_id=request_id))
        self.assertEqual(result["choices"][0]["message"]["role"], "assistant")
        self.assertEqual(self.delays, [75])
        self.assertNotIn("synthetic", json.dumps(self.events))
        self.assertNotIn("test-bearer", json.dumps(self.events))

    def test_rejects_stream_and_unknown_paths_and_methods(self):
        chat = {"model": MODEL, "stream": True, "messages": [{"role": "user", "content": "s"}]}
        status, body, _ = self.request("POST", "/v1/chat/completions", chat, "test-bearer")
        self.assertEqual(status, 400)
        self.assertEqual(body["error"]["code"], "unsupported_streaming")
        self.assertEqual(self.request("GET", "/v1/chat/completions")[0], 405)
        self.assertEqual(self.request("GET", "/v1/models/")[0], 404)
        self.assertEqual(self.request("GET", "/v1//models")[0], 404)
        self.assertEqual(self.delays, [])
        self.assertNotIn("handled", [e["stage"] for e in self.events])

    def test_chat_rejects_non_contract_inputs(self):
        def check(body, status):
            self.assertEqual(
                self.request("POST", "/v1/chat/completions", body, "test-bearer")[0], status
            )
        message = {"role": "user", "content": "fixture"}
        for body in (
            {"model": MODEL, "messages": []},
            {"model": MODEL, "messages": [{"role": "tool", "content": "fixture"}]},
            {"model": MODEL, "messages": [message], "temperature": False},
            {"model": MODEL, "messages": [message], "extra": True},
        ):
            check(body, 422)
        check({"model": MODEL, "messages": [dict(message, content="x" * 9000)]}, 413)
        self.assertEqual(self.delays, [])


if __name__ == "__main__":
    unittest.main()
