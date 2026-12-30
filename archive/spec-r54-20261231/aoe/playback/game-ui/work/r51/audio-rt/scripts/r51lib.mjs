// r44-audio-rt shared helpers, adapted for R51 (r51-audio-rt): Chrome serial lock work/r51/.chrome-lock (retry 4 s, wait cap 60 min),
// R51 memory gate (free >= 1700 MB, or lead-approved fallback), minimal CDP driver, snapshot-server live-URL loader.
// Loopback CDP never goes through the harness proxy.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

export const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(SCRIPT_DIR, '..');                 // work/r51/audio-rt
export const GUI = path.resolve(ROOT, '..', '..', '..');          // playback/game-ui
export const PUBLIC = path.join(GUI, 'public');
export const SNAPSHOT = path.join(ROOT, 'snapshot');   // R51: read-only copy of public/ served by the private snapshot server
export const LOCK = path.resolve(ROOT, '..', '.chrome-lock');      // work/r51/.chrome-lock
export const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const TMP = path.join(ROOT, 'tmp');
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
export const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');
export let LIVE = process.env.R51_LIVE_ORIGIN || 'http://127.0.0.1:54420';
export function setLive(o) { LIVE = o; }

export function vmstat() {
  try {
    const out = execFileSync('vm_stat', { encoding: 'utf8' });
    const page = Number(/page size of (\d+) bytes/.exec(out)?.[1] || 16384);
    const g = (k) => { const m = new RegExp('^' + k + ':\\s*(\\d+)', 'm').exec(out); return m ? Number(m[1]) : 0; };
    const freeMB = g('Pages free') * page / 1048576;
    const inactiveMB = g('Pages inactive') * page / 1048576;
    const purgeMB = g('Pages purgeable') * page / 1048576;
    const specMB = g('Pages speculative') * page / 1048576;
    const reclaimMB = inactiveMB + purgeMB + specMB;
    let pressure = null; try { pressure = Number(execFileSync('sysctl', ['-n', 'kern.memorystatus_vm_pressure_level'], { encoding: 'utf8' }).trim()); } catch (_) {}
    return { page, freeMB: Math.round(freeMB), inactiveMB: Math.round(inactiveMB), reclaimMB: Math.round(reclaimMB), availableMB: Math.round(freeMB + reclaimMB), freePlusInactiveMB: Math.round(freeMB + inactiveMB), pressure };
  } catch (e) { return null; }
}
export function memGate() {
  const v = vmstat();
  const ff = Math.round(os.freemem() / 1048576);
  return { vm: v, osFreeMB: ff, at: new Date().toISOString() };
}
// R51 memory gate (ROUND-PLAN: free >= 1700 MB before launch; Lead 02:11 fallback allowed when free stays low:
// free >= 300 MB AND kern.memorystatus_vm_pressure_level == 1 AND inactive+free >= 4096 MB; the fallback is recorded).
export function memGateDecision(v = vmstat()) {
  if (!v) return { ok: false, mode: 'no-vmstat' };
  if (v.freeMB >= 1700) return { ok: true, mode: 'strict-free>=1700', vm: v };
  const fb = v.freeMB >= 300 && v.pressure === 1 && v.freePlusInactiveMB >= 4096;
  if (fb) return { ok: true, mode: 'lead-fallback: free>=300 & pressure==1 & free+inactive>=4096', vm: v };
  return { ok: false, mode: 'below', vm: v };
}
export async function waitMem({ minFreeMB = 1700, maxWaitMs = 600000, log = () => {} } = {}) {
  const t0 = Date.now();
  for (;;) {
    const m = memGate();
    const d = memGateDecision(m.vm);
    if (d.ok) return { ...m, decision: d };
    if (Date.now() - t0 > maxWaitMs) { const e = new Error('MEM_GATE: ' + JSON.stringify(m) + ' after ' + maxWaitMs + 'ms'); e.code = 'MEM_GATE'; e.mem = m; throw e; }
    await sleep(3000);
  }
}
/** Chrome serial lock: mkdir work/r51/.chrome-lock + owner.txt; retry 4 s until deadline (60 min max). Returns release(). */
export async function acquireLock({ log = () => {}, retryMs = 4000, maxWaitMs = 60 * 60 * 1000 } = {}) {
  fs.mkdirSync(path.dirname(LOCK), { recursive: true });
  const t0 = Date.now();
  let attempt = 0;
  for (;;) {
    attempt++;
    try {
      fs.mkdirSync(LOCK);
      const claim = path.join(LOCK, 'owner.txt');
      fs.writeFileSync(claim, `owner: r51-audio-rt\npid: ${process.pid}\nacquired_at: ${new Date().toISOString()}\nattempt: ${attempt}\nlabel: r51-audio-rt runtime probe\n`);
      log('[lock] acquired_at ' + new Date().toISOString());
      log('[lock] acquired ' + LOCK + ' attempt=' + attempt + ' at ' + new Date().toISOString());
      return function release() {
        try {
          const o = fs.readFileSync(claim, 'utf8');
          if (o.includes('pid: ' + process.pid + '\n')) { fs.unlinkSync(claim); fs.rmdirSync(LOCK); log('[lock] released ' + LOCK + ' at ' + new Date().toISOString()); } else { log('[lock] release refused: owner.txt not ours: ' + JSON.stringify(o.slice(0, 120))); }
        } catch (e) { log('[lock] release skipped/failed: ' + e.message); }
      };
    } catch (e) {
      if (e.code !== 'EEXIST') throw e;
      if (Date.now() - t0 > maxWaitMs) throw new Error('LOCK_WAIT_TIMEOUT: ' + LOCK + ' busy for ' + maxWaitMs + ' ms');
      log('[lock] busy (' + new Date().toISOString() + ') attempt=' + attempt + ' — retry in ' + (retryMs / 1000) + ' s');
      await sleep(retryMs);
    }
  }
}

