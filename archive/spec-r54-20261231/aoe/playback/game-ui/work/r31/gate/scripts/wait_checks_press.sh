#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/gate || exit 1
for i in $(seq 1 300); do
  f=$(node -e "process.stdout.write(String(Math.round(require('os').freemem()/1048576)))")
  pct=$(memory_pressure -Q 2>/dev/null | grep -oE "[0-9]+%" | head -1 | tr -d '%')
  if [ "${pct:-0}" -ge 50 ] && [ "$f" -ge 600 ] && ! pgrep -f "chrome-r30" >/dev/null 2>&1; then
    echo "try $i free=$f pct=$pct at $(date)" >> logs/wait_checks_press.log
    R30_MIN_FREE=550 node scripts/r31_checks.mjs --snap /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/merge2/snap --out checks-r31-merged >> logs/run-checks-r31-merged.log 2>&1
    rc=$?
    echo "rc=$rc at $(date)" >> logs/wait_checks_press.log
    exit $rc
  fi
  sleep 3
done
echo "timed out $(date)" >> logs/wait_checks_press.log; exit 2
