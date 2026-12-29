#!/bin/bash
# Measure GPU use and planner timing. Run it while the vehicle is driving.
# Usage: ./measure.sh [seconds]   (default 25)
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-diffusion-planner
seconds=${1:-25}

log=$(mktemp)
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits -l 1 >"$log" &
smi=$!
trap 'kill $smi 2>/dev/null; rm -f "$log"' EXIT
aw_python diffusion-planner/measure.py "$seconds"
awk -F', ' '{ if ($1 > m) m = $1; if ($2 > u) u = $2; s += $2 }
    END { printf "GPU memory, whole PC: max %d MiB\nGPU load, whole PC: mean %d %%  max %d %%\n", m, s / NR, u }' "$log"
echo "GPU memory by process:"
nvidia-smi | grep -E "MiB +\|$" | grep -vE "[0-9]+W" | sed -E 's/^\| +//; s/ +\|$//'
