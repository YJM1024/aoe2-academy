#!/usr/bin/env node
// R47 speedmap gate — page-level capture (headless only).
// Serves the R46 candidate snapshot (cand/app.js + cand/index.html, copied under this line) read-only from a private
// server over the live public dir, and the live public dir as baseline. Everything is observation via window.__GAME_UI__ +
// DOM + CDP screenshots. Never writes production files.
// Chrome mutex: playback/game-ui/work/r47/.chrome-lock (mkdir, owner file), released in finally.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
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
const CAND = path.join(WORK, 'cand');
const LOCK = path.join(ROOT, 'playback/game-ui/work/r47/.chrome-lock');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env };
for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k];
cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';

const PUB_TOP = fs.readdirSync(PUB).filter((f) => fs.statSync(path.join(PUB, f)).isFile()).sort();
function dirHashes(dir) {
  const out = {};
  for (const f of fs.readdirSync(dir).filter((x) => fs.statSync(path.join(dir, x)).isFile()).sort()) {
    const b = fs.readFileSync(path.join(dir, f)); out[f] = { bytes: b.length, sha256: sha256(b) };
  }
  return out;
}
const pubBefore = dirHashes(PUB);
const candBefore = dirHashes(CAND);

// ---- Chrome mutex (mkdir) ----
function tryLock() {
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r47-speedmap-gate ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); return true; } catch (e) { return false; }
}
const lockWaitStart = Date.now();
let locked = tryLock();
while (!locked && Date.now() - lockWaitStart < 12 * 60 * 1000) {
  let owner = ''; try { owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8').trim(); } catch (e) {}
  console.log('waiting for chrome lock, owner=', owner);
  await sleep(3000);
  locked = tryLock();
}
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('chrome lock acquired', LOCK);
const mem0 = { freeMemMB: Math.round(os.freemem() / 1048576), totalMemMB: Math.round(os.totalmem() / 1048576) };
console.log('mem at start', JSON.stringify(mem0));

const report = {
  schema: 'aoe-r47-speedmap-gate-capture/1',
  generated_at: new Date().toISOString(),
  chrome: CH,
  viewport: [1920, 1080], dpr: 1,
  memAtStart: mem0,
  public_hashes_before: pubBefore,
  cand_hashes_before: candBefore,
  scenarios: {},
  cleanup: {},
};

async function startServer(tag, envExtra) {
  const log = path.join(LOGS, `private-server-${tag}-${Date.now()}.log`);
  const out = fs.openSync(log, 'w');
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-speedmap.mjs'), '--port', '0'],
    { cwd: WORK, stdio: ['ignore', out, out], env: { ...cleanEnv, ...envExtra } });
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
      if (msg.method === 'Network.requestWillBeSent') rec.requests.push((p.request && p.request.url || '').slice(0, 300));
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
  const evj = async (expression, awaitPromise = false) => JSON.parse(await ev(expression, awaitPromise));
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
  return { S, ev, evj, shot, close, rec, chrome };
}

async function waitFor(fn, timeout, label, step = 250) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(step);
  }
  throw new Error('timeout ' + label + (le ? ': ' + le.message : ''));
}

const STATEFIELDS = '{ready:s.ready,frame:s.frame,timeMs:s.timeMs,frameCount:s.frameCount,playing:s.playing,speed:s.speed,rows:s.rows,dataFrame:s.dataFrame,renders:s.renders,renderMsAvg:s.renderMsAvg,lastRenderMs:s.lastRenderMs,renderMsTotal:s.renderMsTotal,renderTotalMs:s.renderTotalMs,renderTotalMsAvg:s.renderTotalMsAvg,minimapMs:s.minimapMs,lastMinimapMs:s.lastMinimapMs,lastFetchMs:s.lastFetchMs,errors:s.errors,heap:s.heap&&{usedMB:Math.round(s.heap.usedJSHeapSize/1048576),totalMB:Math.round(s.heap.totalJSHeapSize/1048576)}}';
const stateExpr = (awaitPromise = false) => `(()=>{const s=window.__GAME_UI__.api.getState();return JSON.stringify(${STATEFIELDS});})()`;
const domExpr = `(()=>{const q=(n)=>document.querySelector(n); const btns=[...document.querySelectorAll('.speed-btn')].map(b=>({slot:b.dataset.slot,dataSpeed:b.dataset.speed===undefined?null:b.dataset.speed,on:b.classList.contains('on'),speed:window.__GAME_UI__?undefined:undefined})); const grp=[...document.querySelectorAll('#speed-group button')].map(b=>({dataSpeed:b.dataset.speed,on:b.classList.contains('on')})); const es=q('#end-screen'); return JSON.stringify({clockSpeed:q('#clock-speed')&&q('#clock-speed').textContent,clockMain:q('#clock-main')&&q('#clock-main').textContent,clockFrame:q('#clock-frame')&&q('#clock-frame').textContent,clockTotal:q('#clock-total')&&q('#clock-total').textContent,clockState:q('#clock-state')&&q('#clock-state').textContent,clockState2:q('#clock-state2')&&q('#clock-state2').textContent,tFrame:q('#t-frame')&&q('#t-frame').textContent,tTime:q('#t-time')&&q('#t-time').textContent,seekValue:q('#seek')&&q('#seek').value,seekMax:q('#seek')&&q('#seek').max,seekbarShown:!!(q('#seekbar')&&q('#seekbar').offsetParent),btnPlayIcon:q('#play-icon')&&q('#play-icon').getAttribute('src'),endScreenHidden:es?es.hidden:null,stageClass:q('#stage')&&q('#stage').className,buttons:btns,debugGroup:grp,url:location.href,hidden:q('#fatal')?q('#fatal').hidden:null});})()`;

