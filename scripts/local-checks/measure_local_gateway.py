"""Run on dedicated temporary RTX 5090 containers and write sanitized receipts."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from benchmark_vllm import benchmark  # noqa: E402
from cdke.inference.api import create_app  # noqa: E402


def command(*args):
    return subprocess.check_output(args, text=True, encoding="utf-8", errors="replace").strip()


def ready(container):
    base = "http://" + command("docker", "port", container, "8000/tcp")
    if not base.startswith("http://127.0.0.1:"):
        raise RuntimeError("Fixture must bind to loopback")
    end = time.monotonic() + 360
    while time.monotonic() < end:
        try:
            if httpx.get(base + "/health", timeout=2, trust_env=False).status_code == 200:
                return base
        except httpx.RequestError:
            pass
        if command("docker", "inspect", "--format", "{{.State.Running}}", container) != "true":
            raise RuntimeError("vLLM exited before health")
        time.sleep(3)
    raise RuntimeError("vLLM did not become healthy in 360 seconds")


def run(model, lock, root, exercise, *, cuda_graphs=False):
    image = lock["image"]["local_tag"]
    if command("docker", "image", "inspect", "--format", "{{.Id}}", image) != lock["image"]["local_image_id"]:
        raise RuntimeError("Local runtime digest differs from lock")
    gpu = lock["host"]["gpu"]
    cards = command("nvidia-smi", "--query-gpu=uuid,name,memory.total,memory.free,driver_version",
                    "--format=csv,noheader,nounits").splitlines()
    observed = [line.split(", ") for line in cards if gpu in line]
    if len(observed) != 1:
        raise RuntimeError("Expected exactly one approved RTX 5090")
    device, _, total, free, driver = observed[0]
    profile = lock["engine_configuration"]
    if int(free) < int(total) * profile["gpu_memory_utilization"]:
        raise RuntimeError("Approved RTX 5090 has insufficient free VRAM for the locked profile")
    if driver != lock["host"]["windows_nvidia_driver"]:
        raise RuntimeError("Host driver differs from runtime lock")
    aliases = model["served_model_name"]
    folder = (root / model["folder"]).resolve(strict=True)
    if not folder.is_relative_to(root):
        raise RuntimeError("Model folder escapes approved storage root")
    selection = [
        "--gpus", f"device={device}",
        "-e", "CUDA_DEVICE_ORDER=" + lock["host"]["selection_environment"]["CUDA_DEVICE_ORDER"],
        "-e", "CUDA_VISIBLE_DEVICES=" + lock["host"]["selection_environment"]["CUDA_VISIBLE_DEVICES"],
    ]
    packages = lock["packages"]
    probe = (
        "import json,os,torch,vllm; print(json.dumps([torch.cuda.get_device_name(0), "
        "torch.cuda.device_count(),vllm.__version__,torch.__version__,torch.version.cuda,os.uname().release]))"
    )
    identity = json.loads(command("docker", "run", "--rm", "--pull", "never", "--network", "none",
                                  *selection, "--entrypoint", "python3", image, "-c", probe).splitlines()[-1])
    if identity != [gpu, 1, packages["vllm"], packages["pytorch"], packages["pytorch_cuda"],
                    lock["host"]["wsl_kernel"]]:
        raise RuntimeError(f"Observed runtime/device differs from lock: {identity}")
    def memory():
        return int(command("nvidia-smi", "-i", device, "--query-gpu=memory.used", "--format=csv,noheader,nounits"))
    name = f"cdke-gw-fixture-{uuid4().hex[:10]}"
    print(f"Starting {aliases} on {gpu}", flush=True)
    runtime_args = [
        image, "/model", "--served-model-name", aliases,
        "--max-model-len", str(profile["max_model_len"]), "--max-num-seqs", str(profile["max_num_seqs"]),
        "--gpu-memory-utilization", str(profile["gpu_memory_utilization"]),
        "--dtype", profile["dtype"],
        "--safetensors-load-strategy", "prefetch", "--no-enable-prefix-caching",
    ]
    if not cuda_graphs:
        runtime_args.append("--enforce-eager")
    container_id = command(
        "docker", "run", "-d", "--pull", "never", "--name", name,
        *selection, "--shm-size", "2g", "-p", f"127.0.0.1:{loopback_port()}:8000",
        "--mount", f"type=bind,src={folder},dst=/model,readonly",
        "-e", "HF_HUB_OFFLINE=1", "-e", "TRANSFORMERS_OFFLINE=1", *runtime_args,
    )
    try:
        base = ready(name)
        running_identity = json.loads(command("docker", "exec", name, "python3", "-c", probe).splitlines()[-1])
        if running_identity != identity:
            raise RuntimeError("Runtime CUDA identity differs from preflight")
        logs = subprocess.run(["docker", "logs", name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace", check=True).stdout
        kernels = sorted(set(re.findall(r"Using (\w*Marlin\w*) for (\w+)", logs)))
        if not kernels:
            raise RuntimeError("Effective Marlin quantization kernel was not observed")
        capture = re.search(r"Graph capturing finished in (\d+) secs, took (\d+\.\d+) GiB", logs)
        if bool(capture) != cuda_graphs:
            raise RuntimeError("Observed CUDA Graph capture differs from the benchmark profile")

        def gateway(queue, **options):
            return create_app(model, runtime_url=base, token="fixture-token", queue=queue,
                              runtime_version=f"vllm-{packages['vllm']}", **options)
        return {
            "utc": datetime.now(timezone.utc).isoformat(), "model": aliases, "revision": model["revision"],
            "runtime_image": lock["image"]["local_image_id"], "runtime": identity,
            "host_driver": driver, "docker_server": command("docker", "version", "--format", "{{.Server.Version}}"),
            "effective_kernels": kernels, "runtime_args": runtime_args[2:],
            "execution_mode": "cuda-graphs" if cuda_graphs else "eager",
            "cuda_graph_capture": (
                {"elapsed_seconds": int(capture[1]), "memory_gib": float(capture[2])} if capture else None
            ),
            "results": exercise(base, gateway, model, memory, name),
        }
    finally:
        subprocess.run(["docker", "rm", "-f", container_id], capture_output=True, check=True, timeout=30)


def loopback_port():
    with socket.socket() as connection:
        connection.bind(("127.0.0.1", 0))
        return connection.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument("--receipt-dir", type=Path, required=True)
    parser.add_argument("--model")
    parser.add_argument("--cuda-graphs", action="store_true",
                        help="Benchmark with CUDA Graphs and require evidence of actual capture")
    args = parser.parse_args()
    raw = (ROOT / "models/manifest.yaml").read_bytes()
    lock = json.loads((ROOT / "ops/runtime-lock.yaml").read_bytes())
    if sha256(raw).hexdigest() != lock["model_manifest_sha256"]:
        raise RuntimeError("Model manifest differs from lock")
    models = [item for item in json.loads(raw)["models"] if args.model in (None, item["served_model_name"])]
    if not models:
        parser.error("Unknown served model alias")
    args.receipt_dir.mkdir(parents=True, exist_ok=True)
    for model in models:
        report = run(model, lock, args.model_root.resolve(strict=True),
                     lambda base, gateway, record, memory, _: benchmark(base, gateway, record, memory),
                     cuda_graphs=args.cuda_graphs)
        path = args.receipt_dir / f"{model['served_model_name']}.json"
        with path.open("x", encoding="utf-8", newline="\n") as receipt:
            receipt.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
