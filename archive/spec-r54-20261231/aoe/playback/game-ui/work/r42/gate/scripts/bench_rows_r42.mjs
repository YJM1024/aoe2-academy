// r42-gate: print per-run bench rows (incl. memory checkpoints) and write results/bench-rows.json.
import fs from 'node:fs'; import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const files = fs.readdirSync(D).filter((f) => /^r42-gate2?-(new|base)-r\d+\.json$/.test(f)).sort();
const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
  const cp = Object.fromEntries((r.memory?.checkpoints || []).map((c) => [c.name, { rssMB: c.rss?.totalRssMB ?? null, rendererMB: c.rss?.byType?.renderer?.rssMB ?? null, gpuMB: c.rss?.byType?.gpu?.rssMB ?? null, heapUsedMB: c.app?.heap ? +(c.app.heap.usedJSHeapSize / 1048576).toFixed(1) : null, cdpHeapUsedMB: c.cdp?.heapUsage?.usedMB ?? null, cdpBackingMB: c.cdp?.heapUsage?.backingStorageMB ?? null }]));
  const st = r.perf.raf.steadyIntervals;
  rows.push({ file: f, label: r.label, arm: /-new-/.test(f) ? 'new' : 'base', appSha: r.inputs.appSha256, indexSha: r.inputs.indexHtmlSha256, cssSha: r.inputs.appCssSha256, query: r.inputs.query ?? null, playMs: r.inputs.playMs, windowMs: r.windowMs, pageWindowMs: r.perf.pageWindowMs,
    fps: r.perf.raf.observedFpsSteady, fpsOverall: r.perf.raf.observedFpsOverall, fpsFromP50: r.perf.raf.steadyFpsFromP50,
    p50: st.p50, p90: st.p90, p99: st.p99, max: st.max, mean: st.mean, sd: st.sd, n: st.n, over50: st.over50, over100: st.over100, over250: st.over250,
    drawMs: r.render.trueDrawMsPerDraw, minimapMs: r.render.minimapMsPerDraw, drawsPerSec: r.render.drawsPerSec, legacyPreMinimapMs: r.render.legacyPreMinimapMsPerDraw,
    activePaintRate: r.perf.interp.activePaintRate, activeRafRate: r.perf.raf.activeRafRate,
    hostCpuPct: r.hostCpuPercentWindow, rendererCpuCores: r.processCpuPlayWindow?.byType?.renderer ?? null, gpuCpuCores: r.processCpuPlayWindow?.byType?.GPU ?? null,
    loadStart: +r.loadavgAtStart[0].toFixed(2), loadEnd: +r.loadavgAtEnd[0].toFixed(2), consoleErrors: (r.consoleErrors || []).length, fatal: r.fatal || null,
    memory: cp, gpuRenderer: r.webgl?.unmaskedRenderer ?? null, chromeVersion: r.browserVersion ?? r.chromeVersion ?? null });
}
fs.writeFileSync(path.join(D, 'bench-rows.json'), JSON.stringify({ rows, generatedAt: new Date().toISOString() }, null, 1));
for (const r of rows) console.log([r.file, r.arm, 'fps ' + r.fps, 'p50/p90/p99 ' + [r.p50, r.p90, r.p99].join('/'), 'max ' + r.max, '>100 ' + r.over100, 'draw ' + r.drawMs, 'mini ' + r.minimapMs, 'draws/s ' + r.drawsPerSec, 'activePaint ' + r.activePaintRate, 'pageWin ' + r.pageWindowMs, 'cpu ' + r.hostCpuPct, 'load ' + r.loadStart + '→' + r.loadEnd,
  'rss ' + ['afterLoad', 'afterSeek', 'prePlay', 'afterPause', 'afterGc'].map((k) => r.memory[k]?.rssMB).join('/'), 'heap ' + ['afterLoad', 'afterSeek', 'prePlay', 'afterPause', 'afterGc'].map((k) => r.memory[k]?.heapUsedMB).join('/'), 'err ' + r.consoleErrors, 'fatal ' + r.fatal].join(' | '));
