#!/usr/bin/env node
// w3-r27-stats-fresh: READ-ONLY fresh capture of the 5 statistics tabs against the R26 promoted default (20d152b9)
// (app.js ccf4f90c..., app.css abc0d7c3..., index a89aaf07...).
// Adapted from work/w3-r15-stats-fresh/scripts/capture_fresh.mjs.
// Differences vs R15:
//   - no shared 54420 production server: a PRIVATE server (private-server.mjs) is spawned on
//     --port 0 and serves the snapshot/ copies of R24 static files; data/ is read-only production data.
//   - extra probes: tab4 technology research% cells, tab6 timeline empty state, styles/layout
//     values, and per-tab stats detail.
// Never writes production files. Chrome = headless=new only, fresh profile under tmp/.
//
// Usage: node capture_fresh.mjs [stats1|noquery|both]
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const SNAPSHOT = path.join(WORK, 'snapshot');
const SHOTS = path.join(WORK, 'shots');
const RESULTS = path.join(WORK, 'results');
const TMP = path.join(WORK, 'tmp');
for (const d of [SHOTS, RESULTS, TMP]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe';
const PUB = path.join(ROOT, 'playback/game-ui/public');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';
const SNAP_FILES = ['app.js', 'app.css', 'index.html', 'ui-fonts.js'];
const snapshotDisk = {};
for (const f of SNAP_FILES) {
  const sp = path.join(SNAPSHOT, f);
  const pp = path.join(PUB, f);
  const sb = fs.readFileSync(sp);
  let same = null;
  try { same = fs.readFileSync(pp).equals(sb); } catch (e) { same = 'missing'; }
  snapshotDisk[f] = { snapshot_bytes: sb.length, snapshot_sha256: sha256(sb), equals_public_at_start: same, mtime: fs.statSync(sp).mtime.toISOString() };
}

const report = {
  schema: 'aoe-r32-stats-default-capture/1',
  generated_at: new Date().toISOString(),
  origin: null,
  chrome: CH,
  viewport: [1920, 1080],
  dpr: 1,
  snapshot_disk: snapshotDisk,
  served: {},
  runs: {},
  cleanup: {},
};

// ---- private server on --port 0 (own process; read-only production data) ----
async function startPrivateServer() {
  const log = path.join(WORK, 'logs', `private-server-${Date.now()}.log`);
  const out = fs.openSync(log, 'w');
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-r32-stats.mjs'), '--port', '0'],
    { cwd: WORK, stdio: ['ignore', out, out], env: cleanEnv });
  let port = 0; const t0 = Date.now();
  while (Date.now() - t0 < 30000) {
    if (srv.exitCode !== null) throw new Error('private server exited ' + srv.exitCode + ' log=' + log);
    try { const s = fs.readFileSync(log, 'utf8'); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(s); if (m) { port = Number(m[1]); break; } } catch (e) {}
    await sleep(200);
  }
  if (!port) throw new Error('private server port timeout log=' + log);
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
  const rec = { consoleErrors: [], exceptions: [], consoleWarnings: [], logEntries: [], networkFailed: [], httpErrors: [], requests: [] };
  rpipe.on('data', (d) => {
    buf += d.toString('utf8'); let i;
    while ((i = buf.indexOf('\0')) >= 0) {
      let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; }
      buf = buf.slice(i + 1);
      const p = msg.params || {};
      if (msg.method === 'Runtime.consoleAPICalled') {
        const text = (p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 500);
        if (p.type === 'error') rec.consoleErrors.push(text);
        else if (p.type === 'warning') rec.consoleWarnings.push(text);
      }
      if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails && p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 600));
      if (msg.method === 'Log.entryAdded') rec.logEntries.push({ level: p.entry.level, text: (p.entry.text || '').slice(0, 300), url: p.entry.url || '' });
      if (msg.method === 'Network.requestWillBeSent') rec.requests.push((p.request && p.request.url || '').slice(0,300));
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
  const shot = async (file) => {
    const s = await S('Page.captureScreenshot', { format: 'png' });
    const b = Buffer.from(s.data, 'base64');
    if (file) fs.writeFileSync(file, b);
    return { bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) };
  };
  const close = async () => {
    try { await send('Browser.close'); } catch (e) {}
    const t = Date.now();
    while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill(); } catch (e) {} await sleep(1000); }
    let alive = chrome.exitCode === null && chrome.signalCode === null;
    if (alive) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(700); }
    alive = chrome.exitCode === null && chrome.signalCode === null;
    return { pid: chrome.pid, exitCode: chrome.exitCode, signalCode: chrome.signalCode, aliveAfterClose: alive, profileDir: prof };
  };
  return { S, ev, shot, close, rec, chrome };
}

