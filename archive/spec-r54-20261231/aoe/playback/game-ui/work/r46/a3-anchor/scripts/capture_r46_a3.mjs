#!/usr/bin/env node
// R46 A3 anchor: READ-ONLY fresh capture of the 5 final statistics tabs from the LIVE default
// playback/game-ui/public (app.js c377afee, 419757 B) through a private read-only server.
// Chain: open / (no query, frame 0) -> seekFrame(9486) -> wait end prompt -> #end-return -> #btnStats
//        -> real clicks on #stats-hotspots button.st-tab (1..5). At every tab record
//        api.getState() (frame, timeMs), api.getEndState(), api.getStatsState() (rows/detail/time),
//        UIFonts.draw rendered texts, and a 1920x1080 screenshot.
// Never writes production files. Chrome = headless=new only, fresh profile under tmp/ (deleted at the end).
// Chrome mutex: workspaces/aoe/playback/game-ui/work/r46/.chrome-lock (mkdir), released in finally.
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
const LOGS = path.join(WORK, 'logs');
for (const d of [SHOTS, RESULTS, TMP, LOGS]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe';
const PUB = path.join(ROOT, 'playback/game-ui/public');
const LOCK = path.join(ROOT, 'playback/game-ui/work/r46/.chrome-lock');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';

const PUB_TOP = fs.readdirSync(PUB).filter((f) => fs.statSync(path.join(PUB, f)).isFile()).sort();
function publicHashes() {
  const out = {};
  for (const f of PUB_TOP) { const b = fs.readFileSync(path.join(PUB, f)); out[f] = { bytes: b.length, sha256: sha256(b) }; }
  return out;
}
const pubBefore = publicHashes();

// ---- Chrome mutex (mkdir) ----
function tryLock() {
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r46-a3-anchor ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); return true; } catch (e) { return false; }
}
const lockWaitStart = Date.now();
let locked = tryLock();
while (!locked && Date.now() - lockWaitStart < 10 * 60 * 1000) {
  let owner = ''; try { owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8').trim(); } catch (e) {}
  console.log('waiting for chrome lock, owner=', owner);
  await sleep(3000);
  locked = tryLock();
}
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('chrome lock acquired', LOCK);

const report = {
  schema: 'aoe-r46-a3-anchor-capture/1',
  generated_at: new Date().toISOString(),
  origin: null,
  chrome: CH,
  viewport: [1920, 1080],
  dpr: 1,
  public_dir: path.relative(ROOT, PUB),
  public_hashes_before: pubBefore,
  steps: [],
  runs: {},
  cleanup: {},
};

async function startPrivateServer() {
  const log = path.join(LOGS, `private-server-${Date.now()}.log`);
  const out = fs.openSync(log, 'w');
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-r46-a3.mjs'), '--port', '0'],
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

async function waitFor(fn, timeout, label, step = 300) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(step);
  }
  throw new Error('timeout ' + label + (le ? ': ' + le.message : ''));
}

const apiRaw = async (L, method, ...a) => JSON.parse(await L.ev(`JSON.stringify(window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')}))`, true));

