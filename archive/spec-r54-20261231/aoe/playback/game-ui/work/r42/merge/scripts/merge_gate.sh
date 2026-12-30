#!/bin/bash
# r42-merge ready-to-use merge gate runner (skeleton; r42-gate prepared, 2026-12-28).
#
# Usage:
#   scripts/merge_gate.sh <cand-snapshot-dir> [tag]
#
#   <cand-snapshot-dir>  a FULL snapshot directory of the merged candidate, i.e. a copy of public/
#                        with the candidate files overlaid (must contain app.js, index.html, app.css, ...).
#   [tag]                result/log name prefix, default $TAG or "r42-merge".
#
# Env:
#   BASE_SNAP=<dir>      baseline snapshot; default ../../../public (the current default).
#                        Use a frozen copy when the merge gate must compare against the pre-merge default.
#   GATES="smoke ctl av flags hudfaces terlayer capture units live verify"
#                        any subset, run in this order (each gate sequentially, one Chrome at a time).
#   SKIP_UNITS=1         skip the three pure unit tests (they need cand/app.js from the candidate).
#   R30_MIN_FREE=<MB>    harness memory gate (os.freemem() check inside r30_lib before Chrome), default 200.
#   MIN_FREE_MB=<MB>     wrapper memory gate (vm_stat Pages free) in scripts/waitrun.sh, default 200.
#   NODE=<node>          default /Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node.
#   FAIL_FAST=1          stop at the first failing gate (default 0: run all gates, collect all results).
#
# Steps:
#   1. clonefile-copy <cand> -> tmp/snap-cand and BASE_SNAP -> tmp/snap-public (rm -rf first; symlinked
#      contexts from R41, e.g. tmp/snap-cand -> snap-default, still work because cp -cR dereferences).
#      cand/app.js <- copy of tmp/snap-cand/app.js (evidence copy for unit.mjs / unit_counters.mjs).
#      Records sha256 of both app.js into logs/<TAG>-chain.log.
#   2. runs each gate via scripts/waitrun.sh (waits for free memory + no other harness Chrome):
#        smoke     r39_smoke.mjs --snap tmp/snap-cand --out <TAG>-smoke          -> results/<TAG>-smoke.json
#        ctl       probe_r40_ctl.mjs --snap tmp/snap-cand --out <TAG>-ctl       -> results/<TAG>-ctl.json
#        av        r40_av_smoke.mjs --snap tmp/snap-cand --out <TAG>-av         -> results/<TAG>-av.json
#        flags     probe_merge_flags.mjs --snap tmp/snap-cand (writes results/merge-flags.json;
#                  then copied to results/<TAG>-flags.json; note: shared fixed output name)
#        hudfaces  probe_hudfaces.mjs --snap tmp/snap-cand --out <TAG>-hudfaces -> results/<TAG>-hudfaces.json
#        terlayer  probe_terlayer.mjs --snap tmp/snap-cand --out <TAG>-terlayer -> results/<TAG>-terlayer.json
#        capture   capture_merge.mjs --variants cand,base --out results/<TAG>-capture.json
#                  -> results/<TAG>-capture.json + shots/cand and shots/base
#        units     unit.mjs / unit_counters.mjs / unit_audio.mjs -> results/<TAG>-unit-agebar.json,
#                  <TAG>-unit-counters.json, <TAG>-unit-audio.json (copies of unit-report.json / unit-counters.json / unit.json)
#        live      live_check_r42.mjs (four served files vs public/) -> results/<TAG>-live.json
#        verify     ../../../scripts/verify-hashes.mjs -> logs/<TAG>-verify-hashes.txt
#   3. writes logs/<TAG>-chain.log (timestamped BEGIN/END/rc per gate, sha256 of both arms) and prints
#      CHAIN_DONE. Exit code 0 only if every executed gate returned rc=0.
#   4. Does NOT modify public/ and does NOT delete tmp/ (cleanup is manual, after recording sizes in
#      CLEANUP-LOG.md; see REPORT.md §清理).
#
# After the gates, run the interleaved A/B bench (same directory):
#   NEW_SNAP=$PWD/tmp/snap-cand BASE_SNAP=$PWD/tmp/snap-public PREFIX=$TAG PLAY_MS=30000 ROUNDS=2 \
#     bash scripts/bench_ab_r42.sh
#   PREFIX=$TAG node scripts/summarize_bench_r42.mjs   # expects results/<PREFIX>-{new,base}-rN.json
# (bench_ab_r42.sh's wait_free + R30_MIN_FREE=300 also applies; never run it in parallel with gates.)
set -u
cd "$(dirname "$0")/.." || exit 1
CAND=${1:?usage: scripts/merge_gate.sh <cand-snapshot-dir> [tag]}
TAG=${2:-${TAG:-r42-merge}}
BASE_SNAP=${BASE_SNAP:-$PWD/../../../public}
GATES=${GATES:-"smoke ctl av flags hudfaces terlayer capture units live verify"}
NODE=${NODE:-/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node}
export R30_MIN_FREE=${R30_MIN_FREE:-200}
export MIN_FREE_MB=${MIN_FREE_MB:-200}
CAND=$(cd "$CAND" 2>/dev/null && pwd) || { echo "cand snapshot dir not found: $1"; exit 1; }
BASE_SNAP=$(cd "$BASE_SNAP" 2>/dev/null && pwd) || { echo "BASE_SNAP not found: $BASE_SNAP"; exit 1; }
[ -f "$CAND/app.js" ] || { echo "cand snapshot lacks app.js: $CAND"; exit 1; }
mkdir -p results logs shots cand tmp
SUM=logs/$TAG-chain.log; : > "$SUM"
log() { echo "[$(date +%T)] $*" | tee -a "$SUM"; }
log "cand=$CAND base=$BASE_SNAP tag=$TAG gates=[$GATES]"

