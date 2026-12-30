#!/usr/bin/env bash
# W5-R27 GPU N=9: headless + GPU (no --disable-gpu), snapshot = current production 20d152b9
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-n9.log
: > "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  echo "=== r$i loadavg $(uptime) ===" >> "$LOG"
  node scripts/bench-gpu.mjs --label r27-gpu-r$i --mode headless --play-ms 30000 --sample-ms 10000 --shot shots/r27-gpu-r$i.png >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
echo "=== done $(date) ===" >> "$LOG"
