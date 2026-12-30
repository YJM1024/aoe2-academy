#!/bin/bash
# R14 SECOND (post-tour, low-load confirmation) N=9 fresh series: 9 sequential identical bench-final.mjs rounds on NEW DEFAULT frozen snapshot; labels r14-quiet-r1..r9.
# Adapted from R12 runner; target app.js c6b32502… / 250927 B. Gate: loadavg1 <= 4.0 AND loadavg5 <= 4.5 and no other bench/smoke/capture/tour process active; otherwise wait 10 s. Per-round timeout 150 s.
set -u
cd "$(dirname "$0")/.." || exit 1
source scripts/clean_env.sh
LOG=logs/perf-quiet-run.log
START_EPOCH=$(date +%s)
echo "$(date '+%F %T %Z') start run_perf_quiet_r14 pid=$$" >> "$LOG"
for i in 1 2 3 4 5 6 7 8 9; do
  while true; do
    ssha=$(shasum -a 256 snapshot/app.js | awk '{print $1}')
    if [ "$ssha" != "c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b" ]; then echo "FATAL snapshot/app.js hash $ssha"; exit 3; fi
    l1=$(sysctl -n vm.loadavg | awk '{print $2}'); l5=$(sysctl -n vm.loadavg | awk '{print $3}')
    busy=$(pgrep -fl 'bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify|capture18_r14|capture18_r12' | grep -v "run_perf_quiet_r14" | wc -l | tr -d ' ')
    if awk -v a="$l1" -v b="$l5" 'BEGIN{exit !(a <= 4.0 && b <= 4.5)}' && [ "$busy" = "0" ]; then
      break
    fi
    now=$(date +%s)
    if [ $((now - START_EPOCH)) -gt 1500 ]; then
      echo "$(date '+%F %T %Z') r$i ABORT gate not met within 1500s: load1=$l1 load5=$l5 busy=$busy" >> "$LOG"
      echo "QUIET_ABORT_INCOMPLETE rounds_launched=$((i-1))" >> "$LOG"
      exit 4
    fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 load5=$l5 busy=$busy" >> "$LOG"
    sleep 10
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 load5=$l5 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r14-quiet-r$i" --app "$PWD/snapshot/app.js" --frame 1200 --playMs 6000 --shot "$PWD/shots/perf/r14-quiet-r$i-frame1200.png" > "logs/perf-quiet-r$i.log" 2>&1 &
  bpid=$!
  ( sleep 150; kill -TERM $bpid 2>/dev/null ) &
  wd=$!
  wait $bpid
  rc=$?
  kill $wd 2>/dev/null; wait $wd 2>/dev/null
  echo "$(date '+%F %T %Z') r$i done rc=$rc" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL9_DONE" >> "$LOG"
