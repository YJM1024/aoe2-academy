#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r51/visual || exit 1
PY=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python
ROOT=/Users/yangjunmin/dsh-workspaces/aoe
step() { echo "[$(date +%H:%M:%S)] >>> $*"; }
step pairs18; $PY scripts/make_pairs18.py || exit 11
step official-ssim-ab; $PY $ROOT/verification/pixel-baseline/measure_ssim.py --pairs results/pairs18-r51.manifest.json --outdir results/official-ssim > logs/official-ssim-ab.log 2>&1 || exit 12
step score-shotsets; $PY scripts/score_shotsets.py --set r51vis_2ec6dd0a=shots/cand --out results/r51-visual-shotsets-score.json > logs/score-shotsets.log 2>&1 || exit 13
step a7; $PY scripts/a7_metric_r45.py > logs/a7.log 2>&1 || exit 14
step verdict-ab; $PY scripts/build_verdict_ab.py || exit 15
step POST-AB DONE
