#!/usr/bin/env node
// r38-fx self-test: boot the page from frozen snapshots through a loopback gzip transport + private ephemeral
// upstream server, read api.getFxRules() (pure rule functions only; no rendering path changed), assert self-test,
// capture a few frames for base vs candidate byte comparison, record console/network errors.
// Usage: node scripts/fx_selftest.mjs [--frames 1437,1757,6318] [--out results/selftest.json]
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const argv = process.argv.slice(2);
const arg = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 ? argv[i + 1] : def; };
const frames = arg('frames', '1437,1757,6318').split(',').map(Number).filter(Number.isFinite);
const outFile = arg('out', 'results/selftest.json');
const SNAPS = { base: path.resolve(WORK, 'tmp/snap-base'), cand: path.resolve(WORK, 'cand') };

let cdpPort = 0, cdpPath = '';
async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
  let nid = 0; const pending = new Map(); const listeners = [];
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed while awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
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
async function launchChrome() {
  const tmp = path.join(WORK, 'tmp', 'chrome'); fs.mkdirSync(tmp, { recursive: true });
  const prof = path.join(tmp, 'prof-' + Date.now() + '-' + Math.random().toString(36).slice(2, 7)); fs.mkdirSync(prof, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  const args = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank'];
  const proc = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env });
  proc.stderr.on('data', () => {});
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no DevToolsActivePort for ' + prof);
  cdpPort = dev.port; cdpPath = dev.path;
  const conn = await cdpConnect();
  return { proc, prof, args, conn };
}
async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

