#!/bin/zsh
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/world
run() {
  local q=$1 label=$2
  node scripts/bench.mjs --label $label --mode headless --snap cand --query "$q" --play-ms 30000 --sample-ms 0 > logs/$label.log 2>&1
  echo "exit=$?" >> logs/$label.log
}
run "layers=shadow" ab-cand-shadow
run "layers=player" ab-cand-player
