// R5 regression: production 54420 byte-identity + fresh-page basic probe. Does NOT restart/modify the server.
import fs from 'node:fs'; import crypto from 'node:crypto';
import { launchLive } from './cdplib.mjs';
const base='http://127.0.0.1:54420';
const out={base,time:new Date().toISOString(),served:{}};
for (const f of ['/','/index.html','/app.js','/app.css','/ui-fonts.js']) {
  const r=await fetch(base+f); const b=Buffer.from(await r.arrayBuffer());
  out.served[f]={status:r.status,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};
}
const live=await launchLive(base+'/?stats=1');
try {
  out.bootMs=live.bootMs; out.stats=live.stats;
  out.state=JSON.parse(await live.ev("JSON.stringify({ready:window.__GAME_UI__.state.ready,frame:window.__GAME_UI__.state.frame,frameCount:window.__GAME_UI__.state.frameCount,playing:window.__GAME_UI__.state.playing,preset:window.__GAME_UI__.state.preset,debug:window.__GAME_UI__.state.debug,statsTab:window.__GAME_UI__.state.statsTab,statsLoaded:window.__GAME_UI__.state.statsLoaded,rows:window.__GAME_UI__.state.rows?window.__GAME_UI__.state.rows.length:null})"));
  out.resources=JSON.parse(await live.ev("JSON.stringify(performance.getEntriesByType('resource').filter(e=>/app\\.js|index\\.html|app\\.css|ui-fonts\\.js/.test(e.name)).map(e=>({name:e.name.replace(location.origin,''),initiatorType:e.initiatorType,transferSize:e.transferSize,decodedBodySize:e.decodedBodySize})))"));
  out.exceptions=live.exceptions.slice(0,10);
  out.consoleErrors=live.consoleMsgs.filter(m=>m.type==='error').slice(0,10);
  out.logErrors=live.logEntries.filter(m=>m.level==='error').map(m=>({text:m.text.slice(0,200),url:m.url.replace(base,'')})).slice(0,20);
  const b=await live.shot('shots/prod-54420-stats1.png');
  out.screenshot={file:'shots/prod-54420-stats1.png',bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};
} finally { await live.close(); }
fs.writeFileSync('results/prod-probe.json',JSON.stringify(out,null,1));
console.log(JSON.stringify({served:out.served,bootMs:out.bootMs,state:out.state,stats:out.stats,resources:out.resources,exceptions:out.exceptions.length,consoleErrors:out.consoleErrors.length,logErrors:out.logErrors,screenshot:out.screenshot},null,1));
