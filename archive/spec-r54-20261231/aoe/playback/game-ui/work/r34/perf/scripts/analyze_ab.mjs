import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const files = fs.readdirSync(path.join(ROOT,'results')).filter(f=>/^ab30-.*\.json$/.test(f)).sort();
const rows = [];
const med = a => { const s=[...a].filter(x=>x!=null&&!Number.isNaN(x)).sort((x,y)=>x-y); return s.length? s[Math.floor((s.length-1)/2)] : null; };
const r1 = v => v==null?null:Math.round(v*100)/100;
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(ROOT,'results',f),'utf8'));
  const R=r.perf?.raf||{}, rd=r.render||{}, L=r.r33Light||{};
  rows.push({ f, app:(r.inputs.appSha256||'').slice(0,8), query:r.inputs.query||'', err:(r.consoleErrors||[]).length, fatal:!!r.fatal,
    fps:R.observedFpsSteady, p50:R.steadyIntervals?.p50, p90:R.steadyIntervals?.p90, p99:R.steadyIntervals?.p99, max:R.steadyIntervals?.max,
    rafN:R.steadyIntervals?.n, drawMs:r1(rd.trueDrawMsPerDraw), preMs:r1(rd.legacyPreMinimapMsPerDraw), miniMs:r1(rd.minimapMsPerDraw),
    draws:rd.drawsInWindow, drawsPerSec:rd.drawsPerSec, advance:r.perf?.frames?.advance, contentMs:r.perf?.frames?.contentAdvanceMs,
    lightApplyMs:r1(L.apply?.perCallMeanMs), lightApplyP50:L.apply?.p50, lightApplyN:L.apply?.calls, lightPostMs:r1(L.applyPost?.perCallMeanMs), lightPostP50:L.applyPost?.p50, lightPostN:L.applyPost?.calls, buildMs:L.buildMs,
    rssPause: (r.memory?.checkpoints||[]).find(c=>c.name==='afterPause')?.rss?.totalRssMB, load:r1(r.loadavgAtStart?.[0]), hostCpu:r.hostCpuPercentWindow, winMs:r.perf?.pageWindowMs });
}
console.log('n='+rows.length);
for (const x of rows) console.log(JSON.stringify(x));
if (rows.length) {
  for (const grp of ['on','off','r32']) {
    const g = rows.filter(x=>x.f.includes('-'+grp+'-r'));
    if (!g.length) continue;
    console.log(grp, 'n='+g.length, 'fps med', med(g.map(x=>x.fps)), 'drawMs med', med(g.map(x=>x.drawMs)), 'p50 med', med(g.map(x=>x.p50)), 'p90 med', med(g.map(x=>x.p90)), 'draws med', med(g.map(x=>x.draws)), 'lightApply med', med(g.map(x=>x.lightApplyMs)), 'lightPost med', med(g.map(x=>x.lightPostMs)), 'err', g.reduce((s,x)=>s+x.err,0), 'fatal', g.filter(x=>x.fatal).length);
  }
}
