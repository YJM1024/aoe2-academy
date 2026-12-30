#!/usr/bin/env node
// r33-color: headless Chrome A/B (base=public, cand=snap/, off=snap with ?colorlight=0), one instance at a time.
// Usage: node capture.mjs --variants base,cand --frames 1200,2500 --tag run1 [--perf N]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..', '..');
const { startTransport } = await import('./transport.mjs');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');
const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const frames = arg('frames', '1200').split(',').map(Number);
const variants = arg('variants', 'base,cand').split(',').filter(Boolean);
const tag = arg('tag', 'run');
const perfN = Number(arg('perf', '0')) || 0;
const SNAPS = { base: path.join(GUI, 'public'), cand: path.join(WORK, 'snap'), off: path.join(WORK, 'snap'), baseoff: path.join(GUI, 'public') };
const QUERIES = { base: '', cand: '', off: '?colorlight=0', baseoff: '?colorlight=0' };
const report = { schema: 'r33-color/capture/1', generatedAt: new Date().toISOString(), tag, frames, variants, hashes: {}, records: [], network: {} };
let cdpPort = 0, cdpPath = '';
async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); });
  let nid = 0; const pending = new Map(); const listeners = [];
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed')); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
    for (const fn of listeners) { try { fn(m); } catch (_) {} }
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const id = ++nid; const ms = method === 'Page.navigate' ? 120000 : 60000;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms);
    pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  return { ws, send, onEvent: (fn) => listeners.push(fn) };
}
async function launchChrome(prof) {
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  const args = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, '--remote-debugging-port=0', 'about:blank'];
  const proc = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env });
  proc.stderr.on('data', () => {});
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no DevToolsActivePort');
  cdpPort = dev.port; cdpPath = dev.path;
  const conn = await cdpConnect();
  return { proc, conn };
}
async function attach(conn) {
  const { targetId } = await conn.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await conn.send('Target.attachToTarget', { targetId, flatten: true });
  const tab = { targetId, sessionId, failures: [], exceptions: [], consoleErrors: [] };
  conn.onEvent((m) => {
    const p = m.params || {}; if (m.sessionId !== sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') tab.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600));
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') tab.consoleErrors.push((p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400));
    else if (m.method === 'Network.loadingFailed') tab.failures.push({ errorText: p.errorText, canceled: !!p.canceled });
  });
  tab.send = (method, params = {}) => conn.send(method, params, sessionId);
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await tab.send(d + '.enable');
  await tab.send('Network.setCacheDisabled', { cacheDisabled: true });
  await tab.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
  tab.shot = async (file) => { const s = await tab.send('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return b; };
  return tab;
}
async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }
let server = null, ch = null, transports = [];
try {
  let upPort = 0, serverLog = '';
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  for (const vtag of variants) {
    const snap = SNAPS[vtag];
    const tr = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
    transports.push(tr);
    const fetched = Buffer.from(await (await fetch(tr.origin + '/app.js')).arrayBuffer());
    report.hashes[vtag] = { app: sha(path.join(snap, 'app.js')), servedMatchesDisk: shaBuf(fetched) === sha(path.join(snap, 'app.js')) };
    const tmp = path.join(WORK, 'tmp'); fs.mkdirSync(tmp, { recursive: true });
    const prof = fs.mkdtempSync(path.join(tmp, 'prof-' + vtag + '-'));
    ch = await launchChrome(prof);
    const tab = await attach(ch.conn);
    await tab.send('Page.navigate', { url: tr.origin + '/' + QUERIES[vtag] });
    await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; return null; }, 120000, 'ready');
    await tab.eval('window.__GAME_UI__.api.waitAssets(20000)', true);
    await sleep(500);
    const vrec = { variant: vtag, frames: [], perf: null };
    for (const f of frames) {
      await tab.eval(`window.__GAME_UI__.api.seekFrame(${f})`, true);
      await waitFor(async () => (await tab.eval('window.__GAME_UI__.state.frame', false)) === f, 90000, 'frame ' + f);
      await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true);
      for (let i = 0; i < 5; i++) { await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true); await sleep(300); const s = await tab.eval('({loading:window.__GAME_UI__.state.apLoading,inflight:window.__GAME_UI__.state.apInflight,q:window.__GAME_UI__.state.apQueue.length})', false); if (s.loading === 0 && s.inflight === 0 && s.q === 0) break; }
      const stt = await tab.eval('(() => { const S = window.__GAME_UI__.state; return { frame: S.frame, renders: S.renders, lastRenderMs: S.lastRenderMs, lastRenderTotalMs: S.lastRenderTotalMs, light: S.r33Light || null, lightCalls: S.r33LightCalls || 0, lightError: S.r33LightError || null, post: S.r33Post || null, postCalls: S.r33PostCalls || 0, postError: S.r33PostError || null, litSprites: S.r34LitSprites || 0 }; })()', false);
      const shot = path.join(WORK, 'shots', tag, `${vtag}-f${f}.png`); fs.mkdirSync(path.dirname(shot), { recursive: true });
      const buf = await tab.shot(shot);
      vrec.frames.push({ ...stt, shot: path.relative(WORK, shot), sha256: shaBuf(buf), bytes: buf.length });
      process.stderr.write(`shot ${vtag} f=${f} renders=${stt.renders} lightMs=${stt.light?.ms ?? '-'} calls=${stt.lightCalls}\n`);
    }
    if (perfN > 0) {
      const times = [];
      for (const f of frames.slice(0, 3)) {
        for (let i = 0; i < perfN; i++) {
          const t = await tab.eval(`(async () => { const t0 = performance.now(); await window.__GAME_UI__.api.seekFrame(${f}); const S = window.__GAME_UI__.state; return { wall: performance.now() - t0, r: S.lastRenderMs, rt: S.lastRenderTotalMs, renders: S.renders }; })()`, true);
          times.push({ f, ...t });
        }
      }
      const arr = (k) => times.map((x) => x[k]).filter((x) => typeof x === 'number').sort((a, b) => a - b);
      const stat = (a) => a.length ? { n: a.length, min: +a[0].toFixed(2), p50: +a[Math.floor(a.length * 0.5)].toFixed(2), p95: +a[Math.floor(a.length * 0.95)].toFixed(2), max: +a[a.length - 1].toFixed(2), mean: +(a.reduce((s, x) => s + x, 0) / a.length).toFixed(2) } : null;
      vrec.perf = { renderMs: stat(arr('r')), renderTotalMs: stat(arr('rt')), wallMs: stat(arr('wall')), raw: times };
    }
    vrec.network = { failures: tab.failures.length, exceptions: tab.exceptions, consoleErrors: tab.consoleErrors };
    report.network[vtag] = vrec.network;
    report.records.push(vrec);
    try { await Promise.race([ch.conn.send('Browser.close'), sleep(2000)]); } catch (_) { }
    try { ch.conn.ws.close(); } catch (_) { }
    { const t = Date.now(); while (ch.proc.exitCode === null && ch.proc.signalCode === null && Date.now() - t < 6000) await sleep(150); if (ch.proc.exitCode === null && ch.proc.signalCode === null) { try { ch.proc.kill('SIGTERM'); } catch (_) { } await sleep(200); } }
    ch = null; await sleep(400);
  }
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('CAPTURE ERROR:', e && e.stack || e);
} finally {
  if (ch) { try { ch.conn.ws.close(); } catch (_) { } const proc = ch.proc; const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 4000) await sleep(150); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGKILL'); } catch (_) { } } }
  try { server?.kill('SIGKILL'); } catch (_) { }
  for (const tr of transports) { try { tr.close(); } catch (_) { } }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'out'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'out', `capture-${tag}.json`), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ ok: report.ok, n: report.records.length, fatal: report.fatal ? report.fatal.slice(0, 500) : undefined, network: report.network }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
