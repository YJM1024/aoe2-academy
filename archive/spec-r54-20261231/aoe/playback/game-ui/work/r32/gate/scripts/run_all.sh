#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r32/gate || exit 1
export R30_BASE=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/public
export R30_MIN_FREE=700
SNAP=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r32/perf-fix/snap
node scripts/run_candidate.mjs --snap "$SNAP" --label r32-perf-fix > logs/run-candidate.log 2>&1; echo "candidate rc=$?" >> logs/run-all.log
node scripts/r31_checks.mjs --snap "$SNAP" --out checks-r32-perf-fix > logs/run-checks.log 2>&1; echo "checks rc=$?" >> logs/run-all.log
echo done >> logs/run-all.log