/** R51: start the private snapshot server (server.mjs copy whose PUBLIC is work/r51/audio-rt/snapshot, read-only public copy). */
export async function openSnapshotServer({ log = () => {} } = {}) {
  const script = path.join(SCRIPT_DIR, 'server_snapshot.mjs');
  const srv = spawn(process.execPath, ['--max-old-space-size=640', script, '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  let out = '', err = '', origin = null;
  srv.stdout.on('data', (d) => { out += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(out); if (m && !origin) origin = 'http://127.0.0.1:' + m[1]; });
  srv.stderr.on('data', (d) => { err += d.toString(); });
  const t0 = Date.now();
  while (!origin && Date.now() - t0 < 60000) await sleep(150);
  if (!origin) { try { srv.kill('SIGKILL'); } catch (_) {} throw new Error('snapshot server did not start: ' + (err || out).slice(0, 500)); }
  log('[snapshot-server] pid=' + srv.pid + ' origin=' + origin);
  const close = async () => { try { srv.kill('SIGTERM'); } catch (_) {} const t = Date.now(); while (srv.exitCode === null && srv.signalCode === null && Date.now() - t < 4000) await sleep(100); if (srv.exitCode === null && srv.signalCode === null) { try { srv.kill('SIGKILL'); } catch (_) {} } };
  return { origin, pid: srv.pid, close, get stderr() { return err; } };
}

export function makeReport(schema) {
  return { schema, generatedAt: new Date().toISOString(), checks: [], measurements: {}, phases: [], exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], network: { responses: [], failures: [] }, preflight: {} };
}
export function makeCheck(report) {
  return function check(name, ok, detail = '') {
    const c = { name, ok: !!ok, status: ok ? 'PASS' : 'FAIL', detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1500) };
    report.checks.push(c); console.log(`${c.status}  ${name}  [${c.detail.slice(0, 240)}]`); return c.ok;
  };
}

