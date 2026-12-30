#!/usr/bin/env node
// R25 promotion minimal regression: default no-action first screen of the current production snapshot
// (app.js 564c5600 = R24 + researchPct star fix + mainmenu-default) vs the pre-mainmenu snapshot
// (candidate/ = R24 + star fix only, app.js 712e2ac1). Read-only; private servers on --port 0; own headless Chrome.
// Usage: node firstscreen_promoted.mjs <promoted|candidate>
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const TMP = path.join(WORK, 'tmp');
const OUT = path.join(WORK, 'shots-promoted');
const RES = path.join(WORK, 'results-promoted');
for (const d of [TMP, OUT, RES]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';
const which = ['candidate','r24'].includes(process.argv[2]) ? process.argv[2] : 'promoted';
const server = which === 'promoted' ? 'private-server-promoted.mjs' : (which === 'r24' ? 'private-server.mjs' : 'private-server-candidate.mjs');

const log = path.join(WORK, 'logs', `firstscreen-${which}-${Date.now()}.log`);
const out = fs.openSync(log, 'w');
const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, server), '--port', '0'], { cwd: WORK, stdio: ['ignore', out, out], env: cleanEnv });
let port = 0; const t0 = Date.now();
while (Date.now() - t0 < 30000) {
  if (srv.exitCode !== null) throw new Error('server exited ' + srv.exitCode);
  try { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(fs.readFileSync(log, 'utf8')); if (m) { port = Number(m[1]); break; } } catch (e) {}
  await sleep(200);
}
if (!port) throw new Error('port timeout');
const origin = `http://127.0.0.1:${port}`;

