// R42-GATE: aggregate interleaved A/B bench JSONs results/r42-gate*-{new,base}-r*.json -> results/bench-ab-summary.json
import fs from 'node:fs'; import path from 'node:path';
const DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const rows = [];
for (const f of fs.readdirSync(DIR).filter((x) => /^r42-gate2?-(new|base)-r\d+\.json$/.test(x)).sort()) {
  const r = JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8'));
  const raf = r.perf.raf; const st = raf.steadyIntervals;
  rows.push({ arm: /-new-/.test(f) ? 'new' : 'base', batch: /r42-gate2-/.test(f) ? 'batch2' : 'batch1', round: Number(/-r(\d+)\./.exec(f)[1]), pairKey: (/r42-gate2-/.test(f) ? 'batch2' : 'batch1') + '-r' + Number(/-r(\d+)\./.exec(f)[1]), file: f,
    appSha: r.inputs.appSha256, cssSha: r.inputs.appCssSha256, indexSha: r.inputs.indexHtmlSha256,
    query: r.inputs.query, playMs: r.inputs.playMs, windowMs: r.windowMs, pageWindowMs: r.perf.pageWindowMs,
    fps: raf.observedFpsSteady, fpsOverall: raf.observedFpsOverall,
    p50: st.p50, p90: st.p90, p99: st.p99, max: st.max, mean: st.mean, sd: st.sd,
    over50: st.over50, over100: st.over100, over250: st.over250,
    allMax: raf.intervals.max, allP99: raf.intervals.p99,
    drawMs: r.render.trueDrawMsPerDraw, minimapMs: r.render.minimapMsPerDraw, drawsPerSec: r.render.drawsPerSec,
    activePaintRate: r.perf.interp.activePaintRate, activeRafRate: raf.activeRafRate,
    loadStart: Number(r.loadavgAtStart[0].toFixed(2)), loadEnd: Number(r.loadavgAtEnd[0].toFixed(2)),
    hostCpuPct: r.hostCpuPercentWindow, rssMB: r.memory?.checkpoints?.[r.memory.checkpoints.length - 1]?.rss?.totalRssMB ?? null,
    consoleErrors: (r.consoleErrors || []).length, fatal: r.fatal || null });
}
const stat = (a) => a.length ? { n: a.length, mean: +(a.reduce((s, v) => s + v, 0) / a.length).toFixed(3), min: Math.min(...a), max: Math.max(...a) } : null;
const out = { rows };
for (const arm of ['new', 'base']) {
  const rs = rows.filter((r) => r.arm === arm);
  out[arm] = { fps: stat(rs.map((r) => r.fps)), drawMs: stat(rs.map((r) => r.drawMs)), minimapMs: stat(rs.map((r) => r.minimapMs)), over100: rs.map((r) => r.over100), pageWindowMs: rs.map((r) => r.pageWindowMs) };
}
const pairs = [...new Set(rows.map((r) => r.pairKey))].sort().map((k) => {
  const n = rows.find((r) => r.arm === 'new' && r.pairKey === k), b = rows.find((r) => r.arm === 'base' && r.pairKey === k);
  return n && b ? { pair: k, fpsDelta: +(n.fps - b.fps).toFixed(2), drawDelta: +(n.drawMs - b.drawMs).toFixed(3), minimapDelta: +(n.minimapMs - b.minimapMs).toFixed(3) } : null;
}).filter(Boolean);
out.pairs = pairs;
out.paired = { fpsDelta: stat(pairs.map((p) => p.fpsDelta)), drawDelta: stat(pairs.map((p) => p.drawDelta)), minimapDelta: stat(pairs.map((p) => p.minimapDelta)) };
fs.writeFileSync(path.join(DIR, 'bench-ab-summary.json'), JSON.stringify(out, null, 1));
console.log(rows.map((r) => `${r.file}: arm=${r.arm} app=${r.appSha.slice(0, 12)} fps=${r.fps} p50=${r.p50} p90=${r.p90} p99=${r.p99} max=${r.max} over100=${r.over100} draw=${r.drawMs} minimap=${r.minimapMs} draws/s=${r.drawsPerSec} activePaint=${r.activePaintRate} pageWin=${r.pageWindowMs} wall=${r.windowMs} load=${r.loadStart}→${r.loadEnd} cpu=${r.hostCpuPct} err=${r.consoleErrors} fatal=${r.fatal}`).join('\n'));
console.log(JSON.stringify({ new: out.new, base: out.base, pairs, paired: out.paired }, null, 1));
