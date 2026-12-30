#!/bin/bash
# W5-R16C low-load confirmatory performance experiment (fully new, pre-registered; see results/perf-preregistration.json
# and the frozen copy prereg/perf-preregistration.frozen.json + prereg/perf-preregistration.sha256).
# N=7 paired blocks, candidate oogfix (6519863f…) vs current default c6b32502…, bench-final frame1200 playMs6000 --disable-gpu.
# Block order is balanced: odd blocks cand->base, even blocks base->cand. All 14 rounds are ITT, none is dropped/rerun.
# Launch gate: no competing bench/smoke/capture/tour/probe node process (busy=0) AND sysctl vm.loadavg load1 <= GATE (5.0);
# poll every 5 s; per-round wait max WAIT_MAX=600 s; global cumulative wait budget TOTAL_WAIT_MAX=2400 s. When the budget is
# exhausted the next busy=0 slot launches regardless of load and is recorded gate_timeout=1 (still ITT, not quiet).
# Pre-launch gate values and rc are appended to logs/gate-r16c.tsv (one line per round).
set -u
cd "$(dirname "$0")/.." || exit 1
W=$PWD
for v in HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NO_PROXY no_proxy NODE_USE_ENV_PROXY; do unset $v; done
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
mkdir -p "$W/results/perf" "$W/shots/perf" "$W/logs" "$W/tmp/perf"
LOG=$W/logs/perf-run.log
TSV=$W/logs/gate-r16c.tsv
: >> "$LOG"

# ---- FROZEN constants (must equal results/perf-preregistration.json design block; do not edit after first round) ----
N=7
GATE=5.0                # launch gate: sysctl vm.loadavg load1 <= GATE at a poll with busy=0
WAIT_MAX=600            # max seconds to wait per round
TOTAL_WAIT_MAX=2400     # global cumulative wait budget (seconds) across the whole experiment
GAP=8                   # fixed seconds between rounds
CAND_SHA=6519863fca706dd707ff22c5b68be7ad1f6517e7b5bfd040523adf3f4109a10b
BASE_SHA=c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b
IDX_SHA=a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd
CSS_SHA=0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835
FONT_SHA=10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b
BENCH_SHA=c037c5fa6fc055095530fa01ec9ac625ae5be4f0213465e2bea48a15d6924cb9

if [ ! -f "$TSV" ]; then
  printf 'label\tarm\tblock\tarm_order\twait_started\tlaunch_time\tgate_load1\tgate_load5\tgate_load15\twaited_seconds\tcum_wait_seconds\tbusy_at_launch\tgate_timeout\trc\tdone_time\tdone_load1\tdone_load5\tdone_load15\n' > "$TSV"
fi

check_sha() {
  local f=$1 want=$2 got
  got=$(shasum -a 256 "$f" | awk '{print $1}')
  if [ "$got" != "$want" ]; then echo "$(date '+%F %T %Z') FATAL hash mismatch $f got=$got want=$want" | tee -a "$LOG"; exit 3; fi
}
check_sha "$W/snapshot-candidate/app.js" "$CAND_SHA"
check_sha "$W/snapshot-base/app.js" "$BASE_SHA"
check_sha "$W/snapshot/index.html" "$IDX_SHA"
check_sha "$W/snapshot/app.css" "$CSS_SHA"
check_sha "$W/snapshot/ui-fonts.js" "$FONT_SHA"
check_sha "$W/scripts/bench-final.mjs" "$BENCH_SHA"
check_sha "$W/results/perf-preregistration.json" "$(awk '{print $1}' "$W/prereg/perf-preregistration.sha256")"

echo "$(date '+%F %T %Z') start run_perf_r16c.sh pid=$$ N=$N gate=$GATE wait_max=$WAIT_MAX total_wait_max=$TOTAL_WAIT_MAX gap=$GAP" >> "$LOG"

