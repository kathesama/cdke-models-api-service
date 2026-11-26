"""DEI-10 local Compose health, isolation, scale and restart probe."""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ["docker", "compose", "--env-file", ".env", "-f", "ops/compose/compose.yaml"]
BASE = "http://127.0.0.1:18185"


def checked(argv: list[str], *, timeout: int = 120) -> str:
    result = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"{argv[0]} operation failed with exit {result.returncode}")
    return result.stdout.strip()


def host_context() -> dict[str, object]:
    drive = ROOT.drive[0].lower()
    wsl_root = f"/mnt/{drive}/{ROOT.relative_to(ROOT.anchor).as_posix()}"
    shell_cmd = f"cd {shlex.quote(wsl_root)} && bash scripts/local-checks/probe-host.sh"
    return json.loads(checked(["wsl", "-d", "Ubuntu", "--exec", "bash", "-lc", shell_cmd]))


def http(path: str, *, body: bytes | None = None) -> dict[str, object]:
    request = urllib.request.Request(
        BASE + path, data=body,
        headers={"Content-Type": "application/json", "Connection": "close"} if body is not None
        else {"Connection": "close"},
    )
    with urllib.request.urlopen(request, timeout=8) as response:
        if response.status != 200:
            raise RuntimeError(f"Proxy returned HTTP {response.status}")
        if path == "/metrics":
            return {"text": response.read().decode("utf-8")}
        return json.load(response)


def wait_healthy(expected_api: int) -> list[dict[str, object]]:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        rows = [json.loads(line) for line in checked(COMPOSE + ["ps", "--format", "json"]).splitlines()]
        api_count = sum(row.get("Service") == "api" for row in rows)
        if api_count == expected_api and len(rows) == expected_api + 5 and all(
            row.get("State") == "running" and row.get("Health") == "healthy" for row in rows
        ):
            return rows
        time.sleep(0.25)
    raise RuntimeError("Compose services did not all become healthy")


def count_replicas(expected: int) -> dict[str, object]:
    checked(COMPOSE + ["up", "-d", "--no-build", "--pull", "never", "--scale", f"api={expected}"])
    wait_healthy(expected)
    instances: set[str] = set()
    successes = 0
    deadline = time.monotonic() + 20
    while successes < max(30, expected * 15) and time.monotonic() < deadline:
        try:
            health = http("/healthz")
            if health.get("service") != "api":
                raise RuntimeError("Proxy health route did not reach API")
            instances.add(str(health["instance"]))
            successes += 1
        except (OSError, urllib.error.URLError):
            time.sleep(0.1)
    if successes < max(30, expected * 15) or len(instances) != expected:
        raise RuntimeError(f"Proxy reached {len(instances)} of {expected} expected API instances")
    return {"api_replicas": expected, "successful_requests": successes, "distinct_instances": len(instances)}


def assert_private_ports(rows: list[dict[str, object]]) -> dict[str, object]:
    published: dict[str, object] = {}
    for row in rows:
        service = str(row["Service"])
        ports = json.loads(checked([
            "docker", "inspect", "--format", "{{json .NetworkSettings.Ports}}", str(row["ID"])
        ]))
        bindings = [entry for entries in ports.values() if entries for entry in entries]
        if service == "proxy":
            if len(bindings) != 1 or bindings[0].get("HostIp") != "127.0.0.1" or bindings[0].get("HostPort") != "18185":
                raise RuntimeError("Proxy is not the sole Windows loopback entrypoint")
        elif bindings:
            raise RuntimeError(f"Unexpected published port on {service}")
        published[service] = bindings
    return published


def assert_secret_scope() -> dict[str, bool]:
    allowed = {
        "api": "gateway_token", "gateway": "gateway_token", "db": "postgres_password"
    }
    observed: dict[str, bool] = {}
    for service in ("api", "gateway", "runtime", "db", "proxy", "prometheus"):
        for secret in ("gateway_token", "postgres_password"):
            should_read = allowed.get(service) == secret
            result = subprocess.run(
                COMPOSE + ["exec", "-T", service, "sh", "-c", f"test -r /run/secrets/{secret}"],
                cwd=ROOT, capture_output=True, timeout=20, check=False,
            )
            can_read = result.returncode == 0
            if can_read != should_read:
                raise RuntimeError(f"Unexpected {secret} access in {service}")
            observed[f"{service}:{secret}"] = can_read
    return observed


def main() -> int:
    context = host_context()
    if context.get("exit_code") != 0:
        raise RuntimeError("Approved host preflight did not pass")
    checked(COMPOSE + ["config", "--quiet"])
    evidence: dict[str, object] = {
        "observer": "Codex",
        "utc": datetime.now(timezone.utc).isoformat(),
        "command": "python scripts/local-checks/dei10_stack_probe.py",
        "approved_bundle_sha256": context["approved_bundle_sha256"],
        "working_tree_sha256": context["working_tree_sha256"],
        "host_probe_sha256": context["probe_sha256"],
        "entrypoint": BASE,
    }
    evidence["replica_matrix"] = [count_replicas(n) for n in (1, 2, 3)]
    rows = wait_healthy(3)
    evidence["published_ports"] = assert_private_ports(rows)
    response = http("/predict", body=b"{}")
    if response.get("upstream", {}).get("model") != "stub":
        raise RuntimeError("Proxy request did not traverse the stub gateway")
    evidence["proxy_predict"] = "HTTP 200, model=stub"
    if 'cdke_stub_up{service="api"} 1' not in str(http("/metrics")["text"]):
        raise RuntimeError("Stub metric is missing through the proxy")
    evidence["proxy_metrics"] = "cdke_stub_up=1"
    query = checked(COMPOSE + [
        "exec", "-T", "prometheus", "wget", "-qO-",
        "http://127.0.0.1:9090/api/v1/query?query=up%7Bjob%3D%22cdke-stub%22%7D",
    ])
    metrics = json.loads(query)
    result = metrics.get("data", {}).get("result", [])
    if len(result) != 1 or result[0]["value"][1] != "1":
        raise RuntimeError("Prometheus is not scraping the stub")
    evidence["prometheus_target"] = "up=1"
    evidence["secret_access"] = assert_secret_scope()
    checked(COMPOSE + ["restart"])
    wait_healthy(3)
    if http("/predict", body=b"{}").get("upstream", {}).get("model") != "stub":
        raise RuntimeError("Proxy route did not survive restart")
    fixture = checked(COMPOSE + [
        "exec", "-T", "db", "psql", "-U", "cdke", "-d", "cdke", "-Atc",
        "SELECT id FROM corpus_records WHERE id='dei10-restore-fixture'",
    ])
    if fixture != "dei10-restore-fixture":
        raise RuntimeError("PostgreSQL state did not survive stack restart")
    evidence["restart_persistence"] = "proxy route and database fixture retained"
    evidence["exit_code"] = 0
    print(json.dumps(evidence, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print(f"DEI-10 stack probe failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
