import { launchLive } from './cdplib_long.mjs';
const OUT = new URL('../crops/', import.meta.url).pathname;
const frames = (process.argv[2]||'6470').split(',').map(Number);
const live = await launchLive('http://127.0.0.1:54420/');
try {
  console.log('launched');
  for (const frame of frames) {
    console.log('seek', frame);
    await live.ev(`window.__GAME_UI__.api.seekFrame(${frame})`); await live.sleep(500);
    console.log('  camera');
    await live.ev('window.__GAME_UI__.api.setManualCamera(204.58287867197785,-10.395887679807455,1.0000110678108556)'); await live.sleep(2000);
    const st = await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {frame:s.frame,dataFrame:s.dataFrame,renders:s.renders,cam:s.cam,manualCamera:s.manualCamera};})())");
    console.log('state', st);
    await live.shot(OUT + `live${frame}_mid.png`);
    console.log('shot saved', frame);
  }
} catch (e) { console.error('ERR', e && e.stack || e); }
finally { await live.close(); }
