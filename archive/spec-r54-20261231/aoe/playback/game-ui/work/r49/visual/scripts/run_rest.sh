#!/bin/bash
# R49 visual: sequential queue for remaining Chrome captures (each step takes the shared R49 lock itself).
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r49/visual || exit 1
echo "[$(date +%H:%M:%S)] rest START"
./scripts/with_lock.sh a3 node scripts/capture_r49_a3.mjs > logs/a3-capture.out 2> logs/a3-capture.err
echo "[$(date +%H:%M:%S)] a3 rc=$?"
./scripts/with_lock.sh stats1 node scripts/capture_promoted.mjs stats1 > logs/stats1-capture.out 2> logs/stats1-capture.err
echo "[$(date +%H:%M:%S)] stats1 rc=$?"
./scripts/with_lock.sh kinds node scripts/probe_kinds_r45.mjs probe > logs/kinds-probe.out 2> logs/kinds-probe.err
echo "[$(date +%H:%M:%S)] kinds rc=$?"
echo "[$(date +%H:%M:%S)] rest DONE"
