#!/usr/bin/env node
// r35-controls self-test: base (public app.js served from snap/app.js.orig override) vs candidate (snap/app.js).
// One headless Chrome per variant; private ephemeral game-ui server + loopback gzip static proxy.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(DIR, '..');
const GUI = path.resolve(WORK, '..', '..', '..');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');
const report = { schema: 'r35-controls/self-test/1', startedAt: new Date().toISOString(), hashes: {}, cases: [], errors: [] };

let cdpPort = 0, cdpPath = '';
async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', () => { clearTimeout(t); rej(new Error('ws error')); }, { once: true }); });
  let nid = 0; const pending = new Map(); const listeners = [];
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
  return { proc, prof, conn: await cdpConnect() };
}

async function attach(conn) {
  const { targetId } = await conn.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await conn.send('Target.attachToTarget', { targetId, flatten: true });
  const tab = { targetId, sessionId, failures: [], exceptions: [], consoleErrors: [] };
  conn.onEvent((m) => {
    const p = m.params || {}; if (m.sessionId !== sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') tab.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600));
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') tab.consoleErrors.push((p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400));
    else if (m.method === 'Network.loadingFailed') tab.failures.push({ requestId: p.requestId, errorText: p.errorText, canceled: !!p.canceled });
  });
  tab.send = (method, params = {}) => conn.send(method, params, sessionId);
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await tab.send(d + '.enable');
  await tab.send('Network.setCacheDisabled', { cacheDisabled: true });
  await tab.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
  tab.api = (method, ...a) => tab.eval(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  tab.shot = async (file) => { const s = await tab.send('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (file) fs.writeFileSync(file, b); return b; };
  await tab.send('Page.addScriptToEvaluateOnNewDocument', { source: "window.__errs=[];window.addEventListener('error',e=>window.__errs.push(String(e.message||e)));window.addEventListener('unhandledrejection',e=>window.__errs.push('rej:'+String(e.reason)));" });
  return tab;
}

async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

let server = null, serverLog = '', upPort = 0;
const transports = []; let ch = null, tab = null, curTr = null;

const PIXELS = `(() => {
  const cv = document.querySelector('#minimap');
  const c = cv.getContext('2d');
  const map = {};
  for (let y = 0; y < cv.height; y += 4) for (let x = 0; x < cv.width; x += 4) { const d = c.getImageData(x, y, 1, 1).data; const k = d[0] + ',' + d[1] + ',' + d[2]; map[k] = (map[k] || 0) + 1; }
  const top = Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, 10);
  const hc = document.querySelector('#hudtext'); const hx = hc.getContext('2d');
  const region = (x, y, w, h) => { const d = hx.getImageData(x, y, w, h).data; let nonEmpty = 0, hsh = 2166136261 >>> 0; for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 0) nonEmpty++; for (let k = 0; k < 4; k++) hsh = Math.imul(hsh ^ d[i + k], 16777619) >>> 0; } return { nonEmpty, digest: ('00000000' + (hsh >>> 0).toString(16)).slice(-8) }; };
  const d = hx.getImageData(294, 1002, 58, 1).data; let red = 0; for (let i = 0; i < 58; i++) if (d[i * 4 + 3] > 200 && d[i * 4] >= 200 && d[i * 4 + 1] <= 40 && d[i * 4 + 2] <= 40) red++;
  return { mmW: cv.width, mmH: cv.height, top, card: region(263, 908, 650, 172), red };
})()`;

const F = 5745;
const variants = [
  ['base', ''],
  ['cand-default', ''],
  ['cand-ctl0', '?ctl=0'],
  ['cand-mmcolor0', '?mmcolor=0'],
  ['cand-off', '?ctl=0&mmcolor=0'],
];

async function runVariant(tag, query) {
  const app = tag === 'base' ? path.join(WORK, 'snap', 'app.js.orig') : path.join(WORK, 'snap', 'app.js');
  const tr = await startTransport({ GUI, upPort, app, snap: path.join(WORK, 'snap') });
  transports.push(tr); curTr = tr;
  ch = await launchChrome();
  tab = await attach(ch.conn);
  const url = tr.origin + '/' + query;
  await tab.send('Page.navigate', { url });
  await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + tag);
  await tab.eval('window.__GAME_UI__.api.waitAssets(20000)', true);
  await sleep(600);
  return tr;
}
async function closeVariant() {
  try { tab = null; } catch (_) {}
  if (ch) { try { await Promise.race([ch.conn.send('Browser.close'), sleep(2000)]); } catch (_) {} try { ch.conn.ws.close(); } catch (_) {} const proc = ch.proc; const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 5000) await sleep(150); if (proc.exitCode === null) try { proc.kill('SIGKILL'); } catch (_) {} }
  ch = null;
}

try {
  report.hashes.baseApp = sha(path.join(WORK, 'snap', 'app.js.orig'));
  report.hashes.candApp = sha(path.join(WORK, 'snap', 'app.js'));
  report.hashes.candCss = sha(path.join(WORK, 'snap', 'app.css'));
  server = spawn(process.execPath, ['--max-old-space-size=512', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  for (const [tag, query] of variants) {
    await runVariant(tag, query);
    await tab.api('seekFrame', F); await sleep(300); await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true);
    const rows = await tab.eval("window.__GAME_UI__.state.rows.map(r => ({i:r.i, m:r.m, o:r.o, t:r.t, hp:r.hp, mh:r.mh}))", false);
    const pick = rows.find((r) => r.m === 109) || rows.find((r) => r.mh != null);
    await tab.api('selectEntity', pick.i); await sleep(500);
    const pix = await tab.eval(PIXELS, false);
    const mmState = await tab.eval("window.__GAME_UI__.api.getMinimapColorState ? window.__GAME_UI__.api.getMinimapColorState() : null", false);
    const ctlState = await tab.eval("window.__GAME_UI__.api.getCtlSelectionState ? window.__GAME_UI__.api.getCtlSelectionState() : null", false);
    const shot = await tab.shot(path.join(WORK, 'shots', `st-${tag}-f${F}.png`));
    report.cases.push({ case: tag, query, frame: F, selected: pick, pixels: pix, mmState, ctlState, shotSha: shaBuf(shot), exceptions: tab.exceptions.slice(), consoleErrors: tab.consoleErrors.slice(), pageErrors: await tab.eval('window.__errs||[]', false), failures: tab.failures.length, transport: { staticHits: curTr.transport.staticHits, staticMisses: curTr.transport.staticMisses.slice(0, 10), apiErrors: curTr.transport.apiErrors.slice(0, 5) } });
    await closeVariant();
  }
  // unit + no-hp selection probes on candidate default (same session as drag test below)
  // drag test on candidate default
  await runVariant('cand-drag', '');
  await tab.api('seekFrame', F); await sleep(300);
  const before = await tab.api('getCameraState');
  await tab.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 700, y: 500, button: 'left', clickCount: 1 });
  await tab.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 760, y: 520, button: 'left' });
  await tab.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 760, y: 520, button: 'left', clickCount: 1 });
  await sleep(400);
  const after = await tab.api('getCameraState');
  report.drag = { before, after, switchedManual: after.manual === true && before.manual === false };
  // selection-card edge cases: a unit (fractional HP), a no-HP object, then restores town center
  { const rows = await tab.eval("window.__GAME_UI__.state.rows.map(r => ({i:r.i, m:r.m, o:r.o, t:r.t, hp:r.hp, mh:r.mh}))", false);
    const unit = rows.find(r => r.t === 70 && r.hp != null && r.mh > 0 && !Number.isInteger(r.hp)) || rows.find(r => r.t === 70 && r.mh > 0);
    const noHp = rows.find(r => r.hp == null || r.mh == null);
    report.selectionProbes = [];
    for (const [label, row] of [['unit', unit], ['noHp', noHp]]) {
      if (!row) continue;
      await tab.api('selectEntity', row.i); await sleep(250);
      const st = await tab.eval("window.__GAME_UI__.api.getCtlSelectionState()", false);
      report.selectionProbes.push({ label, row, state: st && st.state });
    }
  }
  report.exceptions = tab.exceptions.slice(); report.consoleErrors = tab.consoleErrors.slice();
  await closeVariant();
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('TEST ERROR:', e && e.stack || e);
} finally {
  try { await closeVariant(); } catch (_) {}
  try { server?.kill('SIGKILL'); } catch (_) {}
  for (const tr of transports) { try { tr.close(); } catch (_) {} }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', 'selftest-report.json'), JSON.stringify(report, null, 1));
  fs.mkdirSync(path.join(WORK, 'logs'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'logs', 'selftest-server.log'), serverLog);
  console.log(JSON.stringify({ ok: report.ok, cases: report.cases.length, fatal: report.fatal ? report.fatal.slice(0, 800) : undefined }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
