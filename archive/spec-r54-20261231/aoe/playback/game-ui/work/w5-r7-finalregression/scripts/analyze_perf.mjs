import fs from 'node:fs';
const dir = 'results/perf';
const all = fs.readdirSync(dir).filter(f => /^r7-.*\.json$/.test(f)).map(f => JSON.parse(fs.readFileSync(dir + '/' + f, 'utf8')));
const norm = j => ({
  label: j.label, file: j.label + '.json', app: j.inputs.appSha256, appShort: j.inputs.appSha256.slice(0, 8),
  shotSha: j.shot.sha256, shotBytes: j.shot.bytes, draws: j.interp.playingDraws, activeDraws: j.interp.activeDraws,
  activePaintRate: j.interp.activePaintRate, activeRafRate: j.raf.activeRafRate,
  p50: +j.raf.intervalsMs.p50.toFixed(1), p90: +j.raf.intervalsMs.p90.toFixed(1), mean: +(+(+j.raf.intervalsMs.mean).toFixed(1)),
  trueDrawMsPerDraw: +(+j.render.trueDrawMsPerDraw).toFixed(2), legacyRenderMsPerDraw: +(+j.render.legacyRenderMsPerDraw).toFixed(2),
  drawCountInWindow: j.render.drawCountInWindow, windowMs: j.windowMs,
  consoleErrors: j.consoleErrors.length, loadavgStart: j.loadavgAtStart.map(x => +x.toFixed(2)), loadavgEnd: j.loadavgAtEnd.map(x => +x.toFixed(2)),
});
const num = s => Number((s.match(/r(\d+)$/) || [])[1]);
const n419 = all.filter(j => j.label.startsWith('r7-419-')).map(norm).sort((a, b) => num(a.label) - num(b.label));
const n538 = all.filter(j => j.label.startsWith('r7-538-')).map(norm).sort((a, b) => num(a.label) - num(b.label));
const med = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const agg = rs => ({
  n: rs.length,
  draws: rs.map(r => r.draws), drawsMedian: med(rs.map(r => r.draws)), drawsRange: [Math.min(...rs.map(r => r.draws)), Math.max(...rs.map(r => r.draws))],
  drawCountInWindow: rs.map(r => r.drawCountInWindow), drawCountInWindowMedian: med(rs.map(r => r.drawCountInWindow)),
  p50: rs.map(r => r.p50), p50Median: med(rs.map(r => r.p50)), p50Range: [Math.min(...rs.map(r => r.p50)), Math.max(...rs.map(r => r.p50))],
  p90: rs.map(r => r.p90), p90Median: med(rs.map(r => r.p90)), p90Range: [Math.min(...rs.map(r => r.p90)), Math.max(...rs.map(r => r.p90))],
  trueDrawMsPerDraw: rs.map(r => r.trueDrawMsPerDraw), trueDrawMedian: med(rs.map(r => r.trueDrawMsPerDraw)),
  trueDrawRange: [Math.min(...rs.map(r => r.trueDrawMsPerDraw)), Math.max(...rs.map(r => r.trueDrawMsPerDraw))],
  activePaintRate: rs.map(r => r.activePaintRate), activePaintRateMin: Math.min(...rs.map(r => r.activePaintRate)),
  activeRafRate: rs.map(r => r.activeRafRate), activeRafRateMin: Math.min(...rs.map(r => r.activeRafRate)),
  consoleErrors: rs.reduce((a, r) => a + r.consoleErrors, 0), shotShaUnique: [...new Set(rs.map(r => r.shotSha))], appShaUnique: [...new Set(rs.map(r => r.app))],
  loadavgStart: rs.map(r => r.loadavgStart.slice(0, 2)), loadavgEnd: rs.map(r => r.loadavgEnd.slice(0, 2)),
});
// pre-registered-by-me classification: full clean = normal rAF cadence (p50<=83.5 & p90<=100.2), active paint 100%, rAF active>=0.98, >=50 draws
const cleanFull = r => r.p50 <= 83.5 && r.p90 <= 100.2 && r.activeRafRate >= 0.98 && r.draws >= 50;
const degraded = r => !(r.p50 <= 83.5 && r.p90 <= 100.2);
const classify = rs => ({ cleanFull: rs.filter(cleanFull).map(r => r.label), normalCadenceButColdOrShort: rs.filter(r => !cleanFull(r) && !degraded(r)).map(r => r.label), degradedCadence: rs.filter(degraded).map(r => r.label), activePaintBelow1: rs.filter(r => r.activePaintRate < 1).map(r => r.label) });
const pairs = n419.filter(r => num(r.label) >= 8).map(r => {
  const k = Number(r.label.match(/r(\d+)$/)[1]) - 7; const c = n538.find(x => x.label === 'r7-538-ctl-r' + k); if (!c) return null;
  return { pair: k, a419: r.label, b538: c.label, activePaintRate: [r.activePaintRate, c.activePaintRate], p50: [r.p50, c.p50], p90: [r.p90, c.p90], trueDraw: [r.trueDrawMsPerDraw, c.trueDrawMsPerDraw], loadStart419: r.loadavgStart.slice(0, 2), loadStart538: c.loadavgStart.slice(0, 2) };
}).filter(Boolean);
const betterOrTie = (a, b, lowerBetter = false) => lowerBetter ? (a < b ? 'better' : a === b ? 'tie' : 'worse') : (a > b ? 'better' : a === b ? 'tie' : 'worse');
const pairTally = { activePaintRate: pairs.map(p => betterOrTie(p.activePaintRate[0], p.activePaintRate[1])), p50_lowerBetter: pairs.map(p => betterOrTie(p.p50[0], p.p50[1], true)), p90_lowerBetter: pairs.map(p => betterOrTie(p.p90[0], p.p90[1], true)) };
const tally = arr => ({ better: arr.filter(x => x === 'better').length, tie: arr.filter(x => x === 'tie').length, worse: arr.filter(x => x === 'worse').length });
const out = {
  schema: 'aoe-w5-r7-perf-analysis/1', generated_at: new Date().toISOString(),
  note: '419c943a = R7 final candidate (own snapshot). 538edfd4 control = previous R5 default snapshot (work/w5-r5-regression/snapshot/app.js). Same bench-final.mjs, same frame 1200, 6000ms play, --disable-gpu (no --gpu), each run own ephemeral server+proxy+Chrome. Shared host load from parallel fulltour + other scoring processes; see loadavgStart/End.',
  runs419: n419, runs538control: n538,
  agg419All: agg(n419), agg419CleanFull: agg(n419.filter(cleanFull)), agg419Degraded: agg(n419.filter(degraded)),
  agg538ControlAll: agg(n538), agg538ControlCleanFull: agg(n538.filter(cleanFull)),
  classify419: classify(n419), classify538: classify(n538),
  pairs, pairTally, pairTallySummary: { activePaintRate: tally(pairTally.activePaintRate), p50_lowerBetter: tally(pairTally.p50_lowerBetter), p90_lowerBetter: tally(pairTally.p90_lowerBetter) },
};
fs.writeFileSync('results/perf-analysis.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ n419: n419.length, clean419: out.classify419.cleanFull, degraded419: out.classify419.degradedCadence.length, n538: n538.length, clean538: out.classify538.cleanFull, agg419All: { drawsMedian: out.agg419All.drawsMedian, p50Median: out.agg419All.p50Median, p90Median: out.agg419All.p90Median, trueDrawMedian: out.agg419All.trueDrawMedian, activePaintRateMin: out.agg419All.activePaintRateMin, consoleErrors: out.agg419All.consoleErrors, sha: out.agg419All.shotShaUnique }, agg419Clean: { n: out.agg419CleanFull.n, drawsMedian: out.agg419CleanFull.drawsMedian, p50Median: out.agg419CleanFull.p50Median, p90Median: out.agg419CleanFull.p90Median, trueDrawMedian: out.agg419CleanFull.trueDrawMedian, trueDrawRange: out.agg419CleanFull.trueDrawRange, activePaintRateMin: out.agg419CleanFull.activePaintRateMin, activeRafRateMin: out.agg419CleanFull.activeRafRateMin }, agg538All: { n: out.agg538ControlAll.n, drawsMedian: out.agg538ControlAll.drawsMedian, p50Median: out.agg538ControlAll.p50Median, p90Median: out.agg538ControlAll.p90Median, trueDrawMedian: out.agg538ControlAll.trueDrawMedian }, agg538Clean: out.agg538ControlCleanFull }, null, 1));
