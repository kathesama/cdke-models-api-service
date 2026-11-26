#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$repo"
evidence="$repo/docs/sdd/changes/DEI-2"
network=cdke-dei13-wsl-runtime
runtime=cdke-dei13-wsl-runtime
gateway=cdke-dei13-wsl-gateway
api=cdke-dei13-wsl-api

get_env() {
  local key="$1" line
  line="$(grep -E "^${key}=" .env | tail -n 1)"
  [[ -n "$line" ]] || { echo "Missing $key in ignored .env" >&2; exit 1; }
  line="${line#*=}"
  line="${line%\"}"
  line="${line#\"}"
  printf '%s' "$line"
}

model_root="$(wslpath -u "$(get_env MODEL_STORE_DIR)")"
state_root="$(wslpath -u "$(get_env PERSISTENCE_ROOT)")"
embedding="$model_root/multilingual-e5-small"
token="$state_root/cdke/secrets/gateway_token"
db_password="$state_root/cdke/secrets/postgres_password"
for path in "$embedding" "$token" "$db_password"; do
  [[ -e "$path" ]] || { echo 'Required external mount missing' >&2; exit 1; }
done
repo_win="$(wslpath -w "$repo")"
embedding_win="$(wslpath -w "$embedding")"
token_win="$(wslpath -w "$token")"
db_password_win="$(wslpath -w "$db_password")"

for name in "$runtime" "$gateway" "$api"; do
  if docker.exe ps -a --format '{{.Names}}' | grep -Fxq "$name"; then
    echo "Reserved check container exists: $name" >&2
    exit 1
  fi
done
if docker.exe network ls --format '{{.Name}}' | grep -Fxq "$network"; then
  echo 'Reserved check network exists' >&2
  exit 1
fi

candidate_api_id="$(docker.exe image inspect cdke-api:0.1.0 --format '{{.Id}}')"
candidate_gateway_id="$(docker.exe image inspect cdke-gateway:0.1.0 --format '{{.Id}}')"
rollback_api_id="$(docker.exe image inspect cdke-api:dei12-baseline --format '{{.Id}}')"
rollback_gateway_id="$(docker.exe image inspect cdke-gateway:dei12-baseline --format '{{.Id}}')"

stop_pair() {
  docker.exe rm -f "$api" "$gateway" >/dev/null 2>&1 || true
}
cleanup() {
  stop_pair
  docker.exe rm -f "$runtime" >/dev/null 2>&1 || true
  docker.exe network rm "$network" >/dev/null 2>&1 || true
}
trap cleanup EXIT

wait_ready() {
  local name="$1" port="$2" attempt
  for attempt in $(seq 1 40); do
    if docker.exe exec "$name" python3 -c \
      "import urllib.request; urllib.request.urlopen('http://127.0.0.1:${port}/healthz',timeout=2)" \
      >/dev/null 2>&1; then return 0; fi
    sleep 2
  done
  echo "$name did not become healthy" >&2
  return 1
}

start_pair() {
  local api_image="$1" gateway_image="$2"
  docker.exe run -d --name "$gateway" --network "$network" \
    -e MODEL_ID=Qwen/Qwen3-14B-AWQ -e EMBEDDING_DEVICE=cpu \
    -e RUNTIME_URL=http://runtime:8000 \
    -e GATEWAY_TOKEN_FILE=/run/secrets/gateway_token \
    -e INFERENCE_MAX_RUNNING=1 -e INFERENCE_MAX_WAITING=1 \
    -v "$repo_win/models:/app/models:ro" \
    -v "$embedding_win:/models/embeddings:ro" \
    -v "$token_win:/run/secrets/gateway_token:ro" \
    "$gateway_image" >/dev/null
  docker.exe network connect --alias gateway cdke-local_front "$gateway"
  docker.exe run -d --name "$api" --network cdke-local_front \
    -e GATEWAY_URL=http://gateway:8080 \
    -e GATEWAY_TOKEN_FILE=/run/secrets/gateway_token \
    -e POSTGRES_HOST=db -e POSTGRES_PASSWORD_FILE=/run/secrets/postgres_password \
    -e API_MAX_INFLIGHT=8 \
    -v "$embedding_win:/models/embeddings:ro" \
    -v "$token_win:/run/secrets/gateway_token:ro" \
    -v "$db_password_win:/run/secrets/postgres_password:ro" \
    "$api_image" >/dev/null
  docker.exe network connect cdke-local_db_private "$api"
  wait_ready "$gateway" 8080
  wait_ready "$api" 8081
}

smoke() {
  local phase="$1" result="$evidence/DEI-13-wsl-$1-smoke.json"
  docker.exe run --rm --network cdke-local_front \
    -v "$repo_win:/repo:ro" python:3.12-alpine python \
    /repo/scripts/local-checks/dei-13-package-smoke.py "$phase" \
    "http://${api}:8081" > "$result"
  python3 - "$result" <<'PY'
import json, sys
result = json.load(open(sys.argv[1], encoding="utf-8"))
assert result["answer_outcome"] == "answered"
assert result["absent_outcome"] == "abstained"
PY
}

docker.exe network create --internal "$network" >/dev/null
docker.exe run -d --name "$runtime" --network "$network" --network-alias runtime \
  -v "$repo_win/scripts/local-checks/dei-11-runtime-stub.py:/stub.py:ro" \
  python:3.12-alpine python /stub.py >/dev/null
start_pair cdke-api:0.1.0 cdke-gateway:0.1.0
smoke candidate
stop_pair
start_pair cdke-api:dei12-baseline cdke-gateway:dei12-baseline
smoke rollback

python3 - "$evidence/DEI-13-wsl-package-rollback.json" \
  "$candidate_api_id" "$candidate_gateway_id" "$rollback_api_id" "$rollback_gateway_id" <<'PY'
import hashlib, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

paths = [Path("src/cdke"), Path("ops/api/Dockerfile"), Path("ops/gateway/Dockerfile"),
         Path("models/manifest.yaml"), Path("models/embedding-manifest.yaml"),
         Path("evaluation/datasets/catalog.json"), Path("evaluation/sufficiency-policy.json"),
         Path("prompts/answer-v1.txt")]
files = sorted((f for path in paths for f in (path.rglob("*") if path.is_dir() else [path])
                if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc"),
               key=lambda f: f.as_posix())
lines = "".join(f"{p.as_posix()} {hashlib.sha256(p.read_bytes()).hexdigest()}\n" for p in files)
record = {
    "observer": "Codex", "utc": datetime.now(timezone.utc).isoformat(),
    "execution": "Ubuntu WSL2 with docker.exe interoperability",
    "wsl_kernel": subprocess.check_output(["uname", "-r"], text=True).strip(),
    "branch": subprocess.check_output(["git", "branch", "--show-current"], text=True).strip(),
    "head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    "approved_bundle_sha256": "c75457cae027371e8547c23fd78252f308199913b457fc77f530d4ae4d78aedb",
    "candidate_source_sha256": hashlib.sha256(lines.encode()).hexdigest(),
    "candidate_api_image": sys.argv[2], "candidate_gateway_image": sys.argv[3],
    "rollback_api_image": sys.argv[4], "rollback_gateway_image": sys.argv[5],
    "runtime": "delayed private fixture; no GPU inference claim",
    "candidate_smoke": "DEI-13-wsl-candidate-smoke.json",
    "rollback_smoke": "DEI-13-wsl-rollback-smoke.json",
}
Path(sys.argv[1]).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print("WSL2 candidate and rollback smokes passed")
PY
