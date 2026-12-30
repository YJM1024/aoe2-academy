#!/bin/bash
# R50-d7: N=9 sequential frame1200 default-URL determinism runs on the CURRENT DEFAULT
# public/app.js 0710984e (424,551 B), same protocol as work/w5-r26-perf/scripts/run_perf_r26.sh:
#   bench-final.mjs --app snapshot/app.js --frame 1200 --playMs 6000 --shot shots/<label>-frame1200.png
#   headless=new Chrome, --disable-gpu, 1920x1080 DPR1, default URL (no query), fresh profile/cache per round.
# Differences from R26 runner (protocol unchanged): GUI path up 4 levels; results under d7/results;
# temporary Chrome profile/cache under d7/tmp/perf; shared lock work/r50/.chrome-lock (mkdir, retry 15 s,
# wait cap 60 min); snapshot = d7/snapshot (byte-identical 460-file copy of playback/game-ui/public);
# per-round snapshot+public hash verification; memory check before each round.
# Usage: ROUNDS=9 scripts/run_d7.sh
set -u
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
NODE=${NODE:-/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node}
ROUNDS=${ROUNDS:-9}
TAG=${TAG:-r51-d7}
MIN_FREE_MB=${MIN_FREE_MB:-300}
LOCK=$ROOT/../.chrome-lock # = work/r51/.chrome-lock
SUM=logs/run_d7.log
mkdir -p logs results shots tmp/perf
log() { echo "[$(date '+%F %T')] $*" | tee -a "$SUM"; }

free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
inactive_mb() { vm_stat | awk '/Pages inactive/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }

# --- shared Chrome lock: mkdir; retry every 4 s; wait cap 60 min (R51 protocol) ---
deadline=$(( $(date +%s) + 3600 ))
acquired=0
attempt=0
while [ "$(date +%s)" -le "$deadline" ]; do
  attempt=$((attempt+1))
  if mkdir "$LOCK" 2>/dev/null; then
    acquired=1
    printf 'owner: r51-d7\npid: %s\nacquired_at: %s\n' "$$" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$LOCK/owner.txt"
    log "LOCK acquired attempt=$attempt"
    break
  fi
  [ $((attempt % 4)) = 1 ] && log "LOCK busy attempt=$attempt owner=$( [ -f "$LOCK/owner.txt" ] && tr '\n' ' ' < "$LOCK/owner.txt" || echo '?' )"
  sleep 4
done
[ "$acquired" = 1 ] || { log "LOCK_FAILED after attempt=$attempt"; exit 98; }
release() {
  rm -f "$LOCK/owner.txt" 2>/dev/null
  rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date '+%F %T')"
}
on_signal() { log "SIGNAL received, releasing lock and exiting"; release; trap - EXIT; exit 143; }
trap release EXIT
trap on_signal INT TERM

# --- provenance: expected sha256 of the overridden files + full 460-file manifest ---
declare -a EXPECT=(
  "app.js|2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d"
  "hp-window-drops.json|518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca"
  "app.css|868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3"
  "index.html|68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a"
  "ui-fonts.js|10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b"
)
check_snap() {
  local ok=1 e f h got pg
  for e in "${EXPECT[@]}"; do
    f=${e%%|*}; h=${e##*|}
    got=$(shasum -a 256 "$ROOT/snapshot/$f" | awk '{print $1}')
    [ "$got" = "$h" ] || { log "SNAP_HASH_MISMATCH $f got=$got want=$h"; ok=0; }
    pg=$(shasum -a 256 "$ROOT/../../../public/$f" | awk '{print $1}')
    [ "$pg" = "$h" ] || { log "PUBLIC_CHANGED $f public=$pg want=$h"; ok=0; }
  done
  local man_now man_snap
  man_now=$(cd "$ROOT/../../../public" && find . -type f | sed 's|^\./||' | LC_ALL=C sort | xargs -I{} shasum -a 256 "{}")
  man_snap=$(cd "$ROOT/snapshot" && find . -type f | sed 's|^\./||' | LC_ALL=C sort | xargs -I{} shasum -a 256 "{}")
  [ "$man_now" = "$man_snap" ] || { log "PUBLIC_SNAPSHOT_TREE_DIFF"; ok=0; }
  [ "$(printf '%s\n' "$man_snap" | wc -l | tr -d ' ')" = "460" ] || { log "SNAPSHOT_FILE_COUNT_NOT_460"; ok=0; }
  [ "$man_snap" = "$(cat "$ROOT/results/snapshot-manifest.txt")" ] || { log "SNAPSHOT_MANIFEST_CHANGED"; ok=0; }
  [ "$ok" = 1 ]
}
check_snap || { log "ABORT provenance mismatch"; exit 97; }
log "PROVENANCE_OK snapshot=460files app.js=2ec6dd0a hp-window-drops=518f32e5 css=868f40f1 index=68584084 snapshot_manifest_sha=$(shasum -a 256 "$ROOT/results/snapshot-manifest.txt" | awk '{print $1}')"

{ echo "=== chain begin $(date '+%F %T %Z') load=$(sysctl -n vm.loadavg) free_mb=$(free_mb) inactive_mb=$(inactive_mb) ==="; } | tee -a logs/memory.log
ok=0; rc_fail=0
for r in $(seq 1 "$ROUNDS"); do
  # R51 gate (Lead-approved 02:11): free>=300 MB AND pressure level==1 AND inactive+free>=4000 MB
  while :; do
    fm=$(free_mb); im=$(inactive_mb); l1=$(sysctl -n vm.loadavg | awk '{print $2}'); pl=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null)
    sum=$((fm+im))
    if [ "$fm" -ge "$MIN_FREE_MB" ] && [ "$pl" = "1" ] && [ "$sum" -ge 4000 ]; then break; fi
    log "r$r waiting memory free_mb=$fm inactive_mb=$im sum_mb=$sum pressure=$pl load1=$l1"; sleep 5
  done
  log "r$r launch free_mb=$fm inactive_mb=$(inactive_mb) sum_mb=$sum load=$(sysctl -n vm.loadavg) pressure=$pl"
  "$NODE" scripts/bench-final.mjs --label "${TAG}-r$r" --app "$ROOT/snapshot/app.js" --frame 1200 --playMs 6000 \
    --shot "$ROOT/shots/${TAG}-r$r-frame1200.png" > "logs/${TAG}-r$r.log" 2>&1
  rc=$?
  log "r$r done rc=$rc free_mb=$(free_mb) inactive_mb=$(inactive_mb) load=$(sysctl -n vm.loadavg)"
  echo "[$(date '+%F %T')] r$r rc=$rc free_mb=$(free_mb) load=$(sysctl -n vm.loadavg)" >> logs/memory.log
  [ "$rc" = 0 ] && ok=$((ok+1)) || rc_fail=$((rc_fail+1))
done
log "ALL_DONE launch_ok=$ok rc_fail=$rc_fail"
{ echo "=== chain end $(date '+%F %T %Z') load=$(sysctl -n vm.loadavg) free_mb=$(free_mb) ==="; } | tee -a logs/memory.log
release
exit 0
