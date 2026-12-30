#!/usr/bin/env node
// W1-R8-PERF: pre-registration written BEFORE any benchmark round is executed.
// Reads only files already on disk (hashes); writes results/perf-gate-preregistration.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const p = (...x) => path.join(WORK, ...x);
const stat = (f) => { const s = fs.statSync(f); return { bytes: s.size, sha256: sha(f) }; };

const BASE = p('snapshot', 'app.js');
const CAND = p('variants', 'r8-minimal.js');
const BENCH = p('scripts', 'bench-final.mjs');
const CLEAN = p('scripts', 'clean_env.sh');
const GOLDEN = 'f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91';

const rounds = [];
for (let i = 1; i <= 7; i++) {
  const base = 'r8-base-r' + i, cand = 'r8-cand-r' + i;
  const order = i % 2 === 1 ? ['baseline', 'candidate'] : ['candidate', 'baseline'];
  rounds.push({
    round: i,
    order,
    runs: order.map((arm) => ({ arm, label: arm === 'baseline' ? base : cand, shot: 'shots/perf/' + (arm === 'baseline' ? base : cand) + '-frame1200.png' })),
  });
}

const prereg = {
  schema: 'aoe-w1-r8-perf-gate-preregistration/1',
  registered_at: new Date().toISOString(),
  registered_at_local: new Date().toLocaleString('sv-SE', { timeZone: 'Asia/Shanghai' }) + ' +08:00',
  tree_id: 'tree-3cf60c217ffc85d8',
  timeline_task: 'w1-assets-shader',
  executor: 'w1-r8-perf',
  purpose: 'Independent performance gate for W1-WORLD-R8 candidate (r8-minimal.js): default-on warmR8 grade + ctx.filter blur(8px) on the fog multiply layer, vs default baseline 419c943a. Decides whether to recommend promoting R8 to default or keeping it opt-in.',
  candidate: {
    name: 'R8-minimal (warmR8 default-on + Gaussian soft fog edge sigma=8px)',
    file: 'variants/r8-minimal.js', ...stat(CAND),
    base_file: 'snapshot/app.js (byte-identical to game-ui/public/app.js at registration)', ...stat(BASE),
    diff_file: 'variants/r8-minimal.diff', ...stat(p('variants', 'r8-minimal.diff')),
    diff_numstat: '9 additions, 2 deletions, 3 hunks',
    diff_hunks: ['@@ -14,8 +14,11 @@ (GRADE_PRESETS + warmR8; GRADE_MODE default)', '@@ -93,6 +96,8 @@ (FOG_SOFT_EDGE)', '@@ -1230,7 +1235,9 @@ (ctx.filter blur(8px) around fog multiply drawImage)'],
    patch_reproducibility: 'patch retry of diff onto snapshot/app.js reproduces candidate sha256 f8918738… exactly; node --check OK on both.',
  },
  artifacts: {
    snapshot: {
      app_js: stat(p('snapshot', 'app.js')), index_html: stat(p('snapshot', 'index.html')),
      app_css: stat(p('snapshot', 'app.css')), ui_fonts_js: stat(p('snapshot', 'ui-fonts.js')),
    },
    server_mjs_sha256: sha(p('..', '..', 'server.mjs')),
    bench_final_mjs: stat(BENCH), clean_env_sh: stat(CLEAN),
    run_tool: 'scripts/run_one.sh <label> <arm> [query]  ->  scripts/clean_env.sh node scripts/bench-final.mjs --label <label> --app <baseline|candidate> --query <query> --frame 1200 --playMs 6000 --shot <abs shot path>',
  },
  design: {
    type: 'interleaved paired A/B (within round, adjacent): baseline 419c943a vs R8 candidate, alternating order',
    N_rounds: 7,
    N_runs: 14,
    order_assignment: 'odd rounds (1,3,5,7): baseline then candidate; even rounds (2,4,6): candidate then baseline. Fixed now, before data.',
    rounds,
    per_run: 'fresh headless Chrome (--headless=new --disable-gpu, 1920x1080 DPR1, new profile) + fresh ephemeral upstream server.mjs (port 0) + fresh in-process snapshot proxy; default URL (no query); frame 1200; traceId 2959; playMs 6000; 1x; same bench-final.mjs for both arms.',
    isolation: 'serves snapshot/app.js or variant/r8-minimal.js from work/w1-r8-perf; never requests or writes game-ui/public, server.mjs data, metrics, manifest; never touches port 54420; ephemeral upstream on port 0; own files only under work/w1-r8-perf.',
    inclusion: 'PRIMARY ANALYSIS = ALL 7 baseline runs + ALL 7 candidate runs (intention-to-treat). No run is dropped, replaced or re-rolled. Anomalies are reported, not excluded. If a run fatals, it is kept as a fatal and also makes the gate fail.',
    primary_estimand: 'arm median over N=7 for each metric (trueDraw, playingDraws, rAF p50/p90, activePaintRate, windowMs, errors), plus per-round paired differences (cand - base). Medians are over runs, not over draws.',
    timing: 'one continuous window; loadavg(1m,5m,15m) recorded in each run JSON at start/end and noted per round; no competing bench is started by this task; foreign load disclosed, not excluded.',
  },
  metrics: {
    trueDrawMsPerDraw: 'render.trueDrawMsPerDraw = (renderTotalMs_after - renderTotalMs_before) / drawCountInWindow: full JS draw() incl. grade, fog, minimap; higher is worse.',
    playingDraws: 'interp.playingDraws = number of draw() trace samples with ms <= pauseMs (W1 "draws"; lower means fewer draws in the 6s play window); higher is better. W5 P0 draws = this.',
    drawCountInWindow: 'render.drawCountInWindow = renders_after - renders_before (includes pause cleanup); secondary only, not the W5 draws gate.',
    rafP50: 'rAF interval p50 over playing callbacks (ms); lower is better.',
    rafP90: 'rAF interval p90 over playing callbacks (ms); lower is better.',
    activePaintRate: 'interp.activePaintRate = activeDraws/playingDraws (0..1); higher is better.',
    rafActiveRate: 'raf.activeRafRate = active rAF callbacks/playing rAF callbacks; secondary cross-check.',
    consoleErrors: 'report.consoleErrors length (exceptions + console.error API); fatal = report.fatal != null.',
    golden: 'sha256 of paused frame-1200 screenshot (Page.captureScreenshot PNG, 1920x1080). Baseline expected = f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91 (W5-R7 clean golden, 3,429,125 B). Candidate is a visual change: must be deterministic across its 7 runs; its sha is expected to differ from baseline and is recorded as the candidate frame-1200 sha.',
  },
  expected_reference_only_previous_reports: {
    w5_p0_budget: { trueDrawMsPerDraw_le: 16.7, playingDraws_ge: 60, rafP50_le_ms: 100, activePaintRate_ge: 0.50, consoleErrors: 0 },
    w5_r7_clean_subset_419_n3: { playingDraws: 69, rafP50: 83.3, rafP90: 100, activePaintRate: 1.0, rafActiveRate: 0.9857, trueDrawMsPerDraw: 10.76 },
    w5_r7_itt_419_n7: { playingDraws: 64, rafP50: 83.3, rafP90: 100, activePaintRate: 0.9855, rafActiveRate: 0.9538, trueDrawMsPerDraw: 10.69 },
    w5_grade_warm_optin_single_smoke: { note: 'W5-PERF-AUDIT §10: ?grade=warm opt-in measured ~87.39 ms/draw true (legacy 87.23) and draws 60 in earlier app revision; shows grade getImageData+JS loop cost. Reference only, not this app revision.' },
  },
  gates_pre_registered: {
    'G0_inputs': '14/14 run JSONs exist with inputs.appSha256 baseline==419c943a… or candidate==f8918738… (matching arm), inputs.query==\"\", frame==1200, playMs==6000, disableGpu==true; all other snapshot/upstream hashes equal across arms.',
    'G1_hygiene': 'all 14 runs: fatal==null and consoleErrors empty.',
    'G2_baseline_golden': '7/7 baseline frame-1200 screenshots sha256==f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91 (bytes 3429125).',
    'G3_candidate_determinism': '7/7 candidate frame-1200 screenshots have ONE unique sha256 (recorded as candidate golden) and one unique byte size; candidate sha != baseline golden (intended visual change; pixel diff recorded separately).',
    'G4_candidate_W5_P0_budget_median_N7': 'candidate N=7 medians: trueDrawMsPerDraw <= 16.7 ms AND interp.playingDraws >= 60 AND raf.intervalsMs.p50 <= 100 ms AND interp.activePaintRate >= 0.50.',
    'G5_relative_no_regression_vs_baseline_median_N7': 'candidate N=7 medians: trueDrawMsPerDraw <= 1.25 * baseline median; interp.playingDraws >= 0.85 * baseline median; raf.intervalsMs.p50 <= baseline median + 16.7 ms; raf.intervalsMs.p90 <= baseline median + 16.7 ms.',
    'overall_rule': 'R8-PERF-GATE = PASS iff G0..G5 all pass; otherwise FAIL. On FAIL: do NOT recommend promoting R8 to default; recommend keeping it opt-in (current default 419c943a unchanged). On PASS: qualified PASS (headless --disable-gpu, frame1200, 6s, this Mac only) with raw data retained.',
    'regression_definition': 'A deterministic single-frame cost/cadence regression = candidate median trueDraw > 1.25x baseline OR >16.7 ms, or candidate median playingDraws < 0.85x baseline, or candidate median rAF p50/p90 > baseline +16.7 ms.',
  },
  analysis_plan: {
    primary: 'ITT N=7 medians for both arms + per-round paired delta; gate evaluated on these medians only.',
    outlier_reporting: 'descriptive only: flag |x - arm median|/median >10% for playingDraws/drawCountInWindow, >20% for trueDraw; also count clean-subset membership; flagged runs remain in primary.',
    sensitivity_secondary_only: 'pre-registered clean subset (same as W5-R7): p50<=83.5 ms AND p90<=100.2 ms AND rafActiveRate>=0.98 AND playingDraws>=50. Report only, never overrides primary.',
    paired_stats: 'per round: cand-base for trueDraw and playingDraws, sign count (cand worse / better / equal).',
  },
  exploratory_attribution_after_primary: {
    note: 'Run ONLY after all 14 primary runs; not part of the gate; single-arm, same bench, candidate file with query flags; to attribute any cost between default-on grade loop and fog blur(8px).',
    arms: [
      { label: 'r8-diag-softonly-r1', query: '?grade=off', meaning: 'soft fog edge only (blur), grade off' },
      { label: 'r8-diag-softonly-r2', query: '?grade=off' },
      { label: 'r8-diag-gradeonly-r1', query: '?soft=0', meaning: 'warmR8 grade only (getImageData loop), blur off' },
      { label: 'r8-diag-gradeonly-r2', query: '?soft=0' },
      { label: 'r8-diag-rollback-r1', query: '?grade=off&soft=0', meaning: 'both R8 effects off; expect frame-1200 screenshot == baseline golden' },
    ],
  },
  raw_data_retention: 'All 14 primary run JSONs + 14 screenshots + per-run stdout logs retained under results/perf, shots/perf, logs; analysis JSON derived from them; no deletion.',
  golden_baseline_expected: GOLDEN,
};
fs.writeFileSync(p('results', 'perf-gate-preregistration.json'), JSON.stringify(prereg, null, 1));
console.log('wrote', p('results', 'perf-gate-preregistration.json'), 'at', prereg.registered_at);
