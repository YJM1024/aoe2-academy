#!/bin/bash
# waist until free memory >= THRESH then run run_candidate once (mem gate inside still applies)
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/gate || exit 1
LABEL="${1:-r31-merged}"; THRESH="${2:-1250}"
SNAP=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/merge2/snap
OUT=logs/wait_run-$LABEL.log
for i in $(seq 1 240); do
  f=$(node -e "process.stdout.write(String(Math.round(require('os').freemem()/1048576)))")
  # do not compete with any running chrome
  if [ "$f" -ge "$THRESH" ] && ! pgrep -f "chrome-r30" >/dev/null 2>&1; then
    echo "try $i free=$f at $(date)" >> "$OUT"
    node scripts/run_candidate.mjs --snap "$SNAP" --label "$LABEL" >> logs/run-$LABEL.log 2>&1
    rc=$?
    echo "rc=$rc at $(date)" >> "$OUT"
    if [ "$rc" = 0 ] || [ "$rc" = 1 ]; then exit $rc; fi
  fi
  sleep 3
done
echo "timed out $(date)" >> "$OUT"; exit 2
