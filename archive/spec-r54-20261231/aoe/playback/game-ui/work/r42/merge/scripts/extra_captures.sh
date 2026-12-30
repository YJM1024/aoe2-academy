#!/bin/bash
# R42-merge extra 18-frame captures on the merged candidate snapshot (tmp/snap-cand) vs frozen public (tmp/snap-public).
# Runs AFTER merge_gate.sh. One Chrome at a time via waitrun. Each query arm has its own shot dir (no overwrite):
#   alpha0 -> shots/b_alpha, c_alpha ; ageera0 -> shots/b_age, c_age ; ter0 -> shots/b_ter, c_ter ; compose -> shots/comp
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
runq() { local name=$1 bt=$2 ct=$3 q=$4 out=$5; scripts/waitrun.sh "logs/r42-merge-$name.log" "$NODE" scripts/capture_merge_q.mjs --variants "$bt,$ct" --queries "$bt:$q,$ct:$q" --out "$out" > /dev/null 2>&1; echo "$name rc=$?"; }
rm -rf shots/bq shots/cq
runq alpha0 b_alpha c_alpha '?r42alpha=0' results/r42-merge-capture-alpha0.json
runq ageera0 b_age c_age '?ageera=0' results/r42-merge-capture-ageera0.json
runq ter0 b_ter c_ter '?terlayer=0' results/r42-merge-capture-ter0.json
scripts/waitrun.sh "logs/r42-merge-compose18.log" "$NODE" scripts/capture_compose.mjs --variants comp --queries "comp:?compose=1" --out "results/r42-merge-capture-compose.json" > /dev/null 2>&1; echo "compose18 rc=$?"
echo EXTRA_CAPTURES_DONE
