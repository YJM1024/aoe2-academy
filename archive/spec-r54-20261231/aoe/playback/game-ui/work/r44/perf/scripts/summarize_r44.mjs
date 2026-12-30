// r44-perf: build results/bench-ab-summary.json from results/r44-perf-new-r{1..5}.json (+ spares).
// Same row field names as work/r42/perf-recheck/scripts/summarize_recheck.mjs (additive fields only:
// sixSec, playing, sleep, d1-d5 verdicts, medians). 6 s windows follow the rule that reproduces the
// v2.19 ledger numbers from the r42 JSONs: complete 6 s windows counted from the first trace row:
//   bin k = [t0 + k*6000, t0 + (k+1)*6000), k = 0 .. floor((t1-t0)/6000)-1.
import fs from 'node:fs';
import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const files = fs.readdirSync(D).filter((f) => /^r44-perf-new-(r|s)\d+\.json$/.test(f)).sort();
const APP = 'c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99';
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

const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
  const logPath = path.join(D, '..', 'logs', f.replace(/\.json$/, '.log'));
  const logTxt = fs.existsSync(logPath) ? fs.readFileSync(logPath, 'utf8') : '';
  const c = r.perf?.clock || {};
  const st = r.perf?.raf?.steadyIntervals || {};
  const cp = Object.fromEntries((r.memory?.checkpoints || []).map((x) => [x.name, { rssMB: x.rss?.totalRssMB ?? null, rendererMB: x.rss?.byType?.renderer?.rssMB ?? null, gpuMB: x.rss?.byType?.gpu?.rssMB ?? null, heapUsedMB: x.app?.heap?.usedMB ?? null }]));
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
    memory: cp, gpuRenderer: r.webgl?.unmaskedRenderer ?? null, chromeVersion: r.chromeVersion ?? null,
    generatedAt: r.generated_at ?? null, finishedAt: r.finishedAt ?? null,
  });
}

const fin = rows.filter((x) => x.usable);
const median = (a) => { const v = a.filter((x) => x != null).sort((x, y) => x - y); if (!v.length) return null; const m = Math.floor(v.length / 2); return v.length % 2 ? v[m] : Math.round(((v[m - 1] + v[m]) / 2) * 10000) / 10000; };
const mean = (a) => { const v = a.filter((x) => x != null); return v.length ? Math.round((v.reduce((s, x) => s + x, 0) / v.length) * 1000) / 1000 : null; };
const vals = (k) => fin.map((x) => x[k]);
const sixMins = fin.map((x) => x.sixSec.min);
const d1 = { leaf: 'D1', threshold: 'trueDraw median ≤ 33.3 ms', values: vals('drawMs'), median: median(vals('drawMs')), pass: null };
d1.pass = d1.median != null && d1.median <= 33.3;
d1.ratio = d1.pass ? Math.round((33.3 / (33.3 + d1.median)) * 1e6) / 1e6 : 0;
d1.score = Math.round(d1.ratio * 4 * 1e6) / 1e6;
const d2 = { leaf: 'D2', threshold: 'N≥5 usable runs AND each run every complete 6 s window ≥ 60 draws', perRunMinDraws: sixMins, pass: fin.length >= 5 && sixMins.every((v) => v >= 60) };
const d3 = { leaf: 'D3', threshold: 'activePaintRate ≥ 50% (p90 paint ≤0.5ms not measured; historical rule uses activePaintRate only)', values: vals('activePaintRate'), pass: fin.length > 0 && vals('activePaintRate').every((v) => v >= 0.5) };
const d4 = { leaf: 'D4', threshold: 'rAF p50 ≤ 16.7 ms', values: vals('p50'), pass: fin.length > 0 && vals('p50').every((v) => v <= 16.7) };
const d5 = { leaf: 'D5', threshold: 'rAF p90 ≤ 33.3 ms', values: vals('p90'), pass: fin.length > 0 && vals('p90').every((v) => v <= 33.3) };

