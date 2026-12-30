#!/usr/bin/env bash
# R34 perf: R32 baseline (app.js 7738a650 + its css/index) 30 s x 3.
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-ab30-r32.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
for i in 1 2 3; do
  L="ab30-r32base-r$i"
  echo "=== r32base r$i loadavg $(uptime) $(date) ===" >> "$LOG"
  node scripts/bench-r34.mjs --label $L --snap $PWD/snap-r32 --mode headless --play-ms 30000 --sample-ms 0 --shot shots/$L.png >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
