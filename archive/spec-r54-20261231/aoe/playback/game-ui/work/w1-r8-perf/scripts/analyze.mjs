#!/usr/bin/env node
// W1-R8-PERF: post-run analysis exactly per results/perf-gate-preregistration.json.
// Reads raw run JSONs (never modifies them); writes results/perf-gate-analysis.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const P = (...x) => path.join(WORK, ...x);
const sha = (f) => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const prereg = JSON.parse(fs.readFileSync(P('results', 'perf-gate-preregistration.json'), 'utf8'));
const GOLDEN = prereg.golden_baseline_expected;
// NOTE: prereg.candidate.sha256/bytes were clobbered by object-spread order in make_prereg.mjs
// (see results/perf-gate-preregistration-errata.json). Registered gate G0 names the two app hashes
// explicitly; use those constants and assert them against the on-disk artifacts.
const BASE_SHA = '419c943ac7c5426df4feb1fac8689144d4cafd46a3e1d3a78eb8e7b88424328f';
const CAND_SHA = 'f8918738ed5578273f5dae87ba66dfa69d23be6ccf109594c62f7be587d59618';
if (sha(P('snapshot', 'app.js')) !== BASE_SHA) throw new Error('snapshot/app.js sha mismatch');
if (sha(P('variants', 'r8-minimal.js')) !== CAND_SHA) throw new Error('variants/r8-minimal.js sha mismatch');

