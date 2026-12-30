#!/bin/bash
# r44-merge-hud gates on frozen snapshots (tmp/snap-cand = baseline public + cand/public/app.js;
# tmp/snap-public = baseline public, unchanged). Sequential single Chrome, gated by waitrun.sh
# (free-memory gate + no other harness Chrome). Holds the shared r44 Chrome lock
# (work/r44/.chrome-lock, mkdir; retry every 30 s) for the whole run and always rmdir's it.
# Deviation from the round default (MIN_FREE 1700): host free memory is chronically below
# 1700 MB, Lead approved RUN29_MIN_FREE / MIN_FREE = 200 for this merge; recorded in MERGE.md.
# Usage: scripts/run_gates.sh "smoke flags capture"
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
export PATH=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin:$PATH
TAG=${TAG:-r44-merge-hud}
GATES=${1:-"smoke flags capture live"}
LOCK=../.chrome-lock
SUM=logs/$TAG-chain.log
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }

# ---- shared r44 Chrome lock: acquire (mkdir is atomic), retry every 30 s ----
acquired=0
for i in $(seq 1 240); do
  if mkdir "$LOCK" 2>/dev/null; then acquired=1; log "LOCK acquired attempt=$i"; break; fi
  log "LOCK busy (attempt $i), sleep 30s"
  sleep 30
done
if [ "$acquired" != 1 ]; then log "LOCK_FAILED"; exit 98; fi
release() { [ -d "$LOCK" ] && rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date +%T)"; }
trap release EXIT INT TERM

FAILED=0
run() { local name=$1; shift; log "BEGIN $name"; scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; [ $rc -ne 0 ] && FAILED=$((FAILED+1)); return 0; }
for g in $GATES; do
  case "$g" in
    smoke) run smoke node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    flags) run flags node scripts/probe_merge_flags.mjs --snap tmp/snap-cand
           [ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json" ;;
    capture) run capture node scripts/capture_merge.mjs --variants cand,base --out "results/$TAG-capture.json" ;;
    live) R38_LIVE_ORIGIN=http://127.0.0.1:54420 run live node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke-live"
          [ -f "results/$TAG-smoke-live.json" ] && echo "live smoke written results/$TAG-smoke-live.json" ;;
    *) log "unknown gate $g" ;;
  esac
done
log "CHAIN_DONE failed=$FAILED"
release
trap - EXIT INT TERM
exit 0
