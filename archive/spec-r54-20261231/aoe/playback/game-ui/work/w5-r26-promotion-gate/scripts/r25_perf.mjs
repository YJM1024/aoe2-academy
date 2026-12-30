#!/usr/bin/env node
// W5-R25 promotion gate — lightweight perf/rAF observation of promoted snapshot vs R24 base.
// 15 s of rAF intervals + app render counters per variant in fresh headless=new --disable-gpu Chrome; counts
// /mainmenu/ and /api/visibility requests. Private ephemeral server.mjs + loopback gzip transport. Not a gate.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import os from 'node:os';
import { startTransport } from './transport.mjs';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.resolve(WORK, '..', '..');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const variants = arg('variants', 'base,new').split(',');
const MS = Number(arg('ms', 15000));
const SNAPS = { base: path.join(WORK, 'snapshot-base'), new: path.join(WORK, 'snapshot-new') };
const report = { schema: 'w5-r25-promotion-gate/perf/1', generatedAt: new Date().toISOString(), ms: MS, loadavgStart: os.loadavg(), cpus: os.cpus().length, variants: {}, hashes: {} };
let server = null, upPort = 0, serverLog = '';
const cc = (cmd, args) => { try { return execFileSync(cmd, args, { encoding: 'utf8' }).trim(); } catch (e) { return 'ERR ' + e.message; } };
async function main() {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  for (let i = 0; i < 100 && !upPort; i++) await sleep(150);
  if (!upPort) throw new Error('no upstream port');
  for (const tag of variants) {
    const snap = SNAPS[tag]; const tr = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
    report.hashes[tag] = { app: sha(path.join(snap, 'app.js')), css: sha(path.join(snap, 'app.css')), index: sha(path.join(snap, 'index.html')) };
    const tmp = path.join(WORK, 'tmp', 'perf'); fs.mkdirSync(tmp, { recursive: true });
    const prof = path.join(tmp, 'prof-' + tag + '-' + Date.now()); fs.mkdirSync(prof, { recursive: true });
    const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
    const args = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank'];
    if (!args.includes('--headless=new') || !args.includes('--disable-gpu')) throw new Error('refusing non-headless / gpu on');
    const proc = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env }); proc.stderr.on('data', () => {});
    let dev = null; const devFile = path.join(prof, 'DevToolsActivePort');
    for (let i = 0; i < 120 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
    if (!dev) throw new Error('no devtools port');
    const ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
    await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
    let nid = 0; const pending = new Map(); const events = { reqs: [], responses: [], errors: [], exceptions: [] }; const reqUrl = new Map();
    let sid = null;
    ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
      if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (p) { m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } return; }
      if (m.sessionId !== sid) return; const p = m.params || {};
      if (m.method === 'Network.requestWillBeSent') { reqUrl.set(p.requestId, p.request.url); events.reqs.push(p.request.url.replace(tr.origin, '')); }
      else if (m.method === 'Network.responseReceived') events.responses.push({ url: (p.response.url || '').replace(tr.origin, ''), status: p.response.status, type: p.type });
      else if (m.method === 'Network.loadingFailed') events.errors.push({ url: (reqUrl.get(p.requestId) || '').replace(tr.origin, ''), errorText: p.errorText, canceled: !!p.canceled });
      else if (m.method === 'Runtime.exceptionThrown') events.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 400));
      else if (m.method === 'Log.entryAdded') { if (p.entry?.level === 'error' || p.entry?.level === 'warning') events.errors.push({ log: p.entry.level, text: (p.entry.text || '').slice(0, 200), url: (p.entry.url || '').replace(tr.origin, '') }); }
    });
    const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
    sid = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
    const t = (m, p) => send(m, p, sid);
    for (const d of ['Runtime', 'Page', 'Network', 'Log']) await t(d + '.enable');
    await t('Network.setCacheDisabled', { cacheDisabled: true });
    await t('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
    const ev = async (expr, awaitP = true) => { const r = await t('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: awaitP, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
    const v = { loadavgBefore: os.loadavg(), uptime: cc('uptime', []) };
    await t('Page.navigate', { url: tr.origin + '/' });
    for (let i = 0; i < 600; i++) { try { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) break; } catch (_) {} await sleep(150); }
    await ev('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(800);
    const before = await ev('window.__GAME_UI__.api.getState()', false);
    await ev('window.__GAME_UI__.api.seekFrame(1200)', true); await sleep(300);
    await ev('window.__GAME_UI__.api.setSpeed(1)', true); await sleep(100);
    await ev("document.querySelector('#btn-play').click(); 1", false); await sleep(150);
    const probe = await ev(`(async () => {
      const api = window.__GAME_UI__.api; const s0 = api.getState();
      const iv = []; let last = performance.now(); const tEnd = last + ${MS};
      await new Promise((resolve) => { const loop = (ts) => { const now = performance.now(); iv.push(now - last); last = now; if (now < tEnd) requestAnimationFrame(loop); else resolve(); }; requestAnimationFrame(loop); });
      const s1 = api.getState();
      const a = iv.slice(1).sort((x, y) => x - y); const q = (p) => a[Math.min(a.length - 1, Math.floor(p * (a.length - 1)))];
      const sum = a.reduce((x, y) => x + y, 0);
      return { rafN: a.length, rafFps: Math.round(a.length / (sum / 1000) * 10) / 10, rafP50: Math.round(q(0.5) * 100) / 100, rafP90: Math.round(q(0.9) * 100) / 100, rafP99: Math.round(q(0.99) * 100) / 100, rafMax: Math.round(a[a.length - 1] * 100) / 100, rafMean: Math.round(sum / a.length * 100) / 100, rafOver50: a.filter((v) => v > 50).length,
        renders0: s0.renders, renders1: s1.renders, drawsPerSec: Math.round((s1.renders - s0.renders) / (${MS} / 1000) * 100) / 100, lastRenderMs: s1.lastRenderMs, renderMsAvg: s1.renderMsAvg, lastRenderTotalMs: s1.lastRenderTotalMs, renderTotalMsAvg: s1.renderTotalMsAvg, minimapMsAvg: s1.minimapMsAvg, lastMinimapMs: s1.lastMinimapMs,
        f0: s0.frame, f1: s1.frame, df: s1.frame - s0.frame, playing0: s0.playing, playing1: s1.playing, speed: s1.speed, errors: s1.errors || null, heapMB: s1.heap ? Math.round(s1.heap.usedJSHeapSize / 1048576 * 10) / 10 : null };
    })()`, true);
    const loadavgAfterProbe = os.loadavg();
    const mm = await ev('window.__GAME_UI__.api.getMinimapState ? window.__GAME_UI__.api.getMinimapState() : null', false);
    const mainmenuReqs = events.reqs.filter((u) => u.startsWith('/mainmenu/'));
    const visReqs = events.reqs.filter((u) => u.startsWith('/api/visibility'));
    const visResp = events.responses.filter((r) => r.url.startsWith('/api/visibility'));
    const otherNon200 = events.responses.filter((r) => r.status >= 400 && !/incas\.png/.test(r.url));
    Object.assign(v, { probe, afterLoad: { renders: before.renders, frame: before.frame, loadMs: before.loadMs }, minimap: mm, requests: { total: events.reqs.length, mainmenu: mainmenuReqs, visibilityCount: visReqs.length, visibilitySample: visReqs.slice(0, 8), visibility200: visResp.filter((r) => r.status === 200).length, visibilityNon200: visResp.filter((r) => r.status !== 200).length, otherNon200, failures: events.errors.filter((e) => !e.canceled), logWarnErrOrCanceled: events.errors.filter((e) => e.log || e.canceled).length, exceptions: events.exceptions }, loadavgAfterProbe });
    report.variants[tag] = v;
    try { await Promise.race([send('Browser.close'), sleep(1500)]); } catch (_) {}
    try { ws.close(); } catch (_) {}
    for (let i = 0; i < 30 && proc.exitCode === null; i++) await sleep(100);
    if (proc.exitCode === null) { try { proc.kill('SIGTERM'); } catch (_) {} await sleep(500); if (proc.exitCode === null) { try { proc.kill('SIGKILL'); } catch (_) {} } }
    try { tr.close(); } catch (_) {}
  }
  report.loadavgEnd = os.loadavg();
}
try { await main(); report.ok = true; } catch (e) { report.ok = false; report.fatal = String(e && e.stack || e); console.error(e); }
finally {
  try { server?.kill('SIGKILL'); } catch (_) {}
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true }); fs.mkdirSync(path.join(WORK, 'logs'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', 'r25-perf.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'logs', 'r25-perf-server.log'), serverLog);
  for (const [k, v] of Object.entries(report.variants || {})) console.log(k, JSON.stringify({ rafN: v.probe?.rafN, rafFps: v.probe?.rafFps, p50: v.probe?.rafP50, p90: v.probe?.rafP90, p99: v.probe?.rafP99, max: v.probe?.rafMax, over50: v.probe?.rafOver50, drawsPerSec: v.probe?.drawsPerSec, renderMsAvg: v.probe?.renderMsAvg, minimapMsAvg: v.probe?.minimapMsAvg, mainmenu: v.requests?.mainmenu?.length, vis: v.requests?.visibilityCount, non200: v.requests?.otherNon200?.length, exc: v.requests?.exceptions?.length, failures: v.requests?.failures?.length, loadBefore: v.loadavgBefore, loadAfter: v.loadavgAfterProbe }));
  console.log('ok', report.ok, 'fatal', report.fatal ? report.fatal.slice(0, 300) : '');
  process.exit(report.ok ? 0 : 1);
}
