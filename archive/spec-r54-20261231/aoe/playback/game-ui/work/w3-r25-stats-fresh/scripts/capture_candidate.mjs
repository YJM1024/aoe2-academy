#!/usr/bin/env node
// w3-r25-stats-fresh OPT-IN candidate probe: candidate/app.js = R24 + one-line change
// (researchPct column pushed with mode null so the max value 73 at P4 gets no star, matching reference 07).
// Uses its own private server (private-server-candidate.mjs, PUBLIC=candidate/) and fresh headless Chrome.
// Captures tabs 1..5 screenshots, tab4 detail cells/stars, errors. Never touches production.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const SHOTS = path.join(WORK, 'shots');
const RESULTS = path.join(WORK, 'results');
const TMP = path.join(WORK, 'tmp');
for (const d of [SHOTS, RESULTS, TMP]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';

const report = { schema: 'aoe-w3-r25-stats-fresh-candidate/1', generated_at: new Date().toISOString(), runs: {} };

async function startPrivateServer() {
  const log = path.join(WORK, 'logs', `private-server-candidate-${Date.now()}.log`);
  const out = fs.openSync(log, 'w');
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-candidate.mjs'), '--port', '0'],
    { cwd: WORK, stdio: ['ignore', out, out], env: cleanEnv });
  let port = 0; const t0 = Date.now();
  while (Date.now() - t0 < 30000) {
    if (srv.exitCode !== null) throw new Error('server exited ' + srv.exitCode);
    try { const s = fs.readFileSync(log, 'utf8'); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(s); if (m) { port = Number(m[1]); break; } } catch (e) {}
    await sleep(200);
  }
  if (!port) throw new Error('port timeout ' + log);
  return { proc: srv, port, log };
}

async function launch(tag) {
  const prof = path.join(TMP, `chrome-prof-${tag}-${Date.now()}`);
  fs.mkdirSync(prof, { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run',
    '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'],
    { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env: cleanEnv });
  const wpipe = chrome.stdio[3], rpipe = chrome.stdio[4];
  let nid = 0; const pending = new Map(); let buf = '';
  const rec = { consoleErrors: [], exceptions: [], logEntries: [], httpErrors: [], networkFailed: [] };
  rpipe.on('data', (d) => {
    buf += d.toString('utf8'); let i;
    while ((i = buf.indexOf('\0')) >= 0) {
      let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; }
      buf = buf.slice(i + 1);
      const p = msg.params || {};
      if (msg.method === 'Runtime.consoleAPICalled') { if (p.type === 'error') rec.consoleErrors.push((p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 400)); }
      if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails && p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 600));
      if (msg.method === 'Log.entryAdded') rec.logEntries.push({ level: p.entry.level, text: (p.entry.text || '').slice(0, 250), url: p.entry.url || '' });
      if (msg.method === 'Network.responseReceived') { const r = p.response || {}; if ((r.status || 0) >= 400) rec.httpErrors.push({ status: r.status, url: (r.url || '').slice(0, 300) }); }
      if (msg.method === 'Network.loadingFailed') rec.networkFailed.push({ errorText: p.errorText, canceled: !!p.canceled, type: p.type });
      if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); }
    }
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const id = ++nid; pending.set(id, { res, rej });
    const o = { id, method, params }; if (sessionId) o.sessionId = sessionId;
    wpipe.write(JSON.stringify(o) + '\0');
    setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 60000);
  });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true });
  await S('Runtime.enable'); await S('Log.enable');
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => {
    const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise });
    if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  };
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (file) fs.writeFileSync(file, b); return { bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) }; };
  const close = async () => { try { await send('Browser.close'); } catch (e) {} const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(500); } return { pid: chrome.pid, exitCode: chrome.exitCode, signalCode: chrome.signalCode, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null }; };
  return { S, ev, shot, close, rec, chrome };
}
async function waitFor(fn, timeout, label, step = 300) { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(step); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }

let srv = null;
try {
  srv = await startPrivateServer();
  const origin = `http://127.0.0.1:${srv.port}`;
  report.origin = origin; report.private_server = { pid: srv.proc.pid, port: srv.port };
  const L = await launch('cand');
  const run = { mode: 'candidate' };
  try {
    await L.S('Page.navigate', { url: origin + '/?stats=1' });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 120000, 'page ready', 500);
    await waitFor(async () => { const s = JSON.parse(await L.ev(`JSON.stringify({open:window.__GAME_UI__.state.statsOpen, loaded:window.__GAME_UI__.state.statsLoaded})`)); return s.open && s.loaded; }, 90000, 'stats overlay', 400);
    await L.ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
    await sleep(500);
    run.served = JSON.parse(await L.ev(`(async()=>{ const out={}; for (const p of ['/app.js','/app.css','/index.html']) { const r=await fetch(p,{cache:'no-store'}); const b=await r.arrayBuffer(); out[p]={status:r.status,bytes:b.byteLength,sha256:[...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x=>x.toString(16).padStart(2,'0')).join('')}; } return JSON.stringify(out); })()`, true));
    const api = (method, ...a) => L.ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
    run.tabs = [];
    for (const tab of [1, 2, 3, 4, 5]) {
      await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); if(!b) return 'nobtn'; b.click(); return 'ok'; })()`);
      await sleep(260);
      const g = await api('getStatsState');
      const file = `candidate-stats1-tab${tab}.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      run.tabs.push({ tab, shot: { file, ...sh }, detail: g && g.detail && g.detail[tab] ? g.detail[tab] : null, drawMs: g.drawMs });
      console.log(`[candidate] tab${tab} ${sh.width}x${sh.height} ${sh.bytes}B sha=${sh.sha256.slice(0, 16)} drawMs=${g.drawMs}`);
    }
    run.tab4 = run.tabs[3].detail;
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed;
    run.finished_at = new Date().toISOString();
  }
  report.runs.candidate = run;
  // tab4 research% rows+stars summary
  report.tab4_research = run.tab4 ? run.tab4.rows.map((r) => ({ k: r.k, count: r.cells[4], pct: r.cells[5], stars: r.stars })) : null;
  fs.writeFileSync(path.join(RESULTS, 'capture-candidate.json'), JSON.stringify(report, null, 1));
  console.log('tab4 stars:', JSON.stringify(report.tab4_research && report.tab4_research.map((r) => r.stars)));
} finally {
  if (srv && srv.proc.exitCode === null) { try { srv.proc.kill('SIGTERM'); } catch (e) {} await sleep(500); if (srv.proc.exitCode === null) { try { srv.proc.kill('SIGKILL'); } catch (e) {} } report.cleanup = { server: { pid: srv.proc.pid, exitCode: srv.proc.exitCode } }; try { fs.writeFileSync(path.join(RESULTS, 'capture-candidate.json'), JSON.stringify(report, null, 1)); } catch (e) {} }
}
setTimeout(() => process.exit(process.exitCode || 0), 800);
