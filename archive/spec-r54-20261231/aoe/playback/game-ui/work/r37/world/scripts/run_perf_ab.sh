#!/bin/zsh
# r37-world2: quiet-host interleaved 30s A/B (no 10s memory sampling -> comparable to r35 58.45 fps table)
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/world
run() {
  local snap=$1 label=$2
  node scripts/bench.mjs --label $label --mode headless --snap $snap --play-ms 30000 --sample-ms 0 > logs/$label.log 2>&1
  echo "exit=$?" >> logs/$label.log
}
run base ab-base-r1
run cand ab-cand-r1
run cand ab-cand-r2
run base ab-base-r2