const med = (a) => { const s = [...a].sort((x, y) => x - y), n = s.length; if (!n) return null; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const r2 = (x, d = 2) => (x === null || x === undefined || Number.isNaN(x)) ? null : +(+x).toFixed(d);

function loadRun(label, arm) {
  const file = P('results', 'perf', label + '.json');
  const exists = fs.existsSync(file);
  if (!exists) return { label, arm, file: 'results/perf/' + label + '.json', exists: false };
  const j = JSON.parse(fs.readFileSync(file, 'utf8'));
  return {
    label, arm, exists: true, file: 'results/perf/' + label + '.json',
    generated_at: j.generated_at, finishedAt: j.finishedAt,
    appSha256: j.inputs.appSha256, query: j.inputs.query,
    inputs: {
      frame: j.inputs.frame, traceId: j.inputs.traceId, playMs: j.inputs.playMs,
      chromeHeadless: j.inputs.chromeHeadless, disableGpu: j.inputs.disableGpu,
      indexHtmlSha256: j.inputs.indexHtmlSha256, appCssSha256: j.inputs.appCssSha256,
      uiFontsJsSha256: j.inputs.uiFontsJsSha256, serverMjsSha256: j.inputs.serverMjsSha256,
    },
    shot: j.shot ? { sha256: j.shot.sha256, bytes: j.shot.bytes, width: j.shot.width, height: j.shot.height, file: j.shot.file } : null,
    trueDrawMsPerDraw: j.render.trueDrawMsPerDraw,
    legacyRenderMsPerDraw: j.render.legacyRenderMsPerDraw,
    estDrawMsPerDraw: j.render.estDrawMsPerDraw,
    drawCountInWindow: j.render.drawCountInWindow,
    renderTotalMsAvgBefore: j.render.renderTotalMsAvgBefore,
    renderTotalMsAvgAfter: j.render.renderTotalMsAvgAfter,
    minimapMsPerDraw: j.render.minimapMsPerDraw,
    playingDraws: j.interp.playingDraws,
    activeDraws: j.interp.activeDraws,
    activePaintRate: j.interp.activePaintRate,
    fallbackReasons: j.interp.fallbackReasons,
    rafP50: j.raf.intervalsMs.p50,
    rafP90: j.raf.intervalsMs.p90,
    rafMean: j.raf.intervalsMs.mean,
    rafN: j.raf.intervalsMs.n,
    rafMin: j.raf.intervalsMs.min,
    rafMax: j.raf.intervalsMs.max,
    rafTotalFrames: j.raf.totalFrames,
    rafPlayingFrames: j.raf.playingFrames,
    rafActiveFrames: j.raf.activeFrames,
    rafActiveRafRate: j.raf.activeRafRate,
    windowMs: j.windowMs,
    pauseMs: j.pause && j.pause.pauseMs,
    consoleErrors: j.consoleErrors ? j.consoleErrors.length : null,
    consoleErrorsList: j.consoleErrors || [],
    fatal: j.fatal || null,
    loadavgAtStart: j.loadavgAtStart, loadavgAtEnd: j.loadavgAtEnd,
    url: j.url,
  };
}

function agg(rs) {
  const ok = rs.filter(r => r.exists && r.consoleErrors !== null && r.trueDrawMsPerDraw !== undefined);
  const vals = (k) => ok.map(r => r[k]);
  const sumStat = (k) => { const v = vals(k), m = med(v); return { values: v.map(x => r2(x, 3)), median: r2(m, 3), medianRaw: m, min: r2(Math.min(...v), 3), max: r2(Math.max(...v), 3) }; };
  return {
    n_expected: rs.length, n_loaded: ok.length,
    labels: rs.map(r => r.label),
    appSha256_unique: [...new Set(ok.map(r => r.appSha256))],
    shotSha256_unique: [...new Set(ok.map(r => r.shot && r.shot.sha256))],
    shotBytes_unique: [...new Set(ok.map(r => r.shot && r.shot.bytes))],
    trueDrawMsPerDraw: sumStat('trueDrawMsPerDraw'),
    legacyRenderMsPerDraw: sumStat('legacyRenderMsPerDraw'),
    minimapMsPerDraw: sumStat('minimapMsPerDraw'),
    playingDraws: sumStat('playingDraws'),
    activeDraws: sumStat('activeDraws'),
    drawCountInWindow: sumStat('drawCountInWindow'),
    activePaintRate: sumStat('activePaintRate'),
    rafP50: sumStat('rafP50'), rafP90: sumStat('rafP90'), rafMean: sumStat('rafMean'),
    rafActiveRafRate: sumStat('rafActiveRafRate'),
    rafPlayingFrames: sumStat('rafPlayingFrames'),
    windowMs: sumStat('windowMs'),
    consoleErrors_total: ok.reduce((a, r) => a + (r.consoleErrors || 0), 0),
    fatal_count: ok.filter(r => r.fatal).length,
    loadavgStart: ok.map(r => r.loadavgAtStart.map(x => +x.toFixed(2))),
    loadavgEnd: ok.map(r => r.loadavgAtEnd.map(x => +x.toFixed(2))),
    raws: rs,
  };
}

const rounds = prereg.design.rounds;
const baseRuns = [], candRuns = [];
for (const rd of rounds) for (const r of rd.runs) (r.arm === 'baseline' ? baseRuns : candRuns).push(loadRun(r.label, r.arm));
const A = agg(baseRuns), B = agg(candRuns);

// ---- gates ----
const allRuns = [...baseRuns, ...candRuns];
const G0_checks = allRuns.map(r => {
  if (!r.exists) return { label: r.label, ok: false, why: 'missing JSON' };
  const wantSha = r.arm === 'baseline' ? BASE_SHA : CAND_SHA;
  const why = [];
  if (r.appSha256 !== wantSha) why.push('appSha256 mismatch ' + r.appSha256);
  if (r.query !== '') why.push('query=' + JSON.stringify(r.query));
  if (r.inputs.frame !== 1200) why.push('frame=' + r.inputs.frame);
  if (r.inputs.playMs !== 6000) why.push('playMs=' + r.inputs.playMs);
  if (r.inputs.disableGpu !== true) why.push('disableGpu=' + r.inputs.disableGpu);
  return { label: r.label, ok: why.length === 0, why };
});
const uniq = (arr) => [...new Set(arr)];
const sharedInputs = {
  indexHtmlSha256: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.indexHtmlSha256)),
  appCssSha256: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.appCssSha256)),
  uiFontsJsSha256: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.uiFontsJsSha256)),
  serverMjsSha256: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.serverMjsSha256)),
  chromeHeadless: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.chromeHeadless)),
  disableGpu: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.disableGpu)),
  traceId: uniq(allRuns.filter(r => r.exists).map(r => r.inputs.traceId)),
};
const G0_ok = G0_checks.every(c => c.ok) && Object.values(sharedInputs).every(a => a.length === 1);
const G1_checks = allRuns.map(r => ({ label: r.label, exists: r.exists, fatal: r.exists ? r.fatal : 'MISSING', consoleErrors: r.exists ? r.consoleErrors : null, ok: r.exists && !r.fatal && r.consoleErrors === 0 }));
const G1_ok = G1_checks.every(c => c.ok);
const baseShotShas = baseRuns.map(r => r.exists && r.shot ? r.shot.sha256 : null);
const G2_ok = baseRuns.length === 7 && baseRuns.every(r => r.exists && r.shot && r.shot.sha256 === GOLDEN && r.shot.bytes === 3429125);
const candShots = candRuns.filter(r => r.exists && r.shot).map(r => r.shot);
const G3_ok = candShots.length === 7 && uniq(candShots.map(s => s.sha256)).length === 1 && uniq(candShots.map(s => s.bytes)).length === 1 && candShots[0].sha256 !== GOLDEN;

