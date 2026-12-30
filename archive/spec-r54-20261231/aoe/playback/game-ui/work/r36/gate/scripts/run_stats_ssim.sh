#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe
G=playback/game-ui/work/r36/gate
for t in 1 2 3 4 5; do
  case $t in 1) R=04-final-stats-score;; 2) R=05-final-stats-military;; 3) R=06-final-stats-economy;; 4) R=07-final-stats-technology;; 5) R=09-final-stats-timeline;; esac
  mkdir -p $G/ssim/stats/tab$t
  /Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 verification/pixel-baseline/measure_ssim.py --ref playback/reference/supplement/game/$R.png --cand $G/shots/stats-merge-tab$t.png --label r36-stats-tab$t --outdir $G/ssim/stats/tab$t > $G/logs/ssim-stats-tab$t.log 2>&1
  echo "tab$t exit=$?" >> $G/logs/ssim-stats-tab$t.log
done
