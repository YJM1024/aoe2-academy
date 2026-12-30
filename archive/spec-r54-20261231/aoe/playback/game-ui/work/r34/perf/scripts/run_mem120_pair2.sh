#!/usr/bin/env bash
# R34 memory: second interleaved pair (on r2 -> off r2), 120 s each.
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-mem120-pair2.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
echo "=== on r2 $(date) loadavg $(uptime) ===" >> "$LOG"
node scripts/bench-r34.mjs --label mem120-on-r2 --snap $PWD/snap --mode headless --play-ms 120000 --sample-ms 10000 --shot shots/mem120-on-r2.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
echo "=== off r2 $(date) loadavg $(uptime) ===" >> "$LOG"
node scripts/bench-r34.mjs --label mem120-off-r2 --snap $PWD/snap --query "colorlight=0" --mode headless --play-ms 120000 --sample-ms 10000 --shot shots/mem120-off-r2.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