const fields = ['drawMs', 'wallFpsSteady', 'fps', 'fpsOverall', 'p50', 'p90', 'p99', 'max', 'activePaintRate', 'activeRafRate', 'minimapMs', 'drawsPerSec', 'hostCpuPct', 'lostToWallMs', 'over50'];
const agg = {};
for (const k of fields) agg[k] = { median: median(vals(k)), mean: mean(vals(k)), min: Math.min(...vals(k).filter((v) => v != null)), max: Math.max(...vals(k).filter((v) => v != null)), values: vals(k) };
agg.rssAfterPauseMB = { median: median(fin.map((x) => x.memory?.afterPause?.rssMB)), values: fin.map((x) => x.memory?.afterPause?.rssMB) };
agg.rssAfterSeekMB = { median: median(fin.map((x) => x.memory?.afterSeek?.rssMB)), values: fin.map((x) => x.memory?.afterSeek?.rssMB) };
agg.sixSecMinDraws = { median: median(sixMins), min: Math.min(...sixMins), values: sixMins };
agg.sleepEvents = { totalStallCount: fin.reduce((s, x) => s + (x.sleep.stallCount || 0), 0), maxLostToWallMs: Math.max(...fin.map((x) => Math.abs(x.lostToWallMs || 0))) };
agg.consoleErrors = { total: fin.reduce((s, x) => s + x.consoleErrors, 0) };
agg.naturalPlayback = { allAdvanced: fin.every((x) => x.playing.advance > 0 && x.playing.contentAdvanceMs > 0 && x.playing.probePlayingCallbacks > 0), advance: vals('playing').map((p) => p.advance), contentAdvanceMs: vals('playing').map((p) => p.contentAdvanceMs), playingCallbacks: vals('playing').map((p) => p.probePlayingCallbacks) };

const out = {
  generatedAt: new Date().toISOString(),
  note: 'r44-perf: single arm new = final default app.js c377afee (419,757 B), index.html 68584084, app.css 868f40f1, plus ui-fonts.js/colorlight.js/colorcompose.js snapshot copies (sha256 verified). Protocol identical to r42 perf-recheck: bench.mjs sha 31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9 (unchanged copy), headless Chrome GPU ANGLE Metal, 1920x1080 DPR1, play 40 s, steady skip 10 s, sample 0, query "", frame 1200, traceId 2959, MIN_FREE=200, no caffeinate. 6 s windows: complete windows from first trace row (rule that reproduces v2.19 ledger values on r42 JSONs).',
  protocol: { playMs: 40000, steadySkipMs: 10000, sampleMs: 0, mode: 'headless', disableGpu: false, query: '', viewport: { width: 1920, height: 1080, deviceScaleFactor: 1 }, minFreeMB: 200 },
  appSha: APP,
  arms: { new: { n: fin.length, usableFiles: fin.map((x) => x.file), ...agg } },
  leaves: { d1, d2, d3, d4, d5, allPass: d1.pass && d2.pass && d3.pass && d4.pass && d5.pass },
  rows,
};
fs.writeFileSync(path.join(D, 'bench-ab-summary.json'), JSON.stringify(out, null, 1));
for (const r of rows) console.log([r.file, r.usable ? 'USABLE' : 'UNUSABLE', 'draw ' + r.drawMs, 'wallFps ' + r.wallFpsSteady + ' fps ' + r.fps, 'p50/p90 ' + r.p50 + '/' + r.p90, 'active ' + r.activePaintRate, '6s ' + JSON.stringify(r.sixSec.counts) + ' min ' + r.sixSec.min, 'lost ' + r.lostToWallMs, 'stalls ' + r.sleep.stallCount, 'advance ' + r.playing.advance + '/' + r.playing.contentAdvanceMs + 'ms', 'playingCb ' + r.playing.probePlayingCallbacks, 'err ' + r.consoleErrors, 'rss ' + r.memory?.afterPause?.rssMB].join(' | '));
console.log('n', fin.length);
console.log('D1', JSON.stringify(d1)); console.log('D2', JSON.stringify(d2)); console.log('D3', JSON.stringify(d3)); console.log('D4', JSON.stringify(d4)); console.log('D5', JSON.stringify(d5));
console.log('aggregate', JSON.stringify(agg));
