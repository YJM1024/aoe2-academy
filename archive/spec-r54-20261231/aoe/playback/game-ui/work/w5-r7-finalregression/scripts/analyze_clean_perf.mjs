#!/usr/bin/env node
// Post-run analysis of the PRE-REGISTERED quiet-window 419 perf rounds.
// Reads only: results/perf-clean-preregistration.json + results/perf/r7-419-clean-r1..r7.json
// Writes: results/perf-clean-analysis.json (raw values, ranks, medians, outliers, prereg criteria eval).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PREREG = path.join(WORK, 'results', 'perf-clean-preregistration.json');
const OUT = path.join(WORK, 'results', 'perf-clean-analysis.json');
const prereg = JSON.parse(fs.readFileSync(PREREG, 'utf8'));
const GOLDEN = 'f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91';
const W1 = prereg.w1_expected_previous_538_n10_reference;
const labels = prereg.design.labels;
const sha256 = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');

const median = (a) => { const s = [...a].sort((x, y) => x - y); const n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const round = (x, d = 4) => (typeof x === 'number' ? Math.round(x * 10 ** d) / 10 ** d : x);
const fmt = (x) => (x === null || x === undefined ? 'null' : x);

const rounds = labels.map((label, idx) => {
  const file = path.join(WORK, 'results', 'perf', label + '.json');
  const j = JSON.parse(fs.readFileSync(file, 'utf8'));
  const shotFile = j.shot?.file || null;
  const shotExists = shotFile ? fs.existsSync(shotFile) : false;
  return {
    idx: idx + 1, label, file, file_sha256: sha256(file),
    generated_at: j.generated_at, finished_at: j.finishedAt,
    inputs_app_sha256: j.inputs?.appSha256,
    inputs_query: j.inputs?.query, inputs_frame: j.inputs?.frame, inputs_playMs: j.inputs?.playMs, inputs_disableGpu: j.inputs?.disableGpu,
    windowMs: j.windowMs,
    draws_rAF_playing_interp: j.interp?.playingDraws,
    draws_rAF_active_interp: j.interp?.activeDraws,
    drawCountInWindow: j.render?.drawCountInWindow,
    activePaintRate: j.interp?.activePaintRate,
    rafActiveRate: j.raf?.activeRafRate,
    rafPlayingFrames: j.raf?.playingFrames,
    rafActiveFrames: j.raf?.activeFrames,
    raf_totalFrames: j.raf?.totalFrames,
    p50: round(j.raf?.intervalsMs?.p50, 2),
    p90: round(j.raf?.intervalsMs?.p90, 2),
    p99: round(j.raf?.intervalsMs?.p99, 2),
    max: round(j.raf?.intervalsMs?.max, 2),
    mean: round(j.raf?.intervalsMs?.mean, 2),
    trueDrawMsPerDraw: j.render?.trueDrawMsPerDraw,
    legacyRenderMsPerDraw: j.render?.legacyRenderMsPerDraw,
    minimapMsPerDraw: j.render?.minimapMsPerDraw,
    tintMs: j.tintWindow?.ms,
    loadStart: (j.loadavgAtStart || []).map((x) => round(x, 2)),
    loadEnd: (j.loadavgAtEnd || []).map((x) => round(x, 2)),
    load1Start: round(j.loadavgAtStart?.[0], 2),
    load1End: round(j.loadavgAtEnd?.[0], 2),
    consoleErrors: (j.consoleErrors || []).length,
    consoleErrorList: j.consoleErrors || [],
    fatal: j.fatal || null,
    shot: j.shot ? { sha256: j.shot.sha256, bytes: j.shot.bytes, width: j.shot.width, height: j.shot.height, file: shotFile, exists: shotExists, sha256_on_disk: shotExists ? sha256(shotFile) : null } : null,
    shot_is_golden: !!j.shot && j.shot.sha256 === GOLDEN,
    inputs_ok: j.inputs?.appSha256 === prereg.artifact.app_sha256 && j.inputs?.query === '' && j.inputs?.frame === 1200 && j.inputs?.playMs === 6000 && j.inputs?.disableGpu === true,
  };
});

const crit = prereg.design.clean_subset_criteria_same_as_first_pass;
for (const r of rounds) {
  r.meets_clean_subset_criteria = r.p50 <= crit.raf_p50_ms_le && r.p90 <= crit.raf_p90_ms_le && r.rafActiveRate >= crit.activeRafRate_ge && r.draws_rAF_playing_interp >= crit.playingDraws_ge;
  r.meets_strict_clean_plus_paint_1 = r.meets_clean_subset_criteria && r.activePaintRate >= 0.999;
  // W1 report's own mechanical clean rule (for cross-reference only; NOT our preregistered rule): 6300 <= windowMs <= 6600 && minimapMsPerDraw < 1.0.
  r.meets_w1_clean_rule_for_reference = r.windowMs >= 6300 && r.windowMs <= 6600 && r.minimapMsPerDraw < 1.0;
}

const metrics = ['drawCountInWindow', 'draws_rAF_playing_interp', 'draws_rAF_active_interp', 'activePaintRate', 'rafActiveRate', 'rafPlayingFrames', 'p50', 'p90', 'p99', 'max', 'mean', 'trueDrawMsPerDraw', 'legacyRenderMsPerDraw', 'minimapMsPerDraw', 'windowMs', 'tintMs', 'load1Start', 'load1End'];
const stats = (rows) => {
  const o = { n: rows.length, labels: rows.map((r) => r.label.replace('r7-419-clean-', '')) };
  for (const m of metrics) {
    const vals = rows.map((r) => r[m]).filter((v) => typeof v === 'number');
    o[m] = { median: round(median(vals), 4), min: round(Math.min(...vals), 4), max: round(Math.max(...vals), 4), values_in_label_order: rows.map((r) => r[m]) };
  }
  o.total_consoleErrors = rows.reduce((s, r) => s + r.consoleErrors, 0);
  o.fatal_count = rows.filter((r) => r.fatal).length;
  o.golden_shot_count = rows.filter((r) => r.shot_is_golden && r.shot?.sha256_on_disk === GOLDEN).length;
  o.inputs_ok_count = rows.filter((r) => r.inputs_ok).length;
  o.meets_clean_count = rows.filter((r) => r.meets_clean_subset_criteria).length;
  o.meets_strict_clean_count = rows.filter((r) => r.meets_strict_clean_plus_paint_1).length;
  return o;
};

const all = stats(rounds);
const clean = stats(rounds.filter((r) => r.meets_clean_subset_criteria));
const strict = stats(rounds.filter((r) => r.meets_strict_clean_plus_paint_1));
const w1style = stats(rounds.filter((r) => r.meets_w1_clean_rule_for_reference));
const medDraws = all.drawCountInWindow.median;
const medPlaying = all.draws_rAF_playing_interp.median;
const medTrue = all.trueDrawMsPerDraw.median;

// Outlier rule preregistered: playingDraws differs from N=7 median by >10%, or trueDrawMsPerDraw differs from median by >20%, or fails clean-subset criteria; label, do not hide.
const outliers = rounds.map((r) => {
  const pd = (r.draws_rAF_playing_interp - medPlaying) / medPlaying;
  const td = (r.trueDrawMsPerDraw - medTrue) / medTrue;
  const dd = (r.drawCountInWindow - medDraws) / medDraws;
  const reasons = [];
  if (Math.abs(pd) > 0.10) reasons.push(`playingDraws ${r.draws_rAF_playing_interp} vs median ${medPlaying} (${(pd * 100).toFixed(1)}% >10%)`);
  if (Math.abs(td) > 0.20) reasons.push(`trueDraw ${r.trueDrawMsPerDraw} vs median ${medTrue} (${(td * 100).toFixed(1)}% >20%)`);
  if (!r.meets_clean_subset_criteria) reasons.push('fails clean-subset criteria');
  return { label: r.label, is_outlier_by_magnitude: Math.abs(pd) > 0.10 || Math.abs(td) > 0.20, is_outlier_any_rule: reasons.length > 0, playingDraws_rel_pct: round(pd * 100, 2), drawCount_rel_pct: round(dd * 100, 2), trueDraw_rel_pct: round(td * 100, 2), reasons };
});

const critEval = [
  { id: 'no_fatal_no_consoleErrors_all7', rule: '0 errors/fatal on 7/7', actual: `${all.total_consoleErrors} consoleErrors, ${all.fatal_count} fatal over ${rounds.length}`, pass: all.total_consoleErrors === 0 && all.fatal_count === 0 },
  { id: 'golden_shot_all7', rule: 'shot sha == ' + GOLDEN.slice(0, 12) + '... on 7/7 (file hash verified)', actual: `${all.golden_shot_count}/${rounds.length}`, pass: all.golden_shot_count === rounds.length },
  { id: 'median_playingDraws_W1_draws_in_65_69', rule: 'median interp.playingDraws in [65,69] (W1 "draws (playingDraws)" = 67; W1 says render.drawCountInWindow includes pause cleanup and must not be mixed with draws)', actual: medPlaying, pass: medPlaying >= 65 && medPlaying <= 69 },
  { id: 'median_p50_le_83_5', rule: 'median raf p50 <= 83.5 ms', actual: all.p50.median, pass: all.p50.median <= 83.5 },
  { id: 'median_p90_le_100_2', rule: 'median raf p90 <= 100.2 ms', actual: all.p90.median, pass: all.p90.median <= 100.2 },
  { id: 'median_activePaintRate_ge_0_999', rule: 'median interp.activePaintRate >= 0.999 (W1 expected active 1.0)', actual: all.activePaintRate.median, pass: all.activePaintRate.median >= 0.999 },
  { id: 'median_rafActiveRate_ge_0_98', rule: 'median raf.activeRafRate >= 0.98', actual: all.rafActiveRate.median, pass: all.rafActiveRate.median >= 0.98 },
  { id: 'median_trueDraw_in_10_31_11_31', rule: 'median trueDrawMsPerDraw in [10.31, 11.31] ms (W1 approx 10.81 +/- 0.5)', actual: all.trueDrawMsPerDraw.median, pass: medTrue >= 10.31 && medTrue <= 11.31 },
];
const passed = critEval.filter((c) => c.pass).length;

const out = {
  schema: 'aoe-w5-r7-clean-window-analysis/1',
  generated_at: new Date().toISOString(),
  prereg_file: PREREG, prereg_sha256: sha256(PREREG),
  golden_shot_sha256: GOLDEN,
  note_on_endpoint_names: "W1-FOG-SINGLEPASS report §3.2/§3.3 defines its expected 'draws (playingDraws)' = 67 as interp.playingDraws, and explicitly says render.drawCountInWindow includes pause cleanup and should not be mixed with draws. The prereg success rule uses interp.playingDraws. render.drawCountInWindow is reported as a secondary direction reference only (all N=7 median 68) and is NOT a W1 success criterion. The prereg rule was not edited after seeing data.",
  w1_expected_reference: W1,
  rounds,
  all_n7: all,
  clean_subset: clean,
  strict_clean_paint1_subset: strict,
  w1_style_clean_subset_for_reference_only: { rule: '6300 <= windowMs <= 6600 AND minimapMsPerDraw < 1.0 (W1 report mechanical clean rule, not our prereg rule)', labels: w1style.labels, n: w1style.n, medians: { drawCountInWindow: w1style.drawCountInWindow.median, playingDraws: w1style.draws_rAF_playing_interp.median, activePaintRate: w1style.activePaintRate.median, rafActiveRate: w1style.rafActiveRate.median, p50: w1style.p50.median, p90: w1style.p90.median, trueDrawMsPerDraw: w1style.trueDrawMsPerDraw.median, legacyRenderMsPerDraw: w1style.legacyRenderMsPerDraw.median, windowMs: w1style.windowMs.median } },
  outliers,
  prereg_criteria_eval: critEval,
  prereg_criteria_passed: passed,
  prereg_criteria_total: critEval.length,
  prereg_success_rule_met_all: passed === critEval.length,
  counts: { rounds: rounds.length, clean_subset: clean.n, strict_clean: strict.n, outliers_by_magnitude: outliers.filter((o) => o.is_outlier_by_magnitude).length },
};
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log('wrote', OUT);
console.log('\nIDX LABEL   draws playing active paint  rafAct p50   p90   p99   max   mean  true  legacy winMs load1S/1E clean');
for (const r of rounds) {
  console.log([r.idx, r.label.replace('r7-419-clean-', ''), r.drawCountInWindow, r.draws_rAF_playing_interp, r.draws_rAF_active_interp, r.activePaintRate, r.rafActiveRate, r.p50, r.p90, r.p99, r.max, r.mean, r.trueDrawMsPerDraw, r.legacyRenderMsPerDraw, r.windowMs, r.load1Start + '/' + r.load1End, r.meets_clean_subset_criteria ? 'YES' : 'no'].join('\t'));
}
console.log('\nALL N=7 medians:', JSON.stringify({ draws_renderRef: all.drawCountInWindow.median, playingDraws_W1draws: all.draws_rAF_playing_interp.median, activePaintRate: all.activePaintRate.median, rafActiveRate: all.rafActiveRate.median, p50: all.p50.median, p90: all.p90.median, true: all.trueDrawMsPerDraw.median, legacy: all.legacyRenderMsPerDraw.median, windowMs: all.windowMs.median, errors: all.total_consoleErrors, fatal: all.fatal_count, golden: all.golden_shot_count }));
console.log('CLEAN subset labels:', clean.labels.join(','), 'medians:', JSON.stringify({ draws: clean.drawCountInWindow.median, playing: clean.draws_rAF_playing_interp.median, activePaintRate: clean.activePaintRate.median, rafActiveRate: clean.rafActiveRate.median, p50: clean.p50.median, p90: clean.p90.median, true: clean.trueDrawMsPerDraw.median, legacy: clean.legacyRenderMsPerDraw.median }));
console.log('STRICT clean (paint=1.0) labels:', strict.labels.join(','), 'medians:', JSON.stringify({ draws: strict.drawCountInWindow.median, playing: strict.draws_rAF_playing_interp.median, activePaintRate: strict.activePaintRate.median, rafActiveRate: strict.rafActiveRate.median, p50: strict.p50.median, p90: strict.p90.median, true: strict.trueDrawMsPerDraw.median }));
console.log('W1-style clean (reference only) labels:', w1style.labels.join(','), 'medians:', JSON.stringify({ draws_renderRef: w1style.drawCountInWindow.median, playingDraws: w1style.draws_rAF_playing_interp.median, activePaintRate: w1style.activePaintRate.median, rafActiveRate: w1style.rafActiveRate.median, p50: w1style.p50.median, p90: w1style.p90.median, true: w1style.trueDrawMsPerDraw.median, legacy: w1style.legacyRenderMsPerDraw.median }));
console.log('\nCRITERIA:');
for (const c of critEval) console.log(c.pass ? ' PASS ' : ' FAIL ', c.id, '=>', c.actual, '|', c.rule);
console.log(`passed ${passed}/${critEval.length}; all=${out.prereg_success_rule_met_all}`);
console.log('\nOUTLIERS:');
for (const o of outliers) if (o.reasons.length) console.log(' ', o.label, '| playing', o.playingDraws_rel_pct + '%', 'draws', o.drawCount_rel_pct + '%', 'true', o.trueDraw_rel_pct + '%', '|', o.reasons.join('; '));
console.log('\nall ranges:', JSON.stringify({ draws: [all.drawCountInWindow.min, all.drawCountInWindow.max], playing: [all.draws_rAF_playing_interp.min, all.draws_rAF_playing_interp.max], paint: [all.activePaintRate.min, all.activePaintRate.max], rafAct: [all.rafActiveRate.min, all.rafActiveRate.max], p50: [all.p50.min, all.p50.max], p90: [all.p90.min, all.p90.max], true: [all.trueDrawMsPerDraw.min, all.trueDrawMsPerDraw.max], windowMs: [all.windowMs.min, all.windowMs.max], load1: [Math.min(...rounds.map((r) => r.load1Start)), Math.max(...rounds.map((r) => r.load1Start)), Math.max(...rounds.map((r) => r.load1End))] }));
