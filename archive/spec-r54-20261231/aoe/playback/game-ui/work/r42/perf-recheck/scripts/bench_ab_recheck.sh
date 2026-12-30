#!/bin/bash
# R42 perf-recheck: interleaved A/B bench, 3 pairs x 50 s, A-B-B-A order.
# arm "new" = R42 default (promoted 09:52: public/app.js 494cd0d5, index 68584084, colorcompose.js 3f190494)
# arm "base" = R41 pre-R42 default (app d5f8f71f, index ecaba693, same colorlight/app.css/ui-fonts)
# One Chrome at a time; own temp profile; waits for memory + process gates before each arm.
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
PLAY_MS=${PLAY_MS:-50000}
ROUNDS=${ROUNDS:-3}
STEADY_SKIP_MS=${STEADY_SKIP_MS:-10000}
QUERY_EXTRA=${QUERY_EXTRA:-}
NEW_SNAP=${NEW_SNAP:-$PWD/tmp/snap-new}
BASE_SNAP=${BASE_SNAP:-$PWD/tmp/snap-base}
PREFIX=${PREFIX:-r42-recheck}
MIN_FREE=${MIN_FREE:-300}
GAP_S=${GAP_S:-8}

free_mb() { echo $(( $(vm_stat | awk '/Pages free/{gsub("\\.","");print $3}') * 16384 / 1048576 )); }
wait_free() {
  for i in $(seq 1 600); do
    fm=$(free_mb)
    others=$(ps -axo pid=,command= | grep -E "bench\.mjs --label|capture\.mjs|capture_merge|r39_smoke|probe_[a-z0-9_]+\.mjs|r40_av_smoke|assert_agebar|waitrun\.sh" | grep -v grep | grep -v "$$" | wc -l | tr -d ' ')
    if [ "$fm" -ge "$MIN_FREE" ] && [ "$others" = "0" ]; then return 0; fi
    sleep 5
  done
  echo "WAIT_FREE timeout free_mb=$fm others=$others"; return 1
}
run_one() {
  local arm=$1 label=$2 snap=$3 attempt rc
  for attempt in 1 2 3 4 5 6 7 8; do
    wait_free || { echo "SKIP $label (memory/busy gate)"; return 1; }
    echo "[$(date +%T)] start $label attempt=$attempt snap=$snap free_mb=$(free_mb) load=$(sysctl -n vm.loadavg) mem_pressure=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null) swap=$(sysctl -n vm.swapusage | tr ' ' '_')"
    R30_MIN_FREE=$MIN_FREE $NODE scripts/bench.mjs --label "$label" --mode headless --play-ms "$PLAY_MS" --steady-skip-ms "$STEADY_SKIP_MS" --sample-ms 0 --snap "$snap" --query "$QUERY_EXTRA" > "logs/$label.log" 2>&1
    rc=$?
    if [ $rc -eq 0 ] && [ -f "results/$label.json" ]; then break; fi
    echo "[$(date +%T)] retry $label rc=$rc"; sleep 10
  done
  grep -h "^W5R18" "logs/$label.log" | cut -c1-500
  echo "[$(date +%T)] done $label rc=$rc free_mb=$(free_mb) load=$(sysctl -n vm.loadavg)"
  return $rc
}
# Power keeper: this Mac enters Deep Idle/Maintenance Sleep every ~20 s when idle; page performance.now() pauses
# during sleep (wall 16.7 s vs page 8.8 s in the smoke run) which silently inflates page-window fps. A repeated
# `caffeinate -u -d -i -t 6` loop holds UserIsActive=1 and -d/-i keep display+system awake; verified gap-free.
KEEPER=${KEEPER:-1}
if [ "$KEEPER" = "1" ]; then
  ( for i in $(seq 1 3000); do caffeinate -u -d -i -t 6; sleep 0.2; done ) >/dev/null 2>&1 &
  KPID=$!
  trap 'kill $KPID 2>/dev/null; pkill -P $KPID 2>/dev/null' EXIT
  echo "keeper started pid=$KPID"
fi
for r in $(seq 1 "$ROUNDS"); do
  if [ $((r % 2)) -eq 1 ]; then order="new base"; else order="base new"; fi
  echo "### round $r order: $order"
  for arm in $order; do
    if [ "$arm" = "new" ]; then run_one new "${PREFIX}-new-r$r" "$NEW_SNAP"; else run_one base "${PREFIX}-base-r$r" "$BASE_SNAP"; fi
    sleep "$GAP_S"
  done
done
kill $KPID 2>/dev/null; pkill -P $KPID 2>/dev/null
echo ALL_DONE
