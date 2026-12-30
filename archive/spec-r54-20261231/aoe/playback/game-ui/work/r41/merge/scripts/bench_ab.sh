#!/bin/bash
# R40-GATE interleaved A/B bench: arm "new" = promoted default snapshot (app.js 0e12652b),
# arm "base" = R38 baseline snapshot (app.js b666a33d, R38-era promoted build).
# One Chrome at a time (bench.mjs enforces single run); rounds alternate order to cancel drift.
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
PLAY_MS=${PLAY_MS:-60000}
ROUNDS=${ROUNDS:-4}
NEW_SNAP=${NEW_SNAP:-$PWD/tmp/snap-default}
BASE_SNAP=${BASE_SNAP:-$PWD/tmp/snap-r38}
wait_free() { # wait until os.freemem >= 200MB and no other bench/capture process running
  for i in $(seq 1 600); do
    free_mb=$(( $(vm_stat | awk '/Pages free/{gsub("\\.","");print $3}') * 16384 / 1048576 ))
    others=$(ps -axo pid=,command= | grep -E "bench\.mjs --label|capture\.mjs|capture_r40\.mjs|r39_smoke|probe_r40|probe_r39|assert_agebar" | grep -v grep | grep -v "$$" | wc -l | tr -d ' ')
    if [ "$free_mb" -ge 200 ] && [ "$others" = "0" ]; then return 0; fi
    sleep 5
  done
  echo "WAIT_FREE timeout free_mb=$free_mb others=$others"; return 1
}
run_one() { # arm label snap
  local arm=$1 label=$2 snap=$3
  wait_free || { echo "SKIP $label (memory/busy gate)"; return 1; }
  echo "[$(date +%T)] start $label snap=$snap free_mb=$(( $(vm_stat | awk '/Pages free/{gsub("\\.","");print $3}') * 16384 / 1048576 )) load=$(sysctl -n vm.loadavg)"
  R30_MIN_FREE=200 $NODE scripts/bench.mjs --label "$label" --mode headless --play-ms "$PLAY_MS" --sample-ms 0 --snap "$snap" > "logs/$label.log" 2>&1
  local rc=$?
  grep -h "^W5R18 $label " "logs/$label.log" | cut -c1-400
  echo "[$(date +%T)] done $label rc=$rc"
  return $rc
}
for r in $(seq 1 "$ROUNDS"); do
  if [ $((r % 2)) -eq 1 ]; then order="new base"; else order="base new"; fi
  for arm in $order; do
    if [ "$arm" = "new" ]; then run_one new "r40-gate-new-r$r" "$NEW_SNAP"; else run_one base "r40-gate-base-r$r" "$BASE_SNAP"; fi
    sleep 6
  done
done
