#!/bin/bash
# R51 gates: per Lead 02:11 + r51-perf request, release the shared lock right after C1 lands so perf (5 rounds) can run.
# Waits for the C1 result JSON, waits for run29_mac to exit, then TERM the wrapper; if the wrapper already started c3, TERM that node child too.
cd "$(dirname "$0")/.." || exit 1
TAG=r51-gates
SUM=logs/r51-gates-chain.log
R=results/run29-hud-verify-prod-r24-2ec6dd0a.json
for i in $(seq 1 900); do [ -f "$R" ] && break; sleep 1; done
[ -f "$R" ] || { echo "[$(date '+%T')] c1 result never appeared" >> "$SUM"; exit 1; }
# wait for run29 node to exit
for i in $(seq 1 600); do pgrep -f "node scripts/run29_mac.mjs" >/dev/null || break; sleep 1; done
WPID=$(awk '/^pid:/{print $2}' ../.chrome-lock/owner.txt 2>/dev/null)
echo "[$(date '+%F %T')] NOTE release_after_c1: c1 result landed and run29_mac exited; releasing lock to r51-perf per Lead 02:11 request (perf -> tour -> gates remainder). wrapper pid=${WPID:-?}" >> "$SUM"
C3=$(pgrep -f "node scripts/run-r29.mjs")
[ -n "$C3" ] && { echo "[$(date '+%T')] killing c3 child $C3 (started before release)" >> "$SUM"; kill -TERM $C3 2>/dev/null; sleep 2; pkill -TERM -P $C3 2>/dev/null; }
[ -n "${WPID:-}" ] && kill -TERM "$WPID" 2>/dev/null
sleep 3
echo "[$(date '+%T')] lock dir after release: $(ls -d ../.chrome-lock 2>/dev/null || echo absent) owner=$(cat ../.chrome-lock/owner.txt 2>/dev/null | tr '\n' ' ')" >> "$SUM"
