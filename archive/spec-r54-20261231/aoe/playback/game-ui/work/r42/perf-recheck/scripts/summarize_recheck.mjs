// r42 perf-recheck: build results/bench-ab-summary.json from r42-recheck-{new,base}-r{n}.json.
// Wall-clock clock fields from bench.perf.clock (wallFpsSteady/wallPlayWindowMs) are the primary
// timing basis; page-clock fps is kept as a secondary field because the host Mac can enter
// Maintenance Sleep mid-run (page performance.now pauses, wall time does not).
import fs from 'node:fs';
import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const files = fs.readdirSync(D).filter((f) => /^r42-recheck-(new|base)-r\d+\.json$/.test(f)).sort();
const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
  const c = r.perf?.clock || {};
  const st = r.perf?.raf?.steadyIntervals || {};
  const cp = Object.fromEntries((r.memory?.checkpoints || []).map((x) => [x.name, { rssMB: x.rss?.totalRssMB ?? null, rendererMB: x.rss?.byType?.renderer?.rssMB ?? null, gpuMB: x.rss?.byType?.gpu?.rssMB ?? null, heapUsedMB: x.app?.heap?.usedMB ?? null }]));
  rows.push({
    file: f, label: r.label, arm: /-new-/.test(f) ? 'new' : 'base', round: +(/-r(\d+)\.json$/.exec(f)?.[1] || 0),
    appSha: r.inputs?.appSha256, indexSha: r.inputs?.indexHtmlSha256, cssSha: r.inputs?.appCssSha256,
    query: r.inputs?.query ?? null, playMs: r.inputs?.playMs, windowMs: r.windowMs,
    pageWindowMs: c.pagePlayWindowMs ?? null, wallWindowMs: c.wallPlayWindowMs ?? null, lostToWallMs: c.lostToWallMs ?? null,
    wallFpsSteady: c.wallFpsSteady ?? null, fps: r.perf?.raf?.observedFpsSteady ?? null, fpsOverall: r.perf?.raf?.observedFpsOverall ?? null,
    p50: st.p50 ?? null, p90: st.p90 ?? null, p99: st.p99 ?? null, max: st.max ?? null, mean: st.mean ?? null, sd: st.sd ?? null,
    n: st.n ?? null, over50: st.over50 ?? null, over100: st.over100 ?? null, over250: st.over250 ?? null,
    drawMs: r.render?.trueDrawMsPerDraw ?? null, minimapMs: r.render?.minimapMsPerDraw ?? null,
    legacyPreMinimapMs: r.render?.legacyPreMinimapMsPerDraw ?? null,
    drawsPerSec: r.render?.drawsPerSec ?? null,
    activePaintRate: r.perf?.interp?.activePaintRate ?? null, activeRafRate: r.perf?.raf?.activeRafRate ?? null,
    hostCpuPct: r.hostCpuPercentWindow ?? null,
    rendererCpuCores: r.processCpuPlayWindow?.byType?.renderer ?? null, gpuCpuCores: r.processCpuPlayWindow?.byType?.GPU ?? null,
    loadStart: r.loadavgAtStart ? +r.loadavgAtStart[0].toFixed(2) : null, loadEnd: r.loadavgAtEnd ? +r.loadavgAtEnd[0].toFixed(2) : null,
    consoleErrors: (r.consoleErrors || []).length, fatal: r.fatal || null,
    memory: cp, gpuRenderer: r.webgl?.unmaskedRenderer ?? null, chromeVersion: r.browserVersion ?? r.chromeVersion ?? null,
  });
}
const fin = rows.filter((x) => !x.fatal && x.wallWindowMs);
const byArm = (a) => fin.filter((x) => x.arm === a);
const stat = (arr, k) => arr.length ? { n: arr.length, mean: +(arr.reduce((s, x) => s + x[k], 0) / arr.length).toFixed(3), values: arr.map((x) => +(+x[k]).toFixed(3)) } : { n: 0 };
const meanOf = (arm, k) => { const a = arm.map((x) => x[k]).filter((v) => v != null); return a.length ? +(a.reduce((s, v) => s + v, 0) / a.length).toFixed(3) : null; };
const summarize = (arm) => ({
  n: arm.length, wallFpsSteady: meanOf(arm, 'wallFpsSteady'), fps: meanOf(arm, 'fps'), p50: meanOf(arm, 'p50'), p90: meanOf(arm, 'p90'), p99: meanOf(arm, 'p99'), max: meanOf(arm, 'max'),
  over50: meanOf(arm, 'over50'), over100: meanOf(arm, 'over100'), over250: meanOf(arm, 'over250'),
  drawMs: meanOf(arm, 'drawMs'), minimapMs: meanOf(arm, 'minimapMs'), drawsPerSec: meanOf(arm, 'drawsPerSec'),
  activePaintRate: meanOf(arm, 'activePaintRate'), hostCpuPct: meanOf(arm, 'hostCpuPct'),
  rssAfterPause: meanOf(arm.map((x) => ({ v: x.memory?.afterPause?.rssMB ?? null })), 'v'),
  rssAfterSeek: meanOf(arm.map((x) => ({ v: x.memory?.afterSeek?.rssMB ?? null })), 'v'),
});
const pairs = [];
const rounds = [...new Set(fin.map((x) => x.round))].sort((a, b) => a - b);
for (const r of rounds) {
  const n = fin.find((x) => x.round === r && x.arm === 'new');
  const b = fin.find((x) => x.round === r && x.arm === 'base');
  if (!n || !b) continue;
  pairs.push({ round: r,
    dWallFps: +(n.wallFpsSteady - b.wallFpsSteady).toFixed(3), dFps: +(n.fps - b.fps).toFixed(3),
    dDrawMs: +(n.drawMs - b.drawMs).toFixed(3), dMinimapMs: +(n.minimapMs - b.minimapMs).toFixed(3),
    dDrawsPerSec: +(n.drawsPerSec - b.drawsPerSec).toFixed(3),
    dHostCpuPct: n.hostCpuPct != null && b.hostCpuPct != null ? +(n.hostCpuPct - b.hostCpuPct).toFixed(2) : null,
    dRssAfterPauseMB: (n.memory?.afterPause?.rssMB != null && b.memory?.afterPause?.rssMB != null) ? n.memory.afterPause.rssMB - b.memory.afterPause.rssMB : null,
    newAppSha: n.appSha, baseAppSha: b.appSha, newIndexSha: n.indexSha, baseIndexSha: b.indexSha });
}
const paired = (k) => { const v = pairs.map((p) => p[k]).filter((x) => x != null); return v.length ? { n: v.length, mean: +(v.reduce((s, x) => s + x, 0) / v.length).toFixed(3), values: v } : { n: 0 }; };
const out = { generatedAt: new Date().toISOString(),
  note: 'r42 perf-recheck: new = current default app.js 494cd0d5; base = merge base (index ecaba693 + prior app/css). Plain bench.mjs, no caffeinate keeper; 40 s play, 10 s steady skip. wallFpsSteady is the wall-clock rAF rate over the steady window (primary); fps is the page performance.now rate (secondary; inflated if the host slept).',
  protocol: { playMs: 40000, steadySkipMs: 10000, mode: 'headless', disableGpu: false, query: '' },
  arms: { new: summarize(byArm('new')), base: summarize(byArm('base')) },
  rows, pairs, paired: { dWallFps: paired('dWallFps'), dFps: paired('dFps'), dDrawMs: paired('dDrawMs'), dMinimapMs: paired('dMinimapMs'), dHostCpuPct: paired('dHostCpuPct'), dRssAfterPauseMB: paired('dRssAfterPauseMB') },
};
fs.writeFileSync(path.join(D, 'bench-ab-summary.json'), JSON.stringify(out, null, 1));
for (const r of rows) console.log([r.file, r.arm, 'fatal ' + (r.fatal ? 'YES' : 'no'), 'wallMs ' + r.wallWindowMs, 'pageMs ' + r.pageWindowMs, 'lost ' + r.lostToWallMs, 'wallFps ' + r.wallFpsSteady, 'fps ' + r.fps, 'p50/p90 ' + r.p50 + '/' + r.p90, 'draw ' + r.drawMs, 'mini ' + r.minimapMs, 'wins ' + r.over50 + '/' + r.over100, 'rss ' + r.memory?.afterSeek?.rssMB + '/' + r.memory?.afterPause?.rssMB, 'cpu ' + r.hostCpuPct].join(' | '));
console.log('new', JSON.stringify(out.arms.new)); console.log('base', JSON.stringify(out.arms.base)); console.log('paired', JSON.stringify(out.paired));