const prof = path.join(TMP, `chrome-prof-firstscreen-${which}-${Date.now()}`);
fs.mkdirSync(prof, { recursive: true });
const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env: cleanEnv });
const wpipe = chrome.stdio[3], rpipe = chrome.stdio[4];
let nid = 0; const pending = new Map(); let buf = '';
const rec = { consoleErrors: [], exceptions: [], consoleWarnings: [], logEntries: [], networkFailed: [], httpErrors: [], requests: [] };
rpipe.on('data', (d) => {
  buf += d.toString('utf8'); let i;
  while ((i = buf.indexOf('\0')) >= 0) {
    let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; }
    buf = buf.slice(i + 1);
    const p = msg.params || {};
    if (msg.method === 'Runtime.consoleAPICalled') { const text = (p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 300); if (p.type === 'error') rec.consoleErrors.push(text); else if (p.type === 'warning') rec.consoleWarnings.push(text); }
    if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails && p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 400));
    if (msg.method === 'Log.entryAdded') rec.logEntries.push({ level: p.entry.level, text: (p.entry.text || '').slice(0, 200), url: p.entry.url || '' });
    if (msg.method === 'Network.requestWillBeSent') rec.requests.push((p.request && p.request.url || '').slice(0, 200));
    if (msg.method === 'Network.responseReceived') { const r = p.response || {}; if ((r.status || 0) >= 400) rec.httpErrors.push({ status: r.status, url: r.url }); }
    if (msg.method === 'Network.loadingFailed') rec.networkFailed.push({ errorText: p.errorText, canceled: !!p.canceled, type: p.type });
    if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); }
  }
});
const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sessionId) o.sessionId = sessionId; wpipe.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 60000); });
const report = { schema: 'aoe-w3-r25-firstscreen/1', generated_at: new Date().toISOString(), variant: which, origin, log: path.relative(WORK, log) };
try {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true });
  await S('Runtime.enable'); await S('Log.enable');
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  await S('Page.navigate', { url: origin + '/' });
  let ready = false; const tr = Date.now();
  while (Date.now() - tr < 90000) { try { ready = await ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'); } catch (e) {} if (ready) break; await sleep(400); }
  if (!ready) throw new Error('not ready');
  await ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } try { if (window.__GAME_UI__.api.waitAssets) await window.__GAME_UI__.api.waitAssets(20000); } catch(e){} return 1; })()', true);
  await sleep(700);
  report.served = JSON.parse(await ev(`(async()=>{ const out={}; for (const p of ['/app.js','/app.css','/index.html','/ui-fonts.js']) { const r=await fetch(p,{cache:'no-store'}); const b=await r.arrayBuffer(); out[p]={status:r.status, bytes:b.byteLength, sha256:[...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x=>x.toString(16).padStart(2,'0')).join('')}; } return JSON.stringify(out); })()`, true));
  report.state = JSON.parse(await ev(`JSON.stringify((()=>{ const S=window.__GAME_UI__.state; const mm=document.querySelector('#mainmenu'); const mo=document.querySelector('#menu-open'); const UF=window.UIFonts||null; return { href: location.href, ready:S.ready===true, frame:S.frame, frameCount:S.frameCount, preset:S.preset, playing:S.playing, speed:S.speed, mmOpen: S.mmOpen===undefined?null:S.mmOpen, statsOpen:S.statsOpen, endOpen:S.endOpen, mainmenuHidden: mm?mm.hidden:null, mainmenuDisplay: mm?getComputedStyle(mm).display:null, menuOpenEl: mo?{tag:mo.tagName, id:mo.id, title:mo.title}:null, uiFontsLoaded: UF&&UF.isLoaded?UF.isLoaded():null, uiFonts: UF&&UF.stats?UF.stats():null, apiKeys: Object.keys(window.__GAME_UI__.api||{}), mmState: typeof window.__GAME_UI__.api.getMainMenu==='function'? window.__GAME_UI__.api.getMainMenu():null }; })())`));
  const s = await S('Page.captureScreenshot', { format: 'png' });
  const b = Buffer.from(s.data, 'base64');
  const file = `firstscreen-${which}.png`;
  fs.writeFileSync(path.join(OUT, file), b);
  report.shot = { file, bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) };
  const mainmenuReqs = rec.requests.filter((u) => /mainmenu|mmcanvas/.test(u));
  report.requests = { total: rec.requests.length, mainmenu: mainmenuReqs };
  // optional: open the menu via Esc to confirm the new feature is armed (only for promoted variant)
  if (which === 'promoted') {
    await S('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27, nativeVirtualKeyCode: 27 });
    await S('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27, nativeVirtualKeyCode: 27 });
    await sleep(1800);
    report.afterEsc = JSON.parse(await ev(`JSON.stringify((()=>{ const S=window.__GAME_UI__.state; const mm=document.querySelector('#mainmenu'); const api=window.__GAME_UI__.api; return { mmOpen: S.mmOpen===undefined?null:S.mmOpen, mainmenuHidden: mm?mm.hidden:null, mmState: typeof api.getMainMenu==='function'?api.getMainMenu():null, frame:S.frame, playing:S.playing }; })())`));
    report.requests.mainmenuOnEsc = rec.requests.filter((u) => /mainmenu|mmcanvas/.test(u));
    // Esc again should close it back to the same screen
    await S('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27, nativeVirtualKeyCode: 27 });
    await S('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27, nativeVirtualKeyCode: 27 });
    await sleep(600);
    report.afterEscClose = JSON.parse(await ev(`JSON.stringify((()=>{ const S=window.__GAME_UI__.state; const mm=document.querySelector('#mainmenu'); return { mmOpen: S.mmOpen===undefined?null:S.mmOpen, mainmenuHidden: mm?mm.hidden:null }; })())`));
  }
  report.ok = report.state.ready === true && report.state.frame === 0 && rec.consoleErrors.length === 0 && rec.exceptions.length === 0;
} catch (e) {
  report.error = String(e && e.stack || e); report.ok = false;
} finally {
  report.consoleErrors = rec.consoleErrors; report.exceptions = rec.exceptions; report.consoleWarnings = rec.consoleWarnings;
  report.logEntries = rec.logEntries; report.httpErrors = rec.httpErrors; report.networkFailed = rec.networkFailed;
  try { await send('Browser.close'); } catch (e) {}
  const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150);
  if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(500); }
  report.chrome = { pid: chrome.pid, exitCode: chrome.exitCode, signalCode: chrome.signalCode, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null };
  try { srv.kill('SIGTERM'); } catch (e) {}
  const ts = Date.now(); while (srv.exitCode === null && Date.now() - ts < 3000) await sleep(100);
  if (srv.exitCode === null) { try { srv.kill('SIGKILL'); } catch (e) {} }
  report.server = { pid: srv.pid, exitCode: srv.exitCode };
  try { fs.rmSync(prof, { recursive: true, force: true }); } catch (e) {}
  fs.writeFileSync(path.join(RES, `firstscreen-${which}.json`), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ variant: which, ok: report.ok, state: report.state, shot: report.shot, afterEsc: report.afterEsc && { mmOpen: report.afterEsc.mmOpen, hidden: report.afterEsc.mainmenuHidden }, afterEscClose: report.afterEscClose, errs: { consoleErrors: report.consoleErrors, exceptions: report.exceptions, httpErrors: report.httpErrors }, mainmenuReqs: report.requests && report.requests.mainmenu, chrome: report.chrome, server: report.server }, null, 1));
}
setTimeout(() => process.exit(0), 500);
