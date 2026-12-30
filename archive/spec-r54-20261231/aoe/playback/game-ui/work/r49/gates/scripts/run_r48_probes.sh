#!/bin/bash
# R48 speed-merge — sequential headless probes on the default-on candidate, single Chrome, shared work/r48/.chrome-lock.
# Usage: scripts/run_r48_probes.sh "smoke switches core whichframe lifecycle"
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
export PATH=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin:$PATH
TAG=${TAG:-r48-speed-merge}
GATES=${1:-"smoke switches core whichframe lifecycle"}
SUM=logs/$TAG-probes-chain.log
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
# Each probe script acquires and releases work/r48/.chrome-lock itself; this wrapper must NOT hold it.
run() { local name=$1; shift; log "BEGIN $name"; scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; log "END $name rc=$rc"; return 0; }
for g in $GATES; do
  case "$g" in
    smoke) run smoke node scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    switches) run switches node scripts/probe_r48_switches.mjs ;;
    core) run core node scripts/probe_r48_core.mjs all ;;
    whichframe) run whichframe node scripts/probe_r48_whichframe.mjs ;;
    lifecycle) run lifecycle node scripts/probe_lifecycle_r48.mjs ;;
    *) log "unknown probe $g" ;;
  esac
done
log "PROBES_DONE"
