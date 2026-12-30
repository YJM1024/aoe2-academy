#!/usr/bin/env node
// R48 speed-merge — restore-switch probe: ?oldsb=1 on the default-on candidate, speed acceptance per URL.
// Per run: samples frame/dataFrame/renders during play, pause-time lag, a screenshot taken WITHOUT pausing at a
// mid-play moment compared with a fresh static draw of the same frame index, frame-request rate, heap, errors.
// Public and candidate are served read-only by the private static server; the candidate overlay swaps app.js only.
import { spawn, execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { compare } from './compare_png.mjs';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const SHOTS = path.join(WORK, 'shots'); const TMP = path.join(WORK, 'tmp'); const RESULTS = path.join(WORK, 'results');
for (const d of [SHOTS, TMP, RESULTS]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe';
const CAND = path.join(WORK, 'cand'); const PUB = path.join(ROOT, 'playback/game-ui/public');
const LOCK = path.join(ROOT, 'playback/game-ui/work/r48/.chrome-lock');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';

function memFree() {
  try {
    const o = execSync('vm_stat', { encoding: 'utf8' });
    const g = (k) => { const m = new RegExp('Pages ' + k + ':\\s+(\\d+)').exec(o); return m ? Number(m[1]) : 0; };
    return { freeMB: Math.round(g('free') * 16384 / 1048576), inactiveMB: Math.round(g('inactive') * 16384 / 1048576), speculativeMB: Math.round(g('speculative') * 16384 / 1048576) };
  } catch (e) { return null; }
}

let locked = false;
for (let i = 0; i < 400; i++) {
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r48-speed-merge ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {}
  await sleep(1500);
}
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('chrome lock acquired', new Date().toISOString(), 'mem', JSON.stringify(memFree()));

async function startSrv(env) {
  const p = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-fastcatch.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv, ...env } });
  let buf = '', port = 0; const t0 = Date.now();
  p.stdout.on('data', (d) => { buf += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(buf); if (m) port = Number(m[1]); });
  p.stderr.on('data', (d) => { buf += d.toString(); });
  while (!port && Date.now() - t0 < 30000) await sleep(200);
  if (!port) throw new Error('server port timeout: ' + buf.slice(0, 500));
  return { p, port, buf: () => buf };
}
const srvPub = await startSrv({});
const srvCand = await startSrv({ SPEEDMAP_PUBLIC: CAND });
console.log('servers public', srvPub.port, 'cand', srvCand.port);
const out = { schema: 'aoe-r48-speed-merge-switches/1', at: new Date().toISOString(), runs: [], freeze: [], memBefore: memFree() };

