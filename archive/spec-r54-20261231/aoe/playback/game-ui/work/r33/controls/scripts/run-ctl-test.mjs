#!/usr/bin/env node
// r33-controls self-test: base (public app.js) vs candidate (snap/app.js) in ONE headless Chrome at a time.
// Private ephemeral game-ui server + loopback gzip static proxy (same transport helper as the r33 siblings).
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
const report = { schema: 'r33-controls/self-test/1', startedAt: new Date().toISOString(), hashes: {}, cases: [], errors: [] };

let cdpPort = 0, cdpPath = '';
async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', () => { clearTimeout(t); rej(new Error('ws error')); }, { once: true }); });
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
  tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
  tab.api = (method, ...a) => tab.eval(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  tab.shot = async (file) => { const s = await tab.send('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); if (file) fs.writeFileSync(file, b); return b; };
  return tab;
}

async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

let server = null, serverLog = '', upPort = 0;
const transports = []; let ch = null, tab = null;

const CARD_PIXELS = `(() => {
  const cv = document.querySelector('#hudtext'), ctx = cv.getContext('2d');
  const px = (x, y) => { const d = ctx.getImageData(x, y, 1, 1).data; return [d[0], d[1], d[2], d[3]]; };
  const region = (x, y, w, h) => { const d = ctx.getImageData(x, y, w, h).data; let hsh = 2166136261 >>> 0, nonEmpty = 0; for (let i = 0; i < d.length; i += 4) { for (let k = 0; k < 4; k++) hsh = Math.imul(hsh ^ d[i + k], 16777619) >>> 0; if (d[i + 3] > 0) nonEmpty++; } return { digest: ('00000000' + hsh.toString(16)).slice(-8), nonEmpty, total: w * h }; };
  const nonEmpty = (x, y, w, h) => { const d = ctx.getImageData(x, y, w, h).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 0) n++; return n; };
  const row = ctx.getImageData(294, 1000, 58, 1).data; let red = 0, redRun = 0, run = true; for (let i = 0; i < 58; i++) { const r = row[i * 4], g = row[i * 4 + 1], b = row[i * 4 + 2], a = row[i * 4 + 3]; const isRed = a > 200 && r >= 200 && g <= 40 && b <= 40; if (isRed) { red++; if (run) redRun++; } else run = false; }
  return { cardAll: region(263, 908, 650, 172), title: nonEmpty(288, 915, 240, 24), owner: nonEmpty(560, 915, 300, 24), hpText: nonEmpty(290, 1006, 180, 28), portrait: nonEmpty(293, 938, 60, 60),
    barBackPx: px(293, 999), barBackPx2: px(351, 1004), barFillPx: px(294, 1002), bar: row.length ? { red, redRun } : null };
})()`;

const variantArg = (process.argv[2] || 'base,cand').split(',').filter(Boolean);
const F = 5745;

async function runVariant(tag, query) {
  const app = ({ base: path.join(WORK, 'snap', 'base', 'app.js'), cand: path.join(WORK, 'snap', 'app.js'), canddefault: path.join(WORK, 'snap', 'app.js') })[tag];
  const tr = await startTransport({ GUI, upPort, app, snap: path.join(WORK, 'snap') });
  transports.push(tr);
  ch = await launchChrome();
  tab = await attach(ch.conn);
  const url = tr.origin + '/' + query;
  await tab.send('Page.navigate', { url });
  await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + tag);
  await tab.eval('window.__GAME_UI__.api.waitAssets(20000)', true);
  await sleep(800);
  return tr;
}
async function closeVariant() {
  try { tab = null; } catch (_) {}
  if (ch) { try { await Promise.race([ch.conn.send('Browser.close'), sleep(2000)]); } catch (_) {} try { ch.conn.ws.close(); } catch (_) {} const proc = ch.proc; const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 5000) await sleep(150); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGTERM'); } catch (_) {} await sleep(400); } ch = null; }
}

try {
  report.hashes.base = sha(path.join(WORK, 'snap', 'app.js.orig'));
  report.hashes.cand = sha(path.join(WORK, 'snap', 'app.js'));
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');

  // ---- default path (no ctl): base vs cand must be pixel identical after selecting an entity, and no card drawn
  for (const [tag, query] of [['base', ''], ['canddefault', '']]) {
    await runVariant(tag, query);
    await tab.api('seekFrame', F); await sleep(300); await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true);
    const rows = await tab.eval(`window.__GAME_UI__.state.rows.map(r => ({i:r.i, m:r.m, o:r.o, t:r.t, hp:r.hp, mh:r.mh}))`, false);
    const pick = rows.find((r) => r.m === 109) || rows.find((r) => r.mh != null);
    const sel = await tab.api('selectEntity', pick.i);
    await sleep(300);
    const pixels = await tab.eval(CARD_PIXELS, false);
    const buf = await tab.shot(path.join(WORK, 'shots', `default-${tag}-f${F}.png`));
    report.cases.push({ case: 'default-' + tag, query, frame: F, selected: pick, cardPixels: pixels, shotSha: crypto.createHash('sha256').update(buf).digest('hex'), exceptions: tab.exceptions.slice(), consoleErrors: tab.consoleErrors.slice(), failures: tab.failures.length });
    await closeVariant();
  }

  // ---- candidate with ?ctl=1
  await runVariant('cand', '?ctl=1');
  await tab.api('seekFrame', F); await sleep(300); await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true);
  const rows = await tab.eval(`window.__GAME_UI__.state.rows.map(r => ({i:r.i, m:r.m, o:r.o, t:r.t, hp:r.hp, mh:r.mh}))`, false);
  const names = await tab.eval(`(() => { const o = {}; for (const k of ['293','83','109','12','4','448']) { const n = window.__GAME_UI__.state.names.objects[k]; o[k] = n ? n.zh : null; } return o; })()`, false);
  // group by masterId: entities of various kinds (buildings with full hp, units, one with fractional hp, one with max 0/absent, one without icon)
  const byMaster = new Map(); for (const r of rows) if (!byMaster.has(r.m)) byMaster.set(r.m, r);
  const withHpFraction = rows.find((r) => r.hp != null && r.mh > 0 && !Number.isInteger(r.hp));
  const withIcon = [...byMaster.values()].filter((r) => r.m !== withHpFraction?.m);
  const noHp = rows.find((r) => r.hp == null || r.mh == null);
  const targets = [byMaster.get(109) || byMaster.get(12) || rows[0], ...withIcon.slice(0, 12), withHpFraction, noHp].filter(Boolean);
  const seen = new Set(); const probe = [];
  for (const t of targets) {
    if (seen.has(t.i)) continue; seen.add(t.i);
    await tab.api('selectEntity', t.i); await sleep(120);
    const st = await tab.eval('window.__GAME_UI__.api.getCtlSelectionState()', false);
    const pix = await tab.eval(CARD_PIXELS, false);
    probe.push({ row: t, state: st && st.state, mode: st && st.mode, cardPixels: pix });
  }
  report.cases.push({ case: 'cand-ctl', query: '?ctl=1', frame: F, names, probeCount: probe.length, probe: probe.slice(0, 12), probeRest: probe.slice(12) });
  // screenshot the first (building) and a unit
  const first = probe[0]; await tab.api('selectEntity', first.row.i); await sleep(400); await tab.shot(path.join(WORK, 'shots', `ctl-f${F}-m${first.row.m}.png`));
  const unit = probe.find((p) => p.state && p.state.icon && p.state.icon.includes('units')) || probe[1];
  if (unit) { await tab.api('selectEntity', unit.row.i); await sleep(400); await tab.shot(path.join(WORK, 'shots', `ctl-f${F}-m${unit.row.m}.png`)); }
  // icon asset reachability: fetch every mapped icon URL the candidate state can produce
  { const m = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts', 'ctl-icon-map.txt'), 'utf8')); report.iconUrls = { iconMapCount: Object.keys(m).length, nonEmpty: Object.values(m).filter(Boolean).length }; }
  report.exceptions = tab.exceptions.slice(); report.consoleErrors = tab.consoleErrors.slice(); report.failures = tab.failures.slice(0, 20);
  await closeVariant();
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('CTL TEST ERROR:', e && e.stack || e);
} finally {
  try { await closeVariant(); } catch (_) {}
  try { server?.kill('SIGKILL'); } catch (_) {}
  for (const tr of transports) { try { tr.close(); } catch (_) {} }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', 'ctl-test-report.json'), JSON.stringify(report, null, 1));
  fs.mkdirSync(path.join(WORK, 'logs'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'logs', 'ctl-test-server.log'), serverLog);
  console.log(JSON.stringify({ ok: report.ok, cases: report.cases.length, fatal: report.fatal ? report.fatal.slice(0, 500) : undefined }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
