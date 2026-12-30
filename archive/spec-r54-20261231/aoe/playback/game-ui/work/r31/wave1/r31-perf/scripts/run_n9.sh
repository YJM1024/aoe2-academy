#!/usr/bin/env bash
# R31 perf: headless + GPU (no --disable-gpu), mirroring r29/perf/scripts/run_n9.sh
# snapshot = production default (playback/game-ui/public, app.js d4f90dd4)
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-n9.log
: > "$LOG"
N=${1:-9}
for i in $(seq 1 "$N"); do
  echo "=== r$i loadavg $(uptime) $(date) ===" >> "$LOG"
  node scripts/bench-r31.mjs --label r31-gpu-r$i --mode headless --play-ms 30000 --sample-ms 10000 --shot shots/r31-gpu-r$i.png >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
echo "=== done $(date) ===" >> "$LOG"
