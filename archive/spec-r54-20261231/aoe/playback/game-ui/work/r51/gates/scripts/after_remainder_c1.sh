#!/bin/bash
# R51 gates: per Lead 02:17, after the remainder chain (pid passed as $1) ends, launch the scoring C1 rerun with the fixed server (a235339d)
# so the private server serves /hp-window-drops.json 200. Competes for the shared lock by mkdir.
cd "$(dirname "$0")/.." || exit 1
RPID=${1:-41252}
for i in $(seq 1 3600); do kill -0 "$RPID" 2>/dev/null || break; sleep 2; done
echo "[$(date '+%F %T')] NOTE after_remainder_c1: remainder wrapper $RPID ended; launching scoring c1 rerun (fixed server)" >> logs/r51-gates-chain.log
RUN29_SHOTS="run29-2ec6dd0a" bash scripts/run_r51_gates.sh "c1" >> logs/wrapper-console-c1rerun.log 2>&1
echo "[$(date '+%F %T')] NOTE after_remainder_c1: c1 rerun wrapper exited rc=$?" >> logs/r51-gates-chain.log
