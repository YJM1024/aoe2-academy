#!/usr/bin/env bash
# R33 memory baseline: current default 7738a650, 180 s play, 10 s sampling
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-180.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
node scripts/bench-mem.mjs --label mem-base-180 --mode headless --play-ms "${PLAY_MS:-180000}" --sample-ms 10000 --shot shots/mem-base-180-end.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
