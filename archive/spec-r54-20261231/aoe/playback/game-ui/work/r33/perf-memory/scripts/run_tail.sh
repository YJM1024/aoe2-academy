#!/usr/bin/env bash
# R33 perf-memory: play from frame 8000 to the replay end; verify rAF stops and memory settles
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-tail.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
node scripts/bench-ab-mem.mjs --label tail-cur-r1 --frame 8000 --mode headless --play-ms 200000 --sample-ms 10000 --shot shots/tail-cur-r1.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
