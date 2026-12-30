#!/usr/bin/env node
// R47 highspeed-fix — lifecycle probe for ?fastcatch=1: pause/resume, speed change mid-play, seek while playing,
// end-of-replay stop, restart from end, and 1x reached-frame vs public equality. Headless, shared lock.
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { compare } from './compare_png.mjs';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url)); const WORK = path.resolve(SCRIPT_DIR, '..');
const SHOTS = path.join(WORK, 'shots'); const TMP = path.join(WORK, 'tmp'); const RESULTS = path.join(WORK, 'results');
for (const d of [SHOTS, TMP, RESULTS]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'; const CAND = path.join(WORK, 'cand');
const LOCK = path.join(ROOT, 'playback/game-ui/work/r48/.chrome-lock');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const cleanEnv = { ...process.env }; for (const k of Object.keys(cleanEnv)) if (/proxy/i.test(k)) delete cleanEnv[k]; cleanEnv.NO_PROXY = '*'; cleanEnv.no_proxy = '*';
let locked = false;
for (let i = 0; i < 400; i++) { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r48-speed-merge-life ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {} await sleep(1500); }
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('lock acquired', new Date().toISOString());
async function startSrv(env) { const p = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-fastcatch.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv, ...env } }); let buf = '', port = 0; const t0 = Date.now(); p.stdout.on('data', (d) => { buf += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(buf); if (m) port = Number(m[1]); }); p.stderr.on('data', (d) => { buf += d.toString(); }); while (!port && Date.now() - t0 < 30000) await sleep(200); if (!port) throw new Error('server timeout ' + buf.slice(0, 300)); return { p, port }; }
const srvPub = await startSrv({}); const srvCand = await startSrv({ SPEEDMAP_PUBLIC: CAND });
const out = { schema: 'aoe-r48-speed-merge-life/1', at: new Date().toISOString(), runs: [], reached: [] };
async function launch() {
  const prof = path.join(TMP, `chrome-life-${Date.now()}`); fs.mkdirSync(prof, { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env: cleanEnv });
  const wp = chrome.stdio[3], rp = chrome.stdio[4]; let nid = 0; const pending = new Map(); let buf = ''; const rec = { consoleErrors: [], exceptions: [], httpErrors: [], networkFailed: [] };
  rp.on('data', (d) => { buf += d.toString(); let i; while ((i = buf.indexOf('\0')) >= 0) { let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; } buf = buf.slice(i + 1); const p = msg.params || {};
    if (msg.method === 'Runtime.consoleAPICalled' && p.type === 'error') rec.consoleErrors.push((p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 300));
    if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 300));
    if (msg.method === 'Network.responseReceived' && (p.response.status || 0) >= 400) rec.httpErrors.push({ status: p.response.status, url: (p.response.url || '').slice(0, 200) });
    if (msg.method === 'Network.loadingFailed' && !p.canceled) rec.networkFailed.push({ errorText: p.errorText });
    if (msg.id && pending.has(msg.id)) { const q = pending.get(msg.id); pending.delete(msg.id); msg.error ? q.rej(new Error(JSON.stringify(msg.error))) : q.res(msg.result); } } });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sessionId) o.sessionId = sessionId; wp.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 60000); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }); const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true });
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  const api = async (m, ...a) => JSON.parse(await ev(`JSON.stringify(window.__GAME_UI__.api.${m}(${a.map((x) => JSON.stringify(x)).join(',')}))`, true));
  const st = async () => JSON.parse(await ev(`(()=>{const s=window.__GAME_UI__.api.getState(); return JSON.stringify({t:Math.round(performance.now()),frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,speed:s.speed,renders:s.renders});})()`));
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return { file, bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) }; };
  const wf = async (fn, ms, label) => { const s = Date.now(); let le; while (Date.now() - s < ms) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ' ' + le.message : '')); };
  const close = async () => { try { await send('Browser.close'); } catch (e) {} const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(600); }
    let bytes = 0; try { const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; }; bytes = du(prof); } catch (e) {} let del = false; try { fs.rmSync(prof, { recursive: true, force: true }); del = !fs.existsSync(prof); } catch (e) {} return { bytes, deleted: del, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null }; };
  return { S, ev, api, st, shot, wf, close, rec };
}

