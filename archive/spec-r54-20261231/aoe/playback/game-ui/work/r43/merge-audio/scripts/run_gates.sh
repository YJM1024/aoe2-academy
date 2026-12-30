#!/bin/bash
# r43-merge-audio gates on frozen snapshots (tmp/snap-cand = public-before + 3 cand files; tmp/snap-public = public before promotion).
# Sequential, one Chrome at a time; uses waitrun.sh (free-memory gate + no other harness Chrome).
# Usage: scripts/run_gates.sh "smoke av flags capture"
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
export PATH=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin:$PATH
TAG=${TAG:-r43-merge}
GATES=${1:-"smoke av flags capture"}
SUM=logs/$TAG-chain.log
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
FAILED=0
run() { local name=$1; shift; log "BEGIN $name"; scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; [ $rc -ne 0 ] && FAILED=$((FAILED+1)); return 0; }
for g in $GATES; do
  case "$g" in
    smoke) run smoke node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    av)    run av node scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out "$TAG-av" ;;
    flags) run flags node scripts/probe_merge_flags.mjs --snap tmp/snap-cand
           [ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json" ;;
    capture) run capture node scripts/capture_merge.mjs --variants cand,base --out "results/$TAG-capture.json" ;;
    *) log "unknown gate $g" ;;
  esac
done
log "CHAIN_DONE failed=$FAILED"
exit 0
