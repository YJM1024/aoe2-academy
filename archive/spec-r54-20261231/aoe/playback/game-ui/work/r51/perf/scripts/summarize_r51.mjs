// r51-perf: build results/bench-ab-summary.json from results/r51-perf-new-r{1..5}.json (+ spares).
// Protocol and row fields identical to work/r44/perf/scripts/summarize_r44.mjs (same row names, same
// 6 s window rule: complete windows from the first trace row, bin k = [t0+k*6000, t0+(k+1)*6000),
// k = 0 .. floor((t1-t0)/6000)-1). Only the pinned app sha changes (0710984e ...).
// D1-D5 thresholds/formulas copied from metrics ledger v2.22 (replica-metrics-v2.22.json):
//   D1 weight 4: median trueDraw <= 33.3 ms -> PASS; ratio = 33.3/(33.3+median), score = ratio*4
//   D2 weight 1: N>=5 usable runs AND every complete 6 s window of every run >= 60 draws -> PASS 1.0
//   D3 weight 1: activePaintRate >= 50% on all runs -> PASS 1.0 (p90 paint timer not measured; historical rule)
//   D4 weight 5: rAF p50 <= 16.7 ms on all runs -> PASS 1.0
//   D5 weight 1: rAF p90 <= 33.3 ms on all runs -> PASS 1.0
import fs from 'node:fs';
import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const APP = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d';
const files = fs.readdirSync(D).filter((f) => /^r51-perf-new-(r|s)\d+\.json$/.test(f));
const rank = (f) => { const m = /-new-(r|s)(\d+)\.json$/.exec(f); return [m[1] === 'r' ? 0 : 1, +m[2]]; };
files.sort((a, b) => { const x = rank(a), y = rank(b); return x[0] - y[0] || x[1] - y[1]; });

function sixSec(trace) {
  if (!trace || !trace.length) return { windows: 0, counts: [], min: null };
  const t0 = trace[0].ms, t1 = trace[trace.length - 1].ms;
  const n = Math.floor((t1 - t0) / 6000);
  const counts = [];
  for (let k = 0; k < n; k++) counts.push(trace.filter((s) => s.ms >= t0 + k * 6000 && s.ms < t0 + (k + 1) * 6000).length);
  return { windows: n, counts, min: counts.length ? Math.min(...counts) : null, startMs: t0, endMs: t1, binMs: 6000 };
}

// per-run start free memory recorded by the runner in logs/run_perf.log
const runLog = path.join(D, '..', 'logs', 'run_perf.log');
const runLogTxt = fs.existsSync(runLog) ? fs.readFileSync(runLog, 'utf8') : '';
const freeAtStart = (label) => { const m = new RegExp('START ' + label.replace(/[-]/g, '\\-') + ' attempt=\\d+ free_mb=(\\d+)').exec(runLogTxt); return m ? +m[1] : null; };

