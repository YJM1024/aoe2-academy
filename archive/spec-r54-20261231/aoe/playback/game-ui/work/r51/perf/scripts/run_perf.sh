#!/bin/bash
# r51-perf: single-arm (new = default app.js 0710984e) N=5 usable runs + up to 2 spares.
# Protocol identical to work/r44/perf/scripts/run_new.sh (bench.mjs byte-identical, sha 31a9279591e127d3):
#   headless Chrome (--headless=new, GPU on ANGLE Metal), 1920x1080 DPR1, --play-ms 40000
#   --steady-skip-ms 10000 --sample-ms 0 --query "" --frame 1200 --traceId 2959.
# Snapshot tmp/snap-new = 7 front-end files copied from public/ (6 previous + hp-window-drops.json 1.74MB; sha256 verified before every run).
# Holds the shared work/r51/.chrome-lock (mkdir, retry every 4 s, wait cap 60 min) for the whole chain; trap releases it.
# Memory gate (R51 Lead decision 02:11): MIN_FREE default 300 MB (free pages from vm_stat), PLUS
# kern.memorystatus_vm_pressure_level == 1 and inactive+free >= 4000 MB; no caffeinate.
# Reason: the original 1700 MB free gate deadlocked while system page cache was large (inactive ~10.5 GB,
# free ~0.37 GB, pressure level normal). See logs/threshold-policy.txt.
# Usage: scripts/run_perf.sh   (ROUNDS/SPARES env overridable, default 5 2)
set -u
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
MIN_FREE=${MIN_FREE:-300}
ROUNDS=${ROUNDS:-5}
SPARES=${SPARES:-2}
PLAY_MS=${PLAY_MS:-40000}
STEADY_SKIP_MS=${STEADY_SKIP_MS:-10000}
SAMPLE_MS=${SAMPLE_MS:-0}
SNAP=${SNAP:-$ROOT/snapshot}
TAG=${TAG:-r51-perf-new}
LOCK=$ROOT/../.chrome-lock
SUM=logs/run_perf.log
mkdir -p logs results tmp
log() { echo "[$(date '+%F %T')] $*" | tee -a "$SUM"; }

