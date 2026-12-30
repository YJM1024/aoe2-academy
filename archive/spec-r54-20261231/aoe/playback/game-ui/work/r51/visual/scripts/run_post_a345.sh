#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r51/visual || exit 1
PY=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python
ROOT=/Users/yangjunmin/dsh-workspaces/aoe
step() { echo "[$(date +%H:%M:%S)] >>> $*"; }
step reconcile-a3; node scripts/reconcile_r49_a3.mjs || exit 16
step pairs-a3; $PY scripts/make_pairs_a3.py || exit 17
step official-ssim-a3; $PY $ROOT/verification/pixel-baseline/measure_ssim.py --pairs results/pairs-r51-a3.json --outdir results/ssim > logs/official-ssim-a3.log 2>&1 || exit 18
step verdict-a3; node scripts/verdict_r49_a3.mjs || exit 19
step a4-alpha; $PY scripts/verify_a4_r49.py > logs/a4-alpha.log 2>&1 || exit 20
cat logs/a4-alpha.log
step verdict-all; $PY scripts/build_verdict_all.py || exit 21
step POST-A345 DONE
