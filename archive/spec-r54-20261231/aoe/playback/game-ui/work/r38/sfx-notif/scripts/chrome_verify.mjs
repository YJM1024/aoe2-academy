#!/usr/bin/env node
// R37-SFX-EVENTS browser self-test: real Chrome (headless=new) + the r37 private server (candidate dir overlays public).
// Verifies, with the candidate loaded from work/r37/sfx/cand:
//  1. module installed (window.__R37_SFX_EVENTS__) and default enabled;
//  2. no sound before a user gesture (voice context suspended): events before the gesture are skipped and counted;
//  3. after a trusted gesture, a playback advance across a research log entry dispatches exactly one play call with the
//     expected key/channel (age_up at frame 1534 for P1; tech_researched for another; notification for an opponent);
//  4. seeks and backward jumps are silent;
//  5. ?notifsfx=0 disables dispatch entirely.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const LOGS = path.join(WORK, 'logs');
const RESULTS = path.join(WORK, 'results');
const TMP = path.join(WORK, 'tmp-browser');
for (const d of [LOGS, RESULTS, TMP]) fs.mkdirSync(d, { recursive: true });
const CH = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const env = { ...process.env };
for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
env.NO_PROXY = '*'; env.no_proxy = '*';

async function startServer() {
  const log = path.join(LOGS, `server-${process.pid}-${Date.now()}.log`);
  const out = fs.openSync(log, 'w');
  const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(WORK, 'scripts', 'private-server.mjs'), '--port', '0'], { cwd: WORK, stdio: ['ignore', out, out], env });
  let port = 0; const t0 = Date.now();
  while (Date.now() - t0 < 30000) {
    if (srv.exitCode !== null) throw new Error('server exited ' + srv.exitCode);
    try { const s = fs.readFileSync(log, 'utf8'); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(s); if (m) { port = Number(m[1]); break; } } catch (e) {}
    await sleep(150);
  }
  if (!port) throw new Error('server port timeout');
  return { proc: srv, port, log };
}

async function launch(tag) {
  const prof = path.join(TMP, `chrome-prof-${tag}-${Date.now()}`);
  fs.mkdirSync(prof, { recursive: true });
  const chrome = spawn(CH, ['--headless=new', '--no-proxy-server', '--no-first-run', '--autoplay-policy=document-user-activation-required',
    '--remote-debugging-pipe', '--user-data-dir=' + prof, '--window-size=1920,1080', 'about:blank'],
    { stdio: ['ignore', 'ignore', 'ignore', 'pipe', 'pipe'], env });
  const wpipe = chrome.stdio[3], rpipe = chrome.stdio[4];
  let nid = 0; const pending = new Map(); let buf = '';
  const rec = { consoleErrors: [], exceptions: [], httpErrors: [], networkFailed: [], voiceResponses: [] };
  rpipe.on('data', (d) => {
    buf += d.toString('utf8'); let i;
    while ((i = buf.indexOf('\0')) >= 0) {
      let msg; try { msg = JSON.parse(buf.slice(0, i)); } catch (e) { buf = buf.slice(i + 1); continue; }
      buf = buf.slice(i + 1);
      const p = msg.params || {};
      if (msg.method === 'Runtime.consoleAPICalled') {
        const text = (p.args || []).map((a) => a.value != null ? String(a.value) : (a.description || '')).join(' ').slice(0, 400);
        if (p.type === 'error') rec.consoleErrors.push(text);
      }
      if (msg.method === 'Runtime.exceptionThrown') rec.exceptions.push(((p.exceptionDetails && p.exceptionDetails.exception && p.exceptionDetails.exception.description) || p.exceptionDetails.text || '').slice(0, 500));
      if (msg.method === 'Network.responseReceived') {
        const r = p.response || {};
        if ((r.status || 0) >= 400) rec.httpErrors.push({ status: r.status, url: (r.url || '').slice(0, 200) });
        if (/audio\/voice\/|audio-sfx-events|\.wav/.test(r.url || '')) rec.voiceResponses.push({ url: (r.url || '').slice(-60), status: r.status });
      }
      if (msg.method === 'Network.loadingFailed') rec.networkFailed.push({ errorText: p.errorText, canceled: !!p.canceled, type: p.type });
      if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result); }
    }
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const id = ++nid; pending.set(id, { res, rej });
    const o = { id, method, params }; if (sessionId) o.sessionId = sessionId;
    wpipe.write(JSON.stringify(o) + '\0');
    setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method)); } }, 120000);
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
  const close = async () => {
    try { await send('Browser.close'); } catch (e) {}
    const t = Date.now();
    while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 6000) await sleep(150);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (e) {} }
    try { fs.rmSync(prof, { recursive: true, force: true }); } catch (e) {}
  };
  const rec_out = { send, S, ev, close, rec, chrome };
  return rec_out;
}

async function waitFor(ev, expr, timeout, label) {
  const t = Date.now(); let last = null;
  while (Date.now() - t < timeout) {
    try { const v = await ev(expr); last = v; if (v) return v; } catch (e) { last = 'ERR ' + e.message; }
    await sleep(250);
  }
  throw new Error('timeout ' + label + ' last=' + JSON.stringify(last).slice(0, 400));
}