const W = (arm, key) => arm === 'base' ? A[key].medianRaw : B[key].medianRaw;
const bRaw = { trueDraw: W('base', 'trueDrawMsPerDraw'), draws: W('base', 'playingDraws'), p50: W('base', 'rafP50'), p90: W('base', 'rafP90'), active: W('base', 'activePaintRate') };
const cRaw = { trueDraw: W('cand', 'trueDrawMsPerDraw'), draws: W('cand', 'playingDraws'), p50: W('cand', 'rafP50'), p90: W('cand', 'rafP90'), active: W('cand', 'activePaintRate') };
const bMed = { trueDraw: r2(bRaw.trueDraw, 3), draws: bRaw.draws, p50: r2(bRaw.p50, 3), p90: r2(bRaw.p90, 3), active: r2(bRaw.active, 4) };
const cMed = { trueDraw: r2(cRaw.trueDraw, 3), draws: cRaw.draws, p50: r2(cRaw.p50, 3), p90: r2(cRaw.p90, 3), active: r2(cRaw.active, 4) };

const G4_checks = [
  { id: 'trueDrawMsPerDraw<=16.7', value: cMed.trueDraw, threshold: 16.7, ok: cRaw.trueDraw !== null && cRaw.trueDraw <= 16.7 },
  { id: 'playingDraws>=60', value: cMed.draws, threshold: 60, ok: cRaw.draws !== null && cRaw.draws >= 60 },
  { id: 'rafP50<=100', value: cMed.p50, threshold: 100, ok: cRaw.p50 !== null && cRaw.p50 <= 100 },
  { id: 'activePaintRate>=0.50', value: cMed.active, threshold: 0.5, ok: cRaw.active !== null && cRaw.active >= 0.5 },
];
const G4_ok = G4_checks.every(c => c.ok);
const G5_checks = [
  { id: 'cand trueDraw <= 1.25*base trueDraw', base: bMed.trueDraw, cand: cMed.trueDraw, limit: r2(1.25 * bRaw.trueDraw, 3), ok: cRaw.trueDraw !== null && cRaw.trueDraw <= 1.25 * bRaw.trueDraw },
  { id: 'cand playingDraws >= 0.85*base playingDraws', base: bMed.draws, cand: cMed.draws, limit: r2(0.85 * bRaw.draws, 3), ok: cRaw.draws !== null && cRaw.draws >= 0.85 * bRaw.draws },
  // p50/p90 are compared at the bench's reported 0.1 ms precision (JSON carries float noise like 83.39999999999964);
  // both land exactly ON the +16.7 ms boundary. Recorded as pass-at-boundary, not as a performance selling point.
  { id: 'cand rafP50 <= base rafP50 + 16.7', base: bMed.p50, cand: cMed.p50, limit: r2(bMed.p50 + 16.7, 3), delta: r2(cMed.p50 - bMed.p50, 3), boundary: Math.abs((cMed.p50 - bMed.p50) - 16.7) < 0.05, ok: cMed.p50 !== null && cMed.p50 <= r2(bMed.p50 + 16.7, 3) },
  { id: 'cand rafP90 <= base rafP90 + 16.7', base: bMed.p90, cand: cMed.p90, limit: r2(bMed.p90 + 16.7, 3), delta: r2(cMed.p90 - bMed.p90, 3), boundary: Math.abs((cMed.p90 - bMed.p90) - 16.7) < 0.05, ok: cMed.p90 !== null && cMed.p90 <= r2(bMed.p90 + 16.7, 3) },
];
const G5_ok = G5_checks.every(c => c.ok);

const gates = {
  G0_inputs: { ok: G0_ok, checks: G0_checks, sharedInputs },
  G1_hygiene: { ok: G1_ok, checks: G1_checks },
  G2_baseline_golden: { ok: G2_ok, expected_sha256: GOLDEN, expected_bytes: 3429125, got_sha256: baseShotShas, got_bytes: baseRuns.map(r => r.exists && r.shot ? r.shot.bytes : null) },
  G3_candidate_determinism: { ok: G3_ok, candidate_sha256_unique: uniq(candShots.map(s => s.sha256)), candidate_bytes_unique: uniq(candShots.map(s => s.bytes)), differs_from_baseline_golden: candShots.length > 0 && candShots[0].sha256 !== GOLDEN },
  G4_candidate_W5_P0_budget: { ok: G4_ok, checks: G4_checks },
  G5_relative_no_regression: { ok: G5_ok, checks: G5_checks },
};
const failed = Object.entries(gates).filter(([, g]) => !g.ok).map(([k]) => k);
const pass = failed.length === 0;

