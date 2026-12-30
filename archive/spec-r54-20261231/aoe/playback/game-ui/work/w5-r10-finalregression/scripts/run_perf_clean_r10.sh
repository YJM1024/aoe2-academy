#!/bin/bash
# R10 quiet-window perf: 9 sequential identical bench-final.mjs rounds on the frozen new default snapshot.
# Pre-registered design: results/perf-clean-preregistration.json (N=9, ITT, all rounds kept).
# Gate before each launch: loadavg1 <= 8.0 and no other perf/smoke/run29/cold-verify/bench process active; otherwise wait 10 s.
set -u
cd "$(dirname "$0")/.." || exit 1
source scripts/clean_env.sh
LOG=logs/perf-clean-run.log
echo "$(date '+%F %T %Z') start run_perf_clean_r10 pid=$$" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  while true; do
    l1=$(sysctl -n vm.loadavg | awk '{print $2}')
    busy=$(pgrep -fl 'bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify' | grep -v "run_perf_clean_r10" | wc -l | tr -d ' ')
    if awk -v l="$l1" 'BEGIN{exit !(l <= 8.0)}' && [ "$busy" = "0" ]; then
      break
    fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 busy=$busy" >> "$LOG"
    sleep 10
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r10-d5-clean-r$i" --app "$PWD/snapshot/app.js" --frame 1200 --playMs 6000 --shot "$PWD/shots/perf/r10-d5-clean-r$i-frame1200.png" > "logs/perf-clean-r$i.log" 2>&1
  rc=$?
  echo "$(date '+%F %T %Z') r$i done rc=$rc" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL9_DONE" >> "$LOG"
