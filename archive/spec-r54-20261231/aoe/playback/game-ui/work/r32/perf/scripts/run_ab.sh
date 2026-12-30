#!/usr/bin/env bash
# R32 perf: interleaved A/B (R30 d4f90dd4 snapshot vs R32 37ddf06e snapshot), same script, awake-asserted
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
R30=$(cd ../../r31/wave1/r31-perf/snapshot && pwd)
R32=$(cd snapshot && pwd)
LOG=logs/run-ab.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date)" >> "$LOG"
for i in 1 2 3 4; do
  for v in r30 r32; do
    if [ "$v" = r30 ]; then S="$R30"; else S="$R32"; fi
    echo "=== ${v}-$i loadavg $(uptime) $(date) ===" >> "$LOG"
    node scripts/bench-ab.mjs --label m32-ab2-${v}-r$i --mode headless --play-ms 30000 --sample-ms 10000 --snap "$S" >> "$LOG" 2>&1
    echo "exit=$?" >> "$LOG"
  done
done
kill $CAF 2>/dev/null
echo "=== done $(date) ===" >> "$LOG"
