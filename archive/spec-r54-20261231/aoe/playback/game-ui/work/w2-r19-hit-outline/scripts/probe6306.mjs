import { launchLive } from './cdplib_fast.mjs';
const OUT = new URL('../crops/', import.meta.url).pathname;
const live = await launchLive('http://127.0.0.1:54420/');
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await live.sleep(500);
  await live.ev('window.__GAME_UI__.api.seekFrame(6306)'); await live.sleep(300);
  await live.ev('window.__GAME_UI__.api.setManualCamera(204.58287867197785,-10.395887679807455,1.0000110678108556)'); await live.sleep(1800);
  const st = JSON.parse(await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {frame:s.frame,dataFrame:s.dataFrame,renders:s.renders,cam:s.cam};})())"));
  console.log('state', JSON.stringify(st));
  const fs0 = JSON.parse(await live.ev("JSON.stringify(window.__GAME_UI__.api.getFrameStats())"));
  console.log('frameStats keys', Object.keys(fs0||{}));
  console.log('frameStats', JSON.stringify(fs0).slice(0, 3000));
  const hit = JSON.parse(await live.ev("JSON.stringify(window.__GAME_UI__.api.listHitEntities(500).filter(h=>[10359,10308,7718,9078,5490].includes(h.id)))"));
  console.log('hit', JSON.stringify(hit));
  const dr = JSON.parse(await live.ev("JSON.stringify({a:window.__GAME_UI__.api.assetpackDrawn(10359), b:window.__GAME_UI__.api.sampleDrawn(10359), c:window.__GAME_UI__.api.assetpackDrawn(10308)})"));
  console.log('drawn', JSON.stringify(dr));
  await live.shot(OUT + 'live6306_now.png');
  console.log('shot saved');
} catch (e) { console.error('ERR', e && e.stack || e); }
finally { await live.close(); }
