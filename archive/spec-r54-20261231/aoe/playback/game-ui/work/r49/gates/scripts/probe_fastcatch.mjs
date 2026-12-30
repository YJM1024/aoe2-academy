#!/usr/bin/env node
// R47 highspeed-fix — page-level probe for ?fastcatch=1 (headless Chrome, shared work/r47/.chrome-lock).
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
const LOCK = path.join(ROOT, 'playback/game-ui/work/r47/.chrome-lock');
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
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r47-highspeed-fix ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {}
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
const out = { schema: 'aoe-r47-highspeed-fix-probe/1', at: new Date().toISOString(), runs: [], freeze: [], memBefore: memFree() };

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

async function runOne(tag, who, query, speed, durMs, opts = {}) {
  console.log('\n=== fastcatch probe', tag, who, query, 'speed', speed);
  const port = who === 'cand' ? srvCand.port : srvPub.port;
  const L = await launch();
  const run = { tag, who, query, speed, durMs, url: `http://127.0.0.1:${port}/${query}`, mem: memFree() };
  const start = opts.startFrame || 1000;
  try {
    await L.S('Page.navigate', { url: run.url });
    await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(600); await L.api('waitAssets', 20000); await sleep(300);
    run.servedApp = await L.ev(`(()=>{const e=performance.getEntriesByType('resource').find(e=>e.name.endsWith('/app.js')); return e? e.name : null;})()`);
    run.flags = JSON.parse(await L.ev(`JSON.stringify({search:location.search, interp:(()=>{const i=window.__GAME_UI__.api.getInterpState(); return {enabled:i.enabled,query:i.query};})()})`));
    await L.api('seekFrame', start);
    await L.wf(async () => { const s = await L.st(); return s.frame === start && s.dataFrame === start; }, 30000, 'seek start');
    await L.api('waitAssets', 15000); await sleep(500);
    await L.ev(`window.__GAME_UI__.api.setSpeed(${speed}); performance.clearResourceTimings(); true`);
    run.beforePlay = await L.st();
    const t0info = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); window.__GAME_UI__.api.play(); return JSON.stringify({t}); })()`));
    run.playStartT = t0info.t;
    const samples = []; const w0 = Date.now(); const midShots = []; let midShotDone = 0;
    while (Date.now() - w0 < durMs) {
      const sm = await L.st(); const ip = await L.interp();
      sm.interpActive = ip.active; sm.lookFrame = ip.lookFrame; sm.fetching = ip.fetching;
      samples.push(sm);
      if (midShotDone < (opts.midShots || 1) && sm.frame >= start + Math.round(speed * 30) + midShotDone * 200 && sm.playing) {
        const pre = await L.st();
        const file = path.join(SHOTS, `probe-${tag}-${speed}x-midplay-${++midShotDone}.png`);
        const sh = await L.shot(file); const post = await L.st(); const ipm = await L.interp();
        sh.pre = pre; sh.post = post; sh.interp = ipm; sh.dom = await L.dom();
        midShots.push(sh);
      }
      await sleep(180);
    }
    const t1info = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.pause(); const t=performance.now(); return JSON.stringify({t, st:{frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing}}); })()`));
    run.pauseInfo = t1info;
    run.afterPauseImmediate = await L.st();
    await sleep(250);
    run.afterPause250 = await L.st();
    await sleep(600);
    run.afterPauseSettle = await L.st(); run.domAfterPause = await L.dom(); run.interpAfterPause = await L.interp();
    const F = run.afterPauseSettle.frame;
    run.shotPaused = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-paused-f${F}-1920x1080.png`));
    await L.api('seekFrame', F);
    await L.wf(async () => { const s = await L.st(); return s.frame === F && s.dataFrame === F; }, 30000, 'reseek');
    await sleep(600);
    run.shotReseek = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-reseek-f${F}-1920x1080.png`));
    run.pausedVsReseek = (() => { try { const c = compare(run.shotPaused.file, run.shotReseek.file, true); return { identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels }; } catch (e) { return { err: String(e) }; } })();
    for (const sh of midShots) {
      const mf = sh.post.frame;
      await L.api('seekFrame', mf);
      await L.wf(async () => { const s = await L.st(); return s.frame === mf && s.dataFrame === mf; }, 30000, 'mid static');
      await sleep(600);
      const file = path.join(SHOTS, `probe-${tag}-${speed}x-staticf${mf}-1920x1080.png`);
      try { const r = await L.shot(file); const c = compare(sh.file, r.file, true); sh.vsStaticSameFrame = { frame: mf, identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels, diffPct: c.diffPct }; } catch (e) { sh.vsStaticSameFrame = { err: String(e) }; }
      const df = sh.post.dataFrame;
      if (df !== mf) {
        await L.api('seekFrame', df); await L.wf(async () => { const s = await L.st(); return s.frame === df && s.dataFrame === df; }, 30000, 'mid static df');
        await sleep(600);
        try { const r = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-staticdf${df}-1920x1080.png`)); const c = compare(sh.file, r.file, true); sh.vsStaticDataFrame = { frame: df, identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels, diffPct: c.diffPct }; } catch (e) { sh.vsStaticDataFrame = { err: String(e) }; }
      }
      if (mf === F) { try { const c = compare(sh.file, run.shotPaused.file, true); sh.vsPaused = { identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels }; } catch (e) { sh.vsPaused = { err: String(e) }; } }
    }
    const res = JSON.parse(await L.ev(`JSON.stringify(performance.getEntriesByType('resource').filter(e=>e.name.includes('/api/frame')).map(e=>({url:e.name, start:e.startTime, dur:e.duration, transfer:e.transferSize||0})))`));
    const durs = res.map((x) => x.dur).sort((a, b) => a - b);
    const wall = (t1info.t - t0info.t) / 1000;
    const arr = (p) => durs[Math.min(durs.length - 1, Math.floor(durs.length * p))];
    run.resources = { frameRequests: res.length, reqPerSec: Math.round((res.length / wall) * 10) / 10, durMs: { p50: Math.round(arr(0.5) * 10) / 10, p90: Math.round(arr(0.9) * 10) / 10, max: Math.round(durs[durs.length - 1] * 10) / 10 }, avgTransferBytes: Math.round(res.reduce((a, b) => a + b.transfer, 0) / Math.max(1, res.length)), totalTransferBytes: res.reduce((a, b) => a + b.transfer, 0) };
    run.samples = samples; run.wallMs = Math.round(t1info.t - t0info.t);
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed;
    const playing = samples.filter((s) => s.playing);
    const lag = playing.map((s) => s.frame - s.dataFrame);
    run.lagStats = { n: lag.length, min: Math.min(...lag), max: Math.max(...lag), mean: Math.round(lag.reduce((a, b) => a + b, 0) / Math.max(1, lag.length) * 10) / 10, zero: lag.filter((x) => x === 0).length };
    run.interpActiveDuringPlay = playing.filter((s) => s.interpActive).length;
    run.advance = { first: samples[0]?.frame, last: samples[samples.length - 1]?.frame, contentSpeed: (() => { const a = samples[0], b = samples[samples.length - 1]; const dt = (b.t - a.t) / 1000; return dt > 0 ? Math.round(((b.timeMs - a.timeMs) / 1000 / dt) * 1000) / 1000 : null; })() };
    run.pauseLag = { frameAtPause: t1info.st.frame, dataFrameAtPause: t1info.st.dataFrame, lagAtPause: t1info.st.frame - t1info.st.dataFrame, after250: run.afterPause250.frame - run.afterPause250.dataFrame, settled: run.afterPauseSettle.frame - run.afterPauseSettle.dataFrame };
    run.heapPeak = Math.max(...samples.map((s) => s.heap || 0));
    run.midShots = midShots;
    console.log(` ${tag} ${who} ${query} ${speed}×: advance ${run.advance.first}→${run.advance.last} (${run.advance.contentSpeed}×), lag n=${run.lagStats.n} max=${run.lagStats.max} mean=${run.lagStats.mean} zero=${run.lagStats.zero}, pauseLag=${run.pauseLag.lagAtPause}, after250=${run.pauseLag.after250}, settled=${run.pauseLag.settled}, req=${run.resources.reqPerSec}/s p50=${run.resources.durMs.p50}ms interpActive=${run.interpActiveDuringPlay} heapPeak=${run.heapPeak}`);
    for (const sh of midShots) console.log(`   midShot post.frame=${sh.post.frame} dataFrame=${sh.post.dataFrame} pre.frame=${sh.pre.frame} pre.dataFrame=${sh.pre.dataFrame} vsStaticSameFrame=${JSON.stringify(sh.vsStaticSameFrame)} vsStaticDataFrame=${JSON.stringify(sh.vsStaticDataFrame || null)} vsPaused=${JSON.stringify(sh.vsPaused || null)}`);
  } catch (e) { run.error = String(e && e.stack || e); console.error('FASTCATCH PROBE FAILED', tag, run.error); }
  finally { run.cleanup_profile = await L.close(); out.runs.push(run); fs.writeFileSync(path.join(RESULTS, 'probe-fastcatch.json'), JSON.stringify(out, null, 1)); }
}

async function freezeShot(tag, who, q, frames) {
  const port = who === 'cand' ? srvCand.port : srvPub.port;
  const L = await launch(); const r = { tag, who, query: q, shots: [] };
  try {
    await L.S('Page.navigate', { url: `http://127.0.0.1:${port}/${q}` });
    await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(500); await L.api('waitAssets', 20000);
    for (const F of frames) {
      await L.api('seekFrame', F);
      await L.wf(async () => { const s = await L.st(); return s.frame === F && s.dataFrame === F; }, 30000, 'seek ' + F);
      await sleep(700);
      r.shots.push(await L.shot(path.join(SHOTS, `freeze-${tag}-f${F}-1920x1080.png`)));
    }
    r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
  } catch (e) { r.error = String(e && e.stack || e); }
  finally { r.cleanup_profile = await L.close(); out.freeze.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-fastcatch.json'), JSON.stringify(out, null, 1)); }
}

const which = process.argv[2] || 'all';
try {
  if (which === 'all' || which === 'core') {
    await runOne('cand-speedmap', 'cand', '?speedmap=1', 4, 2200);
    await runOne('cand-speedmap-fc', 'cand', '?speedmap=1&fastcatch=1', 4, 2200);
    await runOne('cand-speedmap-fc', 'cand', '?speedmap=1&fastcatch=1', 8, 2200);
    await runOne('public-speedfit', 'public', '?speedfit=1', 4, 2200);
  }
  if (which === 'all' || which === 'fit1x') {
    await runOne('cand-speedfit-fc', 'cand', '?speedfit=1&fastcatch=1', 2, 2200);
    await runOne('cand-fc-1x', 'cand', '?speedmap=1&fastcatch=1', 1, 2000);
    await runOne('cand-default', 'cand', '', 1, 2000);
    await runOne('public-default', 'public', '', 1, 2000);
    await runOne('cand-fconly', 'cand', '?fastcatch=1', 1, 1500);
  }
  if (which === 'perf') {
    // long-window comparison: old display path vs fastcatch at 4x and 8x, no mid screenshot (no pause perturbations)
    await runOne('perf-old', 'cand', '?speedmap=1', 4, 4000, { midShots: 0 });
    await runOne('perf-fc', 'cand', '?speedmap=1&fastcatch=1', 4, 4000, { midShots: 0 });
    await runOne('perf-old', 'cand', '?speedmap=1', 8, 4000, { midShots: 0 });
    await runOne('perf-fc', 'cand', '?speedmap=1&fastcatch=1', 8, 4000, { midShots: 0 });
    await runOne('perf-public', 'public', '?speedfit=1', 8, 4000, { midShots: 0 });
  }
  if (which === 'sameframe') {
    await freezeShot('public-f1124', 'public', '', [1124]);
    await freezeShot('cand-fc-f1124', 'cand', '?speedmap=1&fastcatch=1', [1124]);
  }
  if (which === 'all' || which === 'freeze') {
    for (const [tag, who, q] of [['public', 'public', ''], ['cand-default', 'cand', ''], ['cand-fc', 'cand', '?fastcatch=1'], ['cand-speedmap', 'cand', '?speedmap=1'], ['cand-speedmap-fc', 'cand', '?speedmap=1&fastcatch=1']]) await freezeShot(tag, who, q, [0, 1200, 5000]);
  }
} catch (e) { out.error = String(e && e.stack || e); console.error('FAILED', out.error); }
finally {
  for (const s of [srvPub, srvCand]) { if (s.p.exitCode === null) { try { s.p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (s.p.exitCode === null) { try { s.p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.memAfter = memFree();
  out.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'probe-fastcatch.json'), JSON.stringify(out, null, 1));
  console.log('fastcatch probe done; tmp now:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.error ? 1 : 0), 800);
