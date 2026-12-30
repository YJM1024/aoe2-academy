#!/bin/bash
# r42-gate: sequential default gates (one Chrome at a time). Usage: SNAP=tmp/snap-default OUT=r42 bash scripts/run_gates.sh
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
SNAP=${SNAP:-tmp/snap-default}
TAG=${TAG:-r42}
SUM=logs/$TAG-gates-chain.log
: > "$SUM"
run() { local name=$1; shift; echo "[$(date +%T)] BEGIN $name" >> "$SUM"; R30_MIN_FREE=${R30_MIN_FREE:-200} MIN_FREE_MB=${MIN_FREE_MB:-200} WAIT_MAX_S=${WAIT_MAX_S:-600} scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1; local rc=$?; echo "[$(date +%T)] END $name rc=$rc" >> "$SUM"; }
run ctl $NODE scripts/probe_r40_ctl.mjs --snap "$SNAP" --out "$TAG-ctl-default"
run av $NODE scripts/r40_av_smoke.mjs --snap "$SNAP" --out "$TAG-av-default"
run flags $NODE scripts/probe_merge_flags.mjs --snap "$SNAP"
[ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags-default.json"
run hudfaces $NODE scripts/probe_hudfaces.mjs --snap "$SNAP" --out "$TAG-hudfaces-default"
run terlayer $NODE scripts/probe_terlayer.mjs --snap "$SNAP" --out "$TAG-terlayer-default"
run capture $NODE scripts/capture_merge.mjs --variants cand --out "results/$TAG-capture-default.json"
echo "[$(date +%T)] CHAIN_DONE" >> "$SUM"