const report = { schema: 'r38-fx/selftest/1', generatedAt: new Date().toISOString(), work: WORK, node: process.version, platform: process.platform, chrome: CHROME, frames, records: [], network: {}, hashes: {} };
let server = null; let serverLog = ''; let upPort = 0;
const transports = {}; const tabs = [];
const launchTabs = [];
try {
  // base snapshot = current public, frozen copy under tmp/snap-base (identical bytes; public is read-only for this work)
  fs.mkdirSync(SNAPS.base, { recursive: true });
  const baseApp = path.join(GUI, 'public', 'app.js');
  const baseIdx = path.join(GUI, 'public', 'index.html');
  fs.copyFileSync(baseApp, path.join(SNAPS.base, 'app.js'));
  fs.copyFileSync(baseIdx, path.join(SNAPS.base, 'index.html'));
  fs.copyFileSync(path.join(GUI, 'public', 'app.css'), path.join(SNAPS.base, 'app.css'));
  fs.copyFileSync(path.join(GUI, 'public', 'ui-fonts.js'), path.join(SNAPS.base, 'ui-fonts.js'));

  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  report.upstream = { pid: server.pid, port: upPort };
  const variants = [];
  for (const tag of ['base', 'cand']) {
    const snap = SNAPS[tag];
    const tr = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
    transports[tag] = tr;
    const fetched = Buffer.from(await (await fetch(tr.origin + '/app.js')).arrayBuffer());
    variants.push({ tag, snap, origin: tr.origin, url: tr.origin + '/' });
    report.hashes[tag] = { app: sha(path.join(snap, 'app.js')), servedAppMatchesDisk: crypto.createHash('sha256').update(fetched).digest('hex') === sha(path.join(snap, 'app.js')) };
    if (report.hashes[tag].servedAppMatchesDisk !== true) throw new Error('served app.js mismatch for ' + tag);
  }

  for (const v of variants) {
    const ch = await launchChrome();
    const tag = v.tag;
    const tab = { tag, origin: v.origin, conn: ch.conn, reqUrl: new Map(), failures: [], responses: [], exceptions: [], consoleErrors: [], reqs: 0 };
    ch.conn.onEvent((m) => {
      const p = m.params || {};
      if (m.sessionId !== tab.sessionId) return;
      if (m.method === 'Runtime.exceptionThrown') tab.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600));
      else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') tab.consoleErrors.push((p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500));
      else if (m.method === 'Network.requestWillBeSent') { tab.reqs++; tab.reqUrl.set(p.requestId, p.request.url); }
      else if (m.method === 'Network.responseReceived') tab.responses.push({ url: (p.response?.url || '').replace(v.origin, ''), status: p.response?.status });
      else if (m.method === 'Network.loadingFailed') tab.failures.push({ url: (tab.reqUrl.get(p.requestId) || '').replace(v.origin, ''), errorText: p.errorText, canceled: !!p.canceled });
    });
    tabs.push(tab);
    const { targetId } = await ch.conn.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await ch.conn.send('Target.attachToTarget', { targetId, flatten: true });
    tab.sessionId = sessionId; tab.targetId = targetId;
    tab.send = (method, params = {}) => ch.conn.send(method, params, sessionId);
    for (const d of ['Runtime', 'Page', 'Network', 'Log']) await tab.send(d + '.enable');
    await tab.send('Network.setCacheDisabled', { cacheDisabled: true });
    await tab.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
    tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
    tab.api = (method, ...a) => tab.eval(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
    report['window_' + tag] = await (async () => { await tab.send('Page.navigate', { url: v.url }); await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + tag); await tab.api('waitAssets', 20000); await sleep(700); return tab.eval('JSON.stringify({ w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio, q: location.search })', false); })();

    // read the FX rule self-test
    const fx = JSON.parse(await tab.eval('JSON.stringify(window.__GAME_UI__.api.getFxRules())', false));
    report.records.push({ variant: tag, fxSelfTest: fx.selfTest, rulesOpen: fx.rules.open, rulesImplemented: fx.rules.implemented });
    // default rendering unchanged: capture frames (pause, seek, manual camera none => default follow) and hash
    for (const f of frames) {
      await tab.api('setSpeed', 1); await sleep(100);
      await tab.api('seekFrame', f);
      await waitFor(async () => { const s = await tab.eval('(() => { const s = window.__GAME_UI__.api.getState(); return { playing: s.playing, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows }; })()', false); return s.playing === false && s.frame === f && s.dataFrame === f && s.rows > 0; }, 90000, `seek ${tag} ${f}`);
      await sleep(600);
      const shot = await tab.send('Page.captureScreenshot', { format: 'png' });
      const buf = Buffer.from(shot.data, 'base64');
      const file = path.join(WORK, 'shots', `${tag}-f${f}.png`); fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, buf);
      report.records.push({ variant: tag, frame: f, shotSha256: crypto.createHash('sha256').update(buf).digest('hex'), bytes: buf.length });
    }
    report.network[tag] = { requests: tab.reqs, httpErrors: tab.responses.filter((r) => r.status >= 400), exceptions: tab.exceptions, consoleErrors: tab.consoleErrors, failureTotal: tab.failures.length, nonCanceled: tab.failures.filter((f) => !f.canceled).length };
    try { await Promise.race([ch.conn.send('Browser.close'), sleep(2000)]); } catch (_) {}
    try { ch.conn.ws.close(); } catch (_) {}
    { const t = Date.now(); while (ch.proc.exitCode === null && ch.proc.signalCode === null && Date.now() - t < 5000) await sleep(150); if (ch.proc.exitCode === null && ch.proc.signalCode === null) { try { ch.proc.kill('SIGTERM'); } catch (_) {} await sleep(600); } }
    launchTabs.push({ ch, prof: ch.prof });
    await sleep(400);
  }
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('FX SELFTEST ERROR:', e && e.stack || e);
  for (const tab of tabs) report.network[tab.tag] = { requests: tab.reqs, exceptions: tab.exceptions, consoleErrors: tab.consoleErrors, failureTotal: tab.failures.length };
} finally {
  for (const tab of tabs) { try { await Promise.race([tab.conn.send('Browser.close'), sleep(2000)]); } catch (_) {} try { tab.conn.ws.close(); } catch (_) {} }
  for (const { ch } of launchTabs) {
    try { const proc = ch.proc, prof = ch.prof;
      if (proc) { const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 4000) await sleep(150); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGTERM'); } catch (_) {} await sleep(800); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGKILL'); } catch (_) {} } } }
      try { const out = (await import('node:child_process')).execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!prof || !l.includes(prof) || l.includes('ps -axo')) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
    } catch (_) {}
  }
  try { server?.kill('SIGKILL'); } catch (_) {}
  for (const t of Object.values(transports)) { try { t.close(); } catch (_) {} }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.mkdirSync(path.join(WORK, 'logs'), { recursive: true });
  fs.writeFileSync(path.resolve(WORK, outFile), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(WORK, 'logs', 'fx-selftest-server.log'), serverLog);
  console.log(JSON.stringify({ ok: report.ok, records: report.records.map((r) => r.variant ? (r.frame ? `${r.variant} f${r.frame} ${String(r.shotSha256).slice(0, 12)}` : `${r.variant} selfTest=${r.fxSelfTest && r.fxSelfTest.ok}`) : r), network: Object.fromEntries(Object.entries(report.network || {}).map(([k, v]) => [k, { reqs: v.requests, httpErr: (v.httpErrors || []).length, ex: (v.exceptions || []).length, cerr: (v.consoleErrors || []).length, fail: v.failureTotal, nonCanceled: v.nonCanceled }])), fatal: report.fatal ? report.fatal.slice(0, 400) : undefined }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
