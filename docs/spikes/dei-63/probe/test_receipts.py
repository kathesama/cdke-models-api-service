import io
import json
import os
import subprocess
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from bruno_receipt import EDGE_TEST, safe_results
from timing import classify, execute, main, request


class Receipts(unittest.TestCase):
    def receipt(self, **row):
        return list(safe_results([{"results": [row]}]))[0]

    def test_only_allowlisted_fields_leave_the_raw_report(self):
        receipt = self.receipt(**{
            "name": "edge-524",
            "status": "pass",
            "response": {"status": 524, "duration": 125000, "body": "never copy"},
            "testResults": [
                {"description": EDGE_TEST, "status": "pass"},
                {"description": "Expected contract for edge-524", "status": "pass"},
            ],
            "path": "private local path",
            "request": {"url": "private address", "headers": {"Authorization": "secret"}},
        })
        self.assertEqual(receipt, {
            "case": "edge-524", "status": 524, "elapsed_ms": 125000,
            "margin_above_60s_ms": 65000, "classification": "edge_read_timeout",
            "cf_ray_asserted": True, "passed": True,
        })

    def test_missing_edge_header_fails_even_on_http_success(self):
        self.assertFalse(self.receipt(name="health", status="pass", response={"status": 200})["passed"])

    def test_failed_contract_assertion_does_not_pass_with_ray_header(self):
        receipt = self.receipt(**{
            "name": "health", "status": "pass", "response": {"status": 403, "duration": 220},
            "testResults": [
                {"description": EDGE_TEST, "status": "pass"},
                {"description": "Expected contract for health", "status": "fail"},
            ],
        })
        self.assertTrue(receipt["cf_ray_asserted"])
        self.assertEqual(receipt["status"], 403)
        self.assertFalse(receipt["passed"])

    def test_receipt_rejects_a_missing_contract_assertion(self):
        receipt = self.receipt(**{
            "name": "health", "status": "pass", "response": {"status": 403},
            "testResults": [{"description": EDGE_TEST, "status": "pass"}],
        })
        self.assertTrue(receipt["cf_ray_asserted"])
        self.assertFalse(receipt["passed"])

    def test_receipt_rejects_a_report_without_http_status(self):
        receipt = self.receipt(**{
            "name": "health", "status": "pass", "response": {},
            "testResults": [
                {"description": EDGE_TEST, "status": "pass"},
                {"description": "Expected contract for health", "status": "pass"},
            ],
        })
        self.assertFalse(receipt["passed"])
        self.assertNotIn("status", receipt)

    def test_receipt_rejects_an_unversioned_case(self):
        with self.assertRaisesRegex(ValueError, "Unexpected case name"):
            self.receipt(**{
                "name": "unversioned", "status": "pass", "response": {"status": 200},
                "testResults": [
                    {"description": EDGE_TEST, "status": "pass"},
                    {"description": "Expected contract for unversioned", "status": "pass"},
                ],
            })

    def test_live_524_without_elapsed_time_fails(self):
        receipt = self.receipt(**{
            "name": "edge-524", "status": "pass", "response": {"status": 524},
            "testResults": [
                {"description": EDGE_TEST, "status": "pass"},
                {"description": "Expected contract for edge-524", "status": "pass"},
            ],
        })
        self.assertFalse(receipt["passed"])
        self.assertNotIn("margin_above_60s_ms", receipt)

    def test_deadline_without_elapsed_time_fails(self):
        receipt = self.receipt(
            name="client-deadline", status="error", response={"status": "error"},
            error="timeout of 60000ms exceeded",
        )
        self.assertFalse(receipt["passed"])

    def test_client_deadline_and_unrelated_error_remain_distinct(self):
        base = {
            "name": "client-deadline", "status": "error", "response": {"status": "error", "duration": 0},
            "runDuration": 60.1722533,
        }
        timeout = self.receipt(**base, error="timeout of 60000ms exceeded")
        failed = self.receipt(**base, error="certificate verification failed")
        self.assertEqual(timeout["classification"], "client_deadline")
        self.assertEqual(timeout["elapsed_ms"], 60172)
        self.assertNotIn("status", timeout)
        self.assertFalse(failed["passed"])
        self.assertNotIn("classification", failed)

    def test_simulated_classifier(self):
        self.assertEqual(classify(524), "edge_read_timeout")
        self.assertEqual(classify(503), "unexpected_http_status")

    def test_python_fallback_reads_only_status_and_header_presence(self):
        env = {
            "SPIKE_INFERENCE_ID": "fixture-id",
            "SPIKE_INFERENCE_SECRET": "fixture-secret",
            "SPIKE_GATEWAY_BEARER": "fixture-bearer",
        }
        with patch.dict(os.environ, env), patch("timing.http.client.HTTPSConnection") as factory:
            conn = factory.return_value
            response = conn.getresponse.return_value
            response.status = 524
            response.getheader.return_value = "fixture-ray"
            result = request("edge-524", 210)
            self.assertEqual(result["status"], 524)
            self.assertTrue(result["cf_ray_present"])
            self.assertNotIn("fixture", str(result))
            response.read.assert_not_called()
            conn.close.assert_called_once()

    def test_python_fallback_process_deadline_is_distinct(self):
        with patch("timing.subprocess.run", side_effect=subprocess.TimeoutExpired("fixture", 60)):
            result = execute("client-deadline", 60)
        self.assertEqual(result["classification"], "client_deadline")
        self.assertNotIn("status", result)
        with patch("timing.subprocess.run", return_value=subprocess.CompletedProcess([], 1)):
            self.assertEqual(execute("edge-524", 210)["classification"], "transport_or_runner_error")
        raw = b'{"status":524,"cf_ray_present":true}'
        with patch("timing.subprocess.run", return_value=subprocess.CompletedProcess([], 0, raw)):
            self.assertEqual(execute("edge-524", 210)["status"], 524)

    def test_python_fallback_cli_rejects_missing_edge_and_measures_valid_margin(self):
        for edge, duration in ((False, 125000), (True, None), (True, 30000), (True, 125000)):
            expected = edge and duration == 125000
            result = {"status": 524, "cf_ray_present": edge}
            if duration is not None:
                result["elapsed_ms"] = duration
            with (
                patch("sys.argv", ["timing.py", "edge-524"]),
                patch("timing.execute", return_value=result),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(main(), 0 if expected else 1)
            receipt = json.loads(output.getvalue())
            self.assertEqual(receipt["passed"], expected)
            self.assertEqual(receipt.get("margin_above_60s_ms"), 65000 if expected else None)


if __name__ == "__main__":
    unittest.main()
