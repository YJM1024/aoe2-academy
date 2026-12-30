#!/usr/bin/env node
// W1-R25-WTONE perf: in-page microbenchmark of the exact post-pass loop (getImageData 1920x1080 + 3xUint8 LUT + putImageData)
// on the real #map canvas, headless Chrome, same page as candidate. Also reports renderMsAvg from getState after a seek.
// Usage: node perf_probe.mjs <origin> <query> <label>
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const origin = process.argv[2] || 'http://127.0.0.1:54477'; const QUERY = process.argv[3] || 'wtone=lut'; const label = process.argv[4] || 'wtone';
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const spec = JSON.parse(fs.readFileSync(path.join(DIR, 'specs18.json'), 'utf8'))[10]; // hd-11
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const TMP = path.join(DIR, 'tmp-live', 'perf-' + label + '-' + Date.now()); fs.mkdirSync(TMP, { recursive: true });
const profile = path.join(TMP, 'p'); fs.mkdirSync(profile, { recursive: true });
let chrome, ws, sessionId, nextId = 1; const pending = new Map(); const errors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const waitFor = async (fn, timeout, label) => { const t = Date.now(); while (Date.now() - t < timeout) { const v = await Promise.resolve().then(fn).catch(() => null); if (v) return v; await sleep(200); } throw new Error('timeout ' + label); };
try {
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore'] });
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'devtools');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || ''); });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url: origin + '/?' + QUERY }); await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 90000, 'ready');
  await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(500);
  await js(`window.__GAME_UI__.api.seekFrame(${spec.frame})`); await sleep(150);
  await js(`window.__GAME_UI__.api.setManualCamera(${spec.u},${spec.v},${spec.s})`); await sleep(2500);
  // Microbenchmark the EXACT loop body from variants/wtone2.js (incl. near-black guard) on the real #map canvas, in place.
  const bench = await js(`(async()=>{
    const cv = document.querySelector('#map'); const ctx = cv.getContext('2d', { willReadFrequently: true });
    const rnd = new Uint8Array(256); for (let i=0;i<256;i++) rnd[i]=i;
    const run = (guard, reps) => { const ts=[]; for (let k=0;k<reps;k++){ const t0=performance.now(); const im=ctx.getImageData(0,0,1920,1080), d=im.data; if (guard) { for (let i=0;i<d.length;i+=4){ const r0=d[i],g0=d[i+1],b0=d[i+2]; if(r0>10||g0>10||b0>10){ d[i]=rnd[r0]; d[i+1]=rnd[g0]; d[i+2]=rnd[b0]; } } } else { for (let i=0;i<d.length;i+=4){ d[i]=rnd[d[i]]; d[i+1]=rnd[d[i+1]]; d[i+2]=rnd[d[i+2]]; } } ctx.putImageData(im,0,0); ts.push(performance.now()-t0); } ts.sort((a,b)=>a-b); return { n:reps, min:+ts[0].toFixed(2), median:+ts[Math.floor(reps/2)].toFixed(2), max:+ts[reps-1].toFixed(2), values: ts.map(x=>+x.toFixed(1)) }; };
    // warmup one unmeasured pass per variant
    run(true, 1); run(false, 1);
    return { guard10: run(true, 11), noGuard: run(false, 11), canvas: { w: cv.width, h: cv.height }, ua: navigator.userAgent };
  })()`);
  const st = await js('window.__GAME_UI__.api.getState()');
  const out = { at: new Date().toISOString(), label, url: origin + '/?' + QUERY, query: QUERY, bench, state: { renders: st.renders, renderMsAvg: st.renderMsAvg, lastRenderMs: st.lastRenderMs, renderTotalMsAvg: st.renderTotalMsAvg, heap: st.heap }, errors };
  fs.writeFileSync(path.join(DIR, `perf-${label}.json`), JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1));
  try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} process.exit(0);
} catch (e) { console.error('PERF ERROR', e.stack || e); try { chrome?.kill(); } catch (_) {} process.exit(1); }