async function summarizePage(ev, extra = {}) {
  const raw = await ev(`JSON.stringify((()=>{ const S=window.__GAME_UI__ && window.__GAME_UI__.state || {}; const UF=window.UIFonts||null; let fs=null; try { fs = UF && UF.stats ? UF.stats() : null; } catch(e) { fs = {error:String(e)}; }
    return { href: location.href, ready: S.ready===true, frame: S.frame, frameCount: S.frameCount, preset: S.preset||null, debug: S.debug===undefined?null:S.debug, skin: S.skin||null,
      statsOpen: S.statsOpen===undefined?null:S.statsOpen, statsLoaded: S.statsLoaded===undefined?null:S.statsLoaded, statsTab: S.statsTab===undefined?null:S.statsTab, statsDrawMs: S.statsDrawMs===undefined?null:S.statsDrawMs,
      uiFontsLoaded: UF && UF.isLoaded ? UF.isLoaded() : null, uiFontsStats: fs,
      stuifType: typeof window.__STUIF, stuifErr: window.__stuifErr===undefined?null:window.__stuifErr,
      tabButtons: [...document.querySelectorAll('#stats-hotspots button.st-tab')].map(b=>({tab:b.dataset.tab,active:b.classList.contains('active')})),
      statsScreen: (()=>{ const e=document.querySelector('#stats-screen'); return e?{hidden:e.hidden,visibility:getComputedStyle(e).visibility}:null; })(),
      devicePixelRatio: window.devicePixelRatio, inner:[window.innerWidth, window.innerHeight] }; })())`);
  return { ...JSON.parse(raw), ...extra };
}

async function waitFor(fn, timeout, label, step = 300) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(step);
  }
  throw new Error('timeout ' + label + (le ? ': ' + le.message : ''));
}

// ---------- served asset hashes as seen by the page ----------
async function servedHashes(ev) {
  return JSON.parse(await ev(`(async()=>{ const out={}; for (const p of ['/app.js','/app.css','/index.html','/ui-fonts.js']) { try { const r=await fetch(p,{cache:'no-store'}); const b=await r.arrayBuffer(); const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x=>x.toString(16).padStart(2,'0')).join(''); out[p]={status:r.status, bytes:b.byteLength, sha256:h}; } catch(e) { out[p]={error:String(e)}; } } return JSON.stringify(out); })()`, true));
}

const short = (g) => g ? { tab: g.tab, open: g.open, loaded: g.loaded, loading: g.loading, time: g.time || null, drawMs: g.drawMs ?? null, rows: g.rows ? g.rows.length : null, detailKeys: g.detail ? Object.keys(g.detail) : null, hasDetailForTab: g.detail ? g.detail[tab0(g)] !== undefined : null } : null;
function tab0(g) { return g.tab; }


async function footerInfo(L) {
  const raw = await L.ev(`JSON.stringify((()=>{ const a=window.__GAME_UI__.api; const st=a.getStatsFooterState(); const hs=[...document.querySelectorAll('#stats-hotspots button')].map(b=>({cls:b.className,tab:b.dataset.tab||null,st:b.dataset.st||null,id:b.dataset.id||null,label:b.getAttribute('aria-label'),title:b.title||'',left:b.style.left,top:b.style.top,w:b.style.width,h:b.style.height})); const scr=document.querySelector('#stats-screen'); return {footer:st, hotspots:hs, statsMode:window.__GAME_UI__.state.statsMode||null, screenHidden: scr?scr.hidden:null, canvas: (()=>{ const c=document.querySelector('#statscanvas'); return c?{w:c.width,h:c.height}:null; })() }; })())`);
  return JSON.parse(raw);
}

