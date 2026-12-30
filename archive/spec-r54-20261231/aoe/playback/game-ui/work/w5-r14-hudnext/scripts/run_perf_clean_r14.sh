#!/bin/bash
# R14 quiet-window perf: 9 sequential identical bench-final.mjs rounds on the NEW DEFAULT (HUD-NEXT promotion, no query) frozen snapshot.
# Adapted from R12 runner; target app.js c6b32502… / 250927 B. Gate: loadavg1 <= 8.0 and no other bench/smoke/capture/tour process active; otherwise wait 10 s.
set -u
cd "$(dirname "$0")/.." || exit 1
source scripts/clean_env.sh
LOG=logs/perf-clean-run.log
echo "$(date '+%F %T %Z') start run_perf_clean_r14 pid=$$" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  while true; do
    ssha=$(shasum -a 256 snapshot/app.js | awk '{print $1}')
    if [ "$ssha" != "c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b" ]; then echo "FATAL snapshot/app.js hash $ssha"; exit 3; fi
    l1=$(sysctl -n vm.loadavg | awk '{print $2}')
    busy=$(pgrep -fl 'bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify|capture18_r14|capture18_r12' | grep -v "run_perf_clean_r14" | wc -l | tr -d ' ')
    if awk -v l="$l1" 'BEGIN{exit !(l <= 8.0)}' && [ "$busy" = "0" ]; then
      break
    fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 busy=$busy" >> "$LOG"
    sleep 10
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r14-hudnext-clean-r$i" --app "$PWD/snapshot/app.js" --frame 1200 --playMs 6000 --shot "$PWD/shots/perf/r14-hudnext-clean-r$i-frame1200.png" > "logs/perf-clean-r$i.log" 2>&1
  rc=$?
  echo "$(date '+%F %T %Z') r$i done rc=$rc" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL9_DONE" >> "$LOG"
