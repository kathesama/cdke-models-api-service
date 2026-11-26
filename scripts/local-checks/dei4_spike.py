"""Run the disposable DEI-4 Windows-to-WSL2 Docker transport spike."""

from __future__ import annotations

import json
import hashlib
import os
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ROOT / "scripts" / "local-checks" / "dei4-compose.yaml"
BASE = "http://127.0.0.1:18184"


def docker(project: str, env: dict[str, str], *args: str) -> str:
    result = subprocess.run(
        ["docker", "compose", "-p", project, "-f", str(COMPOSE), *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Docker Compose {args[0]} failed with exit {result.returncode}")
    return result.stdout.strip()


def request(path: str, *, body: bytes | None = None) -> tuple[int, dict[str, object], float]:
    start = time.monotonic()
    req = urllib.request.Request(
        BASE + path,
        data=body,
        headers={"Content-Type": "application/json"} if body is not None else {},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            return response.status, json.load(response), round((time.monotonic() - start) * 1000, 2)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error), round((time.monotonic() - start) * 1000, 2)


def expect_status(path: str, status: int, *, body: bytes | None = None) -> float:
    actual, payload, elapsed = request(path, body=body)
    if actual != status:
        raise RuntimeError(f"{path}: expected HTTP {status}, received {actual}")
    if status == 200 and path == "/predict":
        if payload.get("upstream", {}).get("choices", [{}])[0].get("message", {}).get("content") != "ok":
            raise RuntimeError("Gateway response did not traverse the runtime stub")
    return elapsed


def wait_api() -> None:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            expect_status("/healthz", 200)
            return
        except (OSError, RuntimeError):
            time.sleep(0.2)
    raise RuntimeError("API did not become healthy")


def wait_recovered() -> float:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            status, _, elapsed = request("/predict", body=b"{}")
            if status == 200:
                return elapsed
        except OSError:
            pass
        time.sleep(0.2)
    raise RuntimeError("Gateway did not recover after restart")


def assert_isolated(project: str, env: dict[str, str]) -> dict[str, object]:
    ports: dict[str, object] = {}
    for service in ("api", "gateway", "runtime"):
        container_id = docker(project, env, "ps", "-q", service)
        if not container_id:
            raise RuntimeError(f"Missing {service} container")
        result = subprocess.run(
            ["docker", "inspect", "--format", "{{json .NetworkSettings.Ports}}", container_id],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Cannot inspect {service} port exposure")
        ports[service] = json.loads(result.stdout)
    if any(bindings for bindings in ports["gateway"].values()):
        raise RuntimeError("Gateway has a published host port")
    if any(bindings for bindings in ports["runtime"].values()):
        raise RuntimeError("Runtime has a published host port")
    api_bindings = ports["api"].get("8081/tcp")
    if not api_bindings or len(api_bindings) != 1 or api_bindings[0].get("HostIp") != "127.0.0.1":
        raise RuntimeError("API is not exclusively bound to Windows loopback")
    return ports


def rejected_gateway_identity(project: str, env: dict[str, str], *, missing: bool) -> int:
    header = "{}" if missing else "{'Authorization':'Bearer invalid'}"
    code = (
        "import urllib.request,urllib.error;"
        "r=urllib.request.Request('http://gateway:8080/v1/chat/completions',"
        f"data=b'{{}}',headers={header});"
        "\ntry: urllib.request.urlopen(r,timeout=2)\n"
        "except urllib.error.HTTPError as e: print(e.code)"
    )
    output = docker(project, env, "exec", "-T", "api", "python", "-c", code)
    return int(output)


def main() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 18184))
    project = "cdke-dei4-" + secrets.token_hex(4)
    env = os.environ.copy()
    env["DEI4_TOKEN"] = secrets.token_urlsafe(32)
    evidence: dict[str, object] = {
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "command": "python scripts/local-checks/dei4_spike.py",
        "repository": ROOT.name,
        "docker_project": project,
        "api_url": BASE,
        "docker_backend": "Docker Desktop WSL2",
        "image": "python:3.12-slim-bookworm",
        "transport": "HTTP/1.1 JSON with bearer identity on private Docker bridges",
        "effective_path": "Windows loopback -> API/front -> gateway/api_private -> runtime/runtime_private",
        "stub_sha256": hashlib.sha256((COMPOSE.parent / "dei4_stub.py").read_bytes()).hexdigest(),
        "compose_sha256": hashlib.sha256(COMPOSE.read_bytes()).hexdigest(),
    }
    try:
        docker(project, env, "config", "--quiet")
        docker(project, env, "up", "-d", "--no-build", "--pull", "never")
        wait_api()
        evidence["ports"] = assert_isolated(project, env)
        evidence["invalid_identity_status"] = rejected_gateway_identity(project, env, missing=False)
        if evidence["invalid_identity_status"] != 401:
            raise RuntimeError("Gateway did not reject invalid identity")
        evidence["missing_identity_status"] = rejected_gateway_identity(project, env, missing=True)
        if evidence["missing_identity_status"] != 401:
            raise RuntimeError("Gateway did not reject missing identity")
        evidence["request_ms"] = expect_status("/predict", 200, body=b"{}")
        evidence["timeout_ms"] = expect_status("/probe/timeout", 504, body=b"{}")
        docker(project, env, "stop", "gateway")
        evidence["outage_ms"] = expect_status("/predict", 503, body=b"{}")
        docker(project, env, "start", "gateway")
        evidence["recovery_ms"] = wait_recovered()
        evidence["status"] = "passed"
        evidence["exit_code"] = 0
        return 0
    finally:
        try:
            docker(project, env, "down", "--remove-orphans")
            evidence["cleanup"] = "passed"
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            evidence["cleanup"] = "failed"
        print(json.dumps(evidence, sort_keys=True))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"DEI-4 spike failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
