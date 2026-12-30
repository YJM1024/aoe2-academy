#!/bin/bash
set -u
cd "$(dirname "$0")/.." || exit 1
export R30_MIN_FREE=${R30_MIN_FREE:-200} MIN_FREE_MB=${MIN_FREE_MB:-200}
scripts/waitrun.sh logs/r43-exp1-av2.log node scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out r43-exp1-av
echo "av2 rc=$?" > logs/run_av2.out
