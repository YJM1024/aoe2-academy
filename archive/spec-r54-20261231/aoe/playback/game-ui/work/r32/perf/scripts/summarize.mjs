// R32 perf summary builder: reads results/*.json and writes results/summary.json
import fs from 'node:fs';
import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const R = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, 'results', f), 'utf8'));
const med = (a) => { a = a.filter((x) => typeof x === 'number' && isFinite(x)).slice().sort((x, y) => x - y); const n = a.length; if (!n) return null; return n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2; };
const stat = (a) => { a = a.filter((x) => typeof x === 'number' && isFinite(x)); return a.length ? { median: med(a), min: Math.min(...a), max: Math.max(...a) } : null; };
const row = (label, j) => {
  const p = j.perf, r = j.render, cp = j.memory.checkpoints;
  const g = (n) => { const c = cp.find((x) => x.name === n); return c ? c.rss.totalRssMB : null; };
  const au = cp[cp.length - 1].audio || {};
  return {
    label, file: label + '.json', appSha256: j.inputs.appSha256,
    fpsSteady: p.raf.observedFpsSteady, fpsOverall: p.raf.observedFpsOverall,
    raf_p50: p.raf.intervals.p50, raf_p90: p.raf.intervals.p90, raf_p99: p.raf.intervals.p99, raf_max: p.raf.intervals.max,
    rafCount: p.raf.callbacksInWindow, draws: r.drawsInWindow, drawsPerSec: r.drawsPerSec,
    trueDrawMsPerDraw: r.trueDrawMsPerDraw, legacyPreMinimapMsPerDraw: r.legacyPreMinimapMsPerDraw, minimapMsPerDraw: r.minimapMsPerDraw,
    playingDraws: p.interp.playingDraws, activeDraws: p.interp.activeDraws, oldActivePaintRate: p.interp.activePaintRate,
    activeRafRate: p.raf.activeRafRate,
    frameAdvance: p.frames.advance, contentAdvanceMs: p.frames.contentAdvanceMs,
    pageWindowMs: p.pageWindowMs, wallWindowMs: p.wallWindowMs, hostCpuPercentWindow: j.hostCpuPercentWindow,
    loadavgStart1: j.loadavgAtStart[0],
    consoleErrors: j.consoleErrors.length, afterErrors: j.after.errors ? 1 : 0,
    rssPeakMB: Math.max(...cp.map((c) => c.rss.totalRssMB)), rssPrePlayMB: g('prePlay'), rssAfterPauseMB: g('afterPause'), rssAfterGcMB: g('afterGc'),
    heapAfterGcMB: cp.find((x) => x.name === 'afterGc').cdp.heapUsage.usedMB,
    musicEnabled: au.music ? au.music.enabled : null, musicPlays: au.music ? au.music.plays : null, musicError: au.music ? au.music.error : null,
    sfx: au.sfx, musicApi: au.musicApi, voice: au.voice, voiceLogN: au.voiceLog ? au.voiceLog.length : null,
    pixelsPeakMB: cp[cp.length - 1].app.ap.peakPixelsMB, failedImgs: cp[cp.length - 1].app.ap.failedImgs, failedMeta: cp[cp.length - 1].app.ap.failedMeta,
    atPause: j.after ? { frame: j.after.frame, timeMs: j.after.timeMs, rows: j.after.rows } : null,
  };
};
const files = (prefix) => fs.readdirSync(path.join(ROOT, 'results')).filter((f) => f.startsWith(prefix) && f.endsWith('.json')).sort();
const collect = (prefix) => files(prefix).map((f) => row(f.replace(/\.json$/, ''), R(f)));
const agg = (rows) => {
  const keys = ['fpsSteady', 'fpsOverall', 'raf_p50', 'raf_p90', 'raf_p99', 'raf_max', 'rafCount', 'draws', 'drawsPerSec', 'trueDrawMsPerDraw', 'legacyPreMinimapMsPerDraw', 'minimapMsPerDraw', 'playingDraws', 'activeDraws', 'activeRafRate', 'frameAdvance', 'contentAdvanceMs', 'pageWindowMs', 'wallWindowMs', 'hostCpuPercentWindow', 'loadavgStart1', 'rssPeakMB', 'rssPrePlayMB', 'rssAfterPauseMB', 'rssAfterGcMB', 'heapAfterGcMB', 'pixelsPeakMB'];
  const o = {}; for (const k of keys) o[k] = stat(rows.map((r) => r[k])); return o;
};
const groups = {
  r32_awake_n9: collect('r32-gpu-awake-r'),
  r30_awake_n9: ['r31-gpu-awake-r1', 'r31-gpu-awake-r2', 'r31-gpu-awake-r3', 'r31-gpu-awake-r4', 'r31-gpu-awake-r5', 'r31-gpu-awake-r6', 'r31-gpu-awake-r7', 'r31-gpu-awake-r8', 'r31-gpu-awake-r9'].map((l) => row(l + '@r31', JSON.parse(fs.readFileSync(path.join(ROOT, '..', '..', 'r31', 'wave1', 'r31-perf', 'results', l + '.json'), 'utf8')))),
  ab2_r30: collect('m32-ab2-r30-r'),
  ab2_r32: collect('m32-ab2-r32-r'),
  exp_vhcache: collect('m32-exp-vhcache-r'),
  exp_r30terrain: collect('m32-exp-r30terr-r'),
  exp_opt: collect('m32-exp-opt-r'),
};
const out = {
  schema: 'aoe-r32-perf-summary/1', generatedAt: new Date().toISOString(),
  snapshots: {
    r32: { appSha256: '37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff', role: 'current public default, measured' },
    r30: { appSha256: 'd4f90dd494f63cdb23527f5361e6596fb07b20818a466a52c86f88784d783e5c', role: 'previous default (R31 wave1 snapshot), baseline reused + AB2 rerun' },
    r29: { note: 'see r31 REPORT: 47.23 fps / 15.812 ms median (wake group where applicable)' },
  },
  groups: Object.fromEntries(Object.entries(groups).map(([k, v]) => [k, { n: v.length, agg: agg(v), rows: v }])),
  singles: {
    r32_long120_awake: row('r32-long120-awake', R('r32-long120-awake.json')),
    r31_long120_awake: row('r31-long120-awake@r30', JSON.parse(fs.readFileSync(path.join(ROOT, '..', '..', 'r31', 'wave1', 'r31-perf', 'results', 'r31-long120-awake.json'), 'utf8'))),
    exp_opt_120: row('m32-exp-opt-120', R('m32-exp-opt-120.json')),
  },
  verdict: {
    r32_vs_r30: 'REGRESSION: steady fps 60.00 -> 59.44, trueDraw 8.117 -> 13.489 ms (+66%), one 33 ms frame in every 30 s run, 120s ~2.2% frames late; cause = R31-TER-FIX shared-vertex terrain block in draw()',
    attribution: 'reverting only the terrain block to R30 restores 7.9 ms / 60 fps; optimizing with per-frame vertex screen table restores 6.5 ms / 60 fps with pixel-identical output',
    memory: 'R32 RSS +~200 MB vs R30 and creeping upward over 120 s (2034-2059 MB at 110 s vs ~1582 MB); also present in the terrain-optimized variant, so independent of the terrain regression; 120 s insufficient to call it a leak',
  },
};
fs.writeFileSync(path.join(ROOT, 'results', 'summary.json'), JSON.stringify(out, null, 1));
console.log('summary written', Object.entries(groups).map(([k, v]) => k + ':' + v.length).join(' '));
for (const [k, v] of Object.entries(groups)) {
  const a = agg(v);
  console.log(k.padEnd(14), 'fps', a.fpsSteady.median, 'td', a.trueDrawMsPerDraw.median, 'leg', a.legacyPreMinimapMsPerDraw.median, 'mm', a.minimapMsPerDraw.median, 'fpsAll', a.fpsOverall.median, 'rssPeak', a.rssPeakMB.median, 'rssGc', a.rssAfterGcMB.median, 'hostCpu', a.hostCpuPercentWindow.median);
}
