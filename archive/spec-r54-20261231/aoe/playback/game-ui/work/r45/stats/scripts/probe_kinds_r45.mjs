#!/usr/bin/env node
// R45 A5 probe: READ-ONLY runtime UIFonts.draw capture for the 5 statistics tabs on R45 snapshot (app.js c377afee). Adapted from work/r29/stats/scripts/probe_kinds_r29.mjs.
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
const SNAP_FILES = fs.readdirSync(SNAPSHOT).filter((f) => fs.statSync(path.join(SNAPSHOT, f)).isFile()).sort();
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
  schema: 'aoe-w3-r27-stats-fresh-promotion-capture/1',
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
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-r45-stats.mjs'), '--port', '0'],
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


// --- R27 A5 probe: wrap window.UIFonts.draw to log every text actually rendered through the original-atlas MSDF path ---
const mode = process.argv[2] || 'probe';
const probe = { schema: 'aoe-r45-stats-kinds-probe/1', generated_at: new Date().toISOString(), origin: null, tabs: {}, errors: [] };
let srv = null;
try {
  srv = await startPrivateServer();
  probe.origin = `http://127.0.0.1:${srv.port}`;
  const L = await launch('kinds');
  try {
    await L.S('Page.navigate', { url: probe.origin + '/?stats=1' });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 120000, 'page ready', 500);
    await waitFor(async () => { const s = JSON.parse(await L.ev(`JSON.stringify({open:window.__GAME_UI__.state.statsOpen, loaded:window.__GAME_UI__.state.statsLoaded})`)); return s.open && s.loaded; }, 90000, 'stats overlay open+loaded', 400);
    await L.ev('(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()', true);
    await sleep(500);
    await L.ev(`(()=>{ const U=window.UIFonts; if(!U) return 'noUIFonts'; window.__PL={calls:0, glyphs:0, texts:{}, missing:[]}; const orig=U.draw; U.draw=function(ctx,text,x,y,o){ window.__PL.calls++; try { const m=U.missing(String(text)); if(m && m.length) window.__PL.missing.push(String(text)); } catch(e){} window.__PL.texts[String(text)] = (window.__PL.texts[String(text)]||0)+1; return orig.apply(this, arguments); }; return 'wrapped'; })()`);
    for (const tab of [1, 2, 3, 4, 5]) {
      await L.ev(`(()=>{ window.__PL.calls=0; window.__PL.texts={}; window.__PL.missing=[]; return 1; })()`);
      await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); b.click(); return window.__GAME_UI__.state.statsTab; })()`);
      await sleep(400);
      const pl = JSON.parse(await L.ev('JSON.stringify(window.__PL)'));
      const st = JSON.parse(await L.ev('JSON.stringify(window.__GAME_UI__.api.getStatsState())'));
      probe.tabs[tab] = {
        drawCalls: pl.calls,
        texts: Object.keys(pl.texts).sort(),
        textCount: Object.keys(pl.texts).length,
        missingGlyphs: pl.missing,
        statsTab: st.tab,
        detailHeaders: st.detail && st.detail[tab] ? st.detail[tab].headers : null,
        detailRowCount: st.detail && st.detail[tab] ? st.detail[tab].rows.length : null,
      };
      console.log(`[kinds] tab${tab} UIFonts.draw calls=${pl.calls} distinct texts=${Object.keys(pl.texts).length} missing=${pl.missing.length}`);
    }
    probe.uiFontsStats = JSON.parse(await L.ev('JSON.stringify((window.UIFonts && window.UIFonts.stats) ? window.UIFonts.stats() : null)'));
    probe.stuifErr = await L.ev('window.__stuifErr===undefined?null:String(window.__stuifErr)');
    probe.consoleErrors = L.rec.consoleErrors; probe.exceptions = L.rec.exceptions;
    probe.httpErrors = L.rec.httpErrors;
  } finally { probe.chrome = await L.close(); }
} catch (e) { probe.error = String(e && e.stack || e); process.exitCode = 1; } finally {
  if (srv && srv.proc.exitCode === null) { try { srv.proc.kill('SIGTERM'); } catch (e) {} }
  fs.writeFileSync(path.join(WORK, 'results', 'kinds-probe.json'), JSON.stringify(probe, null, 1));
  console.log('wrote results/kinds-probe.json', probe.error ? 'ERROR' : 'ok');
}
setTimeout(() => process.exit(process.exitCode || 0), 500);
