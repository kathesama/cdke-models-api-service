#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$script_dir/../.." && pwd)
cd "$repo"
if [[ $(git branch --show-current) != feat/DEI-2-local-cdke ]]; then
  echo 'Unexpected CDKE train branch' >&2
  exit 1
fi
gpu_name=$(nvidia-smi --id=1 --query-gpu=name --format=csv,noheader)
if [[ $gpu_name != 'NVIDIA GeForce RTX 5090' ]]; then
  echo 'RTX 5090 is unavailable as GPU 1' >&2
  exit 1
fi

mkdir -p loadtest/results
run_start=$(date -u +%Y%m%d-%H%M%S)
gpu_csv="loadtest/results/$run_start-gpu.csv"
printf 'utc,gpu,memory_used_mib,utilization_percent\n' > "$gpu_csv"
(
  while true; do
    nvidia-smi --id=1 --query-gpu=timestamp,name,memory.used,utilization.gpu \
      --format=csv,noheader,nounits >> "$gpu_csv"
    sleep 1
  done
) &
sampler_pid=$!
cleanup() {
  kill "$sampler_pid" 2>/dev/null || true
  wait "$sampler_pid" 2>/dev/null || true
}
trap cleanup EXIT
powershell.exe -NoProfile -File "$(wslpath -w "$script_dir/dei-14-ac-02.ps1")" "$@"