// ---------- Mode A: official A3 chain /?stats=1 + real tab clicks, tabs 1..5 (+ tab6 probe) ----------
async function runStats1(origin) {
  const run = { mode: 'stats1', url: origin + '/?stats=1', started_at: new Date().toISOString(), tabs: [], shots: [] };
  const L = await launch('stats1');
  try {
    await L.S('Page.navigate', { url: run.url });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 120000, 'page ready', 500);
    await waitFor(async () => { const s = JSON.parse(await L.ev(`JSON.stringify({open:window.__GAME_UI__.state.statsOpen, loaded:window.__GAME_UI__.state.statsLoaded})`)); return s.open && s.loaded; }, 90000, 'stats overlay open+loaded', 400);
    await L.ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
    await sleep(500);
    run.served = await servedHashes(L.ev);
    run.state_at_open = await summarizePage(L.ev);
    run.user_agent = await L.ev('navigator.userAgent');
    const api = (method, ...a) => L.ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
    for (const tab of [1, 2, 3, 4, 5]) {
      const click = await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); if(!b) return 'nobtn'; b.click(); return 'ok:'+window.__GAME_UI__.state.statsTab; })()`);
      await sleep(260);
      const g = await api('getStatsState');
      const gs = g ? { tab: g.tab, open: g.open, loaded: g.loaded, loading: g.loading, time: g.time || null, drawMs: g.drawMs ?? null, rows: g.rows ? g.rows.length : null, detailKeys: g.detail ? Object.keys(g.detail) : null, hasDetailForTab: g.detail ? g.detail[tab] !== undefined : null } : null;
      const file = `r32-stats-stats1-tab${tab}.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      const fi = await footerInfo(L);
      run.tabs.push({ tab, click, stats: gs, detail: g && g.detail && g.detail[tab] ? g.detail[tab] : null, footer: fi.footer, hotspots: fi.hotspots, canvas: fi.canvas });
      run.shots.push({ tab, file, ...sh });
      console.log(`[stats1] tab${tab} click=${click} ${sh.width}x${sh.height} ${sh.bytes}B sha=${sh.sha256.slice(0, 16)} rows=${gs?.rows} drawMs=${gs?.drawMs}`);
    }
    run.state_after = await summarizePage(L.ev);
    // ---- extra probe: tab 6 timeline empty state (no reference; do not fabricate) ----
    try {
      const click6 = await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="6"]'); if(!b) return 'nobtn'; b.click(); return 'ok:'+window.__GAME_UI__.state.statsTab; })()`);
      await sleep(260);
      const g6 = await api('getStatsState');
      const sh6 = await L.shot(path.join(SHOTS, 'r32-stats-stats1-tab6.png'));
      const fi6 = await footerInfo(L);
      run.tab6 = { click: click6, stats: g6 ? { tab: g6.tab, open: g6.open, loaded: g6.loaded, loading: g6.loading, rows: g6.rows ? g6.rows.length : null, note: g6.note } : null, shot: { file: 'r32-stats-stats1-tab6.png', ...sh6 }, footer: fi6.footer, hotspots: fi6.hotspots, canvas: fi6.canvas };
      console.log(`[stats1] tab6 click=${click6} ${sh6.width}x${sh6.height} ${sh6.bytes}B sha=${sh6.sha256.slice(0, 16)}`);
    } catch (e) { run.tab6 = { error: String(e) }; }
    // back to tab 1 for cleanliness
    await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="1"]'); if(b) b.click(); return true; })()`);
    await sleep(120);
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.consoleWarnings = L.rec.consoleWarnings;
    run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed; run.requests = L.rec.requests;
    run.finished_at = new Date().toISOString();
  }
  return run;
}

