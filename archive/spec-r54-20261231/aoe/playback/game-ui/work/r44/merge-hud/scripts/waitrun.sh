#!/bin/bash
# r42-gate: run one gate command only when the host has headroom and no other test Chrome is active.
# Mirrors work/r36/gate/scripts/run29_mac.mjs RUN29_MIN_FREE + work/r41/gate/scripts/bench_ab_r41.sh wait_free:
# wait until free memory (vm_stat Pages free, 16 KB pages) >= MIN_FREE_MB and no other harness process is running,
# then run; the r30_lib harness itself re-checks os.freemem() before spawning Chrome and refuses on MEM_GATE.
# Usage: scripts/waitrun.sh <logfile> <cmd...>
# Env: MIN_FREE_MB (default 200), WAIT_MAX_S (default 900), RETRIES (default 3)
set -u
LOG="$1"; shift
MIN_FREE_MB=${MIN_FREE_MB:-200}
WAIT_MAX_S=${WAIT_MAX_S:-900}
RETRIES=${RETRIES:-3}
cd "$(dirname "$0")/.." || exit 1
free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
others() {
  ps -axo pid=,command= | grep -E "bench\.mjs --label|capture\.mjs|capture_merge|r39_smoke|probe_[a-z0-9_]+\.mjs|r40_av_smoke|assert_agebar|--headless=new|--user-data-dir=.*/work/r42/" \
    | grep -v grep | grep -v "waitrun.sh" | grep -v "ps -axo" | wc -l | tr -d ' '
}
wait_headroom() {
  local deadline=$(( $(date +%s) + WAIT_MAX_S ))
  while :; do
    local f=$(free_mb) o=$(others)
    if [ "$f" -ge "$MIN_FREE_MB" ] && [ "$o" = "0" ]; then echo "[$(date +%T)] headroom ok free_mb=$f others=$o"; return 0; fi
    if [ "$(date +%s)" -ge "$deadline" ]; then echo "[$(date +%T)] WAIT TIMEOUT free_mb=$f others=$o"; return 1; fi
    sleep 3
  done
}
attempt=1
while [ "$attempt" -le "$RETRIES" ]; do
  wait_headroom || true
  echo "[$(date +%T)] attempt $attempt free_mb=$(free_mb) load=$(sysctl -n vm.loadavg) :: $*"
  "$@" > "$LOG" 2>&1
  rc=$?
  echo "[$(date +%T)] rc=$rc free_mb=$(free_mb)"
  if grep -q "MEM_GATE" "$LOG"; then
    echo "[$(date +%T)] MEM_GATE hit, retrying after headroom"; sleep 8; attempt=$((attempt+1)); continue
  fi
  exit $rc
done
echo "GAVE_UP after $RETRIES attempts"; exit 97
