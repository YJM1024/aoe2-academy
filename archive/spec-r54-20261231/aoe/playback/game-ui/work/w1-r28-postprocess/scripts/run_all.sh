#!/bin/bash
set -u
cd "$(dirname "$0")/.."
PY=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python3
run() {
  name="$1"; q="$2"
  node scripts/r28_capture.mjs --variants base,new --query "$q" --file-prefix "${name}-" --out "results/${name}-capture.json" > "logs/${name}-capture.log" 2>&1
  echo "capture $name exit=$?" >> logs/run_all.log
  $PY scripts/r28_score.py --base base --cand new --capture "results/${name}-capture.json" --prefix "${name}-" --json "results/${name}-score.json" > "logs/${name}-score.log" 2>&1
  echo "score $name exit=$?" >> logs/run_all.log
}
: > logs/run_all.log
run default ""
run cc1 "?cc=1"
run vig1 "?vig=1"
run cc1vig1 "?cc=1&vig=1"
echo DONE >> logs/run_all.log
