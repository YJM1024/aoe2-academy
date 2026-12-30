#!/bin/bash
# R49 visual: run a Chrome-using command under the shared R49 Chrome mutex (work/r49/.chrome-lock).
# Usage: with_lock.sh <label> <cmd> [args...]
# Acquires by atomic mkdir, writes owner.txt, waits up to 15 min, releases (rmdir) on exit.
set -u
ROOT=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui
LOCK="$ROOT/work/r49/.chrome-lock"
WORK="$ROOT/work/r49/visual"
LOG="$WORK/logs/lock.log"
LABEL="${1:?label}"; shift
ME="r49-visual-rerun pid=$$ at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
START=$(date +%s)
ACQUIRED=0
while :; do
  if mkdir "$LOCK" 2>/dev/null; then
    printf 'owner: %s\npid: %s\nacquired_at: %s\nlabel: %s\n' "r49-visual-rerun" "$$" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$LABEL" > "$LOCK/owner.txt"
    ACQUIRED=1
    echo "[$(date +%H:%M:%S)] lock ACQUIRED label=$LABEL ($ME)" >> "$LOG"
    break
  fi
  OWNER="$(cat "$LOCK/owner.txt" 2>/dev/null | tr '\n' ' ')"
  NOW=$(date +%s); WAITED=$((NOW-START))
  if [ $WAITED -ge 1800 ]; then
    echo "[$(date +%H:%M:%S)] lock TIMEOUT after ${WAITED}s owner=[$OWNER] label=$LABEL" >> "$LOG"
    echo "lock timeout, owner=$OWNER" >&2
    exit 75
  fi
  # log wait once every 10s
  if [ $((WAITED % 10)) -lt 2 ]; then echo "[$(date +%H:%M:%S)] waiting ${WAITED}s for lock owner=[$OWNER] label=$LABEL" >> "$LOG"; fi
  sleep 2
done
# release helper: only remove if we still own it
release() {
  if [ "$ACQUIRED" = 1 ] && [ -d "$LOCK" ]; then
    CUR="$(cat "$LOCK/owner.txt" 2>/dev/null || true)"
    case "$CUR" in *"pid: $$"*)
      rm -f "$LOCK/owner.txt"
      if rmdir "$LOCK" 2>/dev/null; then echo "[$(date +%H:%M:%S)] lock RELEASED label=$LABEL" >> "$LOG"; else echo "[$(date +%H:%M:%S)] lock RELEASE FAILED (dir not empty or gone) label=$LABEL" >> "$LOG"; fi ;;
    *) echo "[$(date +%H:%M:%S)] lock not ours at release; owner=[$CUR]" >> "$LOG" ;; esac
  fi
}
trap 'release' EXIT
echo "[$(date +%H:%M:%S)] run START label=$LABEL cmd=$*" >> "$LOG"
"$@"
RC=$?
echo "[$(date +%H:%M:%S)] run END label=$LABEL rc=$RC elapsed=$(( $(date +%s) - START ))s" >> "$LOG"
exit $RC
