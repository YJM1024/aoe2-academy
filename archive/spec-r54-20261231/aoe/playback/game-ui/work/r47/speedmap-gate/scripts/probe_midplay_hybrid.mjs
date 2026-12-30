#!/usr/bin/env node
// R47 speedmap gate — diagnostic probe for the high-speed display/data-frame lag seen at 4×/8×.
// Observations only (plus one mid-play screenshot taken through CDP without pausing the page):
//   * during play, sample ST.frame / dataFrame / renders every ~250 ms, and summarize /api/frame resource timings
//     (count per second, duration p50/p90, whether a fetch requested a frame older than the current ST.frame);
//   * take a screenshot mid-play (no pause) and compare with the static pause-state screenshot of the same frame later;
//   * after pause, the queued last-frame fetch resolves -> dataFrame==frame; screenshot equals a fresh seek of that frame.
// Runs after the reach probe; waits for work/r47/.chrome-lock. Headless only.
import { spawn } from 'node:child_process';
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

let locked = false;
for (let i = 0; i < 300; i++) {
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r47-speedmap-gate-lag ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {}
  await sleep(3000);
}
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('chrome lock acquired', new Date().toISOString());

async function startSrv(env) {
  const p = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-speedmap.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv, ...env } });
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
const out = { schema: 'aoe-r47-speedmap-gate-hybrid/1', at: new Date().toISOString(), runs: [] };

async function launch() {
  const prof = path.join(TMP, `chrome-lag-${Date.now()}`); fs.mkdirSync(prof, { recursive: true });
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
      if (msg.method === 'Network.loadingFailed') rec.networkFailed.push({ errorText: p.errorText, canceled: !!p.canceled });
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
  const st = async () => JSON.parse(await ev(`(()=>{const s=window.__GAME_UI__.api.getState(); return JSON.stringify({frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,speed:s.speed,renders:s.renders,lastFetchMs:s.lastFetchMs});})()`));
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
  return { S, ev, api, st, dom, shot, wf, close, rec };
}