const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
  const logPath = path.join(D, '..', 'logs', f.replace(/\.json$/, '.log'));
  const logTxt = fs.existsSync(logPath) ? fs.readFileSync(logPath, 'utf8') : '';
  const c = r.perf?.clock || {};
  const st = r.perf?.raf?.steadyIntervals || {};
  const cp = Object.fromEntries((r.memory?.checkpoints || []).map((x) => [x.name, {
    rssMB: x.rss?.totalRssMB ?? null,
    rendererMB: x.rss?.byType?.renderer?.rssMB ?? null,
    gpuMB: x.rss?.byType?.gpu?.rssMB ?? null,
    heapUsedMB: x.app?.heap?.usedJSHeapSize != null ? Math.round((x.app.heap.usedJSHeapSize / 1048576) * 100) / 100 : (x.app?.heap?.usedMB ?? null),
    cdpHeapUsedMB: x.cdp?.heapUsage?.usedMB ?? null,
  }]));
  const six = sixSec(r.perf?.trace);
  const playing = {
    beforePlaying: r.before?.playing ?? null,
    probePlayingCallbacks: r.perf?.raf?.playingCallbacks ?? null,
    probeCallbacksInWindow: r.perf?.raf?.callbacksInWindow ?? null,
    playingRafRate: r.perf?.raf?.callbacksInWindow ? Math.round((r.perf.raf.playingCallbacks / r.perf.raf.callbacksInWindow) * 1e4) / 1e4 : null,
    frameBefore: r.perf?.frames?.before ?? null,
    frameAtPause: r.perf?.frames?.atPause ?? null,
    advance: r.perf?.frames?.advance ?? null,
    contentAdvanceMs: r.perf?.frames?.contentAdvanceMs ?? null,
    timeMsBefore: r.perf?.frames?.timeMsBefore ?? null,
    timeMsAtPause: r.perf?.frames?.timeMsAtPause ?? null,
    playMsArg: r.inputs?.playMs ?? null,
  };
  const usable = !r.fatal && (r.consoleErrors || []).length === 0 && r.webgl?.ok && r.inputs?.appSha256 === APP &&
    /W5R18 report/.test(logTxt) && Math.abs(c.lostToWallMs ?? 1e9) <= 50 && playing.advance > 0 && playing.contentAdvanceMs > 0 &&
    playing.probePlayingCallbacks > 0 && r.inputs?.disableGpu === false && r.inputs?.query === '';
  rows.push({
    file: f, label: r.label, arm: 'new', round: +(/-new-[rs](\d+)\.json$/.exec(f)?.[1] || 0), spare: /-new-s/.test(f),
    usable, appSha: r.inputs?.appSha256, indexSha: r.inputs?.indexHtmlSha256, cssSha: r.inputs?.appCssSha256,
    uiFontsSha: r.inputs?.uiFontsJsSha256, viewport: r.inputs?.viewport, query: r.inputs?.query ?? null,
    playMs: r.inputs?.playMs, steadySkipMs: r.inputs?.steadySkipMs, sampleMs: r.inputs?.sampleMs, windowMs: r.windowMs,
    pageWindowMs: c.pagePlayWindowMs ?? null, wallWindowMs: c.wallPlayWindowMs ?? null, lostToWallMs: c.lostToWallMs ?? null,
    wallFpsSteady: c.wallFpsSteady ?? null, fps: r.perf?.raf?.observedFpsSteady ?? null, fpsOverall: r.perf?.raf?.observedFpsOverall ?? null,
    p50: st.p50 ?? null, p90: st.p90 ?? null, p99: st.p99 ?? null, max: st.max ?? null, mean: st.mean ?? null, sd: st.sd ?? null,
    n: st.n ?? null, over50: st.over50 ?? null, over100: st.over100 ?? null, over250: st.over250 ?? null,
    drawMs: r.render?.trueDrawMsPerDraw ?? null, minimapMs: r.render?.minimapMsPerDraw ?? null,
    legacyPreMinimapMs: r.render?.legacyPreMinimapMsPerDraw ?? null, drawsPerSec: r.render?.drawsPerSec ?? null, drawsInWindow: r.render?.drawsInWindow ?? null,
    activePaintRate: r.perf?.interp?.activePaintRate ?? null, activeRafRate: r.perf?.raf?.activeRafRate ?? null,
    sixSec: six,
    playing,
    sleep: { stallCount: c.stallCount ?? null, stalls: c.stalls ?? [], lostToWallMs: c.lostToWallMs ?? null, pageWall: [c.pagePlayWindowMs ?? null, c.wallPlayWindowMs ?? null] },
    consoleErrors: (r.consoleErrors || []).length, consoleErrorList: r.consoleErrors || [], fatal: r.fatal || null,
    hostCpuPct: r.hostCpuPercentWindow ?? null,
    loadStart: r.loadavgAtStart ? +r.loadavgAtStart[0].toFixed(2) : null, loadEnd: r.loadavgAtEnd ? +r.loadavgAtEnd[0].toFixed(2) : null,
    freeAtStartMB: freeAtStart(r.label),
    memory: cp, gpuRenderer: r.webgl?.unmaskedRenderer ?? null, chromeVersion: r.chromeVersion ?? null,
    generatedAt: r.generated_at ?? null, finishedAt: r.finishedAt ?? null,
  });
}

