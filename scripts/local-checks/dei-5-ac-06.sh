#!/usr/bin/env bash
# Invoke the Windows Docker client and evidence writer from WSL2.
set -euo pipefail
script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
powershell.exe -NoProfile -File "$(wslpath -w "$script_dir/dei-5-ac-06.ps1")" "$@"
