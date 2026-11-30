"""Exercise the isolated Compose package, secret rotation and rollback locally."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
from tempfile import TemporaryDirectory
import time
from uuid import uuid4

import httpx

from measure_local_gateway import ROOT, command, loopback_port


COMPOSE = ROOT / "ops/compose"
CHAT = "/v1/chat/completions"


def call(args, env=None):
    result = subprocess.run(args, env=env, cwd=ROOT, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        operation = " ".join(args[:3])
        raise RuntimeError(f"{operation} exited {result.returncode}: {result.stderr[-1400:].strip()}")
    return result.stdout.strip()


def image_id(tag):
    return command("docker", "image", "inspect", "--format", "{{.Id}}", tag)


def build(tag, label):
    call(["docker", "build", "--pull=false", "-f", "ops/gateway/Dockerfile",
          "--build-arg", f"CDKE_PACKAGE_REVISION={label}", "-t", tag, "."])
    return image_id(tag)


def write_receipt(path, document):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(document, indent=2) + "\n")


def package_identity():
    paths = [ROOT / "requirements.txt", ROOT / ".dockerignore", ROOT / "models/manifest.yaml",
             ROOT / "scripts/fetch_models.py", Path(__file__).resolve()]
    for folder in ("ops", "src/cdke/inference"):
        paths.extend(path for path in (ROOT / folder).rglob("*")
                     if path.is_file() and "__pycache__" not in path.parts)
    digests = {path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()).hexdigest() for path in paths}
    return sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()


def request(base, token, model, expected_artifact=None):
    response = httpx.post(base + CHAT, timeout=55, trust_env=False,
                          headers={"Authorization": f"Bearer {token}"}, json={
                              "model": model["served_model_name"], "temperature": 0, "max_tokens": 128,
                              "messages": [{"role": "user", "content": "/no_think\nRespond with exactly OK."}],
                          })
    if response.status_code == 200:
        data = response.json()
        if data["model"] != model["served_model_name"] or data["cdke"]["model_revision"] != model["revision"]:
            raise RuntimeError("Packaged runtime returned a different model identity")
        if expected_artifact and data["cdke"]["artifact_sha256"] != expected_artifact:
            raise RuntimeError("Packaged gateway returned a different artifact digest")
    return response.status_code


def wait_ready(base, compose):
    deadline = time.monotonic() + 420
    while time.monotonic() < deadline:
        try:
            if httpx.get(base + "/healthz?ready=true", timeout=3, trust_env=False).status_code == 200:
                return
        except httpx.RequestError:
            pass
        for service in ("gateway", "runtime"):
            cid = compose("ps", "-aq", service)
            if cid and container_info(cid)["State"]["Status"] == "exited":
                raise RuntimeError(f"Packaged {service} exited before readiness")
        time.sleep(3)
    raise RuntimeError("Packaged gateway did not become ready within 420 seconds")


def container_info(cid):
    return json.loads(call(["docker", "inspect", cid]))[0]


def old_database():
    ids = command("docker", "ps", "--filter", "name=cdke-local-db-1", "--format", "{{.ID}}")
    return {cid: container_info(cid)["State"]["StartedAt"] for cid in ids.splitlines()}


def verify_topology(via_compose, base):
    ids = {name: via_compose("ps", "-q", name) for name in ("gateway", "runtime")}
    assert all(ids.values())
    gateway = container_info(ids["gateway"])
    runtime = container_info(ids["runtime"])
    assert runtime["HostConfig"]["ReadonlyRootfs"] and gateway["HostConfig"]["ReadonlyRootfs"]
    assert not runtime["HostConfig"]["Privileged"] and not gateway["HostConfig"]["Privileged"]
    assert runtime["HostConfig"]["CapDrop"] == ["ALL"] and gateway["HostConfig"]["CapDrop"] == ["ALL"]
    assert str(gateway["Config"]["User"]).startswith("10001")
    binds = [entry for bindings in (runtime["NetworkSettings"]["Ports"] or {}).values() for entry in (bindings or [])]
    assert not binds
    loopback = [entry for bindings in gateway["NetworkSettings"]["Ports"].values() for entry in (bindings or [])]
    assert len(loopback) == 1 and loopback[0]["HostIp"] == "127.0.0.1"
    links = runtime["NetworkSettings"]["Networks"]
    assert len(links) == 1
    assert command("docker", "network", "inspect", "--format", "{{.Internal}}", next(iter(links))) == "true"
    mounts = {entry["Destination"]: entry["RW"] for entry in runtime["Mounts"]}
    assert mounts.get("/model") is False and mounts.get("/opt/cdke/serve_locked.py") is False
    assert mounts.get("/opt/cdke/manifest.yaml") is False and mounts.get("/opt/cdke/fetch_models.py") is False
    assert all(entry not in runtime["Config"]["Env"] for entry in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"))
    assert not any(key.startswith(("HF_TOKEN=", "HUGGING_FACE_HUB_TOKEN=")) for key in runtime["Config"]["Env"])
    secret = next(item for item in gateway["Mounts"] if item["Destination"] == "/run/secrets/gateway_token")
    assert not secret["RW"]
    gpu_probe = ("import json,torch; print(json.dumps([torch.cuda.get_device_name(0),"
                 "torch.cuda.device_count()]))")
    gpu = json.loads(command("docker", "exec", ids["runtime"], "python3", "-c", gpu_probe))
    assert gpu == ["NVIDIA GeForce RTX 5090", 1]
    assert httpx.get(base + "/metrics", timeout=5, trust_env=False).status_code == 200
    return ids, {"services": sorted(ids), "runtime_gpu": gpu, "read_only_weights": True,
                 "external_secret_read_only": True, "runtime_network_internal": True,
                 "runtime_published_ports": 0, "gateway_bind": "127.0.0.1", "gateway_user": 10001,
                 "rootfs_read_only": True, "capabilities_dropped": True, "hf_credentials_in_env": False}


def verify_secret_hygiene(container_ids, values):
    for cid in container_ids:
        container = container_info(cid)
        config = container["Config"]
        argv_and_env = json.dumps([container["Path"], container["Args"], config["Env"]])
        runtime_log = subprocess.run(
            ["docker", "logs", cid], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace", check=True,
        ).stdout
        if any(secret in argv_and_env or secret in runtime_log for secret in values):
            raise RuntimeError("A generated test bearer appeared in argv, environment or logs")
        if any(re.match(r"(HF_TOKEN|HUGGING_FACE_HUB_TOKEN|HUGGINGFACEHUB_API_TOKEN)=", item)
               for item in config["Env"]):
            raise RuntimeError("An artifact-download credential was passed to the package")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument("--receipt-dir", type=Path, required=True)
    parser.add_argument("--rollback-dir", type=Path)
    parser.add_argument("--baseline-image")
    args = parser.parse_args()
    identity = package_identity()
    version = {"docker": command("docker", "version", "--format", "{{.Server.Version}}"),
               "compose": command("docker", "compose", "version", "--short")}
    lock = json.loads((ROOT / "ops/runtime-lock.yaml").read_bytes())
    manifest = json.loads((ROOT / "models/manifest.yaml").read_bytes())
    model = manifest["models"][0]
    entries = "".join(f"{name} {info['sha256']}\n" for name, info in sorted(model["files"].items()))
    expected_artifact = sha256(entries.encode("ascii")).hexdigest()
    model_root = args.model_root.resolve(strict=True)
    folder = (model_root / model["folder"]).resolve(strict=True)
    assert folder.is_relative_to(model_root)
    runtime_id = image_id(lock["image"]["local_tag"])
    assert runtime_id == lock["image"]["local_image_id"]
    cards = command("nvidia-smi", "--query-gpu=uuid,name", "--format=csv,noheader").splitlines()
    device, = [line.split(", ")[0] for line in cards if lock["host"]["gpu"] in line]
    legacy = old_database()
    project = f"cdke-gw-{uuid4().hex[:8]}"
    baseline_tag = args.baseline_image or f"cdke-generation-gateway:{project}-baseline"
    print("Building the generation-only gateway image", flush=True)
    baseline = image_id(baseline_tag) if args.baseline_image else build(baseline_tag, "dei60-baseline")
    port = loopback_port()
    base = f"http://127.0.0.1:{port}"
    args.receipt_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="cdke-gw-package-") as temporary:
        directory = Path(temporary)
        file = directory / "gateway.token"
        assert not directory.resolve().is_relative_to(ROOT.resolve())
        old, new = secrets.token_hex(32), secrets.token_hex(32)
        file.write_bytes(old.encode())
        env = dict(os.environ)
        env.update({
            "CDKE_MODEL_ID": model["id"], "CDKE_MODEL_ALIAS": model["served_model_name"],
            "CDKE_MODEL_FOLDER": folder.as_posix(), "CDKE_GPU_UUID": device,
            "CDKE_CUDA_ORDINAL": lock["host"]["selection_environment"]["CUDA_VISIBLE_DEVICES"],
            "CDKE_GATEWAY_SECRET_FILE": file.as_posix(), "CDKE_GATEWAY_PORT": str(port),
            "CDKE_GATEWAY_IMAGE": baseline_tag,
        })
        options = ["docker", "compose", "-p", project, "--env-file", str(COMPOSE / "capacity.env"),
                   "-f", str(COMPOSE / "compose.yaml")]

        def compose(*values):
            return call([*options, "-f", str(COMPOSE / "compose.loopback.yaml"), *values], env)

        default = json.loads(call([*options, "config", "--format", "json"], env))
        assert set(default["services"]) == {"gateway", "runtime"}
        assert all(not service.get("ports") for service in default["services"].values())
        try:
            print("Starting isolated gateway and pinned vLLM", flush=True)
            compose("up", "-d")
            wait_ready(base, compose)
            ids, topology = verify_topology(compose, base)
            assert request(base, old, model) == 200
            assert request(base, new, model) == 401
            compose("restart", "gateway")
            wait_ready(base, compose)
            assert request(base, old, model) == 200
            assert compose("ps", "-q", "runtime") == ids["runtime"]
            file.write_bytes(new.encode())
            compose("up", "-d", "--force-recreate", "--no-deps", "gateway")
            wait_ready(base, compose)
            assert request(base, old, model) == 401
            assert request(base, new, model) == 200
            assert old_database() == legacy
            verify_secret_hygiene([compose("ps", "-q", "gateway"), ids["runtime"]], (old, new))
            report = {"utc": datetime.now(timezone.utc).isoformat(), "gateway_image": baseline,
                      "runtime_image": runtime_id, "model": model["served_model_name"], "topology": topology,
                      "default_published_ports": 0, "after_gateway_restart_http": 200,
                      "rotation": {"previous_bearer": 401, "new_bearer": 200},
                      "test_bearers_external_and_created_after_image_build": True,
                      "bearers_absent_from_argv_env_and_runtime_logs": True,
                      "database_observed_unchanged": bool(legacy)}
            if not args.rollback_dir:
                write_receipt(args.receipt_dir / "compose-smoke.json", report)
                print("DEI-60 package checks passed", flush=True)
            if args.rollback_dir:
                candidate_tag = f"cdke-generation-gateway:{project}-candidate"
                candidate = build(candidate_tag, "dei61-complete-model-profile")
                assert candidate != baseline
                env["CDKE_GATEWAY_IMAGE"] = candidate_tag
                compose("up", "-d", "--force-recreate", "--no-deps", "gateway")
                wait_ready(base, compose)
                assert request(base, new, model, expected_artifact) == 200
                assert container_info(compose("ps", "-q", "gateway"))["Image"] == candidate
                mismatch = directory / "invalid-model-manifest.yaml"
                mismatch.write_text(
                    "services:\n  gateway:\n    environment:\n      MODEL_MANIFEST_SHA256: incorrect-manifest\n",
                    encoding="utf-8",
                )
                call([*options, "-f", str(COMPOSE / "compose.loopback.yaml"), "-f", str(mismatch),
                      "up", "-d", "--force-recreate", "--no-deps", "gateway"], env)
                failed_id = compose("ps", "-aq", "gateway")
                waiter = subprocess.check_output(["docker", "wait", failed_id], text=True, timeout=25)
                assert int(waiter) != 0
                env["CDKE_GATEWAY_IMAGE"] = baseline_tag
                compose("up", "-d", "--force-recreate", "--no-deps", "gateway")
                wait_ready(base, compose)
                assert container_info(compose("ps", "-q", "gateway"))["Image"] == baseline
                assert request(base, new, model) == 200
                assert compose("ps", "-q", "runtime") == ids["runtime"]
                assert old_database() == legacy
                env["CDKE_GATEWAY_IMAGE"] = candidate_tag
                compose("up", "-d", "--force-recreate", "--no-deps", "gateway")
                wait_ready(base, compose)
                assert request(base, new, model, expected_artifact) == 200
                assert container_info(compose("ps", "-q", "gateway"))["Image"] == candidate
                candidate_ids, candidate_topology = verify_topology(compose, base)
                assert candidate_ids["runtime"] == ids["runtime"]
                assert old_database() == legacy
                assert request(base, old, model) == 401
                verify_secret_hygiene(candidate_ids.values(), (old, new))
                assert identity == package_identity()
                assert lock["model_manifest_sha256"] == sha256((ROOT / "models/manifest.yaml").read_bytes()).hexdigest()
                report.update(candidate_image=candidate, candidate_topology=candidate_topology,
                              candidate_rotation_http=[401, 200], package_source_sha256=identity,
                              model_manifest_sha256=lock["model_manifest_sha256"],
                              candidate_artifact_sha256=expected_artifact)
                write_receipt(args.receipt_dir / "compose-smoke.json", report)
                print("DEI-60 package checks passed", flush=True)
                args.rollback_dir.mkdir(parents=True, exist_ok=True)
                write_receipt(args.rollback_dir / "rollback.json", {
                    "utc": datetime.now(timezone.utc).isoformat(), "baseline_image": baseline,
                    "observer": "Codex", "package_source_sha256": identity, "tool_versions": version,
                    "command": ["python", "-B", "scripts/local-checks/verify_local_package.py",
                                "--model-root", "<approved-external-model-store>", "--receipt-dir",
                                args.receipt_dir.as_posix(), "--rollback-dir", args.rollback_dir.as_posix(),
                                "--baseline-image", baseline],
                    "candidate_image": candidate, "before_and_after_http": [200, 200],
                    "candidate_functional_change": "Enforce the complete shared model manifest digest at startup",
                    "candidate_http": 200, "candidate_exit_with_mismatched_manifest": int(waiter),
                    "candidate_artifact_sha256": expected_artifact,
                    "restored_image": baseline, "runtime_container_unchanged": True,
                    "redeployed_candidate_image": candidate, "redeployed_candidate_http": 200,
                    "unchanged_legacy_database": bool(legacy), "candidate_secret_hygiene_verified": True,
                })
                print("DEI-61 rollback checks passed", flush=True)
        finally:
            compose("down", "--timeout", "15")


if __name__ == "__main__":
    main()
