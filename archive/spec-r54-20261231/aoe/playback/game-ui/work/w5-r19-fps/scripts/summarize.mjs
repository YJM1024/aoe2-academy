import fs from 'node:fs';
const dir = new URL('../results/', import.meta.url);
const labels = process.argv.slice(2);
const out = [];
for (const l of labels) {
  const r = JSON.parse(fs.readFileSync(new URL(l + '.json', dir), 'utf8'));
  const p = r.perf?.raf?.intervals || {}; const sp = r.perf?.raf?.steadyIntervals || {}; const rc = r.render || {}; const pix = r.pixels || [];
  out.push({ label: l, loadStart: +r.loadavgAtStart?.[0]?.toFixed?.(1), loadEnd: +r.loadavgAtEnd?.[0]?.toFixed?.(1), loadPlayStart: +(+r.loadavgBeforePlay?.[0] || 0).toFixed(1), p50: p.p50, p90: p.p90, p99: p.p99, mean: +(+p.mean).toFixed(2), fpsOverall: r.perf?.raf?.observedFpsOverall, fpsSteady: r.perf?.raf?.observedFpsSteady, steadyP50: sp.p50, steadyP90: sp.p90, steadyMax: sp.max, draws: rc.drawsInWindow, drawsPerSec: rc.drawsPerSec, trueMs: rc.trueDrawMsPerDraw, legacyMs: rc.legacyPreMinimapMsPerDraw, miniMs: rc.minimapMsPerDraw, paintRatio: r.perf?.raf?.activeRafRate ?? null, fpsBuckets: (r.perf?.raf?.buckets || []).map(b => +b.fps.toFixed(1)), chromeErr: (r.consoleErrors || []).length, frames: r.perf?.frames?.length ?? null, rss: (r.memory?.checkpoints || []).map(c => c.rssMB ?? c.rss ?? null).filter(Boolean).slice(-1)[0] ?? null, counters: r.w5counters || null, pix: r.pixels || [] });
}
for (const o of out) console.log(JSON.stringify(o));
const base = out[0];
if (base.pix.length) {
  for (const o of out.slice(1)) {
    const cmp = o.pix.map(px => { const b = base.pix.find(x => x.frame === px.frame); return { frame: px.frame, map: px.mapHash === b.mapHash, mini: px.miniHash === b.miniHash, shot: px.shotSha256 === b.shotSha256, mapHash: px.mapHash?.slice(0, 12), err: px.error }; });
    console.log('PIXEL vs', base.label, o.label, JSON.stringify(cmp));
  }
}
