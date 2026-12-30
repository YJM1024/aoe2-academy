#!/bin/bash
# W1-R8-PERF: run exactly one isolated bench round.
# usage: run_one.sh <label> <baseline|candidate> [query]
set -uo pipefail
WORK="$(cd "$(dirname "$0")/.." && pwd)"
label="$1"; arm="$2"; query="${3:-}"
case "$arm" in
  baseline) app="$WORK/snapshot/app.js" ;;
  candidate) app="$WORK/variants/r8-minimal.js" ;;
  *) echo "unknown arm $arm" >&2; exit 2 ;;
esac
shot="$WORK/shots/perf/${label}-frame1200.png"
cd "$WORK" || exit 2
if [ -n "$query" ]; then
  exec scripts/clean_env.sh node scripts/bench-final.mjs --label "$label" --app "$app" --query "$query" --frame 1200 --playMs 6000 --shot "$shot"
else
  exec scripts/clean_env.sh node scripts/bench-final.mjs --label "$label" --app "$app" --frame 1200 --playMs 6000 --shot "$shot"
fi
