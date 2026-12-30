#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-exp-r30terr.log
: > "$LOG"
caffeinate -dims & CAF=$!
SNAP=$(cd experiments/snap-r30terr && pwd)
for i in 1 2; do
  echo "=== r30terr-$i $(uptime) $(date) ===" >> "$LOG"
  node scripts/bench-ab.mjs --label m32-exp-r30terr-r$i --mode headless --play-ms 30000 --sample-ms 10000 --snap "$SNAP" >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
kill $CAF 2>/dev/null
echo "=== done $(date) ===" >> "$LOG"
