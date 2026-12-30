#!/bin/bash
# r43-audio-exp1 browser gates on the candidate snapshot (smoke / av / flags), sequential, one Chrome at a time.
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
TAG=${TAG:-r43-exp1}
SUM=logs/$TAG-chain.log; : > "$SUM"
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
FAILED=0
run() { local name=$1; shift; log "BEGIN $name"; scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; [ $rc -ne 0 ] && FAILED=$((FAILED+1)); return 0; }
run smoke node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke"
run av node scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out "$TAG-av"
run flags node scripts/probe_merge_flags.mjs --snap tmp/snap-cand
[ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json"
log "CHAIN_DONE failed=$FAILED"
exit 0