// ---------- Mode B: R14 run29 chain, no query, visible 统计 button at frame 9486 ----------
async function runNoQuery(origin) {
  const run = { mode: 'noquery', url: origin + '/', started_at: new Date().toISOString(), tabs: [], shots: [] };
  const L = await launch('noquery');
  const api = (method, ...a) => L.ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  const settle = async () => { await api('waitAssets', 20000); await sleep(250); };
  try {
    await L.S('Page.navigate', { url: run.url });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 120000, 'page ready', 500);
    await sleep(700); await settle(); await sleep(250);
    run.served = await servedHashes(L.ev);
    run.state_initial = await summarizePage(L.ev);
    await api('seekFrame', 9486); await sleep(120); await api('apReset'); await sleep(300); await api('cameraReset'); await sleep(300); await settle(); await sleep(350);
    await waitFor(async () => { const e = await api('getEndState'); return e.open && e.drawn; }, 20000, 'end prompt');
    run.end_open_at_9486 = await api('getEndState');
    await L.ev(`document.querySelector('#end-return').click()`); await sleep(400);
    await L.ev(`(()=>{ document.querySelector('#btnStats').click(); return true; })()`);
    await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats loaded');
    await sleep(300);
    for (const tab of [1, 2, 3, 4, 5]) {
      let trigger = 'opened';
      if (tab === 2) trigger = await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="2"]'); if(!b) return 'nobtn'; b.click(); return 'click:'+window.__GAME_UI__.state.statsTab; })()`);
      else if (tab >= 3) { await api('setStatsTab', tab); trigger = 'setStatsTab'; }
      await sleep(300);
      const g = await api('getStatsState');
      const gs = g ? { tab: g.tab, open: g.open, loaded: g.loaded, loading: g.loading, time: g.time || null, rows: g.rows ? g.rows.length : null, detailKeys: g.detail ? Object.keys(g.detail) : null, hasDetailForTab: g.detail ? g.detail[tab] !== undefined : null } : null;
      const file = `r32-stats-noquery-tab${tab}.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      run.tabs.push({ tab, trigger, stats: gs });
      run.shots.push({ tab, file, ...sh });
      console.log(`[noquery] tab${tab} trigger=${trigger} ${sh.width}x${sh.height} ${sh.bytes}B sha=${sh.sha256.slice(0, 16)} rows=${gs?.rows}`);
    }
    run.state_after = await summarizePage(L.ev);
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.consoleWarnings = L.rec.consoleWarnings;
    run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed; run.requests = L.rec.requests;
    run.finished_at = new Date().toISOString();
  }
  return run;
}


// ---------- Mode P: plain default page "/" with no query at all; open stats via api (same as the HUD button) ----------
async function runPlain(origin) {
  const run = { mode: 'plain', url: origin + '/', started_at: new Date().toISOString(), tabs: [], shots: [] };
  const L = await launch('plain');
  const api = (method, ...a) => L.ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  try {
    await L.S('Page.navigate', { url: run.url });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 150000, 'page ready', 500);
    await L.ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
    await sleep(400);
    run.served = await servedHashes(L.ev);
    run.state_initial = await summarizePage(L.ev);
    await api('openStats', 1);
    await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 60000, 'plain stats loaded');
    await sleep(500);
    for (const tab of [1, 2, 3, 4, 5, 6]) {
      const click = await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); if(!b) return 'nobtn'; b.click(); return 'ok:'+window.__GAME_UI__.state.statsTab; })()`);
      await sleep(300);
      const g = await api('getStatsState');
      const gs = g ? { tab: g.tab, open: g.open, loaded: g.loaded, loading: g.loading, time: g.time || null, drawMs: g.drawMs ?? null, rows: g.rows ? g.rows.length : null } : null;
      const file = `r32-stats-plain-tab${tab}.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      const fi = await footerInfo(L);
      run.tabs.push({ tab, click, stats: gs, detail: g && g.detail && g.detail[tab] ? g.detail[tab] : null, footer: fi.footer, hotspots: fi.hotspots, canvas: fi.canvas });
      run.shots.push({ tab, file, ...sh });
      console.log(`[plain] tab${tab} click=${click} ${sh.width}x${sh.height} ${sh.bytes}B sha=${sh.sha256.slice(0, 16)} rows=${gs?.rows}`);
    }
    run.state_after = await summarizePage(L.ev);
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.consoleWarnings = L.rec.consoleWarnings;
    run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed; run.requests = L.rec.requests;
    run.finished_at = new Date().toISOString();
  }
  return run;
}

const mode = process.argv[2] || 'both';
let srv = null;
try {
  srv = await startPrivateServer();
  report.origin = `http://127.0.0.1:${srv.port}`;
  report.private_server = { pid: srv.proc.pid, port: srv.port, log: path.relative(WORK, srv.log) };
  console.log('private server', report.origin, 'pid', srv.proc.pid);
  if (mode === 'stats1' || mode === 'both') report.runs.stats1 = await runStats1(report.origin);
  if (mode === 'plain' || mode === 'both') { await sleep(800); report.runs.plain = await runPlain(report.origin); }
  if (mode === 'noquery' || mode === 'both') {
    await sleep(1200);
    report.runs.noquery = await runNoQuery(report.origin);
  }
  report.ok = Object.entries(report.runs).every(([, r]) => r.shots.length >= 5 && r.consoleErrors.length === 0 && r.exceptions.length === 0 && r.shots.every((s) => s.width === 1920 && s.height === 1080));
  fs.writeFileSync(path.join(RESULTS, `capture-${mode}.json`), JSON.stringify(report, null, 1));
  console.log('wrote', path.join(RESULTS, `capture-${mode}.json`), 'ok=', report.ok);
} catch (e) {
  report.error = String(e && e.stack || e);
  fs.writeFileSync(path.join(RESULTS, `capture-${mode}-FAILED.json`), JSON.stringify(report, null, 1));
  console.error('CAPTURE FAILED:', e && e.stack || e);
  process.exitCode = 1;
} finally {
  if (srv && srv.proc.exitCode === null) {
    try { srv.proc.kill('SIGTERM'); } catch (e) {}
    const t = Date.now();
    while (srv.proc.exitCode === null && Date.now() - t < 3000) await sleep(100);
    if (srv.proc.exitCode === null) { try { srv.proc.kill('SIGKILL'); } catch (e) {} }
    report.cleanup.server = { pid: srv.proc.pid, exitCode: srv.proc.exitCode, signalCode: srv.proc.signalCode };
    try { fs.writeFileSync(path.join(RESULTS, `capture-${mode}.json`), JSON.stringify(report, null, 1)); } catch (e) {}
  }
}
setTimeout(() => process.exit(process.exitCode || 0), 1000);
