#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/gate || exit 1
THRESH="${1:-1250}"
for i in $(seq 1 400); do
  f=$(node -e "process.stdout.write(String(Math.round(require('os').freemem()/1048576)))")
  if [ "$f" -ge "$THRESH" ] && ! pgrep -f "chrome-r30" >/dev/null 2>&1; then
    echo "try $i free=$f at $(date)" >> logs/wait_checks2.log
    R30_MIN_FREE="$THRESH" node scripts/r31_checks2.mjs --snap /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/merge2/snap --out checks2-r31-merged >> logs/run-checks2-r31-merged.log 2>&1
    rc=$?
    echo "rc=$rc at $(date)" >> logs/wait_checks2.log
    if [ "$rc" = 0 ] || [ "$rc" = 1 ]; then exit $rc; fi
  fi
  sleep 3
done
echo "timed out $(date)" >> logs/wait_checks2.log; exit 2
