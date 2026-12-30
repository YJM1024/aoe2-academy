#!/bin/zsh
# usage: run-one.sh <label> <A|B> [variant]
set -u
W=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w5-r19-fog-gate
cd $W
label=$1; arm=$2; variant=${3:-}
args=(scripts/bench-fog.mjs --label "$label" --arm "$arm" --mode headless --frame 1200 --play-ms 30000 --sample-ms 10000 --speed 0.5)
if [[ "$arm" == "B" ]]; then args+=(--camera 204.58287867197785,-10.395887679807455,1.0000110678108556); fi
if [[ -n "$variant" ]]; then args+=(--app "$variant"); fi
echo "[run-one] $(date +%H:%M:%S) $label arm=$arm app=${variant:-BASE}" >> logs/gate-progress.log
node $args > logs/"$label".log 2>&1
rc=$?
echo "[run-one] $(date +%H:%M:%S) DONE $label rc=$rc $(grep -o 'W5FOG.*' logs/"$label".log | tail -1 | cut -c1-160)" >> logs/gate-progress.log
