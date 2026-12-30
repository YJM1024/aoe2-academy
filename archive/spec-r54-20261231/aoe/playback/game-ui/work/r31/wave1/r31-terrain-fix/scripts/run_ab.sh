#!/bin/bash
cd "$(dirname "$0")"
for i in $(seq 1 100); do
  free=$(node -e 'const os=require("os");console.log(Math.round(os.freemem()/1048576))')
  if [ "$free" -ge 900 ]; then
    echo "[$(date +%T)] free=${free}MB -> launching AB base"
    R30_MIN_FREE=500 R30_WAIT_FREE=30000 node ab_shot.mjs --snap /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/base --out ab-base > ../results/ab-base.log 2>&1
    ec=$?
    echo "exit=$ec" >> ../results/ab-base.log
    if grep -q "MEM_GATE" ../results/ab-base.log; then sleep 5; continue; fi
    exit $ec
  fi
  sleep 4
done
exit 3
