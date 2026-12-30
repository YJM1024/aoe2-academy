#!/bin/bash
# R49 visual: bodies executed under ONE holding of work/r49/.chrome-lock (no re-poll between steps).
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r49/visual || exit 1
echo "[$(date +%H:%M:%S)] bodies START"
node scripts/capture_merge.mjs --variants cand --query '?ab=1' --out results/r49-visual-capture.json > logs/ab18-capture.out 2> logs/ab18-capture.err
echo "[$(date +%H:%M:%S)] ab18 rc=$?"
node scripts/capture_r49_a3.mjs > logs/a3-capture.out 2> logs/a3-capture.err
echo "[$(date +%H:%M:%S)] a3 rc=$?"
node scripts/capture_promoted.mjs stats1 > logs/stats1-capture.out 2> logs/stats1-capture.err
echo "[$(date +%H:%M:%S)] stats1 rc=$?"
node scripts/probe_kinds_r45.mjs probe > logs/kinds-probe.out 2> logs/kinds-probe.err
echo "[$(date +%H:%M:%S)] kinds rc=$?"
echo "[$(date +%H:%M:%S)] bodies DONE"
