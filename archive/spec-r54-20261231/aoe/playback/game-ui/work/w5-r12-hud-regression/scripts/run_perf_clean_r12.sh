#!/bin/bash
# R12 quiet-window perf: 9 sequential identical bench-final.mjs rounds on the NEW DEFAULT (HUD promotion, no query) frozen snapshot.
# Pre-registered: results/perf-clean-preregistration.json (N=9, ITT, all rounds kept; same design as R10 run_perf_clean_r10.sh).
# Gate before each launch: loadavg1 <= 8.0 and no other perf/smoke/capture process active; otherwise wait 10 s.
set -u
cd "$(dirname "$0")/.." || exit 1
source scripts/clean_env.sh
LOG=logs/perf-clean-run.log
echo "$(date '+%F %T %Z') start run_perf_clean_r12 pid=$$" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  while true; do
    l1=$(sysctl -n vm.loadavg | awk '{print $2}')
    busy=$(pgrep -fl 'bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify|capture18_r12' | grep -v "run_perf_clean_r12" | wc -l | tr -d ' ')
    if awk -v l="$l1" 'BEGIN{exit !(l <= 8.0)}' && [ "$busy" = "0" ]; then
      break
    fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 busy=$busy" >> "$LOG"
    sleep 10
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r12-hud-clean-r$i" --app "$PWD/snapshot/app.js" --frame 1200 --playMs 6000 --shot "$PWD/shots/perf/r12-hud-clean-r$i-frame1200.png" > "logs/perf-clean-r$i.log" 2>&1
  rc=$?
  echo "$(date '+%F %T %Z') r$i done rc=$rc" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL9_DONE" >> "$LOG"
