#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r36/gate/world-hud
PY=/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3
$PY scripts/r34_score.py --base base --cand cand --json results/r36-score.json > logs/r36-score.log 2>&1
echo "score exit=$?" >> logs/r36-score.log
