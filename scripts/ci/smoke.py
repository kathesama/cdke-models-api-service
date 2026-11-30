"""Run the local DEI-61 checks and smoke the built gateway against an offline stub."""

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[2]
TESTS = ("tests/contracts", "tests/integration", "tests/local")
SOURCE_GROUPS = ("src/cdke/inference", "ops", "models", "tests", "scripts")
FIXTURE_CODE = """
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == '/health' else 404)
        self.end_headers()

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path == '/tokenize':
            body = {'count': 8, 'max_model_len': 4096}
        elif self.path == '/v1/chat/completions':
            body = {'id': 'stub', 'object': 'chat.completion', 'created': 1, 'model': payload['model'],
                    'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': 'OK'},
                                 'finish_reason': 'stop'}],
                    'usage': {'prompt_tokens': 8, 'completion_tokens': 1, 'total_tokens': 9}}
        else:
            self.send_response(404)
            self.end_headers()
            return
        raw = json.dumps(body).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass

HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
"""
CLIENT_CODE = """
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = 'http://127.0.0.1:8080'
token = Path('/run/secrets/gateway_token').read_text().strip()
with urlopen(base + '/healthz?ready=true', timeout=3) as response:
    assert json.load(response)['runtime_ready']
payload = {'model': 'qwen3-14b-awq', 'messages': [{'role': 'user', 'content': 'Fixture'}], 'max_tokens': 8}
body = json.dumps(payload).encode()
header = {'Content-Type': 'application/json'}
target = base + '/v1/chat/completions'
try:
    urlopen(Request(target, body, header), timeout=3)
except HTTPError as error:
    assert error.code == 401
else:
    raise AssertionError('Unauthenticated client accepted')
header['Authorization'] = 'Bearer ' + token
with urlopen(Request(target, body, header), timeout=4) as response:
    assert response.status == 200
    reply = json.load(response)
    assert reply['model'] == payload['model'] and reply['usage']['completion_tokens'] == 1
print('stub-ready-unauthorized-and-json-passed')
"""


def command(*args, timeout=120):
    process = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=timeout)
    if process.returncode:
        raise RuntimeError(f"Local command {args[:2]} exited {process.returncode}: {process.stderr[-900:]}")
    return process.stdout.strip()


def candidate_identity():
    paths = {ROOT / "requirements.txt", ROOT / ".dockerignore", ROOT / "docs/contracts/openapi.yaml"}
    for group in SOURCE_GROUPS:
        paths.update(path for path in (ROOT / group).rglob("*")
                     if path.is_file() and "__pycache__" not in path.parts)
    digests = {path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()).hexdigest() for path in sorted(paths)}
    return sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()


def restrict_secret_file(path):
    if os.name != "nt":
        path.chmod(0o600)
        assert path.stat().st_mode & 0o777 == 0o600
        return {"owner_only": True, "platform": "posix"}
    sid = next(csv.reader([command("whoami", "/user", "/fo", "csv", "/nh")]))[-1].strip()
    system = "S-1-5-18"
    command("icacls", str(path), "/inheritance:r", "/grant:r", f"*{sid}:(R,W)", f"*{system}:(F)")
    env = {**os.environ, "CDKE_SMOKE_SECRET_FILE": str(path)}
    inspect = (
        "$acl = Get-Acl -LiteralPath $env:CDKE_SMOKE_SECRET_FILE; "
        "$access = @($acl.Access | ForEach-Object { "
        "@{ sid = $_.IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value; "
        "inherited = $_.IsInherited; type = $_.AccessControlType.ToString() } }); "
        "@{ protected = $acl.AreAccessRulesProtected; access = $access } | ConvertTo-Json -Depth 4 -Compress"
    )
    data = json.loads(subprocess.check_output(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", inspect], env=env, text=True,
    ))
    assert data["protected"] and {rule["sid"] for rule in data["access"]} == {sid, system}
    assert all(not rule["inherited"] and rule["type"] == "Allow" for rule in data["access"])
    return {"platform": "windows", "protected_dacl": True,
            "explicit_principals": ["operator", "LocalSystem"], "inherited_grants": 0}


