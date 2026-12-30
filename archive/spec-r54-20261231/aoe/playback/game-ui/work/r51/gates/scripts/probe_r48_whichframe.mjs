#!/usr/bin/env node
// R47 highspeed-fix — which real frame is on screen during ?fastcatch=1 play, and retained heap after pause.
// Steps: play at 4x/8x -> take a screenshot WITHOUT pausing (record frame/dataFrame before+after) -> pause at once
// -> statically draw every candidate frame in [pre-2 .. post+2] and find the closest match (SSIM) to the mid shot.
// The same browser also records usedJSHeapSize after a forced GC when idle. Headless, shared chrome lock.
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
for (let i = 0; i < 400; i++) { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r48-speed-merge-wf ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); locked = true; break; } catch (e) {} await sleep(1500); }
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
console.log('lock acquired', new Date().toISOString());
async function startSrv(env) { const p = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'private-server-fastcatch.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', 'pipe', 'pipe'], env: { ...cleanEnv, ...env } }); let buf = '', port = 0; const t0 = Date.now(); p.stdout.on('data', (d) => { buf += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(buf); if (m) port = Number(m[1]); }); p.stderr.on('data', (d) => { buf += d.toString(); }); while (!port && Date.now() - t0 < 30000) await sleep(200); if (!port) throw new Error('server timeout ' + buf.slice(0, 300)); return { p, port }; }
const srvCand = await startSrv({ SPEEDMAP_PUBLIC: CAND });
const out = { schema: 'aoe-r48-speed-merge-whichframe/1', at: new Date().toISOString(), runs: [] };
async function launch() {
  const prof = path.join(TMP, `chrome-wf-${Date.now()}`); fs.mkdirSync(prof, { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', '--enable-precise-memory-info', 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env: cleanEnv });
  const wp = chrome.stdio[3], rp = chrome.stdio[4]; let nid = 0; const pending = new Map(); let buf = ''; const rec = { consoleErrors: [], exceptions: [], httpErrors: [], networkFailed: [] };
  rp.on('data', (d) => { buf += d.toString(); let i; while ((i = buf.indexOf('\0')) >= 0) { let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; } buf = buf.slice(i + 1); const p = msg.params || {};
    if (msg.method === 'Runtime.consoleAPICalled' && p.type === 'error') rec.consoleErrors.push((p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 300));
    if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 300));
    if (msg.method === 'Network.responseReceived' && (p.response.status || 0) >= 400) rec.httpErrors.push({ status: p.response.status, url: (p.response.url || '').slice(0, 200) });
    if (msg.id && pending.has(msg.id)) { const q = pending.get(msg.id); pending.delete(msg.id); msg.error ? q.rej(new Error(JSON.stringify(msg.error))) : q.res(msg.result); } } });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); const o = { id, method, params }; if (sessionId) o.sessionId = sessionId; wp.write(JSON.stringify(o) + '\0'); setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 60000); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }); const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable'); await S('Network.enable'); await S('Network.setCacheDisabled', { cacheDisabled: true });
  await S('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const ev = async (expression, awaitPromise = false) => { const r = await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  const api = async (m, ...a) => JSON.parse(await ev(`JSON.stringify(window.__GAME_UI__.api.${m}(${a.map((x) => JSON.stringify(x)).join(',')}))`, true));
  const st = async () => JSON.parse(await ev(`(()=>{const s=window.__GAME_UI__.api.getState(); return JSON.stringify({t:Math.round(performance.now()),frame:s.frame,timeMs:s.timeMs,dataFrame:s.dataFrame,playing:s.playing,speed:s.speed,renders:s.renders,heap:s.heap&&s.heap.usedJSHeapSize});})()`));
  const shot = async (file) => { const s = await S('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return { file, bytes: b.length, width: b.readUInt32BE(16), height: b.readUInt32BE(20), sha256: sha256(b) }; };
  const wf = async (fn, ms, label) => { const s = Date.now(); let le; while (Date.now() - s < ms) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ' ' + le.message : '')); };
  const close = async () => { try { await send('Browser.close'); } catch (e) {} const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} await sleep(600); }
    let bytes = 0; try { const du = (d) => { let n = 0; for (const f of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); try { n += f.isDirectory() && !f.isSymbolicLink() ? du(p) : fs.lstatSync(p).size; } catch (e) {} } return n; }; bytes = du(prof); } catch (e) {} let del = false; try { fs.rmSync(prof, { recursive: true, force: true }); del = !fs.existsSync(prof); } catch (e) {} return { bytes, deleted: del, aliveAfterClose: chrome.exitCode === null && chrome.signalCode === null }; };
  return { S, ev, api, st, shot, wf, close, rec };
}
const gcHeap = async (L) => { try { await L.S('HeapProfiler.collectGarbage'); } catch (e) {} await sleep(300); return JSON.parse(await L.ev(`JSON.stringify({used: performance.memory ? performance.memory.usedJSHeapSize : null, total: performance.memory ? performance.memory.totalJSHeapSize : null})`)); };

