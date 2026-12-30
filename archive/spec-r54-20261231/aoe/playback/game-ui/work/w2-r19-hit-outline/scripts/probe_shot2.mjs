import { launchLive } from './cdplib_long.mjs';
const OUT = new URL('../crops/', import.meta.url).pathname;
const frame = Number(process.argv[2]||6470);
const live = await launchLive('http://127.0.0.1:54420/');
try {
  console.log('launched');
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(60000); return 1; })()', true);
  console.log('assets ready');
  await live.ev(`window.__GAME_UI__.api.seekFrame(${frame})`); await live.sleep(1500);
  await live.ev('window.__GAME_UI__.api.setManualCamera(204.58287867197785,-10.395887679807455,1.0000110678108556)'); await live.sleep(2500);
  const st = await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {frame:s.frame,dataFrame:s.dataFrame,renders:s.renders,cam:s.cam,manualCamera:s.manualCamera};})())");
  console.log('state', st);
  const fs0 = await live.ev("JSON.stringify(window.__GAME_UI__.api.getFrameStats())");
  console.log('frameStats', (fs0||'').slice(0,1200));
  await live.shot(OUT + `live${frame}_mid.png`);
  console.log('shot saved', frame);
} catch (e) { console.error('ERR', e && e.stack || e); }
finally { await live.close(); }
