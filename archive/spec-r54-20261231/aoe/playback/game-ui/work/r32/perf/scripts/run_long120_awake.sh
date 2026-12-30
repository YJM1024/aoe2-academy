#!/usr/bin/env bash
# R32 perf: awake-asserted 120 s default continuous play
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-long120-awake.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date)" >> "$LOG"
node scripts/bench-r32.mjs --label r32-long120-awake --mode headless --play-ms 120000 --sample-ms 10000 --shot shots/r32-long120-awake-end.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date) ===" >> "$LOG"
