#!/usr/bin/env bash
# R34 perf: interleaved A/B 30 s x 3 rounds (default -> off -> r32 baseline).
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
: "${ROUNDS:=1 2 3}"
LOG=logs/run-ab30.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
for i in "${ROUNDS[@]}"; do
  for v in on off r32; do
    if [ "$v" = on ]; then S="--snap $PWD/snap"; Q=""; L="ab30-on-r$i"; fi
    if [ "$v" = off ]; then S="--snap $PWD/snap"; Q="colorlight=0"; L="ab30-off-r$i"; fi
    if [ "$v" = r32 ]; then S="--snap $PWD/snap-r32"; Q=""; L="ab30-r32-r$i"; fi
    echo "=== $v r$i loadavg $(uptime) $(date) ===" >> "$LOG"
    node scripts/bench-r34.mjs --label $L $S --query "$Q" --mode headless --play-ms 30000 --sample-ms 0 --shot shots/$L.png >> "$LOG" 2>&1
    echo "exit=$?" >> "$LOG"
  done
done
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
