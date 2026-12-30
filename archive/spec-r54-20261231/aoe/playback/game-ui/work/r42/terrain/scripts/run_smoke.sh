#!/bin/sh
# R42-TER: single headless smoke on the candidate snapshot (one Chrome only; never parallel).
cd "$(dirname "$0")/.." || exit 1
node scripts/r39_smoke.mjs --snap "$(pwd)/cand" --out results/r42-ter-smoke.json > logs/smoke.log 2>&1
echo smoke_exit=$?
