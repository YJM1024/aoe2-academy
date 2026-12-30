#!/usr/bin/env bash
# R32 perf: awake-asserted N=9 (caffeinate -dims held for the duration; releases on exit)
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-n9-awake.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date)" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  echo "=== r$i loadavg $(uptime) $(date) ===" >> "$LOG"
  node scripts/bench-r32.mjs --label r32-gpu-awake-r$i --mode headless --play-ms 30000 --sample-ms 10000 --shot shots/r32-gpu-awake-r$i.png >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
kill $CAF 2>/dev/null
echo "=== done $(date) ===" >> "$LOG"
