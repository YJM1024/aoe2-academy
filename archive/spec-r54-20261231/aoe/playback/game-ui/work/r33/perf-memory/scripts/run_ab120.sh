#!/usr/bin/env bash
# R33 perf-memory: interleaved A/B 120 s same-condition memory curves
# CUR = 现行默认 7738a650 snapshot (work/r33/perf-memory/snap); R30 = work/r31/wave1/r31-perf/snapshot (d4f90dd4)
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
R30=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-perf/snapshot
LOG=logs/run-ab120.log
: > "$LOG"
caffeinate -dims & CAF=$!
echo "caffeinate pid=$CAF $(date) loadavg $(uptime)" >> "$LOG"
for i in 1 2; do
 for v in cur r30; do
   if [ "$v" = cur ]; then S=""; else S="--snap $R30"; fi
   echo "=== $v r$i loadavg $(uptime) $(date) ===" >> "$LOG"
   node scripts/bench-ab-mem.mjs --label ab120-${v}-r$i $S --mode headless --play-ms 120000 --sample-ms 10000 --shot shots/ab120-${v}-r$i.png >> "$LOG" 2>&1
   echo "exit=$?" >> "$LOG"
 done
done
kill $CAF 2>/dev/null
echo "=== done $(date)" >> "$LOG"
