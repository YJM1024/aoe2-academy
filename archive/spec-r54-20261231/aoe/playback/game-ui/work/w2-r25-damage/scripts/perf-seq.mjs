#!/usr/bin/env node
// R25 exploratory sequential-playback timing: seek consecutive frames, collect ST.lastRenderMs/lastRenderTotalMs,
// damage cache build/hit counters, and probe-side (non-invasive, monkeypatched in page) getImageData/putImageData timings.
// Usage: node perf-seq.mjs <origin> "<query>" <fromFrame> <toFrame> <out.json>
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url))); const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const origin = process.argv[2], query = process.argv[3] || '', from = +process.argv[4], to = +process.argv[5], outFile = process.argv[6] || path.join(DIR, 'perf-seq.json');
const u = 175.12308964610838, v = -6.860575523767734, s = 1.1824565147198172;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = path.join(TMP, 'perfseq-profile-' + Date.now()); fs.mkdirSync(profile, { recursive: true });
const chrome = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
chrome.stderr.on('data', () => {});
let dev = null; for (let i = 0; i < 100 && !dev; i++) { await sleep(200); const f = path.join(profile, 'DevToolsActivePort'); if (fs.existsSync(f)) { const l = fs.readFileSync(f, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
const ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
let nid = 0; const pending = new Map(); let errors = [];
ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); return; } if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push((m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 200)); });
let sessionId = null;
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
const url = origin + '/?' + query;
await cdp('Page.navigate', { url });
const t0 = Date.now(); let st = null;
while (Date.now() - t0 < 120000) { st = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (st && st.ready) break; await sleep(200); }
if (!st || !st.ready) throw new Error('not ready');
await js('window.__GAME_UI__.api.waitAssets(15000)');
// probe-side monotonic instrumentation of the canvas readback/copy calls used by the damage cache
await js(`(()=>{ const P = window.__perf = { getMs:0, getN:0, putMs:0, putN:0, drawMs:0, drawN:0 };
  const proto = CanvasRenderingContext2D.prototype; const g = proto.getImageData, p = proto.putImageData, d = proto.drawImage;
  proto.getImageData = function(...a){ const t=performance.now(); const r=g.apply(this,a); P.getMs += performance.now()-t; P.getN++; return r; };
  proto.putImageData = function(...a){ const t=performance.now(); const r=p.apply(this,a); P.putMs += performance.now()-t; P.putN++; return r; };
  proto.drawImage = function(...a){ const t=performance.now(); const r=d.apply(this,a); P.drawMs += performance.now()-t; P.drawN++; return r; };
  return true; })()`);
const samples = [];
for (let f = from; f <= to; f++) {
  const before = await js('({r:window.__GAME_UI__.state.renders, built:window.__GAME_UI__.state.dmgBuilt||0, applied:window.__GAME_UI__.state.dmgApplied||0, hit:window.__GAME_UI__.state.dmgCacheHits||0, P:JSON.parse(JSON.stringify(window.__perf))})');
  await js(`window.__GAME_UI__.api.seekFrame(${f})`);
  await js(`window.__GAME_UI__.api.setManualCamera(${u},${v},${s})`);
  // wait until a render happens after seek (renders counter advances) and state settles
  let a = null; const tt = Date.now();
  while (Date.now() - tt < 8000) { a = await js('({r:window.__GAME_UI__.state.renders, built:window.__GAME_UI__.state.dmgBuilt||0, applied:window.__GAME_UI__.state.dmgApplied||0, hit:window.__GAME_UI__.state.dmgCacheHits||0, last:window.__GAME_UI__.state.lastRenderMs, total:window.__GAME_UI__.state.lastRenderTotalMs, frame:window.__GAME_UI__.state.frame, P:JSON.parse(JSON.stringify(window.__perf))})'); if (a.r > before.r) break; await sleep(50); }
  await sleep(260);
  const c = await js('({r:window.__GAME_UI__.state.renders, built:window.__GAME_UI__.state.dmgBuilt||0, applied:window.__GAME_UI__.state.dmgApplied||0, hit:window.__GAME_UI__.state.dmgCacheHits||0, last:window.__GAME_UI__.state.lastRenderMs, total:window.__GAME_UI__.state.lastRenderTotalMs, frame:window.__GAME_UI__.state.frame, P:JSON.parse(JSON.stringify(window.__perf))})');
  const rec = { frame: f, renders: c.r - before.r, lastRenderMs: c.last, lastRenderTotalMs: c.total, builtDelta: c.built - before.built, hitDelta: c.hit - before.hit, appliedDelta: c.applied - before.applied,
    getMs: +(c.P.getMs - before.P.getMs).toFixed(2), getN: c.P.getN - before.P.getN, putMs: +(c.P.putMs - before.P.putMs).toFixed(2), putN: c.P.putN - before.P.putN, drawMs: +(c.P.drawMs - before.P.drawMs).toFixed(2), drawN: c.P.drawN - before.P.drawN, reachedFrame: c.frame };
  samples.push(rec); console.log('SEQ', JSON.stringify(rec));
}
fs.writeFileSync(outFile, JSON.stringify({ at: new Date().toISOString(), url, from, to, errors: errors.slice(), samples }, null, 1));
try { await Promise.race([cdp('Browser.close'), sleep(1200)]); } catch (_) {}
process.exit(0);