async function runOne(tag, port, query, speed, durMs) {
  console.log('\n=== lag probe', tag, query, 'speed', speed);
  const L = await launch();
  const run = { tag, query, speed, durMs, url: `http://127.0.0.1:${port}/${query}` };
  try {
    await L.S('Page.navigate', { url: run.url });
    await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(600); await L.api('waitAssets', 20000); await sleep(300);
    await L.api('seekFrame', 1000);
    await L.wf(async () => { const s = await L.st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'seek 1000');
    await L.api('waitAssets', 15000); await sleep(500);
    await L.ev(`window.__GAME_UI__.api.setSpeed(${speed}); performance.clearResourceTimings(); true`);
    run.beforePlay = await L.st();
    const t0info = JSON.parse(await L.ev(`(()=>{ const t=performance.now(); window.__GAME_UI__.api.play(); return JSON.stringify({t}); })()`));
    run.playStartT = t0info.t;
    const samples = []; const w0 = Date.now(); let midShot = null, midState = null, midDom = null;
    while (Date.now() - w0 < durMs) {
      const sm = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.getState(); return JSON.stringify({t:performance.now(),frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,renders:s.renders,playing:s.playing}); })()`));
      samples.push(sm);
      if (!midShot && sm.frame >= 1000 + Math.round(speed * 30)) {
        // screenshot WITHOUT pausing; state read right after
        const file = `probe-${tag}-${speed}x-midplay-${Date.now()}.png`;
        midShot = await L.shot(path.join(SHOTS, file));
        midState = await L.st(); midDom = await L.dom();
        midShot.state = midState; midShot.dom = midDom;
      }
      await sleep(200);
    }
    const t1info = JSON.parse(await L.ev(`(()=>{ const s=window.__GAME_UI__.api.pause(); const t=performance.now(); return JSON.stringify({t, st:{frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing}}); })()`));
    run.pauseInfo = t1info;
    await L.wf(async () => { const s = await L.st(); return s.dataFrame === s.frame; }, 30000, 'dataFrame==frame after pause');
    await sleep(900);
    run.afterPauseSettle = await L.st(); run.domAfterPause = await L.dom();
    const F = run.afterPauseSettle.frame;
    run.shotPaused = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-paused-f${F}-1920x1080.png`));
    await L.api('seekFrame', F);
    await L.wf(async () => { const s = await L.st(); return s.frame === F && s.dataFrame === F; }, 30000, 'reseek');
    await sleep(700);
    run.shotReseek = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-reseek-f${F}-1920x1080.png`));
    // hybrid evidence: while paused, render the exact mid-play ST.frame and the exact mid-play dataFrame as static frames
    if (midState && midState.dataFrame !== midState.frame) {
      const pairs = [['staticAtMidFrame', midState.frame], ['staticAtDataFrame', midState.dataFrame]];
      for (const [key, ff] of pairs) {
        await L.api('seekFrame', ff);
        await L.wf(async () => { const s = await L.st(); return s.frame === ff && s.dataFrame === ff; }, 30000, 'seek ' + ff);
        await sleep(700);
        run[key] = await L.shot(path.join(SHOTS, `probe-${tag}-${speed}x-${key}-f${ff}-1920x1080.png`));
      }
    }
    // resource timings for /api/frame
    const res = JSON.parse(await L.ev(`JSON.stringify(performance.getEntriesByType('resource').filter(e=>e.name.includes('/api/frame')).map(e=>({url:e.name, start:e.startTime, dur:e.duration, transfer:e.transferSize||0})))`));
    const durs = res.map((x) => x.dur).sort((a, b) => a - b);
    const wall = (t1info.t - t0info.t) / 1000;
    run.resources = {
      frameRequests: res.length, reqPerSec: Math.round((res.length / wall) * 10) / 10,
      durMs: { p50: Math.round(durs[Math.floor(durs.length * 0.5)] * 10) / 10, p90: Math.round(durs[Math.floor(durs.length * 0.9)] * 10) / 10, max: Math.round(durs[durs.length - 1] * 10) / 10 },
      avgTransferBytes: Math.round(res.reduce((a, b) => a + b.transfer, 0) / Math.max(1, res.length)),
      totalTransferBytes: res.reduce((a, b) => a + b.transfer, 0),
    };
    run.samples = samples;
    run.wallMs = Math.round(t1info.t - t0info.t);
    run.afterPlayEnded = await L.ev(`JSON.stringify([...document.scripts].map(s=>s.src).filter(Boolean))`);
    run.consoleErrors = L.rec.consoleErrors; run.exceptions = L.rec.exceptions; run.httpErrors = L.rec.httpErrors; run.networkFailed = L.rec.networkFailed;
    // comparisons
    if (midShot) {
      if (midShot.state.dataFrame !== midShot.state.frame) {
        const staticOfMidFrame = `cand-speedmap1-f${midShot.state.frame}-paused-1920x1080.png`;
        run.midVsSeek = { name: staticOfMidFrame, ssim: (() => { try { if (fs.existsSync(path.join(SHOTS, staticOfMidFrame))) { const c = compare(midShot.file, path.join(SHOTS, staticOfMidFrame), true); return { identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels, diffPct: c.diffPct }; } } catch (e) { return { err: String(e) }; } return { err: 'no static shot for that frame' }; })() };
      }
    }
    run.pausedVsReseek = (() => { try { const c = compare(run.shotPaused.file, run.shotReseek.file, true); return { identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels }; } catch (e) { return { err: String(e) }; } })();
    run.midVs = {};
    for (const key of ['staticAtMidFrame', 'staticAtDataFrame']) {
      if (run[key] && midShot) { try { const c = compare(midShot.file, run[key].file, true); run.midVs[key] = { file: run[key].file, identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels, diffPct: c.diffPct, diffBBox: c.diffBBox }; } catch (e) { run.midVs[key] = { err: String(e) }; } }
    }
    console.log(` ${tag} ${speed}×: samples frame ${samples[0]?.frame}→${samples[samples.length - 1]?.frame}, dataFrame last ${samples[samples.length - 1]?.dataFrame}, maxLag ${Math.max(...samples.map((x) => x.frame - x.dataFrame))}, frames/s ${((samples[samples.length - 1].frame - samples[0].frame) / ((samples[samples.length - 1].t - samples[0].t) / 1000)).toFixed(1)}, frameReqs ${run.resources.frameRequests} (${run.resources.reqPerSec}/s), p50 ${run.resources.durMs.p50}ms p90 ${run.resources.durMs.p90}ms, avgBytes ${run.resources.avgTransferBytes}`);
    console.log(`   midShot frame=${midState.frame} dataFrame=${midState.dataFrame} renders=${midState.renders}; paused f=${F} vs reseek identical=${run.pausedVsReseek.identical}; midVs=${JSON.stringify(run.midVs)}`);
  } catch (e) { run.error = String(e && e.stack || e); console.error('LAG PROBE FAILED', tag, run.error); }
  finally { run.cleanup_profile = await L.close(); out.runs.push(run); fs.writeFileSync(path.join(RESULTS, 'probe-midplay-hybrid.json'), JSON.stringify(out, null, 1)); }
}

try {
  await runOne('cand', srvCand.port, '?speedmap=1', 4, 2600);
  await runOne('cand', srvCand.port, '?speedmap=1', 8, 2600);
  await runOne('public', srvPub.port, '?speedfit=1', 4, 2600);
} catch (e) { out.error = String(e && e.stack || e); console.error('FAILED', out.error); }
finally {
  for (const s of [srvPub, srvCand]) { if (s.p.exitCode === null) { try { s.p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (s.p.exitCode === null) { try { s.p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'probe-midplay-hybrid.json'), JSON.stringify(out, null, 1));
  console.log('lag probe done; tmp now:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.error ? 1 : 0), 800);
