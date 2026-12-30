import { launchChrome } from './lib.mjs';
const t0 = Date.now(); const log = (...a) => console.error('[dbg +' + ((Date.now() - t0) / 1000).toFixed(1) + 's]', ...a);
log('launch');
const b = await launchChrome(); log('launched');
try {
  await b.S('Page.navigate', { url: 'http://127.0.0.1:54522/' }); log('navigated');
  for (let i = 0; i < 30; i++) {
    await new Promise(r => setTimeout(r, 2000));
    let s; try { s = await b.ev('JSON.stringify({rs:document.readyState,url:location.href,gui:!!window.__GAME_UI__,step:document.getElementById("load-step")?.textContent,ready:window.__GAME_UI__?.state?.ready,booting:window.__GAME_UI__?.state?.booting,err:window.__GAME_UI__?.state?.error||null,title:document.title})'); } catch (e) { s = 'evErr ' + String(e).slice(0, 200); }
    log(i, s);
    if (s.includes('"ready":true')) break;
  }
  log('exceptions', JSON.stringify(b.exceptions), 'console', JSON.stringify(b.consoleMsgs.slice(0, 10)));
} catch (e) { log('ERR', e && e.stack || e); }
await b.close(); log('closed');