// ---------------------------------------------------------------------------
let srvCand = null, srvPub = null;
const results = report.scenarios;

async function scenario(def) {
  const { name, base, query, perf = false, speeds = [], endSpeeds = [], pauseChecks = [], clickMatrix = true, shots = [0, 1200, 5000] } = def;
  const origin = base === 'cand' ? `http://127.0.0.1:${srvCand.port}` : `http://127.0.0.1:${srvPub.port}`;
  const url = origin + '/' + query;
  console.log('\n=== scenario', name, url);
  const run = { name, base, query, url, started_at: new Date().toISOString(), shots: {} };
  const L = await launch(name);
  const api = async (method, ...a) => JSON.parse(await L.ev(`JSON.stringify(window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')}))`, true));
  const st = async () => JSON.parse(await L.ev(stateExpr()));
  const dom = async () => JSON.parse(await L.ev(domExpr));
  try {
    await L.S('Page.navigate', { url });
    await waitFor(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true)'), 150000, 'page ready', 500);
    await sleep(700); await api('waitAssets', 20000); await sleep(300);
    run.userAgent = await L.ev('navigator.userAgent');
    run.href = await L.ev('location.href');
    run.appScripts = await L.ev(`JSON.stringify([...document.scripts].map(s=>s.src).filter(Boolean))`);
    run.blockStats = JSON.parse(await L.ev('JSON.stringify({dom:document.querySelectorAll("*").length, speedBtns:document.querySelectorAll(".speed-btn").length})'));
    run.state_initial = await st();
    run.dom_initial = await dom();
    console.log(' loaded frame', run.state_initial.frame, 'loadMs', run.state_initial.ready, 'speed', run.state_initial.speed);

    // ---- speed control matrix: real clicks on the 4 visible .speed-btn + debug group + API setSpeed values ----
    if (clickMatrix) {
      run.clickMatrix = { visible: {}, debugGroup: {}, api: [] };
      for (const slot of ['slow', 'normal', 'fast', 'faster']) {
        const r = JSON.parse(await L.ev(`(()=>{const b=document.querySelector('.speed-btn[data-slot="${slot}"]'); if(!b) return JSON.stringify({err:'missing'}); b.click(); const s=window.__GAME_UI__.api.getState(); return JSON.stringify({speed:s.speed, on:[...document.querySelectorAll('.speed-btn.on')].map(x=>x.dataset.slot), clock:document.querySelector('#clock-speed').textContent});})()`));
        run.clickMatrix.visible[slot] = r;
        console.log('  click', slot, '->', JSON.stringify(r));
      }
      for (const ds of ['0.5', '1', '2', '4', '8']) {
        const r = JSON.parse(await L.ev(`(()=>{const b=document.querySelector('#speed-group button[data-speed="${ds}"]'); b.click(); const s=window.__GAME_UI__.api.getState(); return JSON.stringify({speed:s.speed, on:[...document.querySelectorAll('#speed-group button.on')].map(x=>x.dataset.speed)});})()`));
        run.clickMatrix.debugGroup[ds] = r;
      }
      // reset to normal (click normal visible button)
      await L.ev(`document.querySelector('.speed-btn[data-slot="normal"]').click()`);
      for (const v of [0.5, 1, 2, 3, 4, 8, 16, 0.25, 1.5, 0, -8, '4', '0.5', 'abc', null]) {
        const r = JSON.parse(await L.ev(`(()=>{const before=window.__GAME_UI__.api.getState().speed; const s=window.__GAME_UI__.api.setSpeed(${JSON.stringify(v)}); return JSON.stringify({before, after:s.speed, on:[...document.querySelectorAll('.speed-btn.on')].map(x=>x.dataset.slot)});})()`));
        run.clickMatrix.api.push({ v, ...r });
        await L.ev(`window.__GAME_UI__.api.setSpeed(1)`);
      }
      run.flagEval = await L.ev(`(function(){ try { return JSON.stringify({ SPEEDMAP: (typeof SPEEDMAP==='undefined')?null:SPEEDMAP, SPEEDFIT: (typeof SPEEDFIT==='undefined')?null:SPEEDFIT, allowed: (function(){ const out=[]; for (const v of [0.5,1,2,4,8,16]) { window.__GAME_UI__.api.setSpeed(1); window.__GAME_UI__.api.setSpeed(v); if (window.__GAME_UI__.api.getState().speed===v) out.push(v); } window.__GAME_UI__.api.setSpeed(1); return out; })() }); } catch(e) { return JSON.stringify({err:String(e)}); } })()`);
      console.log('  flagEval', run.flagEval);
    }

    // ---- paused screenshots ----
    for (const f of shots) {
      await api('seekFrame', f);
      await waitFor(async () => { const s = await st(); return s.frame === f && s.dataFrame === f; }, 30000, 'seek data ' + f);
      await api('waitAssets', 20000); await sleep(800);
      const file = `${name}-f${f}-paused-1920x1080.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      const s = await st(); const d = await dom();
      run.shots['paused_f' + f] = { file, ...sh, state: { frame: s.frame, timeMs: s.timeMs, dataFrame: s.dataFrame, rows: s.rows, speed: s.speed, playing: s.playing }, dom: { clockSpeed: d.clockSpeed, clockMain: d.clockMain, tFrame: d.tFrame, tTime: d.tTime, seekValue: d.seekValue, clockState: d.clockState } };
      console.log('  shot paused f' + f, sh.width + 'x' + sh.height, sh.bytes + 'B', sh.sha256.slice(0, 16), 't=' + s.timeMs, 'speed=' + s.speed);
    }

    // ---- performance window: 1x, timeline frame 1000, 12 s ----
    if (perf) {
      await L.ev(`(()=>{ window.__SM_RAF=[]; window.__SM_ON=false; const orig=window.requestAnimationFrame; window.requestAnimationFrame=function(cb){ return orig.call(window, function(t){ if(window.__SM_ON){ try{ const s=window.__GAME_UI__.state; window.__SM_RAF.push({t:t, playing:!!s.playing, frame:s.frame}); }catch(e){} } return cb(t); }); }; return true; })()`);
      await api('seekFrame', 1000);
      await waitFor(async () => { const s = await st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'perf seek data');
      await api('waitAssets', 20000); await sleep(700);
      const pre = await st();
      const startInfo = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); window.__SM_ON=true; window.__GAME_UI__.api.play(); return JSON.stringify({t, playing:window.__GAME_UI__.api.getState().playing}); })()`));
      const tPlay = Date.now();
      await sleep(12000);
      const stopInfo = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); window.__SM_ON=false; const s=window.__GAME_UI__.api.pause(); const a=window.__GAME_UI__.api.getState(); return JSON.stringify({t, playingAfter:a.playing, state:{frame:a.frame,timeMs:a.timeMs,dataFrame:a.dataFrame,renders:a.renders,renderTotalMs:a.renderTotalMs,renderMsTotal:a.renderMsTotal,minimapMs:a.minimapMs,lastRenderMs:a.lastRenderMs,lastRenderTotalMs:a.lastRenderTotalMs}}); })()`));
      await sleep(900);
      const post = await st();
      const raf = JSON.parse(await L.ev('JSON.stringify(window.__SM_RAF.slice(-4000))'));
      const domAfter = await dom();
      const inWin = raf.filter((x) => x.t >= startInfo.t && x.t <= stopInfo.t);
      const iv = []; for (let i = 1; i < inWin.length; i++) iv.push(inWin[i].t - inWin[i - 1].t);
      // rAF timestamp is identical for all callbacks in one frame -> dedupe to measure real frame cadence
      const uniq = []; for (const x of inWin) { if (!uniq.length || x.t !== uniq[uniq.length - 1].t) uniq.push(x); }
      const ivu = []; for (let i = 1; i < uniq.length; i++) ivu.push(uniq[i].t - uniq[i - 1].t);
      const draws = stopInfo.state.renders - pre.renders;
      const trueDrawTotal = stopInfo.state.renderTotalMs - pre.renderTotalMs;
      const legacyTotal = stopInfo.state.renderMsTotal - pre.renderMsTotal;
      const mmTotal = stopInfo.state.minimapMs - pre.minimapMs;
      const r3 = (v) => Math.round(v * 1000) / 1000;
      run.perf = {
        window: 'seekFrame(1000) -> pause(), 12 s wall',
        wallMs: stopInfo.t - startInfo.t, hostWallMs: Date.now() - tPlay,
        pre: { frame: pre.frame, timeMs: pre.timeMs, renders: pre.renders, renderTotalMs: pre.renderTotalMs, renderMsTotal: pre.renderMsTotal },
        atPause: stopInfo.state, afterPauseRepaint: { frame: post.frame, timeMs: post.timeMs, dataFrame: post.dataFrame, playing: post.playing, renders: post.renders, speed: post.speed },
        framesAdvanced: stopInfo.state.frame - pre.frame, contentAdvancedMs: stopInfo.state.timeMs - pre.timeMs,
        contentRateVsWall: r3((stopInfo.state.timeMs - pre.timeMs) / (stopInfo.t - startInfo.t)),
        raf: { callbacks: inWin.length, framesWithCallbacks: uniq.length, intervals: { n: iv.length, p50: r3(q(iv, 0.5)), p90: r3(q(iv, 0.9)), p99: r3(q(iv, 0.99)), min: r3(Math.min(...iv)), max: r3(Math.max(...iv)), mean: r3(iv.reduce((a, b) => a + b, 0) / Math.max(1, iv.length)) }, frameIntervals: { n: ivu.length, p50: r3(q(ivu, 0.5)), p90: r3(q(ivu, 0.9)), p99: r3(q(ivu, 0.99)), min: r3(Math.min(...ivu)), max: r3(Math.max(...ivu)), mean: r3(ivu.reduce((a, b) => a + b, 0) / Math.max(1, ivu.length)) }, frameTimestampFps: r3(uniq.length / ((stopInfo.t - startInfo.t) / 1000)), fps: r3(inWin.length / ((stopInfo.t - startInfo.t) / 1000)) },
        draws, drawsPerSec: r3(draws / ((stopInfo.t - startInfo.t) / 1000)),
        trueDrawMsPerDraw: draws > 0 ? r3(trueDrawTotal / draws) : null, trueDrawTotalMs: r3(trueDrawTotal),
        legacyMsPerDraw: draws > 0 ? r3(legacyTotal / draws) : null, minimapMsPerDraw: draws > 0 ? r3(mmTotal / draws) : null,
        domAfter: { clockMain: domAfter.clockMain, clockState: domAfter.clockState, tFrame: domAfter.tFrame, seekValue: domAfter.seekValue, clockSpeed: domAfter.clockSpeed },
      };
      console.log('  perf: frame timestamp intervals p50', run.perf.raf.frameIntervals.p50, 'p90', run.perf.raf.frameIntervals.p90, 'frameTimestampFps', run.perf.raf.frameTimestampFps, '| draws', draws, '| trueDraw ms/draw', run.perf.trueDrawMsPerDraw, '| contentRate', run.perf.contentRateVsWall);
    }

    // ---- speed tests: real click on the visible button (or API for 4x under speedfit) ----
    run.speedTests = [];
    const slotFor = { 0.5: 'slow', 1: 'normal', 2: 'fast', 4: 'fast', 8: 'faster' };
    for (const v of speeds) {
      await api('seekFrame', 1000);
      await waitFor(async () => { const s = await st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'speedtest seek data');
      await api('waitAssets', 15000); await sleep(500);
      // choose speed via visible button where the slot maps to v under this scenario's mapping, else via API
      const pick = JSON.parse(await L.ev(`(()=>{ const b=document.querySelector('.speed-btn[data-slot="${slotFor[v]}"]'); b.click(); let s=window.__GAME_UI__.api.getState(); let how='click-slot-${slotFor[v]}'; if (s.speed!==${v}) { s=window.__GAME_UI__.api.setSpeed(${v}); how='api-setSpeed (slot click gave '+s.speed+')'; } return JSON.stringify({speed:s.speed, how, on:[...document.querySelectorAll('.speed-btn.on')].map(x=>x.dataset.slot), clock:document.querySelector('#clock-speed').textContent}); })()`));
      const t0 = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.getState(); window.__GAME_UI__.api.play(); return JSON.stringify({t, before:{frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,renders:s.renders,renderTotalMs:s.renderTotalMs,playing:s.playing}}); })()`));
      const dur = v === 0.5 ? 4500 : 3200;
      const samples = []; const ts = Date.now();
      while (Date.now() - ts < dur) {
        const sm = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.getState(); const i=window.__GAME_UI__.api.getInterpState(); return JSON.stringify({t:performance.now(),tms:s.timeMs,frame:s.frame,dataFrame:s.dataFrame,playing:s.playing,renders:s.renders,interp:i.active}); })()`));
        samples.push(sm); await sleep(110);
      }
      const t1 = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.pause(); const a=window.__GAME_UI__.api.getState(); return JSON.stringify({t, after:{frame:a.frame,timeMs:a.timeMs,dataFrame:a.dataFrame,renders:a.renders,renderTotalMs:a.renderTotalMs,playing:a.playing,speed:a.speed}}); })()`));
      await sleep(800);
      const s2 = await st(); const d2 = await dom();
      const wall = t1.t - t0.t;
      const dTimeMs = t1.after.timeMs - t0.before.timeMs;
      // frame advance in the sampled window vs timeline content
      const res = {
        v, how: pick.how, speedSet: pick.speed, on: pick.on, clockAtSet: pick.clock,
        t0: t0.t, wallMs: Math.round(wall), before: t0.before, after: t1.after,
        framesAdvanced: t1.after.frame - t0.before.frame, contentAdvancedMs: dTimeMs,
        measuredSpeed: Math.round((dTimeMs / wall) * 1000) / 1000,
        dataFrameAtPause: t1.after.dataFrame, frameMinusDataAtPause: t1.after.frame - t1.after.dataFrame,
        afterPause: { frame: s2.frame, dataFrame: s2.dataFrame, playing: s2.playing, speed: s2.speed, renders: s2.renders, changes: s2.renders - t1.after.renders, frameMovedAfterPause: s2.frame - t1.after.frame },
        domAfterPause: { clockSpeed: d2.clockSpeed, clockState: d2.clockState, tFrame: d2.tFrame, tTime: d2.tTime, seekValue: d2.seekValue, on: d2.buttons.filter((b) => b.on).map((b) => b.slot) },
        samples,
      };
      // display keep-up from samples
      const first = samples[0], last = samples[samples.length - 1];
      res.samplesSummary = {
        n: samples.length, spanMs: Math.round(last.t - first.t),
        frameRate: Math.round(((last.frame - first.frame) / (last.t - first.t)) * 1000 * 100) / 100,
        dataFrameRate: Math.round(((last.dataFrame - first.dataFrame) / (last.t - first.t)) * 1000 * 100) / 100,
        contentRate: Math.round(((last.tms - first.tms) / (last.t - first.t)) * 1000 * 100) / 100,
        interpActiveSamples: samples.filter((x) => x.interp).length, samplesN: samples.length,
        maxFrameMinusData: Math.max(...samples.map((x) => x.frame - x.dataFrame)),
        rendersDelta: last.renders - first.renders,
      };
      run.speedTests.push(res);
      console.log(`  speed ${v}×: measured=${res.measuredSpeed}× (content ${dTimeMs}ms / wall ${Math.round(wall)}ms), frames+${res.framesAdvanced}, dataFrame at pause=${res.dataFrameAtPause}, frame-data=${res.frameMinusDataAtPause}, rAF-rate frame=${res.samplesSummary.frameRate}/s dataFrame=${res.samplesSummary.dataFrameRate}/s, interp ${res.samplesSummary.interpActiveSamples}/${res.samplesSummary.n}, afterPause frameMoved=${res.afterPause.frameMovedAfterPause}, renders+${res.afterPause.changes}, clock=${JSON.stringify(d2.clockSpeed)}, on=${JSON.stringify(res.domAfterPause.on)}`);
    }

    // ---- mid-play pause/resume checks at given speeds ----
    run.pauseChecks = [];
    for (const v of pauseChecks) {
      await api('seekFrame', 1000);
      await waitFor(async () => { const s = await st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'pausecheck seek data'); await sleep(400);
      await L.ev(`document.querySelector('.speed-btn[data-slot="${v === 8 ? 'faster' : 'fast'}"]').click(); window.__GAME_UI__.api.setSpeed(${v});`);
      const r = {};
      r.speedSet = (await st()).speed;
      await api('play'); await sleep(1400);
      const p = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.pause(); const a=window.__GAME_UI__.api.getState(); return JSON.stringify({t, st:{frame:a.frame,timeMs:a.timeMs,dataFrame:a.dataFrame,playing:a.playing,renders:a.renders}}); })()`));
      await sleep(900); const s1 = await st(); const d1 = await dom();
      r.pausedAt = p.st; r.afterPauseSettle = { frame: s1.frame, timeMs: s1.timeMs, dataFrame: s1.dataFrame, playing: s1.playing, renders: s1.renders, rendersAdded: s1.renders - p.st.renders, frameMoved: s1.frame - p.st.frame };
      r.domAtPause = { clockState: d1.clockState, clockSpeed: d1.clockSpeed, clockMain: d1.clockMain, tFrame: d1.tFrame, seekValue: d1.seekValue };
      const t2 = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.play(); return JSON.stringify({t, st:{frame:s.frame,timeMs:s.timeMs,playing:s.playing}}); })()`));
      await sleep(700);
      const t3 = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.pause(); const a=window.__GAME_UI__.api.getState(); return JSON.stringify({t, st:{frame:a.frame,timeMs:a.timeMs,dataFrame:a.dataFrame,playing:a.playing}}); })()`));
      r.resumed = { from: t2.st, afterMs: Math.round(t3.t - t2.t), to: t3.st, framesAdvanced: t3.st.frame - t2.st.frame, contentAdvancedMs: t3.st.timeMs - t2.st.timeMs };
      await sleep(400);
      run.pauseChecks.push(r);
      console.log(`  pause@${v}×: paused frame ${p.st.frame} timeMs ${p.st.timeMs} dataFrame ${p.st.dataFrame} -> after settle frame ${s1.frame} dataFrame ${s1.dataFrame} +renders ${s1.renders - p.st.renders}; resume +${r.resumed.framesAdvanced} frames / ${r.resumed.afterMs}ms`);
    }

    // ---- end-of-replay behaviour at given speeds: play into the last frame and let the end prompt appear ----
    run.endTests = [];
    for (const v of endSpeeds) {
      const start = JSON.parse(await L.ev(`(()=>{ const t=window.__GAME_UI__.state.timeline.frameTimes; const last=t.length-1; const rem=${v}*2600; let i=last; while(i>0 && t[i] > t[last]-rem) i--; return JSON.stringify({frame:i,timeMs:t[i],lastMs:t[last],last,remainingMs:t[last]-t[i]}); })()`));
      await api('seekFrame', start.frame);
      await waitFor(async () => { const s = await st(); return s.frame === start.frame && s.dataFrame === start.frame; }, 30000, 'endtest seek data'); await sleep(400);
      await L.ev(`window.__GAME_UI__.api.setSpeed(${v});`);
      const stBefore = await st();
      const go = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const s=window.__GAME_UI__.api.play(); return JSON.stringify({t, playing:s.playing, speed:s.speed, frame:s.frame}); })()`));
      let samples = []; let ended = null; const tW = Date.now();
      while (Date.now() - tW < 40000) {
        const sm = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.getState(); const e=window.__GAME_UI__.api.getEndState(); return JSON.stringify({t:performance.now(),frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,renders:s.renders,endOpen:e.open,endDrawn:e.drawn}); })()`));
        samples.push(sm);
        if (!sm.playing) { ended = sm; break; }
        await sleep(100);
      }
      let endState = null;
      try { endState = await waitFor(async () => { const e = await api('getEndState'); return (e.open && e.drawn) ? e : null; }, 15000, 'end prompt drawn'); } catch (e) { run.endTests.push({ v, error: String(e) }); console.log('  end', v, 'no end prompt', String(e)); continue; }
      await sleep(700);
      const sE = await st(); const dE = await dom();
      const file = `${name}-end-${v}x-f${sE.frame}-1920x1080.png`;
      const sh = await L.shot(path.join(SHOTS, file));
      // restart from the end: the API play() path (setPlaying(true) with frame>=last -> showFrame(0)); end prompt is modal for
      // keyboard only, the API bypasses the dialog so record endOpen before/after separately.
      const rs = JSON.parse(await L.ev(`(()=>{ const e0=window.__GAME_UI__.api.getEndState().open; const s=window.__GAME_UI__.api.play(); return JSON.stringify({frame:s.frame,playing:s.playing,endOpenBefore:e0,endOpenAfter:window.__GAME_UI__.api.getEndState().open}); })()`));
      await sleep(700);
      const rs2 = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); const a=window.__GAME_UI__.api.pause(); const s=window.__GAME_UI__.api.getState(); return JSON.stringify({t, frame:s.frame,timeMs:s.timeMs,playing:s.playing,speed:s.speed,dataFrame:s.dataFrame}); })()`));
      const res = {
        v, start, playStart: go, endedSample: ended, endState, endShot: { file, ...sh },
        stateAtEnd: { frame: sE.frame, timeMs: sE.timeMs, frameCount: sE.frameCount, playing: sE.playing, speed: sE.speed, dataFrame: sE.dataFrame, renders: sE.renders },
        domAtEnd: { clockSpeed: dE.clockSpeed, clockMain: dE.clockMain, clockFrame: dE.clockFrame, clockTotal: dE.clockTotal, clockState: dE.clockState, clockState2: dE.clockState2, tFrame: dE.tFrame, tTime: dE.tTime, seekValue: dE.seekValue, seekMax: dE.seekMax, on: dE.buttons.filter((b) => b.on).map((b) => b.slot), endScreenHidden: dE.endScreenHidden, stageClass: dE.stageClass },
        restartFromEnd: { afterPlayCall: rs, after700ms: rs2 },
        samples,
      };
      run.endTests.push(res);
      console.log(`  end@${v}×: start f${start.frame} rem ${start.remainingMs}ms -> ended frame ${ended && ended.frame} timeMs ${ended && ended.timeMs} playing ${ended && ended.playing} dataFrame ${ended && ended.dataFrame} renders ${ended && ended.renders} | endPrompt open=${endState.open} drawn=${endState.drawn} title=${JSON.stringify(endState.title)} buttons=${JSON.stringify(endState.buttons)} | DOM tFrame=${JSON.stringify(dE.tFrame)} seek=${dE.seekValue}/${dE.seekMax} clock=${JSON.stringify(dE.clockMain)} state=${JSON.stringify(dE.clockState)} speed=${JSON.stringify(dE.clockSpeed)} on=${JSON.stringify(res.domAtEnd.on)} | restart after play(): frame ${rs.frame} playing ${rs.playing}, after 700ms frame ${rs2.frame} | wall ${Math.round((ended ? ended.t : Date.now()) - go.t)}ms`);
    }

    // ---- 1x playback reached frame -> pause -> screenshot, then paused seek to same frame -> screenshot (self-consistency) ----
    if (def.playReach) {
      run.playReach = {};
      await api('seekFrame', 1100);
      await waitFor(async () => { const s = await st(); return s.frame === 1100 && s.dataFrame === 1100; }, 30000, 'playReach seek'); await api('waitAssets', 15000); await sleep(500);
      await L.ev(`window.__GAME_UI__.api.setSpeed(1); window.__GAME_UI__.api.play();`);
      const tW = Date.now(); let F = null;
      while (Date.now() - tW < 20000) {
        const s = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.getState(); window.__GAME_UI__.api.pause(); return JSON.stringify({frame:s.frame, playing:s.playing, speed:s.speed}); })()`));
        if (s.frame >= 1100 + 40) { F = s.frame; run.playReach.reachedBy1xPlay = { ...s, wallMs: Date.now() - tW }; break; }
      }
      if (F == null) run.playReach.error = 'no frame reached';
      else {
        await waitFor(async () => { const s = await st(); return s.dataFrame === F; }, 30000, 'playReach dataFrame ' + F);
        await api('waitAssets', 15000); await sleep(900);
        const f1 = `${name}-playreached-f${F}-1920x1080.png`, f2 = `${name}-playreached-f${F}-reseek-1920x1080.png`;
        run.playReach.frame = F;
        run.playReach.shotReached = { file: f1, ...(await L.shot(path.join(SHOTS, f1))) };
        const sA = await st(); run.playReach.stateReached = { frame: sA.frame, timeMs: sA.timeMs, playing: sA.playing, dataFrame: sA.dataFrame, speed: sA.speed };
        await api('seekFrame', F);
        await waitFor(async () => { const s = await st(); return s.frame === F && s.dataFrame === F; }, 30000, 'playReach reseek'); await sleep(700);
        run.playReach.shotReseek = { file: f2, ...(await L.shot(path.join(SHOTS, f2))) };
        console.log('  playReach: 1x play reached frame', F, 'in', run.playReach.reachedBy1xPlay.wallMs + 'ms; shotReached sha', run.playReach.shotReached.sha256.slice(0, 16), 'reseek sha', run.playReach.shotReseek.sha256.slice(0, 16));
      }
    }

    run.state_final = await st();
  } catch (e) {
    run.error = String(e && e.stack || e);
    console.error('SCENARIO FAILED', name, e && e.stack || e);
  } finally {
    run.chrome = await L.close();
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.consoleWarnings = L.rec.consoleWarnings;
    run.logEntries = L.rec.logEntries; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed;
    run.requestCount = L.rec.requests.length;
    run.requests = L.rec.requests.filter((u) => /\/app\.js|\/index\.html/.test(u)).slice(0, 4);
    run.finished_at = new Date().toISOString();
    results[name] = run;
    // delete ONLY our own profile dir
    const cp = run.chrome;
    if (cp?.profileDir && cp.profileDir.startsWith(TMP + path.sep)) {
      const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; };
      let before = 0; try { before = du(cp.profileDir); } catch (e) {}
      let delOk = false, err = null;
      try { fs.rmSync(cp.profileDir, { recursive: true, force: true }); delOk = !fs.existsSync(cp.profileDir); } catch (e) { err = String(e); }
      run.cleanup_profile = { dir: cp.profileDir, bytes: before, deleted: delOk, error: err };
    }
    // write incremental result so nothing is lost if a later scenario fails
    fs.writeFileSync(path.join(RESULTS, 'capture-speedmap.json'), JSON.stringify(report, null, 1));
  }
}

function q(a, p) { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * (s.length - 1)))]; }

try {
  srvCand = await startServer('cand', { SPEEDMAP_PUBLIC: CAND });
  srvPub = await startServer('public', {});
  report.servers = { cand: { pid: srvCand.proc.pid, port: srvCand.port, log: path.relative(WORK, srvCand.log) }, public: { pid: srvPub.proc.pid, port: srvPub.port, log: path.relative(WORK, srvPub.log) } };
  console.log('servers cand', srvCand.port, 'public', srvPub.port);

  const SCEN = [
    { name: 'cand-default', base: 'cand', query: '', perf: true, speeds: [1], endSpeeds: [], pauseChecks: [1] },
    { name: 'cand-speedmap0', base: 'cand', query: '?speedmap=0', perf: false, speeds: [1], endSpeeds: [], pauseChecks: [] },
    { name: 'cand-speedmaptrue', base: 'cand', query: '?speedmap=true', perf: false, speeds: [], endSpeeds: [], pauseChecks: [], shots: [0, 1200] },
    { name: 'cand-speedmap1', base: 'cand', query: '?speedmap=1', perf: true, speeds: [0.5, 1, 4, 8], endSpeeds: [4, 8], pauseChecks: [4, 8], playReach: true },
    { name: 'cand-speedfit1', base: 'cand', query: '?speedfit=1', perf: false, speeds: [0.5, 1, 2, 4, 8], endSpeeds: [], pauseChecks: [] },
    { name: 'cand-both1', base: 'cand', query: '?speedmap=1&speedfit=1', perf: false, speeds: [], endSpeeds: [], pauseChecks: [], shots: [0] },
    { name: 'public-default', base: 'public', query: '', perf: true, speeds: [1], endSpeeds: [1], pauseChecks: [], playReach: true },
    { name: 'public-speedfit1', base: 'public', query: '?speedfit=1', perf: false, speeds: [1], endSpeeds: [], pauseChecks: [] },
  ];
  const only = process.argv.slice(2);
  for (const def of SCEN) { if (only.length && !only.includes(def.name)) continue; await scenario(def); }

  report.public_hashes_after = dirHashes(PUB);
  report.public_unchanged = JSON.stringify(report.public_hashes_after) === JSON.stringify(pubBefore);
  report.cand_hashes_after = dirHashes(CAND);
  report.cand_unchanged = JSON.stringify(report.cand_hashes_after) === JSON.stringify(candBefore);
  report.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'capture-speedmap.json'), JSON.stringify(report, null, 1));
  console.log('DONE public_unchanged=', report.public_unchanged, 'cand_unchanged=', report.cand_unchanged);
} catch (e) {
  report.error = String(e && e.stack || e);
  fs.writeFileSync(path.join(RESULTS, 'capture-speedmap-FAILED.json'), JSON.stringify(report, null, 1));
  console.error('CAPTURE FAILED:', e && e.stack || e);
  process.exitCode = 1;
} finally {
  for (const s of [srvCand, srvPub]) {
    if (s && s.proc.exitCode === null) {
      try { s.proc.kill('SIGTERM'); } catch (e) {}
      const t = Date.now();
      while (s.proc.exitCode === null && Date.now() - t < 3000) await sleep(100);
      if (s.proc.exitCode === null) { try { s.proc.kill('SIGKILL'); } catch (e) {} }
    }
  }
  try { if (fs.existsSync(LOCK)) { const owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (String(process.pid) === owner.match(/pid=(\d+)/)?.[1]) { fs.rmSync(LOCK, { recursive: true, force: true }); console.log('chrome lock released'); } } } catch (e) {}
  report.cleanup.tmpRemaining = fs.existsSync(TMP) ? fs.readdirSync(TMP) : [];
  report.cleanup.memAtEndMB = Math.round(os.freemem() / 1048576);
}
setTimeout(() => process.exit(process.exitCode || 0), 1000);