const report = { schema: 'r37-sfx-events-browser-verify/1', at: new Date().toISOString(), chrome: CH, runs: {} };
const srv = await startServer();
const base = `http://127.0.0.1:${srv.port}/`;
const stateExpr = `JSON.stringify((() => { const a = window.__R37_SFX_EVENTS__; const v = window.__VOICE__; return { api: a ? a.state() : null, hasVoice: !!v, ctx: v && v.audio && v.audio.ctx ? v.audio.ctx.state : null, frame: window.__GAME_UI__ && window.__GAME_UI__.state.frame }; })())`;
const probe = async (L) => JSON.parse(await L.ev(stateExpr));
const click = async (L, x = 960, y = 500) => {
  await L.S('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await L.S('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
};
try {
  // ---------- Run A: default ----------
  {
    const L = await launch('default');
    await L.S('Page.navigate', { url: base });
    await waitFor(L.ev, `!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready)`, 90000, 'page ready');
    await waitFor(L.ev, `!!(window.__R37_SFX_EVENTS__ && window.__R37_SFX_EVENTS__.state().lastFrame !== null)`, 5000, 'module installed');
    const pre = await probe(L);
    // Before any gesture: seek around, then simulate a forward "playing" jump through frame 1534 by seeking (should be silent).
    await L.ev(`window.__GAME_UI__.api.seekFrame(1530)`);
    await sleep(300);
    await L.ev(`window.__GAME_UI__.api.seekFrame(1540)`);
    await sleep(500);
    const afterSeeksBeforeGesture = await probe(L);
    // Gesture (click on body) to arm the audio context
    await click(L);
    await waitFor(L.ev, `(() => { const v = window.__VOICE__; return !!(v && v.audio && v.audio.ctx && v.audio.ctx.state === 'running'); })()`, 15000, 'voice ctx running');
    await sleep(300);
    const armed = await probe(L);
    // Forward seek alone must stay silent even after arming
    await L.ev(`window.__GAME_UI__.api.seekFrame(1530)`);
    await sleep(250);
    const beforeFwd = await probe(L);
    await L.ev(`window.__GAME_UI__.api.seekFrame(1540)`);
    await sleep(400);
    const afterSeekFwd = await probe(L);
    // Now real playback across an event: seek to just before frame 1534, then play.
    await L.ev(`window.__GAME_UI__.api.seekFrame(1500)`);
    await sleep(300);
    await L.ev(`window.__GAME_UI__.api.play()`);
    await sleep(2600);
    await L.ev(`window.__GAME_UI__.api.pause()`);
    await sleep(300);
    const afterPlay = await probe(L);
    // Second playback window: P1's first ordinary technology 'Men-at-Arms'? owner=1 techId=222 completes at frame 1930.
    await L.ev(`window.__GAME_UI__.api.seekFrame(1920)`);
    await sleep(400);
    await L.ev(`window.__GAME_UI__.api.play()`);
    await sleep(1800);
    await L.ev(`window.__GAME_UI__.api.pause()`);
    await sleep(300);
    const afterPlayTech = await probe(L);
    report.runs.default = { pre, afterSeeksBeforeGesture, armed, beforeFwd, afterSeekFwd, afterPlay, afterPlayTech,
      consoleErrors: L.rec.consoleErrors.slice(0, 10), exceptions: L.rec.exceptions.slice(0, 10), httpErrors: L.rec.httpErrors.slice(0, 10), networkFailed: L.rec.networkFailed.slice(0, 5), voiceResponses: L.rec.voiceResponses.slice(0, 20) };
    await L.close();
  }
  // ---------- Run B: ?notifsfx=0 ----------
  {
    const L = await launch('off');
    await L.S('Page.navigate', { url: base + '?notifsfx=0' });
    await waitFor(L.ev, `!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready)`, 90000, 'page ready off');
    await L.ev(`window.__GAME_UI__.api.seekFrame(1500)`);
    await sleep(300);
    await click(L);
    await sleep(800);
    await L.ev(`window.__GAME_UI__.api.play()`);
    await sleep(2600);
    await L.ev(`window.__GAME_UI__.api.pause()`);
    await sleep(300);
    report.runs.notifsfxOff = { state: await probe(L), consoleErrors: L.rec.consoleErrors.slice(0, 10), exceptions: L.rec.exceptions.slice(0, 10) };
    await L.close();
  }
} finally {
  try { srv.proc.kill('SIGTERM'); } catch (e) {}
  try { fs.rmSync(TMP, { recursive: true, force: true }); } catch (e) {}
}
fs.writeFileSync(path.join(RESULTS, 'browser-verify.json'), JSON.stringify(report, null, 1));
const a = report.runs.default || {};
const pick = (s) => s && { enabled: s.api && s.api.enabled, armed: s.api && s.api.armed, frames: s.api && s.api.frames, steps: s.api && s.api.steps, seeks: s.api && s.api.seeks, skipped: s.api && s.api.skipped, dispatching: s.api && s.api.dispatching, log: s.api && s.api.log.slice(-6), dispatchLog: s.api && s.api.dispatchLog.slice(-6), ctx: s.ctx, frame: s.frame };
console.log(JSON.stringify({ pre: pick(a.pre), afterSeeksBeforeGesture: pick(a.afterSeeksBeforeGesture), armed: pick(a.armed), afterSeekFwd: pick(a.afterSeekFwd), afterPlay: pick(a.afterPlay), afterPlayTech: pick(a.afterPlayTech),
  off: report.runs.notifsfxOff && pick(report.runs.notifsfxOff.state), errors: { default: a.consoleErrors, defaultEx: a.exceptions, defaultHttp: a.httpErrors } }, null, 1));
