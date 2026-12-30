import fs from 'node:fs';
const dir = process.argv[2] || 'results/perf';
const pat = new RegExp(process.argv[3] || '^r7-');
const rows=[];
for (const f of fs.readdirSync(dir).filter(x=>pat.test(x)).sort()) {
  const j=JSON.parse(fs.readFileSync(dir+'/'+f,'utf8'));
  rows.push({file:f,label:j.label,app:j.inputs.appSha256.slice(0,8),draws:j.interp.playingDraws,active:j.interp.activeDraws,activeRate:j.interp.activePaintRate,araf:j.raf.activeRafRate,p50:+j.raf.intervalsMs.p50.toFixed(1),p90:+j.raf.intervalsMs.p90.toFixed(1),mean:+(+j.raf.intervalsMs.mean).toFixed(1),true:+(+j.render.trueDrawMsPerDraw).toFixed(2),dcw:j.render.drawCountInWindow,win:j.windowMs,err:j.consoleErrors.length,shot:j.shot?.sha256.slice(0,12),ls:j.loadavgAtStart.slice(0,2).map(x=>+x.toFixed(1)),le:j.loadavgAtEnd.slice(0,2).map(x=>+x.toFixed(1))});
}
for(const r of rows) console.log(JSON.stringify(r));
const med=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2};
const group=(name,rs)=>{ if(!rs.length)return; console.log(name, JSON.stringify({n:rs.length,draws:rs.map(r=>r.draws),drawsMed:med(rs.map(r=>r.draws)),p50:rs.map(r=>r.p50),p50Med:med(rs.map(r=>r.p50)),p90:rs.map(r=>r.p90),p90Med:med(rs.map(r=>r.p90)),activeMin:Math.min(...rs.map(r=>r.activeRate)),arafMin:Math.min(...rs.map(r=>r.araf)),true:rs.map(r=>r.true),trueMed:med(rs.map(r=>r.true)),err:rs.reduce((a,r)=>a+r.err,0),shots:[...new Set(rs.map(r=>r.shot))]}));};
group('ALL419', rows.filter(r=>r.label.startsWith('r7-419')));
group('CLEAN419(p50<=83.5&p90<=100.2&araf>=0.98&draws>=50)', rows.filter(r=>r.label.startsWith('r7-419')&&r.p50<=83.5&&r.p90<=100.2&&r.araf>=0.98&&r.draws>=50));
group('LOADED419', rows.filter(r=>r.label.startsWith('r7-419')&&!(r.p50<=83.5&&r.p90<=100.2&&r.araf>=0.98&&r.draws>=50)));
group('ALL538CTL', rows.filter(r=>r.label.startsWith('r7-538')));
