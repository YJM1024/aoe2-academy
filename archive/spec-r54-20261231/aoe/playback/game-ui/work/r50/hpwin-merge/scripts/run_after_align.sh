#!/bin/bash
# r50-hpwin-merge: after the alignment run releases work/r50/.chrome-lock, run probe + minimal gates sequentially
# under the same shared lock. Usage: bash scripts/run_after_align.sh
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-300}
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
[ -x "$NODE" ] || NODE=$(command -v node)
LOCK=../.chrome-lock
SUM=logs/after-align-chain.log
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
acquired=0
for i in $(seq 1 300); do
  if mkdir "$LOCK" 2>/dev/null; then echo "owner=r50-hpwin-merge post-align $$ at $(date '+%F %T')" > "$LOCK/owner.txt"; acquired=1; log "LOCK acquired attempt=$i"; break; fi
  sleep 5
done
if [ "$acquired" != 1 ]; then log "LOCK_FAILED"; exit 98; fi
release() { [ -d "$LOCK" ] && rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date +%T)"; }
trap release EXIT INT TERM
FAILED=0
run() { local name=$1; shift; log "BEGIN $name"; "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; [ $rc -ne 0 ] && FAILED=$((FAILED+1)); return 0; }
run probe "$NODE" scripts/probe_hpwin.mjs
run rules "$NODE" scripts/r30_rules.mjs --snap cand/snapshot --out r50-hpwin-rules
run smoke "$NODE" scripts/r39_smoke.mjs --snap cand/snapshot --out r50-hpwin-smoke
log "CHAIN_DONE failed=$FAILED"
release
trap - EXIT INT TERM
exit 0
