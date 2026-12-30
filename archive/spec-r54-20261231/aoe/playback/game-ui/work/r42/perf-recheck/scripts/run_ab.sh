#!/bin/bash
# R42 perf-recheck wrapper: runs the interleaved A/B bench with a power keeper.
# Usage: run_ab.sh <PREFIX> <ROUNDS> [PLAY_MS] [QUERY_EXTRA]
cd "$(dirname "$0")/.." || exit 1
PREFIX=${1:-r42-recheck}
ROUNDS=${2:-3}
PLAY_MS=${3:-50000}
QUERY_EXTRA=${4:-}
export PREFIX ROUNDS PLAY_MS QUERY_EXTRA STEADY_SKIP_MS=10000 GAP_S=8
# power keeper (see bench_ab_recheck.sh comment)
( for i in $(seq 1 3000); do caffeinate -u -d -i -t 6; sleep 0.2; done ) >/dev/null 2>&1 &
KPID=$!
trap 'kill $KPID 2>/dev/null; pkill -P $KPID 2>/dev/null' EXIT
LOG=logs/bench-ab-${PREFIX}.log
echo "keeper $KPID -> $LOG"
bash scripts/bench_ab_recheck.sh > "$LOG" 2>&1
RC=$?
kill $KPID 2>/dev/null; pkill -P $KPID 2>/dev/null
echo "WRAPPER_DONE rc=$RC"
grep -E "^###|W5R18CLOCK|W5R18 " "$LOG" | cut -c1-400
