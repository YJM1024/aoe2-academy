#!/bin/bash
# r44-gate-final: full C2 gate set on the frozen snapshot tmp/snap-cand (= public/ at 14:20 CST, app.js c377afee).
# Sequential single Chrome; holds shared lock work/r44/.chrome-lock (mkdir; retry every 30 s) for the whole run.
# Memory threshold 200 MB (Lead approved deviation from 1700); no caffeinate.
# Usage: scripts/run_gates.sh "rules smoke ctl av flags hudfaces terlayer capture live verify"
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
export PATH=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin:$PATH
TAG=${TAG:-r44-gate-final}
GATES=${1:-"rules smoke ctl av flags hudfaces terlayer capture live verify"}
LOCK=../.chrome-lock
SUM=logs/$TAG-chain.log
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
acquired=0
for i in $(seq 1 240); do
  if mkdir "$LOCK" 2>/dev/null; then acquired=1; log "LOCK acquired attempt=$i"; break; fi
  log "LOCK busy (attempt $i), sleep 30s"
  sleep 30
done
if [ "$acquired" != 1 ]; then log "LOCK_FAILED"; exit 98; fi
echo "owner=r44-gate-final $$ at $(date '+%F %T')" > "$LOCK/owner.txt"
release() { [ -d "$LOCK" ] && rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date +%T)"; }
trap release EXIT INT TERM

FAILED=0
run() { local name=$1; shift; log "BEGIN $name"; scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; [ $rc -ne 0 ] && FAILED=$((FAILED+1)); return 0; }
for g in $GATES; do
  case "$g" in
    rules) run rules node scripts/r30_rules.mjs --snap tmp/snap-cand --out "$TAG-rules" ;;
    checks31) run checks31 node scripts/r31_checks.mjs --snap tmp/snap-cand --out "$TAG-checks31" ;;
    smoke) run smoke node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    ctl) run ctl node scripts/probe_r40_ctl.mjs --snap tmp/snap-cand --out "$TAG-ctl" ;;
    av) run av node scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out "$TAG-av" ;;
    flags) run flags node scripts/probe_merge_flags.mjs --snap tmp/snap-cand
           [ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json" ;;
    hudfaces) run hudfaces node scripts/probe_hudfaces.mjs --snap tmp/snap-cand --out "$TAG-hudfaces" ;;
    terlayer) run terlayer node scripts/probe_terlayer.mjs --snap tmp/snap-cand --out "$TAG-terlayer" ;;
    capture) run capture node scripts/capture_merge.mjs --variants cand,base --out "results/$TAG-capture.json" ;;
    live) R38_LIVE_ORIGIN=http://127.0.0.1:54420 run live node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke-live" ;;
    verify) log "BEGIN verify"; "$PWD/scripts/waitrun.sh" "logs/$TAG-verify-hashes.txt" node ../../../scripts/verify-hashes.mjs >> "$SUM" 2>&1; echo "verify rc=$?" | tee -a "$SUM"; log "END verify" ;;
    *) log "unknown gate $g" ;;
  esac
done
log "CHAIN_DONE failed=$FAILED"
release
trap - EXIT INT TERM
exit 0
