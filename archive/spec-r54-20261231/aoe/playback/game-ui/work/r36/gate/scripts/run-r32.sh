#!/bin/bash
# R32 behavior rerun wrapper: retry only when the memory gate or startup fails before any check ran (no stale results kept).
cd "$(dirname "$0")/.." || exit 1
for attempt in 1 2 3 4 5 6; do
  echo "=== attempt $attempt start $(date +%H:%M:%S) free=$(node -e 'console.log(Math.round(require("os").freemem()/1048576))')MB"
  W5_VARIANT=cand RUN29_MIN_FREE=1200 node scripts/run29_mac.mjs > "logs/run29-r32-run${attempt}.log" 2>&1
  rc=$?
  echo "=== attempt $attempt exit $rc $(date +%H:%M:%S)"
  if [ $rc -eq 0 ] || [ $rc -eq 1 ]; then
    # rc 1 with a written report = completed run (FAIL checks); only retry on gate/startup errors
    if grep -q "^SUMMARY old-list" "logs/run29-r32-run${attempt}.log"; then echo "run completed"; break; fi
  fi
  cp results/run29-hud-verify-cand.json "results/run29-hud-verify-cand.attempt${attempt}.json" 2>/dev/null
  sleep 45
done