busy_count() {
  ps -axo pid=,command= | grep -E 'node .*(bench|smoke|capture|live_ab|live_capture|run29|final_live|tour|probe\.mjs|eval_at|dump_|age-ab|hpbar|flm-)' | grep -v 'w5-r16c-oogperf' | grep -v 'grep -E' | grep -v 'serve-candidate' | grep -v -- '--port' | wc -l | tr -d ' '
}

WAITED_TOTAL=0

run_round() {
  local arm=$1 block=$2 order=$3 label app t0 waited=0 gate_timeout=0 busy=0 l1=0 l5=0 l15=0 lastlog=0 ns eff_max
  if [ "$arm" = "cand" ]; then label="r16c-cand-r$block"; app="$W/snapshot-candidate/app.js"; else label="r16c-base-r$block"; app="$W/snapshot-base/app.js"; fi
  local wait_started; wait_started=$(date '+%Y-%m-%dT%H:%M:%S%z')
  t0=$(date +%s)
  if [ "$WAITED_TOTAL" -ge "$TOTAL_WAIT_MAX" ]; then eff_max=0; else eff_max=$(( TOTAL_WAIT_MAX - WAITED_TOTAL )); if [ "$eff_max" -gt "$WAIT_MAX" ]; then eff_max=$WAIT_MAX; fi; fi
  while true; do
    read -r l1 l5 l15 < <(sysctl -n vm.loadavg | tr -d '{}')
    busy=$(busy_count)
    ns=$(( $(date +%s) - t0 ))
    if [ "$busy" = "0" ]; then
      if awk -v l="$l1" -v g="$GATE" 'BEGIN{exit !(l <= g)}'; then break; fi
      if [ "$ns" -ge "$eff_max" ]; then gate_timeout=1; break; fi
    fi
    if [ $(( ns - lastlog )) -ge 60 ]; then echo "$(date '+%F %T %Z') $label waiting load1=$l1 busy=$busy waited=${ns}s eff_max=${eff_max}s total=${WAITED_TOTAL}s" >> "$LOG"; lastlog=$ns; fi
    sleep 5
  done
  waited=$(( $(date +%s) - t0 ))
  WAITED_TOTAL=$(( WAITED_TOTAL + waited ))
  local launch_time; launch_time=$(date '+%Y-%m-%dT%H:%M:%S%z')
  echo "$(date '+%F %T %Z') $label launch load1=$l1 load5=$l5 load15=$l15 busy=$busy waited=${waited}s eff_max=${eff_max}s total=${WAITED_TOTAL}s gate_timeout=$gate_timeout" >> "$LOG"
  node "$W/scripts/bench-final.mjs" --label "$label" --app "$app" --frame 1200 --playMs 6000 --shot "$W/shots/perf/$label-frame1200.png" > "$W/logs/perf-$label.log" 2>&1
  local rc=$?
  read -r d1 d5 d15 < <(sysctl -n vm.loadavg | tr -d '{}')
  local done_time; done_time=$(date '+%Y-%m-%dT%H:%M:%S%z')
  echo "$(date '+%F %T %Z') $label done rc=$rc load=$(sysctl -n vm.loadavg)" >> "$LOG"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$label" "$arm" "$block" "$order" "$wait_started" "$launch_time" "$l1" "$l5" "$l15" "$waited" "$WAITED_TOTAL" "$busy" "$gate_timeout" "$rc" "$done_time" "$d1" "$d5" "$d15" >> "$TSV"
  sleep "$GAP"
}

for i in $(seq 1 "$N"); do
  if [ $(( i % 2 )) -eq 1 ]; then
    run_round cand "$i" 1
    run_round base "$i" 2
  else
    run_round base "$i" 1
    run_round cand "$i" 2
  fi
done

echo "$(date '+%F %T %Z') ALL14_DONE total_wait=${WAITED_TOTAL}s" >> "$LOG"
date '+%F %T %Z' > "$W/logs/perf-run.done"