async function runOne(tag, q, speed, at) {
  const L = await launch(); const r = { tag, query: q, speed };
  try {
    await L.S('Page.navigate', { url: `http://127.0.0.1:${srvCand.port}/${q}` });
    await L.wf(async () => await L.ev('!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready===true)'), 150000, 'ready');
    await sleep(500); await L.api('waitAssets', 20000);
    await L.api('seekFrame', 1000); await L.wf(async () => { const s = await L.st(); return s.frame === 1000 && s.dataFrame === 1000; }, 30000, 'seek');
    await L.api('waitAssets', 15000); await sleep(300);
    r.heapIdleAfterGc = await gcHeap(L);
    await L.ev(`window.__GAME_UI__.api.setSpeed(${speed}); window.__GAME_UI__.api.play(); true`);
    await L.wf(async () => { const s = await L.st(); return s.frame >= at; }, 15000, 'at frame');
    const pre = await L.st();
    const sh = await L.shot(path.join(SHOTS, `wf48-${tag}-${speed}x-mid.png`));
    const post = await L.st();
    await L.api('pause');
    const paused = await L.st();
    await sleep(300);
    r.heapPausedBeforeGc = await gcHeap(L);
    r.midShot = sh; r.pre = pre; r.post = post; r.paused = paused;
    const cands = []; const lo = Math.max(0, pre.frame - 3), hi = Math.min(9486, post.frame + 3);
    for (let f = lo; f <= hi; f++) cands.push(f);
    for (const f of cands) {
      await L.api('seekFrame', f); await L.wf(async () => { const s = await L.st(); return s.frame === f && s.dataFrame === f; }, 30000, 'seek ' + f);
      await sleep(450);
      const file = path.join(SHOTS, `wf48-${tag}-${speed}x-static-f${f}.png`);
      await L.shot(file);
      const c = compare(sh.file, file, true);
      (r.matches || (r.matches = [])).push({ frame: f, ssimGray: c.ssimGray, identical: c.identical, diffPixels: c.diffPixels, diffPct: c.diffPct });
    }
    r.matches.sort((a, b) => b.ssimGray - a.ssimGray);
    r.best = r.matches[0]; r.runnerUp = r.matches[1];
    r.errors = { console: L.rec.consoleErrors, exceptions: L.rec.exceptions, http: L.rec.httpErrors, networkFailed: L.rec.networkFailed };
    console.log(tag, speed + '×', 'pre', pre.frame, 'post', post.frame, 'paused', paused.frame, 'best', JSON.stringify(r.best), 'runnerUp', JSON.stringify(r.runnerUp), 'heap idle/paused', r.heapIdleAfterGc.used, r.heapPausedBeforeGc.used);
  } catch (e) { r.error = String(e && e.stack || e); console.error('WF FAILED', r.error); }
  finally { r.cleanup = await L.close(); out.runs.push(r); fs.writeFileSync(path.join(RESULTS, 'probe-r48-whichframe.json'), JSON.stringify(out, null, 1)); }
}
try {
  const sel = process.argv[2] || 'all';
  if (sel === 'all' || sel === 'quick') { await runOne('r48def', '', 8, 1150); await runOne('r48fcoff', '?fastcatch=0', 8, 1150); }
  if (sel === 'all' || sel === 'four') await runOne('r48def', '', 4, 1150);
} catch (e) { out.error = String(e && e.stack || e); }
finally {
  for (const s of [srvCand]) { if (s.p.exitCode === null) { try { s.p.kill('SIGTERM'); } catch (e) {} await sleep(300); if (s.p.exitCode === null) { try { s.p.kill('SIGKILL'); } catch (e) {} } } }
  try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (e) {}
  out.finished_at = new Date().toISOString(); fs.writeFileSync(path.join(RESULTS, 'probe-r48-whichframe.json'), JSON.stringify(out, null, 1));
  console.log('whichframe done; tmp:', fs.readdirSync(TMP));
}
setTimeout(() => process.exit(out.error ? 1 : 0), 800);
