#!/usr/bin/env bash
# Run from Ubuntu WSL2 after exactly one reviewed vLLM model is ready.
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo 'usage: dei-5-ac-03.sh MODEL_ID CONTAINER_NAME EVIDENCE_SLUG' >&2
  exit 2
fi
model_id=$1
container_name=$2
slug=$3
if [[ ! $slug =~ ^[a-z0-9-]+$ || ! $container_name =~ ^[a-z0-9-]+$ ]]; then
  echo 'invalid container or evidence slug' >&2
  exit 2
fi

repository=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
cd "$repository"
model_root=/mnt/d/models/diplomado
evidence=docs/sdd/changes/DEI-2
alias=$(python3 - "$model_id" <<'PY'
import json
import sys
from pathlib import Path

manifest = json.loads(Path('models/manifest.yaml').read_text(encoding='utf-8'))
rows = [row for row in manifest['models'] if row['id'] == sys.argv[1]]
if len(rows) != 1:
    raise SystemExit('model is not uniquely pinned')
print(rows[0]['served_model_name'])
PY
)

python3 scripts/fetch_models.py --model "$model_id" --root "$model_root" --verify-only >/dev/null
python3 - "$model_id" "$container_name" "$model_root" "$evidence/DEI-5-$slug-runtime.json" <<'PY'
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

model_id, container_name, root, output = sys.argv[1:]
manifest_bytes = Path('models/manifest.yaml').read_bytes()
workload_bytes = Path('benchmarks/workload-v1.json').read_bytes()
lock_bytes = Path('ops/runtime-lock.yaml').read_bytes()
manifest = json.loads(manifest_bytes)
lock = json.loads(lock_bytes)
row = next(item for item in manifest['models'] if item['id'] == model_id)
if lock['status'].startswith('candidate'):
    raise SystemExit('runtime lock is still a candidate')
if lock['model_manifest_sha256'] != hashlib.sha256(manifest_bytes).hexdigest():
    raise SystemExit('model manifest differs from runtime lock')
if lock['benchmark_workload_sha256'] != hashlib.sha256(workload_bytes).hexdigest():
    raise SystemExit('workload differs from runtime lock')
if lock['engine_configuration']['kv_cache_dtype'] != 'bfloat16':
    raise SystemExit('KV dtype is not explicitly pinned')
result = subprocess.run(['docker.exe', 'inspect', container_name], capture_output=True, text=True, check=True)
container = json.loads(result.stdout)[0]
if container['State']['Status'] != 'running' or container['Image'] != lock['image']['local_image_id']:
    raise SystemExit('running image differs from the locked image')
expected = str(Path(root, row['folder'])).replace('/mnt/d/', 'D:/').replace('\\', '/').lower()
mounts = container['Mounts']
weight_mount = next((mount for mount in mounts if mount['Destination'] == '/models'), None)
if not weight_mount or weight_mount['RW'] or weight_mount['Source'].replace('\\', '/').lower() != expected:
    raise SystemExit('weights are not mounted from the reviewed external folder read-only')
ports = container['HostConfig']['PortBindings']
if ports != {'8000/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '18186'}]}:
    raise SystemExit('direct benchmark is not bound to the expected loopback port')
env = set(container['Config']['Env'])
for required in ('CUDA_DEVICE_ORDER=PCI_BUS_ID', 'CUDA_VISIBLE_DEVICES=1', 'VLLM_DISABLE_COMPILE_CACHE=1'):
    if required not in env:
        raise SystemExit('GPU selection or compilation setting differs from lock')
cmd = container['Config']['Cmd']
for name, value in (('--dtype', 'bfloat16'), ('--kv-cache-dtype', 'bfloat16'),
                    ('--max-model-len', '4096'), ('--max-num-seqs', '2'),
                    ('--gpu-memory-utilization', '0.8')):
    if name not in cmd or cmd[cmd.index(name) + 1] != value:
        raise SystemExit(f'engine option differs from lock: {name}')
if '--served-model-name' not in cmd or cmd[cmd.index('--served-model-name') + 1] != row['served_model_name']:
    raise SystemExit('served alias differs from model manifest')
report = {
    'observer': 'Codex', 'utc': datetime.now(timezone.utc).isoformat(),
    'container_started_at': container['State']['StartedAt'],
    'model_id': model_id, 'revision': row['revision'],
    'weight_sha256': {name: info['sha256'] for name, info in row['files'].items()},
    'served_model_name': row['served_model_name'],
    'runtime_lock_sha256': hashlib.sha256(lock_bytes).hexdigest(),
    'manifest_sha256': hashlib.sha256(manifest_bytes).hexdigest(),
    'workload_sha256': hashlib.sha256(workload_bytes).hexdigest(),
    'image_id': container['Image'], 'gpu': lock['host']['gpu'],
    'weights_external_read_only': True, 'host_bind': '127.0.0.1:18186',
    'dtype': 'bfloat16', 'kv_cache_dtype': 'bfloat16',
    'quantization': lock['effective_weight_methods'][model_id],
    'command_validated': True,
}
Path(output).write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
PY

curl -fsS --max-time 10 http://127.0.0.1:18186/v1/models | python3 -c "import json,sys; data=json.load(sys.stdin); assert '$alias' in [row.get('id') for row in data['data']]"
vram_file="$evidence/DEI-5-$slug-vram.csv"
printf 'timestamp,gpu,memory_used_mib,utilization_percent\n' > "$vram_file"
(
  while true; do
    nvidia-smi --id=1 --query-gpu=timestamp,name,memory.used,utilization.gpu --format=csv,noheader,nounits >> "$vram_file"
    sleep 1
  done
) &
sampler_pid=$!
cleanup() {
  kill "$sampler_pid" 2>/dev/null || true
  wait "$sampler_pid" 2>/dev/null || true
}
trap cleanup EXIT
python3 scripts/benchmark_vllm.py --model-id "$model_id" --served-model-name "$alias" \
  --output "$evidence/DEI-5-$slug-direct-benchmark.json"
cleanup
trap - EXIT
python3 - "$vram_file" <<'PY'
import csv
import sys
from pathlib import Path

rows = list(csv.DictReader(Path(sys.argv[1]).open(encoding='utf-8')))
if not rows or any('RTX 5090' not in row['gpu'] for row in rows):
    raise SystemExit('VRAM sampler did not observe the selected RTX 5090')
print(f'VRAM samples={len(rows)} peak_mib={max(int(row["memory_used_mib"].strip()) for row in rows)}')
PY