// ---- pairs ----
const pairs = rounds.map(rd => {
  const b = baseRuns.find(r => r.label === rd.runs.find(x => x.arm === 'baseline').label);
  const c = candRuns.find(r => r.label === rd.runs.find(x => x.arm === 'candidate').label);
  const d = (a, bb) => (a === null || bb === null || a === undefined || bb === undefined) ? null : r2(a - bb, 3);
  const ratio = (a, bb) => (a === null || bb === null || a === undefined || bb === undefined || bb === 0) ? null : r2(a / bb, 3);
  return {
    round: rd.round, order: rd.order, base: b.label, cand: c.label,
    trueDraw: { base: r2(b.trueDrawMsPerDraw), cand: r2(c.trueDrawMsPerDraw), delta: d(c.trueDrawMsPerDraw, b.trueDrawMsPerDraw), ratio: ratio(c.trueDrawMsPerDraw, b.trueDrawMsPerDraw) },
    playingDraws: { base: b.playingDraws, cand: c.playingDraws, delta: d(c.playingDraws, b.playingDraws), ratio: ratio(c.playingDraws, b.playingDraws) },
    rafP50: { base: r2(b.rafP50), cand: r2(c.rafP50), delta: d(c.rafP50, b.rafP50) },
    rafP90: { base: r2(b.rafP90), cand: r2(c.rafP90), delta: d(c.rafP90, b.rafP90) },
    activePaintRate: { base: b.activePaintRate, cand: c.activePaintRate },
    loadStart: { base: b.loadavgAtStart.map(x => +x.toFixed(2)), cand: c.loadavgAtStart.map(x => +x.toFixed(2)) },
    loadEnd: { base: b.loadavgAtEnd.map(x => +x.toFixed(2)), cand: c.loadavgAtEnd.map(x => +x.toFixed(2)) },
  };
});
const sign = (arr) => ({ worse: arr.filter(x => x > 0).length, better: arr.filter(x => x < 0).length, equal: arr.filter(x => x === 0).length });
const deltas = {
  trueDraw_worse_if_positive: sign(pairs.map(p => p.trueDraw.delta)),
  playingDraws_worse_if_negative: { worse: pairs.filter(p => p.playingDraws.delta < 0).length, better: pairs.filter(p => p.playingDraws.delta > 0).length, equal: pairs.filter(p => p.playingDraws.delta === 0).length },
};

// ---- clean subset (secondary sensitivity only) ----
const isClean = (r) => r.exists && r.rafP50 <= 83.5 && r.rafP90 <= 100.2 && r.rafActiveRafRate >= 0.98 && r.playingDraws >= 50;
const clean = { rule: 'p50<=83.5 && p90<=100.2 && rafActiveRafRate>=0.98 && playingDraws>=50', baseline: baseRuns.filter(isClean).map(r => r.label), candidate: candRuns.filter(isClean).map(r => r.label) };
const aggClean = (rs) => { const a = agg(rs); return { n: a.n_loaded, playingDraws: a.playingDraws, trueDrawMsPerDraw: a.trueDrawMsPerDraw, rafP50: a.rafP50, rafP90: a.rafP90, activePaintRate: a.activePaintRate, rafActiveRafRate: a.rafActiveRafRate }; };
const cleanAgg = { baseline: aggClean(baseRuns.filter(isClean)), candidate: aggClean(candRuns.filter(isClean)) };

// ---- outlier flags (descriptive only; never excluded) ----
const flags = [];
for (const [arm, rs, ag] of [['baseline', baseRuns, A], ['candidate', candRuns, B]]) {
  for (const r of rs) {
    if (!r.exists) continue;
    const f = [];
    if (ag.trueDrawMsPerDraw.median && Math.abs(r.trueDrawMsPerDraw - ag.trueDrawMsPerDraw.median) / ag.trueDrawMsPerDraw.median > 0.20) f.push('trueDraw >20% from arm median');
    if (ag.playingDraws.median && Math.abs(r.playingDraws - ag.playingDraws.median) / ag.playingDraws.median > 0.10) f.push('playingDraws >10% from arm median');
    if (ag.drawCountInWindow.median && Math.abs(r.drawCountInWindow - ag.drawCountInWindow.median) / ag.drawCountInWindow.median > 0.10) f.push('drawCountInWindow >10% from arm median');
    if (f.length) flags.push({ arm, label: r.label, trueDraw: r2(r.trueDrawMsPerDraw), playingDraws: r.playingDraws, drawCountInWindow: r.drawCountInWindow, flags: f });
  }
}