rm -rf tmp/snap-cand tmp/snap-public || exit 1
cp -cR "$CAND" tmp/snap-cand || exit 1
cp -cR "$BASE_SNAP" tmp/snap-public || exit 1
cp tmp/snap-cand/app.js cand/app.js || exit 1
log "cand app.js $(shasum -a 256 tmp/snap-cand/app.js | awk '{print $1}')"
log "base app.js $(shasum -a 256 tmp/snap-public/app.js | awk '{print $1}')"
log "cand index  $(shasum -a 256 tmp/snap-cand/index.html | awk '{print $1}')"
log "base index  $(shasum -a 256 tmp/snap-public/index.html | awk '{print $1}')"

FAILED=0
run() { # name cmd...
  local name=$1; shift
  log "BEGIN $name"
  scripts/waitrun.sh "logs/$TAG-$name.log" "$@" >> "$SUM" 2>&1
  local rc=$?
  log "END $name rc=$rc"
  if [ $rc -ne 0 ]; then FAILED=$((FAILED+1)); [ "${FAIL_FAST:-0}" = "1" ] && GATE_ABORT=1; fi
  return $rc
}
for g in $GATES; do
  [ "${GATE_ABORT:-0}" = "1" ] && { log "FAIL_FAST: skipping remaining gates"; break; }
  case "$g" in
    smoke)
      run smoke "$NODE" scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    ctl)
      run ctl "$NODE" scripts/probe_r40_ctl.mjs --snap tmp/snap-cand --out "$TAG-ctl" ;;
    av)
      run av "$NODE" scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out "$TAG-av" ;;
    flags)
      run flags "$NODE" scripts/probe_merge_flags.mjs --snap tmp/snap-cand
      [ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json" ;;
    hudfaces)
      run hudfaces "$NODE" scripts/probe_hudfaces.mjs --snap tmp/snap-cand --out "$TAG-hudfaces" ;;
    terlayer)
      run terlayer "$NODE" scripts/probe_terlayer.mjs --snap tmp/snap-cand --out "$TAG-terlayer" ;;
    capture)
      run capture "$NODE" scripts/capture_merge.mjs --variants cand,base --out "results/$TAG-capture.json" ;;
    units)
      [ "${SKIP_UNITS:-0}" = "1" ] && { log "units skipped (SKIP_UNITS=1)"; continue; }
      log "BEGIN units"
      scripts/waitrun.sh "logs/$TAG-unit-agebar.log" "$NODE" scripts/unit.mjs >> "$SUM" 2>&1; echo "unit-agebar rc=$?" | tee -a "$SUM"
      scripts/waitrun.sh "logs/$TAG-unit-counters.log" "$NODE" scripts/unit_counters.mjs >> "$SUM" 2>&1; echo "unit-counters rc=$?" | tee -a "$SUM"
      scripts/waitrun.sh "logs/$TAG-unit-audio.log" "$NODE" scripts/unit_audio.mjs >> "$SUM" 2>&1; echo "unit-audio rc=$?" | tee -a "$SUM"
      cp results/unit-report.json "results/$TAG-unit-agebar.json" 2>/dev/null
      cp results/unit-counters.json "results/$TAG-unit-counters.json" 2>/dev/null
      cp results/unit.json "results/$TAG-unit-audio.json" 2>/dev/null
      log "END units (rc above; unit.json contains the audio 37 checks)" ;;
    live)
      log "BEGIN live"
      "$NODE" scripts/live_check_r42.mjs > "logs/$TAG-live.log" 2>&1; echo "live rc=$?" | tee -a "$SUM"
      [ -f results/live-hashes.json ] && cp results/live-hashes.json "results/$TAG-live.json"
      log "END live" ;;
    verify)
      log "BEGIN verify"
      "$NODE" ../../../scripts/verify-hashes.mjs > "logs/$TAG-verify-hashes.txt" 2>&1; echo "verify rc=$?" | tee -a "$SUM"
      tail -3 "logs/$TAG-verify-hashes.txt" | tee -a "$SUM"
      log "END verify" ;;
    *) log "unknown gate $g (skipped)" ;;
  esac
done
# summary line for the caller: each gate result file's own ok flag is authoritative; this counts rc only.
log "CHAIN_DONE failed_gates=$FAILED"
[ "$FAILED" = "0" ]
