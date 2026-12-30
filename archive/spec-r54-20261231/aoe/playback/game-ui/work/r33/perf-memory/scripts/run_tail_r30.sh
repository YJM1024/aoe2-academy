#!/usr/bin/env bash
# R33 perf-memory: play from frame 8000 to the replay end; verify rAF stops and memory settles
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
LOG=logs/run-tail-r30.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
node scripts/bench-ab-mem.mjs --label tail-r30-r1 --frame 8000 --snap /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-perf/snapshot --mode headless --play-ms 200000 --sample-ms 10000 --shot shots/tail-r30-r1.png >> "$LOG" 2>&1
echo "exit=$?" >> "$LOG"
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
