import { launchLive } from './cdplib_fast.mjs';
const live = await launchLive('http://127.0.0.1:54420/');
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await live.sleep(500);
  await live.ev('window.__GAME_UI__.api.seekFrame(6306)'); await live.sleep(300);
  await live.ev('window.__GAME_UI__.api.setManualCamera(204.58287867197785,-10.395887679807455,1.0000110678108556)'); await live.sleep(1500);
  const a = JSON.parse(await live.ev("JSON.stringify(window.__GAME_UI__.api.listHitEntities(500).filter(h=>h.cx>550&&h.cx<970&&h.cy>640&&h.cy<900))"));
  console.log('hits', JSON.stringify(a));
  const b = JSON.parse(await live.ev("JSON.stringify((()=>{const ST=window.__GAME_UI__.state; const out={}; for(const k of [210,12212,2226]){const m=ST.apMeta.get(k); out[k]=m?Object.keys(m):null;} out.drawn=[...ST.apDrawnIds||[]].filter(x=>[210,12212,2226,10359,10308].includes(x)); out.liteEnabled=ST.liteEnabled; out.preset=ST.preset; out.layers=ST.layers; out.drawnSample=[...ST.drawnSampleIds||[]].filter(x=>x>0).slice(0,20); return out;})())"));
  console.log('ST', JSON.stringify(b).slice(0,1500));
  const c = JSON.parse(await live.ev("JSON.stringify((()=>{const ST=window.__GAME_UI__.state; const m=ST.apMeta.get(210); return m?{frame:m.frames&&m.frames.slice(0,3), pages:m.pages, root:m.root}:null;})())"));
  console.log('meta210', JSON.stringify(c).slice(0,1000));
  // toggle: hide 210 by disabling all assetpack? compare canvas region pixels via canvas toDataURL of map region is hard; instead use screenshot with markers on? 
  await live.shot(new URL('../crops/live6306_probeB.png', import.meta.url).pathname);
} catch (e) { console.error('ERR', e && e.stack || e); }
finally { await live.close(); }