/** Minimal CDP driver over the LIVE default server (no private server, no snapshot proxy). */
export async function openChrome({ report, profileTag = 'prof', extraArgs = [], log = () => {}, minFreeMB = 1700, positionals = [] }) {
  const gate = await waitMem({ minFreeMB, log });
  report.preflight = { ...(report.preflight || {}), memGate: gate };
  fs.mkdirSync(TMP, { recursive: true });
  const profileDir = path.join(TMP, profileTag + '-' + process.pid + '-' + Date.now());
  fs.mkdirSync(profileDir, { recursive: true });
  report.preflight = { ...(report.preflight || {}), memBeforeChrome: memGate(), profileDirRel: path.relative(ROOT, profileDir), chrome: CHROME, snapshotServed: true };
  log('[mem] before chrome ' + JSON.stringify(memGate()));
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  const chromeArgs = ['--headless=new', '--no-proxy-server', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling',
    '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--autoplay-policy=document-user-activation-required', '--password-store=basic', '--use-mock-keychain',
    '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, ...extraArgs, ...positionals, 'about:blank'];
  report.chromeArgs = chromeArgs.map((a) => a.startsWith('--user-data-dir=') ? '--user-data-dir=<profile>' : a);
  const chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env });
  const errPath = path.join(ROOT, 'logs', 'chrome-stderr-' + profileTag + '.log');
  fs.mkdirSync(path.dirname(errPath), { recursive: true });
  const errLog = fs.createWriteStream(errPath, { flags: 'a' }); chrome.stderr.on('data', (d) => errLog.write(d));
  report.chromePid = chrome.pid; report.chromeStderr = path.relative(ROOT, errPath);
  const ws = await (async () => {
    const devFile = path.join(profileDir, 'DevToolsActivePort');
    const t0 = Date.now();
    while (Date.now() - t0 < 30000) { if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) return new WebSocket('ws://127.0.0.1:' + l[0] + l[1]); } await sleep(100); }
    throw new Error('DevToolsActivePort timeout');
  })();
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 30000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
  report.preflight.memAtWsOpen = memGate();
  let sessionId = null, nextId = 1; const pending = new Map();
  let phase = 'init';
  const phaseMark = (label) => { phase = label; report.phases.push({ label, at: new Date().toISOString() }); };
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (evt) => {
    const m = JSON.parse(typeof evt.data === 'string' ? evt.data : Buffer.from(evt.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.sessionId && sessionId && m.sessionId !== sessionId) return;
    const p = m.params || {};
    if (m.method === 'Runtime.exceptionThrown') report.exceptions.push({ phase, text: String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 800) });
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') report.consoleErrors.push({ phase, text: (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 600) });
    else if (m.method === 'Log.entryAdded' && p.entry?.level === 'error') report.logErrors.push({ phase, text: (p.entry.text || '').slice(0, 300), url: (p.entry.url || '').replace(LIVE, '') });
    else if (m.method === 'Network.responseReceived') { const r = { phase, url: (p.response?.url || '').replace(LIVE, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type }; if (r.status >= 400) report.httpErrors.push(r); report.network.responses.push(r); }
    else if (m.method === 'Network.loadingFailed') report.network.failures.push({ phase, errorText: p.errorText, type: p.type, canceled: !!p.canceled });
  });
  const cdp = (method, params = {}) => new Promise((res, rej) => {
    if (ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')'));
    const id = nextId++;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout: ' + method)); }, 180000);
    pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  const ev = async (expression, awaitPromise = false) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
  const shot = async (name) => { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); const f = path.join(ROOT, 'results', name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); report.shots = report.shots || []; report.shots.push({ file: path.relative(ROOT, f), bytes: b.length, sha256: shaBuf(b) }); return f; };
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
  await cdp('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const waitFor = async (fn, timeout = 120000, label = 'cond') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
  const goto = async (url, label = 'goto') => {
    phaseMark(label);
    await cdp('Page.navigate', { url });
    try { await cdp('Page.bringToFront'); } catch (_) {}
    const t0 = Date.now();
    await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors && s.errors.length) throw new Error('page errors ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
    report.bootMs = report.bootMs || {}; report.bootMs[label] = Date.now() - t0;
    return Date.now() - t0;
  };
  const close = async () => {
    try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close'), sleep(2000)]); } catch (_) {}
    try { ws?.close(); } catch (_) {}
    const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 6000) await sleep(150);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(800); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } }
    await sleep(300);
    try { fs.rmSync(profileDir, { recursive: true, force: true }); report.preflight.profileDeleted = !fs.existsSync(profileDir); } catch (e) { report.preflight.profileDeleteError = e.message; }
    report.preflight.memAfterClose = memGate();
  };
  return { cdp, ev, goto, waitFor, shot, phaseMark, close, chrome, get phase() { return phase; }, get profileDir() { return profileDir; } };
}