const fin = rows.filter((x) => x.usable);
const median = (a) => { const v = a.filter((x) => x != null).sort((x, y) => x - y); if (!v.length) return null; const m = Math.floor(v.length / 2); return v.length % 2 ? v[m] : Math.round(((v[m - 1] + v[m]) / 2) * 10000) / 10000; };
const mean = (a) => { const v = a.filter((x) => x != null); return v.length ? Math.round((v.reduce((s, x) => s + x, 0) / v.length) * 1000) / 1000 : null; };
const vals = (k) => fin.map((x) => x[k]);
const sixMins = fin.map((x) => x.sixSec.min);
const d1 = { leaf: 'D1', weight: 4, threshold: 'trueDraw median ≤ 33.3 ms', values: vals('drawMs'), median: median(vals('drawMs')), pass: null };
d1.pass = d1.median != null && d1.median <= 33.3;
d1.ratio = d1.pass ? Math.round((33.3 / (33.3 + d1.median)) * 1e6) / 1e6 : 0;
d1.score = Math.round(d1.ratio * 4 * 1e6) / 1e6;
const d2 = { leaf: 'D2', weight: 1, threshold: 'N≥5 usable runs AND each run every complete 6 s window ≥ 60 draws', perRunMinDraws: sixMins, pass: fin.length >= 5 && sixMins.every((v) => v >= 60), ratio: 0, score: 0 };
d2.ratio = d2.pass ? 1 : 0; d2.score = d2.ratio * 1;
const d3 = { leaf: 'D3', weight: 1, threshold: 'activePaintRate ≥ 50% (p90 paint ≤0.5ms not measured; historical rule uses activePaintRate only)', values: vals('activePaintRate'), pass: fin.length > 0 && vals('activePaintRate').every((v) => v >= 0.5), ratio: 0, score: 0 };
d3.ratio = d3.pass ? 1 : 0; d3.score = d3.ratio * 1;
const d4 = { leaf: 'D4', weight: 5, threshold: 'rAF p50 ≤ 16.7 ms', values: vals('p50'), pass: fin.length > 0 && vals('p50').every((v) => v <= 16.7), ratio: 0, score: 0 };
d4.ratio = d4.pass ? 1 : 0; d4.score = d4.ratio * 5;
const d5 = { leaf: 'D5', weight: 1, threshold: 'rAF p90 ≤ 33.3 ms', values: vals('p90'), pass: fin.length > 0 && vals('p90').every((v) => v <= 33.3), ratio: 0, score: 0 };
d5.ratio = d5.pass ? 1 : 0; d5.score = d5.ratio * 1;

const fields = ['drawMs', 'wallFpsSteady', 'fps', 'fpsOverall', 'p50', 'p90', 'p99', 'max', 'activePaintRate', 'activeRafRate', 'minimapMs', 'drawsPerSec', 'hostCpuPct', 'lostToWallMs', 'over50'];
const agg = {};
for (const k of fields) agg[k] = { median: median(vals(k)), mean: mean(vals(k)), min: Math.min(...vals(k).filter((v) => v != null)), max: Math.max(...vals(k).filter((v) => v != null)), values: vals(k) };
agg.rssAfterPauseMB = { median: median(fin.map((x) => x.memory?.afterPause?.rssMB)), values: fin.map((x) => x.memory?.afterPause?.rssMB) };
agg.rssAfterSeekMB = { median: median(fin.map((x) => x.memory?.afterSeek?.rssMB)), values: fin.map((x) => x.memory?.afterSeek?.rssMB) };
agg.rssAfterGcMB = { median: median(fin.map((x) => x.memory?.afterGc?.rssMB)), values: fin.map((x) => x.memory?.afterGc?.rssMB) };
agg.heapAfterPauseMB = { median: median(fin.map((x) => x.memory?.afterPause?.heapUsedMB)), values: fin.map((x) => x.memory?.afterPause?.heapUsedMB) };
agg.heapAfterGcMB = { median: median(fin.map((x) => x.memory?.afterGc?.heapUsedMB)), values: fin.map((x) => x.memory?.afterGc?.heapUsedMB) };
agg.freeAtStartMB = { median: median(fin.map((x) => x.freeAtStartMB)), min: Math.min(...fin.map((x) => x.freeAtStartMB).filter((v) => v != null)), values: fin.map((x) => x.freeAtStartMB) };
agg.sixSecMinDraws = { median: median(sixMins), min: Math.min(...sixMins), values: sixMins, allWindows: fin.map((x) => x.sixSec.counts) };
agg.sleepEvents = { totalStallCount: fin.reduce((s, x) => s + (x.sleep.stallCount || 0), 0), maxLostToWallMs: Math.max(...fin.map((x) => Math.abs(x.lostToWallMs || 0))) };
agg.consoleErrors = { total: fin.reduce((s, x) => s + x.consoleErrors, 0) };
agg.naturalPlayback = { allAdvanced: fin.every((x) => x.playing.advance > 0 && x.playing.contentAdvanceMs > 0 && x.playing.probePlayingCallbacks > 0), advance: vals('playing').map((p) => p.advance), contentAdvanceMs: vals('playing').map((p) => p.contentAdvanceMs), playingCallbacks: vals('playing').map((p) => p.probePlayingCallbacks) };

