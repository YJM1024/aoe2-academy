#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-exp-opt120.log
: > "$LOG"
caffeinate -dims & CAF=$!
SNAP=$(cd experiments/snap-opt && pwd)
echo "=== opt120 $(uptime) $(date) ===" >> "$LOG"
node scripts/bench-ab.mjs --label m32-exp-opt-120 --mode headless --play-ms 120000 --sample-ms 10000 --snap "$SNAP" >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date) ===" >> "$LOG"
