// R40-GATE: aggregate interleaved A/B bench JSONs (results/r40-gate-{new,base}-r*.json).
import fs from 'node:fs'; import path from 'node:path';
const DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const rows = [];
for (const f of fs.readdirSync(DIR).filter((x) => /^r40-gate-(new|base)-r\d+\.json$/.test(x)).sort()) {
  const r = JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8'));
  rows.push({ arm: /-new-/.test(f) ? 'new' : 'base', round: Number(/-r(\d+)\./.exec(f)[1]), file: f,
    appSha: r.inputs.appSha256, query: r.inputs.query, playMs: r.inputs.playMs,
    fps: r.perf.raf.observedFpsSteady, p50: r.perf.raf.steadyIntervals.p50, p90: r.perf.raf.steadyIntervals.p90,
    p99: r.perf.raf.steadyIntervals.p99, max: r.perf.raf.steadyIntervals.max,
    over50: r.perf.raf.steadyIntervals.over50, over100: r.perf.raf.steadyIntervals.over100, over250: r.perf.raf.steadyIntervals.over250,
    drawMs: r.render.trueDrawMsPerDraw, minimapMs: r.render.minimapMsPerDraw, drawsPerSec: r.render.drawsPerSec,
    loadStart: Number(r.loadavgAtStart[0].toFixed(2)), loadEnd: Number(r.loadavgAtEnd[0].toFixed(2)),
    hostCpuPct: r.hostCpuPercentWindow, rssMB: r.memory?.checkpoints?.[r.memory.checkpoints.length - 1]?.rss?.totalRssMB ?? null,
    consoleErrors: (r.consoleErrors || []).length, fatal: r.fatal || null });
}
const stat = (a) => a.length ? { n: a.length, mean: +(a.reduce((s, v) => s + v, 0) / a.length).toFixed(3), min: Math.min(...a), max: Math.max(...a) } : null;
const out = { rows };
for (const arm of ['new', 'base']) {
  const rs = rows.filter((r) => r.arm === arm);
  out[arm] = { fps: stat(rs.map((r) => r.fps)), drawMs: stat(rs.map((r) => r.drawMs)), minimapMs: stat(rs.map((r) => r.minimapMs)), over100: rs.map((r) => r.over100) };
}
const pairs = [...new Set(rows.map((r) => r.round))].map((rd) => {
  const n = rows.find((r) => r.arm === 'new' && r.round === rd), b = rows.find((r) => r.arm === 'base' && r.round === rd);
  return n && b ? { round: rd, fpsDelta: +(n.fps - b.fps).toFixed(2), drawDelta: +(n.drawMs - b.drawMs).toFixed(3) } : null;
}).filter(Boolean);
out.pairs = pairs;
out.paired = { fpsDelta: stat(pairs.map((p) => p.fpsDelta)), drawDelta: stat(pairs.map((p) => p.drawDelta)) };
fs.writeFileSync(path.join(DIR, 'bench-ab-summary.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ new: out.new, base: out.base, pairs, paired: out.paired }, null, 1));
console.log(rows.map((r) => `${r.file}: app=${r.appSha.slice(0, 12)} fps=${r.fps} draw=${r.drawMs} p99=${r.p99} over100=${r.over100} load=${r.loadStart}→${r.loadEnd} cpu=${r.hostCpuPct} rss=${r.rssMB}`).join('\n'));