async function openPage(q, who) {
  const port = who === 'cand' ? srvCand.port : srvPub.port;
  const L = await launch();
  await L.S('Page.navigate', { url: `http://127.0.0.1:${port}/${q}` });
  await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
  await sleep(500); await L.api('waitAssets', 20000); await sleep(200);
  return L;
}

try {
  // ---- 1. pause / resume / speed change / seek while playing at 4x with the switch --------------------------
  {
    const L = await openPage('', 'cand'); const r = { name: 'pause-resume-speedchange-seek', steps: [] };
    try {
      await L.api('seekFrame', 1000); await L.wf(async () => { const s = await L.st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'seek');
      await L.ev(`window.__GAME_UI__.api.setSpeed(4); window.__GAME_UI__.api.play(); true`);
      await sleep(900);
      const s1 = await L.st(); r.steps.push({ step: 'play 4x', ...s1 });
      await L.api('pause'); await sleep(250); const p1 = await L.st(); r.steps.push({ step: 'pause', ...p1 });
      await L.api('play'); await sleep(500); const s2 = await L.st(); r.steps.push({ step: 'resume', ...s2 });
      await L.api('pause'); await sleep(150); const p2 = await L.st(); r.steps.push({ step: 'pause2', ...p2 });
      await L.ev(`window.__GAME_UI__.api.setSpeed(8); window.__GAME_UI__.api.play(); true`); await sleep(500);
      const s3 = await L.st(); r.steps.push({ step: 'play 8x', ...s3 });
      await L.ev(`window.__GAME_UI__.api.setSpeed(1.5); true`); // rejected (not allowed)
      const s4 = await L.st(); r.steps.push({ step: 'reject 1.5', speedAllowed: s4.speed });
      await L.ev(`window.__GAME_UI__.api.setSpeed(1); true`); await sleep(400);
      const s5 = await L.st(); r.steps.push({ step: 'during 8x->1x', ...s5 });
      await L.api('pause'); await sleep(200); const p3 = await L.st(); r.steps.push({ step: 'pause3', ...p3 });
      await L.api('seekFrame', 2000); await L.wf(async () => { const s = await L.st(); return s.frame === 2000 && s.dataFrame === 2000; }, 30000, 'seek 2000');
      await L.ev(`window.__GAME_UI__.api.setSpeed(4); window.__GAME_UI__.api.play(); true`); await sleep(400);
      await L.api('seekFrame', 3000); await sleep(250); const s6 = await L.st(); r.steps.push({ step: 'seek while playing -> 3000', ...s6 });
      await L.ev(`window.__GAME_UI__.api.setSpeed(4); window.__GAME_UI__.api.play(); true`); await sleep(500); const s7 = await L.st(); r.steps.push({ step: 'play after seek', ...s7 });
      await L.api('pause'); await sleep(200); r.final = await L.st();
      r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
    } catch (e) { r.error = String(e && e.stack || e); }
    finally { r.cleanup = await L.close(); out.runs.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-lifecycle.json'), JSON.stringify(out, null, 1)); }
    console.log('lifecycle 1', JSON.stringify(r.steps.map((s) => [s.step, s.frame, s.dataFrame, s.playing, s.speed])), 'errors', JSON.stringify(r.errors || r.error));
  }
  // ---- 2. natural end from near last frame at 4x with the switch -------------------------------------------
  {
    const L = await openPage('', 'cand'); const r = { name: 'end-4x' };
    try {
      await L.api('seekFrame', 9434); await L.wf(async () => { const s = await L.st(); return s.frame === 9434 && s.dataFrame === 9434; }, 30000, 'seek');
      await L.ev(`window.__GAME_UI__.api.setSpeed(4); window.__GAME_UI__.api.play(); true`);
      await L.wf(async () => { const s = await L.st(); return s.playing === false; }, 15000, 'ended');
      await sleep(400); r.end = await L.st();
      r.endState = JSON.parse(await L.ev(`JSON.stringify((()=>{const e=window.__GAME_UI__.api.getEndState(); const s=window.__GAME_UI__.api.getState(); return {endOpen:e.open, endDrawn:e.drawn, note:e.note, frame:s.frame, dataFrame:s.dataFrame, playing:s.playing, timeMs:s.timeMs};})())`));
      await sleep(600); r.shotEnd = await L.shot(path.join(SHOTS, 'life-r48-end-4x-f9486.png'));
      // ---- R48 added: restart/replay from the end (setPlaying(true) at the last frame restarts at frame 0) ----
      await L.ev(`window.__GAME_UI__.api.setSpeed(4); window.__GAME_UI__.api.play(); true`);
      await sleep(700); r.afterReplay = await L.st();
      await L.api('pause'); await sleep(250); r.afterReplayPause = await L.st();
      r.replayRestarted = r.afterReplay.frame < 9486 && r.afterReplay.playing === true;
      r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
    } catch (e) { r.error = String(e && e.stack || e); }
    finally { r.cleanup = await L.close(); out.runs.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-lifecycle.json'), JSON.stringify(out, null, 1)); }
    console.log('lifecycle end', JSON.stringify(r.endState || r.error).slice(0, 500));
    console.log('lifecycle replay', JSON.stringify(r.afterReplay || null), JSON.stringify(r.afterReplayPause || null));
  }
  // ---- 3. 1x reached frame at playback with the switch vs public default screenshot byte equality ----------
  {
    const runReach = async (who, q, tag) => {
      const L = await openPage(q, who); const r = { tag, who, query: q };
      try {
        await L.api('seekFrame', 1000); await L.wf(async () => { const s = await L.st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'seek');
        await sleep(300); await L.api('play');
        await L.wf(async () => { const s = await L.st(); return s.frame >= 1120; }, 20000, 'reached');
        await L.api('pause'); await sleep(500);
        r.reached = await L.st();
        const F = r.reached.frame;
        r.shotPlayed = await L.shot(path.join(SHOTS, `reached-${tag}-f${F}-1920x1080.png`));
        await L.api('seekFrame', F); await sleep(600);
        r.shotSeek = await L.shot(path.join(SHOTS, `reached-${tag}-f${F}-reseek-1920x1080.png`));
        r.playedVsSeek = (() => { try { const c = compare(r.shotPlayed.file, r.shotSeek.file, true); return { identical: c.identical, ssimGray: c.ssimGray, diffPixels: c.diffPixels }; } catch (e) { return { err: String(e) }; } })();
        r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
      } catch (e) { r.error = String(e && e.stack || e); }
      finally { r.cleanup = await L.close(); out.reached.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-lifecycle.json'), JSON.stringify(out, null, 1)); }
      console.log('reached', tag, r.reached && r.reached.frame, 'vsSeek', JSON.stringify(r.playedVsSeek || null), r.error || '');
    };
    await runReach('cand', '', 'r48-default');
    await runReach('public', '', 'public-default');
    // compare the two reached screenshots only if same frame; else report hashes
    const a = out.reached[0], b = out.reached[1];
    if (a && b && a.reached && b.reached) out.reachedCompare = { candFrame: a.reached.frame, publicFrame: b.reached.frame, sameFrame: a.reached.frame === b.reached.frame, candSha: a.shotPlayed.sha256, publicSha: b.shotPlayed.sha256, identical: a.reached.frame === b.reached.frame && a.shotPlayed.sha256 === b.shotPlayed.sha256 };
    fs.writeFileSync(path.join(RESULTS, 'probe-lifecycle.json'), JSON.stringify(out, null, 1));
    console.log('reachedCompare', JSON.stringify(out.reachedCompare));
  }
} catch (e) { out.error = String(e && e.stack || e); console.error('FAILED', out.error); }
finally {
  for (const s of [srvPub, srvCand]) { if (s.p.exitCode === null) { try { s.p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (s.p.exitCode === null) { try { s.p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.finished_at = new Date().toISOString();
  fs.writeFileSync(path.join(RESULTS, 'probe-lifecycle.json'), JSON.stringify(out, null, 1));
  console.log('lifecycle probe done; tmp now:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.error ? 1 : 0), 800);
