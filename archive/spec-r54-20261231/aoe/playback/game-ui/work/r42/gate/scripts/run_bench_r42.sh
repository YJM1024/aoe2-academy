#!/bin/bash
# r42-gate: two interleaved A/B batches (4 pairs total), 45 s play each, default(d5f8f71f) vs pre-R41 dc5121da.
cd "$(dirname "$0")/.." || exit 1
PREFIX=r42-gate PLAY_MS=${PLAY_MS:-45000} ROUNDS=2 bash scripts/bench_ab_r42.sh > logs/bench-ab-r42-batch1.log 2>&1
PREFIX=r42-gate2 PLAY_MS=${PLAY_MS:-45000} ROUNDS=2 bash scripts/bench_ab_r42.sh > logs/bench-ab-r42-batch2.log 2>&1
echo BENCH_ALL_DONE >> logs/bench-ab-r42-batch2.log
