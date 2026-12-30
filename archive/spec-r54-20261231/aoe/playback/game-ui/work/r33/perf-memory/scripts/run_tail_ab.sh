#!/usr/bin/env bash
# R33 perf-memory: late-replay (frame 8000) interleaved A/B, order reversed vs first pair
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
R30=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-perf/snapshot
LOG=logs/run-tail-ab.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
for v in r30 cur; do
  if [ "$v" = cur ]; then S=""; else S="--snap $R30"; fi
  echo "=== tail-$v-r2 loadavg $(uptime) $(date) ===" >> "$LOG"
  node scripts/bench-ab-mem.mjs --label tail-${v}-r2 --frame 8000 --mode headless $S --play-ms 200000 --sample-ms 10000 --shot shots/tail-${v}-r2.png >> "$LOG" 2>&1
  echo "exit=$?" >> "$LOG"
done
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