const scoreD1D5 = Math.round((d1.score + d2.score + d3.score + d4.score + d5.score) * 1e6) / 1e6;

const out = {
  generatedAt: new Date().toISOString(),
  note: 'r51-perf: single arm new = final default app.js 2ec6dd0a (426,255 B, R50 hpwin-merge promotion), index.html 68584084, app.css 868f40f1, plus ui-fonts.js/colorlight.js/colorcompose.js and hp-window-drops.json (1,739,994 B) snapshot copies (sha256 verified before every run). Protocol identical to r44 perf / r49 perf: bench.mjs sha 31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9 (unchanged copy), headless Chrome GPU ANGLE Metal, 1920x1080 DPR1, play 40 s, steady skip 10 s, sample 0, query "", frame 1200, traceId 2959, MIN_FREE=200, no caffeinate. D1-D5 thresholds and formulas from ledger v2.22 (unchanged in v2.24). MIN_FREE=1700 per R51 plan.',
  protocol: { playMs: 40000, steadySkipMs: 10000, sampleMs: 0, mode: 'headless', disableGpu: false, query: '', viewport: { width: 1920, height: 1080, deviceScaleFactor: 1 }, minFreeMB: 200, benchSha256: '31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9' },
  appSha: APP,
  arms: { new: { n: fin.length, usableFiles: fin.map((x) => x.file), ...agg } },
  leaves: { d1, d2, d3, d4, d5, scoreD1D5, allPass: d1.pass && d2.pass && d3.pass && d4.pass && d5.pass },
  rows,
};
fs.writeFileSync(path.join(D, 'bench-ab-summary.json'), JSON.stringify(out, null, 1));
for (const r of rows) console.log([r.file, r.usable ? 'USABLE' : 'UNUSABLE', 'draw ' + r.drawMs, 'wallFps ' + r.wallFpsSteady + ' fps ' + r.fps, 'p50/p90 ' + r.p50 + '/' + r.p90, 'active ' + r.activePaintRate, '6s ' + JSON.stringify(r.sixSec.counts) + ' min ' + r.sixSec.min, 'lost ' + r.lostToWallMs, 'stalls ' + r.sleep.stallCount, 'advance ' + r.playing.advance + '/' + r.playing.contentAdvanceMs + 'ms', 'playingCb ' + r.playing.probePlayingCallbacks, 'err ' + r.consoleErrors, 'rss ' + r.memory?.afterPause?.rssMB, 'heap ' + r.memory?.afterPause?.heapUsedMB, 'freeStart ' + r.freeAtStartMB].join(' | '));
console.log('n', fin.length);
console.log('D1', JSON.stringify(d1)); console.log('D2', JSON.stringify(d2)); console.log('D3', JSON.stringify(d3)); console.log('D4', JSON.stringify(d4)); console.log('D5', JSON.stringify(d5));
console.log('score D1-D5', scoreD1D5, 'allPass', out.leaves.allPass);
console.log('aggregate', JSON.stringify(agg));
