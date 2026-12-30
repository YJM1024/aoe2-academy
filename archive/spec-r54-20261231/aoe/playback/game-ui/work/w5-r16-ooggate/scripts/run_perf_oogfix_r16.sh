#!/bin/bash
# W5-R16 perf gate: 6 sequential bench-final.mjs rounds on candidate oogfix snapshot (app 6519863f…).
# ITT; load>8.0 at start/end -> not-quiet flag, never dropped; prefer load<=8.0, wait up to 240s per round then launch anyway.
# v2 (18:37 CST, BEFORE round 1 launched — v1 was killed while still waiting, 0 rounds measured):
#   busy detection only counts real node probe processes (ps command match), because v1's pgrep -fl matched an 8h-old
#   orphaned `bash -c … cp … live_capture.mjs …` wrapper (pid 85280) forever → busy=1 with zero real probes.
#   waited now counts total time in the wait loop regardless of busy, so launch_anyway after 240s is reachable.
set -u
cd "$(dirname "$0")/.." || exit 1
W=$PWD
for v in HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NO_PROXY no_proxy NODE_USE_ENV_PROXY; do unset $v; done
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
LOG=$W/logs/perf-run.log
: >> "$LOG"
echo "$(date '+%F %T %Z') start run_perf_oogfix_r16 v2 pid=$$" >> "$LOG"
sha_c=$(shasum -a 256 snapshot-candidate/app.js | awk '{print $1}')
[ "$sha_c" = "6519863fca706dd707ff22c5b68be7ad1f6517e7b5bfd040523adf3f4109a10b" ] || { echo "FATAL candidate hash $sha_c" | tee -a "$LOG"; exit 3; }
for i in 1 2 3 4 5 6; do
  waited=0
  while true; do
    l1=$(sysctl -n vm.loadavg | awk '{print $2}')
    busy=$(ps -axo pid=,command= | grep -E 'node .*(bench-final\.mjs|w5_full_tour_current|w5_smoke\.mjs|run29_mac\.mjs|final_live\.mjs|w1_live_ab\.mjs|w5_cold_verify|capture18_r14|capture18_r12|live_capture\.mjs)' | grep -v 'run_perf_oogfix_r16' | grep -v 'grep -E' | wc -l | tr -d ' ')
    if [ "$busy" = "0" ] && awk -v l="$l1" 'BEGIN{exit !(l <= 8.0)}'; then break; fi
    if [ "$waited" -ge 240 ]; then echo "$(date '+%F %T %Z') r$i launch_anyway load1=$l1 busy=$busy (waited ${waited}s)" >> "$LOG"; break; fi
    echo "$(date '+%F %T %Z') r$i waiting: load1=$l1 busy=$busy waited=${waited}s" >> "$LOG"
    sleep 10; waited=$((waited+10))
  done
  echo "$(date '+%F %T %Z') r$i launch load1=$l1 ($(sysctl -n vm.loadavg))" >> "$LOG"
  node scripts/bench-final.mjs --label "r16-oogfix-r$i" --app "$W/snapshot-candidate/app.js" --frame 1200 --playMs 6000 --shot "$W/shots/perf/r16-oogfix-r$i-frame1200.png" > "logs/perf-r$i.log" 2>&1
  rc=$?
  echo "$(date '+%F %T %Z') r$i done rc=$rc load=$(sysctl -n vm.loadavg)" >> "$LOG"
done
echo "$(date '+%F %T %Z') ALL6_DONE" >> "$LOG"
