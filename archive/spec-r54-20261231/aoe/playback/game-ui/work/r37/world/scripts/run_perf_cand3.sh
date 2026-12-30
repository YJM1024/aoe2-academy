#!/bin/zsh
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/world
node scripts/bench.mjs --label perf-cand3-120s --mode headless --snap cand3 --play-ms 120000 --sample-ms 0 --jumps 600,2400,3600,4800,6000,9000 --post-jump-play-ms 10000 > logs/perf-cand3-120s.log 2>&1
echo "exit=$?" >> logs/perf-cand3-120s.log
node scripts/bench.mjs --label ab-cand3-r1 --mode headless --snap cand3 --query "layers=player,shadow" --play-ms 30000 --sample-ms 0 > logs/ab-cand3-r1.log 2>&1
echo "exit=$?" >> logs/ab-cand3-r1.log
