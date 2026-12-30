import fs from 'node:fs'; import path from 'node:path';
const W=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
const pre=JSON.parse(fs.readFileSync(W+'/results/quiet-replication-preregistration.json'));
const med=(a)=>{const s=[...a].sort((x,y)=>x-y); const n=s.length; return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2;};
const R={base:[],cand:[]};
for(let r=1;r<=7;r++) for(const arm of ['base','cand']){ const f=W+`/results/perf/gpu2-${arm}-r${r}.json`; if(!fs.existsSync(f)) continue; const d=JSON.parse(fs.readFileSync(f)); R[arm].push({round:r,d}); }
const get=(d)=>({label:d.label,appSha256:d.inputs.appSha256,query:d.inputs.query,frame:d.inputs.frame,playMs:d.inputs.playMs,disableGpu:d.inputs.disableGpu,fatal:d.fatal||null,consoleErrors:d.consoleErrors||[],shotSha:d.shot?.sha256,shotBytes:d.shot?.bytes,trueDraw:d.render.trueDrawMsPerDraw,legacy:d.render.legacyRenderMsPerDraw,draws:d.interp.playingDraws,activePaintRate:d.interp.activePaintRate,drawCountInWindow:d.render.drawCountInWindow,p50:d.raf.intervalsMs?.p50,p90:d.raf.intervalsMs?.p90,rafActive:d.raf.activeRafRate,rafPlaying:d.raf.playingFrames,activeDraws:d.interp.activeDraws,windowMs:d.windowMs,loadStart:d.loadavgAtStart});
const rows={base:R.base.map(x=>({round:x.round,...get(x.d)})),cand:R.cand.map(x=>({round:x.round,...get(x.d)}))};
const summary={}; for(const arm of ['base','cand']){ const a=rows[arm]; summary[arm]={n:a.length,trueDraw:med(a.map(x=>x.trueDraw)),legacy:med(a.map(x=>x.legacy)),draws:med(a.map(x=>x.draws)),activePaintRate:med(a.map(x=>x.activePaintRate)),drawCountInWindow:med(a.map(x=>x.drawCountInWindow)),p50:med(a.map(x=>x.p50)),p90:med(a.map(x=>x.p90)),rafActive:med(a.map(x=>x.rafActive)),rafPlaying:med(a.map(x=>x.rafPlaying))}; }
const B=summary.base,C=summary.cand;
const paired=[]; for(let r=1;r<=7;r++){ const b=rows.base.find(x=>x.round===r),c=rows.cand.find(x=>x.round===r); if(b&&c) paired.push({round:r,trueDraw:c.trueDraw-b.trueDraw,trueRatio:c.trueDraw/b.trueDraw,draws:c.draws-b.draws,p50:c.p50-b.p50,p90:c.p90-b.p90,activePaintRate:c.activePaintRate-b.activePaintRate}); }
const golden='f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91';
const gates={
 G0:{pass:rows.base.length===7&&rows.cand.length===7&&[...rows.base,...rows.cand].every(x=>x.query===''&&x.frame===1200&&x.playMs===6000&&x.disableGpu===true&&x.appSha256===(x.label.includes('-base-')?pre.baseline.sha256:pre.candidate.sha256)),detail:'14 runs app hash/query/frame/playMs/disableGpu'},
 G1:{pass:[...rows.base,...rows.cand].every(x=>x.fatal===null&&x.consoleErrors.length===0),detail:'fatal null + consoleErrors empty'},
 G2:{pass:rows.base.every(x=>x.shotSha===golden),detail:'baseline shots '+[...new Set(rows.base.map(x=>x.shotSha))].join(',')},
 G3:{pass:rows.cand.every(x=>x.shotSha===rows.cand[0].shotSha)&&rows.cand[0].shotSha!==golden,detail:'cand shots '+[...new Set(rows.cand.map(x=>x.shotSha))].join(',')},
 G4:{pass:B.trueDraw<=16.7&&C.trueDraw<=16.7&&B.draws>=60&&C.draws>=60&&B.p50<=100&&C.p50<=100&&B.activePaintRate>=0.5&&C.activePaintRate>=0.5,detail:{trueDraw:[B.trueDraw,C.trueDraw],draws:[B.draws,C.draws],p50:[B.p50,C.p50],activePaintRate:[B.activePaintRate,C.activePaintRate]}},
 G5:{pass:C.trueDraw/B.trueDraw<=1.25&&C.draws/B.draws>=0.85&&C.p50<=B.p50+16.7&&C.p90<=B.p90+16.7,detail:{trueRatio:+(C.trueDraw/B.trueDraw).toFixed(4),drawsRatio:+(C.draws/B.draws).toFixed(4),p50delta:+(C.p50-B.p50).toFixed(2),p90delta:+(C.p90-B.p90).toFixed(2)}}
};
const out={generated_at:new Date().toISOString(),prereg_sha256:pre.candidate?undefined:undefined,rows,summary,paired,gates,overall:Object.values(gates).every(g=>g.pass)?'PASS':'FAIL'};
fs.writeFileSync(W+'/results/quiet-replication-analysis.json',JSON.stringify(out,null,1));
console.log(JSON.stringify({summary,paired,gates,overall:out.overall},null,1));