async function run() {
  const run = { mode: 'noquery-final-frame', url: null, started_at: new Date().toISOString(), tabs: [], shots: [] };
  const L = await launch('a3');
  const api = (method, ...a) => apiRaw(L, method, ...a);
  const settle = async () => { await api('waitAssets', 20000); await sleep(250); };
  try {
    await L.S('Page.navigate', { url: report.origin + '/' });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 120000, 'page ready', 500);
    await sleep(700); await settle(); await sleep(250);
    run.user_agent = await L.ev('navigator.userAgent');
    run.url = await L.ev('location.href');
    run.state_initial = await api('getState');
    run.state_initial_full = JSON.parse(await L.ev(`JSON.stringify({frame:window.__GAME_UI__.state.frame, frameCount:window.__GAME_UI__.state.frameCount, statsOpen:window.__GAME_UI__.state.statsOpen, statsTab:window.__GAME_UI__.state.statsTab, statsLoaded:window.__GAME_UI__.state.statsLoaded, devicePixelRatio:window.devicePixelRatio, inner:[window.innerWidth,window.innerHeight], lang:document.documentElement.lang})`));
    report.steps.push({ step: 'initial-loaded', state: run.state_initial });

    await api('seekFrame', 9486); await sleep(120); await api('apReset'); await sleep(300); await api('cameraReset'); await sleep(300); await settle(); await sleep(350);
    const st9486 = await api('getState');
    run.state_at_final_frame = st9486;
    report.steps.push({ step: 'seekFrame-9486', state: st9486 });
    await waitFor(async () => { const e = await api('getEndState'); return e.open && e.drawn; }, 20000, 'end prompt');
    const endState = await api('getEndState');
    run.end_open_at_final = endState;
    run.timeMs_at_end_prompt = (await api('getState')).timeMs;
    report.steps.push({ step: 'end-prompt-open', end: endState, timeMs: run.timeMs_at_end_prompt });

    // wrap UIFonts.draw to record every text actually painted (original-atlas MSDF path)
    run.wrap = await L.ev(`(()=>{ const U=window.UIFonts; if(!U) return 'noUIFonts'; window.__PL={calls:0, texts:{}, missing:[]}; const orig=U.draw; U.draw=function(ctx,text,x,y,o){ window.__PL.calls++; try { const m=U.missing(String(text)); if(m && m.length) window.__PL.missing.push(String(text)); } catch(e){} window.__PL.texts[String(text)]=(window.__PL.texts[String(text)]||0)+1; return orig.apply(this, arguments); }; return 'wrapped'; })()`);

    await L.ev(`document.querySelector('#end-return').click()`); await sleep(400);
    run.state_after_end_return = await api('getState');
    run.end_after_return = await api('getEndState');
    report.steps.push({ step: 'end-return-clicked', state: run.state_after_end_return, end: run.end_after_return });

    const btn = await L.ev(`(()=>{ const b=document.querySelector('#btnStats'); if(!b) return 'nobtn'; b.click(); return 'clicked'; })()`);
    await waitFor(async () => { const g = await api('getStatsState'); return g.open && g.loaded && !g.loading; }, 30000, 'stats loaded');
    await sleep(350);
    run.btnStats_click = btn;
    await L.ev(`(async()=>{ if(window.__uiFontsReady) { try { await window.__uiFontsReady; } catch(e){} } return 1; })()`, true);

    const slugs = { 1: 'score', 2: 'military', 3: 'economy', 4: 'technology', 5: 'society' };
    for (const tab of [1, 2, 3, 4, 5]) {
      let trigger;
      if (tab === 1) trigger = 'opened-by-btnStats';
      else {
        await L.ev(`(()=>{ window.__PL.calls=0; window.__PL.texts={}; window.__PL.missing=[]; return 1; })()`);
        trigger = await L.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); if(!b) return 'nobtn'; b.click(); return 'click:tab' + window.__GAME_UI__.state.statsTab; })()`);
        await sleep(400);
      }
      const g = await api('getStatsState');
      const st = await api('getState');
      const end = await api('getEndState');
      const pl = JSON.parse(await L.ev('JSON.stringify(window.__PL || {calls:0,texts:{},missing:[]})'));
      const hotspots = JSON.parse(await L.ev(`JSON.stringify([...document.querySelectorAll('#stats-hotspots button.st-tab')].map(b=>({tab:b.dataset.tab,active:b.classList.contains('active')})))`));
      const domState = JSON.parse(await L.ev(`JSON.stringify({frame:window.__GAME_UI__.state.frame, frameCount:window.__GAME_UI__.state.frameCount, statsOpen:window.__GAME_UI__.state.statsOpen, statsTab:window.__GAME_UI__.state.statsTab, statsLoaded:window.__GAME_UI__.state.statsLoaded})`));
      const overlayState = JSON.parse(await L.ev(`(()=>{ const st=n=>{const e=document.querySelector(n); if(!e) return null; const c=getComputedStyle(e); const r=e.getBoundingClientRect(); return {display:c.display, visibility:c.visibility, z:c.zIndex, opacity:c.opacity, hidden:!!e.hidden, w:Math.round(r.width), h:Math.round(r.height)};}; return JSON.stringify({badge:st('#badge'), seekbar:st('#seekbar'), clock:st('#clock'), clockState:st('#clock-state'), frameReadout:st('#t-frame'), statsScreen:st('#stats-screen'), statscanvas:st('#statscanvas'), statsHotspots:st('#stats-hotspots')}); })()`));
      const file = `r46-a3-tab${tab}-f9486-t773272-${slugs[tab]}-1920x1080.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      const entry = {
        tab, name: slugs[tab], trigger,
        state: { frame: st.frame, timeMs: st.timeMs, frameCount: st.frameCount, playing: st.playing },
        domState, overlayState,
        endState: end,
        stats: {
          tab: g.tab, open: g.open, loaded: g.loaded, loading: g.loading, error: g.error ?? null,
          time: g.time, drawMs: g.drawMs ?? null,
          headers: g.headers, tabs: g.tabs ?? null, tabCount: Array.isArray(g.tabs) ? g.tabs.length : null, teamSource: g.teamSource ?? null, note: g.note ?? null,
          rows: g.rows,
          detail: g.detail ? g.detail[tab] : null,
          detailKeys: g.detail ? Object.keys(g.detail) : null,
        },
        hotspotButtons: hotspots,
        paintedTexts: Object.keys(pl.texts).sort(),
        paintedTextCounts: pl.texts,
        paintCalls: pl.calls,
        missingGlyphs: pl.missing,
        shot: { file, ...sh },
      };
      run.tabs.push(entry);
      run.shots.push({ tab, file, ...sh });
      console.log(`[r46-a3] tab${tab} ${slugs[tab]} trigger=${trigger} frame=${st.frame} timeMs=${st.timeMs} statsTime=${g.time} rows=${g.rows?.length} painted=${Object.keys(pl.texts).length} shot=${sh.width}x${sh.height} ${sh.bytes}B sha=${sh.sha256.slice(0, 16)}`);
    }
    run.state_after = await api('getState');
    run.state_after_full = JSON.parse(await L.ev(`JSON.stringify({frame:window.__GAME_UI__.state.frame, statsOpen:window.__GAME_UI__.state.statsOpen, statsTab:window.__GAME_UI__.state.statsTab, statsLoaded:window.__GAME_UI__.state.statsLoaded})`));
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.consoleWarnings = L.rec.consoleWarnings;
    run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed;
    run.requestCount = L.rec.requests.length; run.requests = L.rec.requests;
    run.finished_at = new Date().toISOString();
  }
  return run;
}

