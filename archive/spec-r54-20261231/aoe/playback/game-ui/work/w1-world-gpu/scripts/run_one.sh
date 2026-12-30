#!/bin/bash
# W1-WORLD-GPU: run exactly one isolated bench round (fresh upstream + fresh Chrome per run, like W1-R8-PERF).
# usage: run_one.sh <label> <app-path-relative-to-work> [query]
set -uo pipefail
WORK="$(cd "$(dirname "$0")/.." && pwd)"
label="$1"; app="$WORK/$2"; query="${3:-}"
shot="$WORK/shots/perf/${label}-frame1200.png"
cd "$WORK" || exit 2
if [ -n "$query" ]; then
  exec scripts/clean_env.sh node scripts/bench-final.mjs --label "$label" --app "$app" --query "$query" --frame 1200 --playMs 6000 --shot "$shot"
else
  exec scripts/clean_env.sh node scripts/bench-final.mjs --label "$label" --app "$app" --frame 1200 --playMs 6000 --shot "$shot"
fi