// ---- diagnostics (exploratory) ----
const diagLabels = [
  ['r8-diag-softonly-r1', '?grade=off', 'soft fog edge only (blur 8px, grade off)'],
  ['r8-diag-softonly-r2', '?grade=off', 'soft fog edge only (blur 8px, grade off)'],
  ['r8-diag-gradeonly-r1', '?soft=0', 'warmR8 grade only (getImageData loop, blur off)'],
  ['r8-diag-gradeonly-r2', '?soft=0', 'warmR8 grade only (getImageData loop, blur off)'],
  ['r8-diag-rollback-r1', '?grade=off&soft=0', 'both R8 effects off (rollback)'],
];
const diagnostics = [];
for (const [label, query, meaning] of diagLabels) {
  const r = loadRun(label, 'candidate-diag');
  if (!r.exists) { diagnostics.push({ label, query, meaning, exists: false }); continue; }
  diagnostics.push({
    label, query, meaning, exists: true, generated_at: r.generated_at,
    queryActual: r.query, appSha256: r.appSha256,
    trueDrawMsPerDraw: r2(r.trueDrawMsPerDraw), legacyRenderMsPerDraw: r2(r.legacyRenderMsPerDraw), minimapMsPerDraw: r2(r.minimapMsPerDraw),
    playingDraws: r.playingDraws, activeDraws: r.activeDraws, activePaintRate: r.activePaintRate,
    drawCountInWindow: r.drawCountInWindow, rafP50: r2(r.rafP50), rafP90: r2(r.rafP90), rafActiveRafRate: r.rafActiveRafRate,
    windowMs: r.windowMs, shot: r.shot, consoleErrors: r.consoleErrors, fatal: r.fatal,
    loadavgAtStart: r.loadavgAtStart.map(x => +x.toFixed(2)), loadavgAtEnd: r.loadavgAtEnd.map(x => +x.toFixed(2)),
  });
}

const out = {
  schema: 'aoe-w1-r8-perf-gate-analysis/1',
  generated_at: new Date().toISOString(),
  registration: { file: 'results/perf-gate-preregistration.json', sha256: sha(P('results', 'perf-gate-preregistration.json')), registered_at: prereg.registered_at },
  input_hashes: {
    baseline_app_sha256: BASE_SHA, candidate_app_sha256: CAND_SHA,
    snapshot_app_sha256_on_disk: sha(P('snapshot', 'app.js')), candidate_app_sha256_on_disk: sha(P('variants', 'r8-minimal.js')),
    prereg_golden_baseline: GOLDEN,
  },
  analysis_rule: prereg.gates_pre_registered.overall_rule,
  main: {
    baseline: A, candidate: B,
    medians: { baseline: bMed, candidate: cMed },
    ratio_cand_over_base: {
      trueDraw: r2(cRaw.trueDraw / bRaw.trueDraw, 3),
      playingDraws: r2(cRaw.draws / bRaw.draws, 3),
      rafP50: r2(cRaw.p50 / bRaw.p50, 3),
      rafP90: r2(cRaw.p90 / bRaw.p90, 3),
    },
    pairs, paired_deltas: deltas,
  },
  gates, failed_gates: failed, pass,
  verdict: pass ? 'PASS' : 'FAIL',
  recommendation: pass
    ? 'qualified PASS — within pre-registered N=7 medians, candidate meets W5 P0 budget and shows no regression vs 419; limited to this headless --disable-gpu frame-1200 6s protocol.'
    : 'FAIL — do NOT recommend promoting R8 to default; keep opt-in / keep default on 419c943a.',
  clean_subset_secondary: { ...clean, agg: cleanAgg },
  outlier_flags_descriptive: flags,
  diagnostics_exploratory: diagnostics,
};
fs.writeFileSync(P('results', 'perf-gate-analysis.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({
  verdict: out.verdict, failed_gates: failed,
  baseMed: bMed, candMed: cMed, ratio: out.main.ratio_cand_over_base,
  gates: Object.fromEntries(Object.entries(gates).map(([k, v]) => [k, v.ok])),
  clean: { baseline: clean.baseline, candidate: clean.candidate },
  flags: flags.map(f => f.label + ':' + f.flags.join('|')),
  diag: diagnostics.map(d => d.exists ? { label: d.label, trueDraw: d.trueDrawMsPerDraw, draws: d.playingDraws, p50: d.rafP50, p90: d.rafP90, active: d.activePaintRate, shot: d.shot && d.shot.sha256 && d.shot.sha256.slice(0, 12), errs: d.consoleErrors } : { label: d.label, exists: false }),
}, null, 1));