free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
inactive_mb() { vm_stat | awk '/Pages inactive/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
pressure_lvl() { sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1; }
# NOTE: only real bench.mjs process lines count. Other lines in work/r49 wrap their probes in
# `bash -c ...work/r49/...mjs` which matched the r44-style pattern and deadlocked wait_headroom
# (self-blocked while holding the lock). The lock itself is the mutual-exclusion guarantee.
others() {
  ps -axo pid=,command= | grep -E "bench\.mjs --label" \
    | grep -v grep | grep -v "run_perf.sh" | grep -v "ps -axo" | wc -l | tr -d ' '
}

# --- shared Chrome lock: mkdir, retry every 3 s (max 30 min, lead relaxed the cap; tour holds it ~19 min) ---
acquired=0
for i in $(seq 1 900); do
  if mkdir "$LOCK" 2>/dev/null; then acquired=1; echo "owner: r51-perf\npid: $$\nacquired_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$LOCK/owner.txt"; log "LOCK acquired attempt=$i (owner r51-perf)"; break; fi
  [ $((i % 15)) = 1 ] && log "LOCK busy (attempt $i) owner=$( [ -f "$LOCK/owner.txt" ] && tr '\n' ' ' < "$LOCK/owner.txt" || echo '?' )"
  sleep 4
done
[ "$acquired" = 1 ] || { log "LOCK_FAILED"; exit 98; }
release() { rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date '+%T')"; }
# EXIT runs release once; INT/TERM release then actually terminate (a bare `trap release TERM`
# only runs the function and lets the script continue — that produced a duplicate runner in chain2).
on_signal() { log "SIGNAL received, releasing lock and exiting"; release; trap - EXIT; exit 143; }
trap release EXIT
trap on_signal INT TERM

# --- snapshot sha256 provenance check ---
declare -a EXPECT=(
  "app.js|2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d"
  "hp-window-drops.json|518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca"
  "index.html|68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a"
  "app.css|868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3"
  "ui-fonts.js|10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b"
  "colorlight.js|8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81"
  "colorcompose.js|3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856"
)
check_snap() {
  local ok=1 e f h
  for e in "${EXPECT[@]}"; do
    f=${e%%|*}; h=${e##*|}
    local got; got=$(sha256sum "$SNAP/$f" | awk '{print $1}')
    if [ "$got" != "$h" ]; then log "SNAP_HASH_MISMATCH $f got=$got want=$h"; ok=0; fi
    local pg; pg=$(sha256sum "$ROOT/../../../public/$f" | awk '{print $1}')
    if [ "$pg" != "$h" ]; then log "PUBLIC_CHANGED $f public=$pg snapshot=$h"; ok=0; fi
  done
  [ "$ok" = 1 ]
}
check_snap || { log "ABORT snapshot provenance mismatch"; exit 97; }
log "SNAP_OK snap=$SNAP sha256 verified"

wait_headroom() {
  local deadline=$(( $(date +%s) + 900 ))
  while :; do
    local fm im pl o; fm=$(free_mb); im=$(inactive_mb); pl=$(pressure_lvl); o=$(others)
    if [ "$fm" -ge "$MIN_FREE" ] && [ "$pl" = "1" ] && [ $((fm + im)) -ge 4000 ] && [ "$o" = "0" ]; then log "headroom ok free_mb=$fm inactive_mb=$im sum_mb=$((fm + im)) pressure=$pl others=$o"; return 0; fi
    if [ "$(date +%s)" -ge "$deadline" ]; then log "WAIT TIMEOUT free_mb=$fm inactive_mb=$im pressure=$pl others=$o"; return 1; fi
    sleep 3
  done
}

# usable-run check per r44 REPORT: rc 0, report line, no fatal, no console errors,
# GPU available, hashes match, page/wall clock aligned (no host stall), advanced while playing.
usable() {
  local lab=$1 rc=$2 logfile=$3
  $NODE -e '
    const fs=require("fs"); const p=process.argv[1], log=fs.readFileSync(process.argv[2],"utf8");
    let r; try { r=JSON.parse(fs.readFileSync(p,"utf8")); } catch(e){ console.log("BAD_JSON "+e.message); process.exit(1); }
    const why=[];
    if (r.fatal) why.push("fatal="+String(r.fatal).slice(0,120));
    if ((r.consoleErrors||[]).length) why.push("consoleErrors="+r.consoleErrors.length);
    if (!(r.webgl && r.webgl.ok)) why.push("webgl_unavailable");
    if (r.inputs?.appSha256!=="2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d") why.push("appSha");
    if (r.inputs?.indexHtmlSha256!=="68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a") why.push("indexSha");
    if (r.inputs?.appCssSha256!=="868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3") why.push("cssSha");
    if (!(r.inputs?.viewport?.width===1920 && r.inputs?.viewport?.height===1080)) why.push("viewport");
    if (r.inputs?.query!=="") why.push("query");
    if (!(r.inputs?.playMs===40000 && r.inputs?.steadySkipMs===10000 && r.inputs?.sampleMs===0)) why.push("args");
    if (!r.inputs?.disableGpu===false) why.push("gpuFlag");
    const c=r.perf?.clock||{};
    if (!(c.wallPlayWindowMs>0)) why.push("noWallWindow");
    if (!(Math.abs(c.lostToWallMs)<=50)) why.push("clockLost="+c.lostToWallMs);
    const f=r.perf?.frames||{};
    if (!(f.advance>0)) why.push("noAdvance");
    if (!(f.contentAdvanceMs>0)) why.push("noContentAdvance");
    if (!/W5R18 report/.test(log)) why.push("no_report_line");
    if (process.argv[3]!=="0") why.push("rc="+process.argv[3]);
    console.log(why.length? "UNUSABLE "+why.join(";"): "USABLE ok");
    process.exit(why.length?1:0);
  ' "$ROOT/results/$lab.json" "$logfile" "$rc"
}

attempt_n=0
run_round() {
  local r=$1 kind=$2 lab="$TAG-r$1"
  [ "$kind" = spare ] && lab="$TAG-s$1"
  local att
  for att in 1 2; do
    wait_headroom || { log "SKIP $lab (no headroom)"; return 1; }
    attempt_n=$((attempt_n+1)); local attid=$lab-att$att
    log "START $lab attempt=$att free_mb=$(free_mb) inactive_mb=$(inactive_mb) sum_mb=$(( $(free_mb) + $(inactive_mb) )) pressure=$(pressure_lvl) min_free=$MIN_FREE load=$(sysctl -n vm.loadavg)"
    MIN_FREE=$MIN_FREE R30_MIN_FREE=$MIN_FREE $NODE scripts/bench.mjs --label "$lab" --mode headless \
      --play-ms "$PLAY_MS" --steady-skip-ms "$STEADY_SKIP_MS" --sample-ms "$SAMPLE_MS" \
      --snap "$SNAP" --query "" > "logs/.$attid.tmp.log" 2>&1
    local rc=$?
    cp -f "logs/.$attid.tmp.log" "logs/$lab-attempt$att.log" 2>/dev/null
    local verdict; verdict=$(usable "$lab" "$rc" "$PWD/logs/.$attid.tmp.log"); local u=$?
    log "END $lab attempt=$att rc=$rc $verdict free_mb=$(free_mb)"
    if [ "$u" = 0 ]; then
      mv -f "logs/.$attid.tmp.log" "logs/$lab.log"
      rm -f "logs/$lab-attempt$att.log"
      return 0
    fi
    mv -f "results/$lab.json" "results/$lab-attempt$att-unusable.json" 2>/dev/null
    mv -f "logs/$lab-attempt$att.log" "logs/$lab-attempt$att-unusable.log" 2>/dev/null
    rm -f "logs/.$attid.tmp.log"
    sleep 5
  done
  return 1
}

{ echo "=== chain begin $(date '+%F %T') ==="; pmset -g log | grep -E "Entering Sleep|Wake from|Sleep.*due to" | tail -20; } > logs/pmset-before.txt 2>&1

ok=0
for r in $(seq 1 "$ROUNDS"); do
  if run_round "$r" primary; then ok=$((ok+1)); else log "PRIMARY_FAIL r$r"; fi
  { date '+%F %T'; pmset -g log | grep -E "Entering Sleep|Wake from" | tail -4; } >> logs/pmset-during.txt 2>&1
  sleep 6
done
log "PRIMARY_DONE usable=$ok / $ROUNDS"
extra=0
s=1
while [ "$ok" -lt 5 ] && [ "$s" -le "$SPARES" ]; do
  if run_round "$s" spare; then ok=$((ok+1)); extra=$((extra+1)); else log "SPARE_FAIL s$s"; fi
  sleep 6; s=$((s+1))
done
log "CHAIN_DONE usable=$ok spares_used=$extra"
{ echo "=== chain end $(date '+%F %T') ==="; pmset -g log | grep -E "Entering Sleep|Wake from|Sleep.*due to" | tail -20; } > logs/pmset-after.txt 2>&1
# chain5 ran with a stray `trap - EXIT` here and therefore left .chrome-lock behind (r49-gates cleared the
# stale lock at 00:21:34); call release explicitly and let the EXIT trap do the same if exit is reached early.
release
exit 0