async function launch() {
  const prof = path.join(TMP, `chrome-fc-${Date.now()}`); fs.mkdirSync(prof, { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env: cleanEnv });
  const wp = chrome.stdio[3], rp = chrome.stdio[4]; let nid = 0; const pending = new Map(); let buf = '';
  const rec = { consoleErrors: [], exceptions: [], httpErrors: [], networkFailed: [] };
  rp.on('data', (d) => {
    buf += d.toString(); let i;
    while ((i = buf.indexOf('\0')) >= 0) {
      let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; }
      buf = buf.slice(i + 1); const p = msg.params || {};
      if (msg.method === 'Runtime.consoleAPICalled' && p.type === 'error') rec.consoleErrors.push((p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 300));
      if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 300));
      if (msg.method === 'Network.responseReceived' && (p.response.status || 0) >= 400) rec.httpErrors.push({ status: p.response.status, url: (p.response.url || '').slice(0, 200) });
      if (msg.method === 'Network.loadingFailed' && !p.canceled) rec.networkFailed.push({ errorText: p.errorText });
      if (msg.id && pending.has(msg.id)) { const q = pending.get(msg.id); pending.delete(msg.id); msg.error ? q.rej(new Error(JSON.stringify(msg.error))) : q.res(msg.result); }
    }
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sessionId) o.sessionId = sessionId; wp.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 60000); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true });
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  const api = async (m, ...a) => JSON.parse(await ev(`JSON.stringify(window.__GAME_UI__.api.${m}(${a.map((x) => JSON.stringify(x)).join(',')}))`, true));
  const st = async () => JSON.parse(await ev(`(()=>{const s=window.__GAME_UI__.api.getState(); return JSON.stringify({t:Math.round(performance.now()),frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,speed:s.speed,renders:s.renders,lastFetchMs:s.lastFetchMs,heap:s.heap&&s.heap.usedJSHeapSize});})()`));
  const interp = async () => JSON.parse(await ev(`JSON.stringify(window.__GAME_UI__.api.getInterpState())`));
  const dom = async () => JSON.parse(await ev(`(()=>{const q=(n)=>document.querySelector(n); return JSON.stringify({clockSpeed:q('#clock-speed')&&q('#clock-speed').textContent,clockMain:q('#clock-main')&&q('#clock-main').textContent,tFrame:q('#t-frame')&&q('#t-frame').textContent,seek:q('#seek')&&q('#seek').value,on:[...document.querySelectorAll('.speed-btn.on')].map(b=>b.dataset.slot),state:q('#clock-state')&&q('#clock-state').textContent});})()`));
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return { file, bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) }; };
  const wf = async (fn, ms, label) => { const s = Date.now(); let le; while (Date.now() - s < ms) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout ' + label + (le ? ' ' + le.message : '')); };
  const close = async () => {
    try { await send('Browser.close'); } catch (e) {}
    const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(600); }
    let bytes = 0; try { const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; }; bytes = du(prof); } catch (e) {}
    let del = false; try { fs.rmSync(prof, { recursive: true, force: true }); del = !fs.existsSync(prof); } catch (e) {}
    return { bytes, deleted: del, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null };
  };
  return { S, ev, api, st, interp, dom, shot, wf, close, rec };
}



const out2 = out;
async function probe(tag, q) {
  const L = await launch(); const r = { tag, query: q };
  try {
    await L.S('Page.navigate', { url: `http://127.0.0.1:${srvCand.port}/${q}` });
    await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(600); await L.api('waitAssets', 20000); await sleep(300);
    r.dom = JSON.parse(await L.ev(`JSON.stringify((()=>{const q=(s)=>document.querySelector(s); const sp=q('#score-panel'); const rr=sp?sp.getBoundingClientRect():null; return {href:location.href, oldsb: window.__OLDSB__, cls: document.documentElement.className, spHidden: sp?sp.hidden:null, spDisplay: sp?getComputedStyle(sp).display:null, spRect: rr?{x:rr.x,y:rr.y,w:rr.width,h:rr.height}:null, scoreRows: document.querySelectorAll('.score-row').length, speedBtns:[...document.querySelectorAll('.speed-btn')].map(b=>b.dataset.slot) };})())`));
    r.speeds = [];
    for (const v of [0.5, 1, 4, 8, 2]) {
      r.speeds.push({ v, got: JSON.parse(await L.ev(`(()=>{ const a=window.__GAME_UI__.api; a.setSpeed(1); a.setSpeed(${v}); const s=a.getState(); return JSON.stringify(s.speed); })()`)) });
    }
    await L.ev(`window.__GAME_UI__.api.setSpeed(1); true`);
    r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
  } catch (e) { r.error = String(e && e.stack || e); }
  finally { r.cleanup_profile = await L.close(); out.runs.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-r48-switches.json'), JSON.stringify(out, null, 1)); }
  console.log('switch probe', tag, JSON.stringify(r.dom || r.error), JSON.stringify(r.speeds || null), JSON.stringify(r.errors || null));
}
try {
  await probe('r48-default', '');
  await probe('r48-oldsb-1', '?oldsb=1');
  await probe('r48-oldsb-1-speedmap0-fastcatch0', '?oldsb=1&speedmap=0&fastcatch=0');
  await probe('r48-oldsb-0', '?oldsb=0');
} catch (e) { out.error = String(e && e.stack || e); console.error('FAILED', out.error); }
finally {
  for (const s of [srvPub, srvCand]) { if (s.p.exitCode === null) { try { s.p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (s.p.exitCode === null) { try { s.p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.memAfter = memFree(); out.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'probe-r48-switches.json'), JSON.stringify(out, null, 1));
  console.log('r48 switches probe done; tmp now:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.error ? 1 : 0), 800);
