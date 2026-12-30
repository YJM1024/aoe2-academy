#!/bin/bash
# R25 N=9 fresh series on the CURRENT DEFAULT frozen snapshot (app.js 4818bdd95e7333753d892c0f2ad90dc16edf1d4904acd8a1703e56626fa6cd32).
# Same methodology as R14 clean runner: 9 sequential identical bench-final.mjs rounds, default URL (no query), frame1200, playMs 6000, headless --disable-gpu.
# Gate: loadavg1 <= 8.0 and no other bench/smoke/capture/tour process active; otherwise wait 10 s.
set -u
cd "$(dirname "$0")/.." || exit 1
source scripts/clean_env.sh
LOG=logs/perf-clean-run.log
TARGET=4818bdd95e7333753d892c0f2ad90dc16edf1d4904acd8a1703e56626fa6cd32
echo "$(date '+%F %T %Z') start run_perf_r25 pid=$$" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  while true; do
    ssha=$(shasum -a 256 snapshot/app.js | awk '{print $1}')
    if [ "$ssha" != "$TARGET" ]; then echo "FATAL snapshot/app.js hash $ssha"; exit 3; fi
    l1=$(sysctl -n vm.loadavg | awk '{print $2}')
    busy=$(pgrep -fl 'bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify|capture18' | grep -v "run_perf_r25" | wc -l | tr -d ' ')
    if awk -v l="$l1" 'BEGIN{exit !(l <= 8.0)}' && [ "$busy" = "0" ]; then
      break
    fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 busy=$busy" >> "$LOG"
    sleep 10
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r25-final-clean-r$i" --app "$PWD/snapshot/app.js" --frame 1200 --playMs 6000 --shot "$PWD/shots/perf/r25-final-clean-r$i-frame1200.png" > "logs/perf-clean-r$i.log" 2>&1
  rc=$?
  echo "$(date '+%F %T %Z') r$i done rc=$rc" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL9_DONE" >> "$LOG"
