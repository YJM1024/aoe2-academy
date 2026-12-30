#!/usr/bin/env node
// R47 speedmap gate — supplement: "1× play-reached frame screenshot vs same-frame static seek screenshot" and
// "cand ?speedmap=1 1× play-reached vs cand default 1× play-reached at the same frame".
// Earlier attempt inside capture_speedmap.mjs paused in the same tick it sampled (so no frame could advance).
// This standalone probe: seek 1100 -> play -> poll until frame>=1140 -> pause -> wait dataFrame==F -> screenshot ->
// seekFrame(F) again -> screenshot. Headless only, Chrome lock = work/r47/.chrome-lock (mkdir).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const SHOTS = path.join(WORK, 'shots'); const TMP = path.join(WORK, 'tmp'); const LOGS = path.join(WORK, 'logs'); const RESULTS = path.join(WORK, 'results');
for (const d of [SHOTS, TMP, LOGS, RESULTS]) fs.mkdirSync(d, { recursive: true });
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
for (let i = 0; i < 240; i++) {
  try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r47-speedmap-gate-reach ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {}
  console.log('waiting for chrome lock', i); await sleep(3000);
}
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('chrome lock acquired', new Date().toISOString());

const out = { schema: 'aoe-r47-speedmap-gate-reach/1', at: new Date().toISOString(), runs: {} };
const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-speedmap.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv } });
let srvPort = 0; let srvBuf = '';
srv.stdout.on('data', (d) => { srvBuf += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(srvBuf); if (m) srvPort = Number(m[1]); });
srv.stderr.on('data', (d) => { srvBuf += d.toString(); });
// candidate overlay is chosen by env at server start; start a second server for cand with SPEEDMAP_PUBLIC
const srvCand = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-speedmap.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv, SPEEDMAP_PUBLIC: CAND } });
let candPort = 0; let candBuf = '';
srvCand.stdout.on('data', (d) => { candBuf += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(candBuf); if (m) candPort = Number(m[1]); });
srvCand.stderr.on('data', (d) => { candBuf += d.toString(); });
let t0 = Date.now();
while ((!srvPort || !candPort) && Date.now() - t0 < 30000) await sleep(200);
if (!srvPort || !candPort) throw new Error('server port timeout ' + srvPort + ' ' + candPort);
console.log('servers public', srvPort, 'cand', candPort);

