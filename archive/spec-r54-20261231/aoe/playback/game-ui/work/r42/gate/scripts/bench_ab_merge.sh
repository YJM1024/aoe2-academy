#!/bin/bash
# R41-GATE interleaved A/B bench: arm "new" = current promoted default dc5121da (tmp/snap-default),
# arm "base" = pre-promotion default 0e12652b (tmp/snap-base, copied from work/r40/audio-volume/snap; files
# app.js/app.css/index.html match work/r40/merge/backup). One Chrome at a time; rounds alternate order.
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
PLAY_MS=${PLAY_MS:-45000}
ROUNDS=${ROUNDS:-2}
NEW_SNAP=${NEW_SNAP:-$PWD/tmp/snap-default}
BASE_SNAP=${BASE_SNAP:-$PWD/tmp/snap-base}
wait_free() {
  for i in $(seq 1 600); do
    free_mb=$(( $(vm_stat | awk '/Pages free/{gsub("\\.","");print $3}') * 16384 / 1048576 ))
    others=$(ps -axo pid=,command= | grep -E "bench\.mjs --label|capture\.mjs|capture_merge|capture_r40\.mjs|r39_smoke|probe_r40|probe_r39|probe_merge|r40_av_smoke|assert_agebar" | grep -v grep | grep -v "$$" | wc -l | tr -d ' ')
    if [ "$free_mb" -ge 300 ] && [ "$others" = "0" ]; then return 0; fi
    sleep 5
  done
  echo "WAIT_FREE timeout free_mb=$free_mb others=$others"; return 1
}
run_one() {
  local arm=$1 label=$2 snap=$3
  wait_free || { echo "SKIP $label (memory/busy gate)"; return 1; }
  echo "[$(date +%T)] start $label snap=$snap free_mb=$(( $(vm_stat | awk '/Pages free/{gsub("\\.","");print $3}') * 16384 / 1048576 )) load=$(sysctl -n vm.loadavg)"
  R30_MIN_FREE=300 $NODE scripts/bench.mjs --label "$label" --mode headless --play-ms "$PLAY_MS" --sample-ms 0 --snap "$snap" > "logs/$label.log" 2>&1
  local rc=$?
  grep -h "^W5R18 $label " "logs/$label.log" | cut -c1-400
  echo "[$(date +%T)] done $label rc=$rc"
  return $rc
}
for r in $(seq 1 "$ROUNDS"); do
  if [ $((r % 2)) -eq 1 ]; then order="new base"; else order="base new"; fi
  for arm in $order; do
    if [ "$arm" = "new" ]; then run_one new "${PREFIX:-r41-gate}-new-r$r" "$NEW_SNAP"; else run_one base "${PREFIX:-r41-gate}-base-r$r" "$BASE_SNAP"; fi
    sleep 6
  done
done
echo ALL_DONE