def stub_smoke(image):
    network = f"cdke-gateway-stub-{uuid4().hex[:8]}"
    containers = []
    command("docker", "network", "create", "--internal", network)
    try:
        with TemporaryDirectory(prefix="cdke-offline-stub-") as temporary:
            path = Path(temporary)
            runtime = path / "stub.py"
            runtime.write_text(FIXTURE_CODE, encoding="utf-8")
            secret = path / "gateway.token"
            secret.write_text(secrets.token_hex(32), encoding="ascii")
            permissions = restrict_secret_file(secret)
            containers.append(command(
                "docker", "run", "-d", "--pull", "never", "--network", network, "--network-alias", "runtime",
                "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
                "--mount", f"type=bind,src={runtime},dst=/stub.py,readonly",
                "--entrypoint", "python", image, "/stub.py",
            ))
            containers.append(command(
                "docker", "run", "-d", "--pull", "never", "--network", network,
                "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
                "--mount", f"type=bind,src={secret},dst=/run/secrets/gateway_token,readonly",
                "-e", "GATEWAY_TOKEN_FILE=/run/secrets/gateway_token", "-e", "MODEL_ID=Qwen/Qwen3-14B-AWQ",
                "-e", "MODEL_MANIFEST_SHA256=" + sha256((ROOT / "models/manifest.yaml").read_bytes()).hexdigest(),
                "-e", "RUNTIME_URL=http://runtime:8000", "-e", "RUNTIME_VERSION=fixture", image,
            ))
            end = time.monotonic() + 24
            while True:
                try:
                    outcome = command("docker", "exec", containers[-1], "python", "-c", CLIENT_CODE, timeout=12)
                    assert outcome == "stub-ready-unauthorized-and-json-passed"
                    return permissions
                except RuntimeError:
                    if time.monotonic() >= end:
                        raise
                    time.sleep(1)
    finally:
        if containers:
            command("docker", "rm", "-f", *containers)
        command("docker", "network", "rm", network)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gateway-image", required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    identity = candidate_identity()
    test_args = ("-B", "-m", "pytest", "-p", "no:asyncio", "-p", "no:cacheprovider", "-q", *TESTS)
    tests = command(sys.executable, *test_args)
    print(tests, flush=True)
    gateway = command("docker", "image", "inspect", "--format", "{{.Id}}", args.gateway_image)
    build_args = ("docker", "build", "--pull=false", "-q", "-f", "ops/runtime/Dockerfile.vllm", "ops/runtime")
    rebuilt = command(*build_args, timeout=240)
    permissions = stub_smoke(gateway)
    lock = json.loads((ROOT / "ops/runtime-lock.yaml").read_bytes())
    pinned = lock["image"]["local_image_id"]
    images = json.loads(command("docker", "image", "inspect", pinned, rebuilt))
    if identity != candidate_identity():
        raise RuntimeError("Candidate source changed while testing")
    report = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "observer": "Codex",
        "source_sha256": identity,
        "source_scope": ["requirements.txt", ".dockerignore", "docs/contracts/openapi.yaml", *SOURCE_GROUPS],
        "commands": [["python", *test_args], list(build_args), ["internal Docker network", "gateway", "runtime stub"]],
        "pytest": tests.splitlines()[-1], "pytest_exit": 0, "stub_exit": 0,
        "gateway_image": gateway, "rebuilt_runtime_image": rebuilt,
        "locally_pinned_runtime_image": pinned,
        "runtime_rebuild_layer_identity": images[0]["RootFS"]["Layers"] == images[1]["RootFS"]["Layers"],
        "runtime_lock_sha256": sha256((ROOT / "ops/runtime-lock.yaml").read_bytes()).hexdigest(),
        "runtime_build_exit": 0, "stub_network": "private with no published ports",
        "external_secret_permissions": permissions,
        "hosted_ci": "not run by this local gate",
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    with args.receipt.open("x", encoding="utf-8", newline="\n") as receipt:
        receipt.write(json.dumps(report, indent=2) + "\n")
    print("Local pytest, pinned runtime build and packaged isolated stub passed", flush=True)


if __name__ == "__main__":
    main()
