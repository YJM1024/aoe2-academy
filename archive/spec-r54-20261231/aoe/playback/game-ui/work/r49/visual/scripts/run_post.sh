#!/bin/bash
# R49 visual: pure-CPU post-processing (no Chrome, no lock).
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r49/visual || exit 1
PY=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python
ROOT=/Users/yangjunmin/dsh-workspaces/aoe
step() { echo "[$(date +%H:%M:%S)] >>> $*"; }
step pairs18; $PY scripts/make_pairs18.py || exit 11
step official-ssim-ab; $PY $ROOT/verification/pixel-baseline/measure_ssim.py --pairs results/pairs18-r49.manifest.json --outdir results/official-ssim > logs/official-ssim-ab.log 2>&1 || exit 12
step score-shotsets; $PY scripts/score_shotsets.py --set r49vis_0710984e=shots/cand --out results/r49-visual-shotsets-score.json > logs/score-shotsets.log 2>&1 || exit 13
step a7; $PY scripts/a7_metric_r45.py > logs/a7.log 2>&1 || exit 14
step verdict-ab; $PY scripts/build_verdict_ab.py || exit 15
step reconcile-a3; node scripts/reconcile_r49_a3.mjs || exit 16
step pairs-a3; $PY scripts/make_pairs_a3.py || exit 17
step official-ssim-a3; $PY $ROOT/verification/pixel-baseline/measure_ssim.py --pairs results/pairs-r49-a3.json --outdir results/ssim > logs/official-ssim-a3.log 2>&1 || exit 18
step verdict-a3; node scripts/verdict_r49_a3.mjs || exit 19
step a4-alpha; $PY scripts/verify_a4_r49.py > logs/a4-alpha.log 2>&1 || exit 20
cat logs/a4-alpha.log
step verdict-all; $PY scripts/build_verdict_all.py || exit 21
step POST DONE