async function runOne(name, port, query) {
  const prof = path.join(TMP, `chrome-reach-${name}-${Date.now()}`); fs.mkdirSync(prof, { recursive: true });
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
  const st = async () => JSON.parse(await ev(`(()=>{const s=window.__GAME_UI__.api.getState(); return JSON.stringify({frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,speed:s.speed,renders:s.renders});})()`));
  const dom = async () => JSON.parse(await ev(`(()=>{const q=(n)=>document.querySelector(n); return JSON.stringify({clockSpeed:q('#clock-speed')&&q('#clock-speed').textContent,clockMain:q('#clock-main')&&q('#clock-main').textContent,tFrame:q('#t-frame')&&q('#t-frame').textContent,seek:q('#seek')&&q('#seek').value,on:[...document.querySelectorAll('.speed-btn.on')].map(b=>b.dataset.slot),state:q('#clock-state')&&q('#clock-state').textContent});})()`));
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return { file, bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) }; };
  const wf = async (fn, ms, label) => { const s = Date.now(); let le; while (Date.now() - s < ms) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout ' + label + (le ? ' ' + le.message : '')); };
  const run = { name, query, url: `http://127.0.0.1:${port}/${query}` };
  try {
    await S('Page.navigate', { url: run.url });
    await wf(async () => await ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(600); await api('waitAssets', 20000); await sleep(300);
    run.appScript = await ev(`JSON.stringify([...document.scripts].map(s=>s.src).filter(Boolean))`);
    await api('seekFrame', 1100);
    await wf(async () => { const s = await st(); return s.frame === 1100 && s.dataFrame === 1100; }, 30000, 'seek 1100');
    await api('waitAssets', 15000); await sleep(500);
    await api('setSpeed', 1);
    const tPlay = Date.now();
    await api('play');
    // poll only (NO pause inside the poll this time)
    let F = null; let voted = null;
    while (Date.now() - tPlay < 25000) { const s = await st(); if (s.frame >= 1140) { F = s.frame; voted = s; break; } await sleep(60); }
    if (F == null) throw new Error('no frame reached in 25s');
    const pauseInfo = await api('pause');
    const wallMs = Date.now() - tPlay;
    // NOTE (2nd attempt): between the poll seeing frame F and pause() executing, one more tick may have advanced
    // ST.frame to F+k; showFrame(F+k) is then the fetch that resolves after pause, so dataFrame settles at F+k,
    // not at the polled F. Wait for the settled state and take that frame as the anchor.
    let settled = null; { const s0 = Date.now(); while (Date.now() - s0 < 30000) { const s = await st(); if (!s.playing && s.dataFrame === s.frame && s.frame >= 1100) { settled = s; break; } await sleep(200); } }
    if (!settled) throw new Error('timeout settled paused state after pause (polled F=' + F + ')');
    const polledF = F; F = settled.frame;
    run.reachedByPoll = { polledF, voted, wallMs, settled };
    run.tailProgress = settled.frame - voted.frame;
    await api('waitAssets', 15000); await sleep(900);
    run.stateAfterReached = await st(); run.domAfterReached = await dom();
    run.shotReached = await shot(path.join(SHOTS, `${name}-playreached-f${F}-1920x1080.png`));
    await api('seekFrame', F);
    await wf(async () => { const s = await st(); return s.frame === F && s.dataFrame === F; }, 30000, 'reseek');
    await sleep(700);
    run.stateAfterReseek = await st();
    run.shotReseek = await shot(path.join(SHOTS, `${name}-playreached-f${F}-reseek-1920x1080.png`));
    run.frame = F;
    console.log(`reach ${name}: polledF=${polledF} -> settledF=${F} wall ${wallMs}ms reachedState=${JSON.stringify(run.stateAfterReached)} dom=${JSON.stringify(run.domAfterReached)}`);
    console.log(`  reached sha ${run.shotReached.sha256.slice(0, 16)} (${run.shotReached.bytes}B)  reseek sha ${run.shotReseek.sha256.slice(0, 16)} (${run.shotReseek.bytes}B)`);
  } catch (e) { run.error = String(e && e.stack || e); console.error('REACH FAILED', name, run.error); }
  finally {
    run.consoleErrors = rec.consoleErrors; run.exceptions = rec.exceptions; run.httpErrors = rec.httpErrors; run.networkFailed = rec.networkFailed;
    try { await send('Browser.close'); } catch (e) {}
    const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(600); }
    let bytes = 0; try { const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; }; bytes = du(prof); } catch (e) {}
    let del = false; try { fs.rmSync(prof, { recursive: true, force: true }); del = !fs.existsSync(prof); } catch (e) {}
    run.cleanup_profile = { dir: prof, bytes, deleted: del, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null };
    out.runs[name] = run;
    fs.writeFileSync(path.join(RESULTS, 'reach-play-1x.json'), JSON.stringify(out, null, 1));
  }
}

try {
  await runOne('cand-speedmap1', candPort, '?speedmap=1');
  await runOne('cand-default', candPort, '');
  await runOne('public-default', srvPort, '');
} catch (e) { out.error = String(e && e.stack || e); console.error('FAILED', out.error); }
finally {
  for (const p of [srv, srvCand]) { if (p.exitCode === null) { try { p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (p.exitCode === null) { try { p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'reach-play-1x.json'), JSON.stringify(out, null, 1));
  console.log('reach done; tmp now:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.runs['public-default'] && out.runs['public-default'].error ? 1 : 0), 800);