const mode = process.argv[2] || 'noquery';
let srv = null;
try {
  srv = await startPrivateServer();
  report.origin = `http://127.0.0.1:${srv.port}`;
  report.private_server = { pid: srv.proc.pid, port: srv.port, log: path.relative(WORK, srv.log) };
  console.log('private server', report.origin, 'pid', srv.proc.pid);
  report.runs.noquery = await run();
  report.run_ok = report.runs.noquery.tabs.length === 5 && report.runs.noquery.shots.length === 5 &&
    report.runs.noquery.consoleErrors.length === 0 && report.runs.noquery.exceptions.length === 0 &&
    report.runs.noquery.shots.every((s) => s.width === 1920 && s.height === 1080);
  report.public_hashes_after = publicHashes();
  report.public_unchanged = JSON.stringify(report.public_hashes_after) === JSON.stringify(pubBefore);
  fs.writeFileSync(path.join(RESULTS, 'capture-r46-a3.json'), JSON.stringify(report, null, 1));
  console.log('wrote results/capture-r46-a3.json ok=', report.run_ok, 'public_unchanged=', report.public_unchanged);
} catch (e) {
  report.error = String(e && e.stack || e);
  fs.writeFileSync(path.join(RESULTS, 'capture-r46-a3-FAILED.json'), JSON.stringify(report, null, 1));
  console.error('CAPTURE FAILED:', e && e.stack || e);
  process.exitCode = 1;
} finally {
  if (srv && srv.proc.exitCode === null) {
    try { srv.proc.kill('SIGTERM'); } catch (e) {}
    const t = Date.now();
    while (srv.proc.exitCode === null && Date.now() - t < 3000) await sleep(100);
    if (srv.proc.exitCode === null) { try { srv.proc.kill('SIGKILL'); } catch (e) {} }
    report.cleanup.server = { pid: srv.proc.pid, exitCode: srv.proc.exitCode, signalCode: srv.proc.signalCode };
  }
  // delete own headless Chrome profile/cache dir (and only that), log size
  const cp = report.runs?.noquery?.chrome;
  if (cp?.profileDir && cp.profileDir.startsWith(TMP + path.sep) && fs.existsSync(cp.profileDir)) {
    const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; };
    const before = du(cp.profileDir);
    let delOk = false, err = null;
    try { fs.rmSync(cp.profileDir, { recursive: true, force: true }); delOk = !fs.existsSync(cp.profileDir); } catch (e) { err = String(e); }
    report.cleanup.profile = { dir: cp.profileDir, bytes_before_delete: before, deleted: delOk, error: err, tmp_empty: fs.readdirSync(TMP).length === 0 };
  }
  try { fs.writeFileSync(path.join(RESULTS, 'capture-r46-a3.json'), JSON.stringify(report, null, 1)); } catch (e) {}
  try { if (fs.existsSync(LOCK)) { const owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (String(process.pid) === owner.match(/pid=(\d+)/)?.[1]) { fs.rmSync(LOCK, { recursive: true, force: true }); console.log('chrome lock released'); } } } catch (e) {}
}
setTimeout(() => process.exit(process.exitCode || 0), 1000);
