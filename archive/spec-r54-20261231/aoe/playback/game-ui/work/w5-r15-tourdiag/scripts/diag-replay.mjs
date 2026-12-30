#!/usr/bin/env node
// W5 R15 tour diagnosis: isolated sequential replay around R14 i=9163.
// Read-only w.r.t. production. Own hash-verified snapshot + ephemeral upstream + ephemeral proxy + own headless Chrome.
// See ../manifest.json (written before this experiment).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const RESULTS = path.join(WORK, 'results');
const LOGS = path.join(WORK, 'logs');
const TMP = path.join(WORK, 'tmp');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const APP_SHA = 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b';
const APP_BYTES = 250927;
const EXPECTED = {
  'app.js': { sha256: APP_SHA, bytes: APP_BYTES },
  'index.html': { sha256: 'a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd', bytes: 13338 },
  'app.css': { sha256: '0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835', bytes: 22176 },
  'ui-fonts.js': { sha256: '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b', bytes: 14378 },
};
const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf('--' + name); return i >= 0 && i + 1 < args.length ? args[i + 1] : def; };
const START = Number(opt('start', '9140'));
const END = Number(opt('end', '9200'));
const TAG = opt('tag', 'replay');
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const REC_FILE = path.join(RESULTS, `${TAG}-records-${RUN}.jsonl`);
const LOG_FILE = path.join(LOGS, `${TAG}-${RUN}.log`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function logLine(s) { const l = `${new Date().toISOString()} ${s}`; console.log(l); try { fs.appendFileSync(LOG_FILE, l + '\n'); } catch (_) {} }

function verifyInputs() {
  const problems = [];
  const hashes = {};
  for (const f of Object.keys(EXPECTED)) {
    const p = path.join(SNAP, f); const b = fs.statSync(p); const h = sha(p);
    hashes['snapshot/' + f] = { sha256: h, bytes: b.size };
    if (h !== EXPECTED[f].sha256 || b.size !== EXPECTED[f].bytes) problems.push('snapshot ' + f + ' mismatch');
  }
  hashes['public/app.js@start'] = { sha256: sha(path.join(GUI, 'public/app.js')), bytes: fs.statSync(path.join(GUI, 'public/app.js')).size };
  if (hashes['public/app.js@start'].sha256 !== APP_SHA) problems.push('production public/app.js differs from frozen hash');
  return { problems, hashes };
}

// --- CDP plumbing -----------------------------------------------------------------------------------------
let ws = null, sessionId = null, nextId = 1; const pending = new Map();
function cdp(method, params = {}, timeoutMs = 30000) {
  return new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) return rej(new Error('ws not open (' + method + ')'));
    const id = nextId++; let timer = null;
    const entry = { method, res: (v) => { if (timer) clearTimeout(timer); res(v); }, rej: (e) => { if (timer) clearTimeout(timer); rej(e); } };
    pending.set(id, entry);
    if (timeoutMs > 0) timer = setTimeout(() => { if (pending.get(id) === entry) { pending.delete(id); rej(new Error(method + ' timeout ' + timeoutMs)); } }, timeoutMs);
    try { ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); } catch (e) { pending.delete(id); rej(e); }
  });
}
async function js(expression, awaitPromise = true, timeoutMs = 60000) {
  const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }, timeoutMs);
  if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result?.value;
}
async function waitFor(fn, timeout = 60000, label = 'condition', interval = 150) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(interval); }
  throw new Error('timeout waiting for ' + label + (le ? ' / ' + le.message : ''));
}

// --- instrumentation injected before any page script ------------------------------------------------------
const INSTALL_SOURCE = `(() => {
  const D = window.__TOURDIAG__ = { origin: performance.now(), rafSched: [], rafFired: [], drawStarts: [], rendersLog: [], probes: [], errors: [], lastRenders: -1 };
  window.addEventListener('error', (e) => D.errors.push({ at: +(performance.now() - D.origin).toFixed(1), text: String(e.message || e.error || '') }));
  window.addEventListener('unhandledrejection', (e) => D.errors.push({ at: +(performance.now() - D.origin).toFixed(1), text: String((e.reason && e.reason.message) || e.reason) }));
  const origRAF = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = function (cb) {
    const id = D.rafSched.length;
    D.rafSched.push({ id, at: +(performance.now() - D.origin).toFixed(1) });
    return origRAF((ts) => {
      const st = window.__GAME_UI__ && window.__GAME_UI__.state;
      const f = { id, at: +(performance.now() - D.origin).toFixed(1), ts: +ts.toFixed(1), rendersBefore: st ? st.renders : -1, frameBefore: st ? st.frame : -1, dataFrameBefore: st ? st.dataFrame : -1 };
      let threw = null;
      try { cb(ts); } catch (e) { threw = String((e && e.message) || e); throw e; } finally {
        const st2 = window.__GAME_UI__ && window.__GAME_UI__.state;
        f.after = +(performance.now() - D.origin).toFixed(1); f.rendersAfter = st2 ? st2.renders : -1; f.frameAfter = st2 ? st2.frame : -1; f.lastRenderMs = st2 ? st2.lastRenderMs : null; if (threw) f.err = threw;
        D.rafFired.push(f);
      }
    });
  };
  const origGet = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
    const ctx = origGet.call(this, type, ...rest);
    if (type === '2d' && this.id === 'map' && ctx && !ctx.__tdWrapped) {
      ctx.__tdWrapped = true;
      const ofr = ctx.fillRect.bind(ctx);
      ctx.fillRect = function (x, y, w, h) {
        if (x === 0 && y === 0 && w === 1920 && h === 1080) {
          const st = window.__GAME_UI__ && window.__GAME_UI__.state;
          D.drawStarts.push({ idx: D.drawStarts.length, at: +(performance.now() - D.origin).toFixed(1), frame: st ? st.frame : -1, dataFrame: st ? st.dataFrame : -1, rendersBefore: st ? st.renders : -1 });
        }
        return ofr(x, y, w, h);
      };
    }
    return ctx;
  };
  (function poll() {
    try {
      const st = window.__GAME_UI__ && window.__GAME_UI__.state;
      if (st && st.renders !== D.lastRenders) {
        D.lastRenders = st.renders;
        D.rendersLog.push({ at: +(performance.now() - D.origin).toFixed(1), renders: st.renders, frame: st.frame, dataFrame: st.dataFrame, lastRenderMs: st.lastRenderMs });
      }
    } catch (e) {}
    setTimeout(poll, 4);
  })();
})();`;

const PROBE_EXPR = (i) => `(async () => {
  const D = window.__TOURDIAG__, ST = window.__GAME_UI__.state, api = window.__GAME_UI__.api;
  const i = ${Number(i)};
  const t0 = performance.now() - D.origin; const r0 = ST.renders;
  const probe = { i, t0: +t0.toFixed(1), r0, drawIdx0: D.drawStarts.length, rendersLogIdx0: D.rendersLog.length, rafFiredIdx0: D.rafFired.length };
  D.probes.push(probe);
  let err = null;
  try { await api.seekFrame(i); } catch (e) { err = String((e && e.message) || e); }
  const t1 = performance.now() - D.origin;
  const rows = ST.rows ? ST.rows.length : -1;
  probe.t1 = +t1.toFixed(1); probe.ms = +(t1 - t0).toFixed(1); probe.afterRenders = ST.renders; probe.drawDelta = ST.renders - r0;
  probe.fetch = ST.lastFetchMs || 0; probe.rows = rows; probe.frame = ST.frame; probe.dataFrame = ST.dataFrame; probe.err = err;
  probe.ok = err === null && ST.frame === i && ST.dataFrame === i && rows > 0;
  probe.playing = ST.playing; probe.renderMs = ST.lastRenderMs; probe.timeMsAt = ST.timeline && ST.timeline.frameTimes ? ST.timeline.frameTimes[i] : null;
  probe.drawIdx1 = D.drawStarts.length; probe.rendersLogIdx1 = D.rendersLog.length; probe.rafFiredIdx1 = D.rafFired.length;
  return JSON.stringify(probe);
})()`;

let upstream = null, proxy = null, chrome = null; let origin = '', proxyPort = 0, upPort = 0; let upLog = '';
const ts = new Date().toISOString().replace(/[:.]/g, '-');
const profile = path.join(TMP, `profile-${TAG}-${ts}`), cacheDir = path.join(TMP, `cache-${TAG}-${ts}`);
fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
const activeFile = path.join(RESULTS, `active-session-${TAG}-${ts}.json`);
let activeWritten = false;
async function cleanup() {
  try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close', {}, 3000), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { if (chrome && chrome.exitCode === null) chrome.kill('SIGTERM'); } catch (_) {}
  try { if (upstream && upstream.exitCode === null) upstream.kill('SIGTERM'); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  await sleep(600);
  try { if (chrome && chrome.exitCode === null) chrome.kill('SIGKILL'); } catch (_) {}
  try { if (upstream && upstream.exitCode === null) upstream.kill('SIGKILL'); } catch (_) {}
  if (activeWritten) { try { fs.appendFileSync(activeFile + '.closed', new Date().toISOString() + ' cleanup done\n'); } catch (_) {} }
}

async function main() {
  const v0 = verifyInputs();
  logLine('INPUTS ' + JSON.stringify(v0));
  if (v0.problems.length) throw new Error('input verification failed: ' + v0.problems.join('; '));

  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'node-tmp'), TMPDIR: path.join(TMP, 'node-tmp') } });
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); return true; } return false; }, 20000, 'upstream port');
  logLine('UPSTREAM pid=' + upstream.pid + ' port=' + upPort);

  const SNAP_MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const override = (u.pathname === '/' || u.pathname === '/index.html') ? path.join(SNAP, 'index.html')
      : u.pathname === '/app.js' ? path.join(SNAP, 'app.js')
      : u.pathname === '/app.css' ? path.join(SNAP, 'app.css')
      : u.pathname === '/ui-fonts.js' ? path.join(SNAP, 'ui-fonts.js') : null;
    if (override && req.method === 'GET') {
      const body = fs.readFileSync(override);
      res.writeHead(200, { 'content-type': SNAP_MIME[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' });
      return res.end(body);
    }
    const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => {
      r.on('error', () => { try { res.destroy(); } catch (_) {} });
      try { res.writeHead(r.statusCode, r.headers); } catch (_) { r.resume(); return; }
      r.pipe(res);
    });
    p.on('error', (e) => { try { res.writeHead(502); res.end(String(e)); } catch (_) {} });
    req.pipe(p);
  });
  await new Promise((res, rej) => { proxy.once('error', rej); proxy.listen(0, '127.0.0.1', res); });
  proxyPort = proxy.address().port; origin = `http://127.0.0.1:${proxyPort}`;
  const served = {};
  for (const p of ['/app.js', '/', '/app.css', '/ui-fonts.js']) { const b = Buffer.from(await (await fetch(origin + p)).arrayBuffer()); served[p] = { sha256: crypto.createHash('sha256').update(b).digest('hex'), bytes: b.length }; }
  if (served['/app.js'].sha256 !== APP_SHA) throw new Error('served app.js hash mismatch');
  logLine('PROXY port=' + proxyPort + ' served=' + JSON.stringify(served));

  chrome = spawn(CHROME, ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'node-tmp'), TMPDIR: path.join(TMP, 'node-tmp') } });
  fs.mkdirSync(path.join(TMP, 'node-tmp'), { recursive: true });
  chrome.stderr.on('data', () => {});
  const meta = { run: RUN, tag: TAG, startedAt: new Date().toISOString(), chromePid: chrome.pid, upstreamPid: upstream.pid, upstreamPort: upPort, proxyPort, origin, profile, cacheDir, served, startIndex: START, endIndex: END, manifest: path.join(WORK, 'manifest.json') };
  fs.writeFileSync(activeFile, JSON.stringify(meta, null, 2)); activeWritten = true;
  logLine('CHROME pid=' + chrome.pid + ' origin=' + origin);
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  const events = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown' || m.method === 'Log.entryAdded' || (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error')) events.push({ ts: new Date().toISOString(), method: m.method, text: JSON.stringify(m.params).slice(0, 500) });
  });
  ws.addEventListener('close', () => { for (const [id, p] of pending) { pending.delete(id); try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } });

  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }, 15000);
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true }, 15000)).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
  await cdp('Page.addScriptToEvaluateOnNewDocument', { source: INSTALL_SOURCE }, 15000);
  await cdp('Page.bringToFront', {}, 15000);
  await cdp('Page.navigate', { url: origin + '/' }, 30000);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null', true, 15000); return s && s.ready ? s : null; }, 120000, 'ready', 250);
  await sleep(700);
  logLine('WAITASSETS ' + JSON.stringify(await js('window.__GAME_UI__.api.waitAssets(20000)', true, 30000)));
  await sleep(500);
  const s0 = JSON.parse(await js(`JSON.stringify((() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, frame: s.frame, frameCount: s.frameCount, rows: s.rows, renders: s.renders, loadMs: s.loadMs, apLoaded: s.ap.loadedCount, heapMB: s.heap ? Math.round(s.heap.usedJSHeapSize/1048576) : null, trace: { rafSched: window.__TOURDIAG__.rafSched.length, rafFired: window.__TOURDIAG__.rafFired.length, drawStarts: window.__TOURDIAG__.drawStarts.length, rendersLog: window.__TOURDIAG__.rendersLog.length } }; })())`));
  logLine('INITIAL ' + JSON.stringify(s0));
  if (s0.frame !== 0 || s0.frameCount !== 9487) throw new Error('unexpected initial state');

  const records = [];
  // warmup: jump to a nearby earlier frame first? R14 seq seeks: from 0 the seg4 started at 8878. We replay sequential from 8878? too long.
  // Instead sequential from START; first frame after load pays a longer fetch (as R14's frame 8878 did at segment start).
  const tSeg = Date.now();
  for (let i = START; i <= END; i++) {
    const tA = Date.now();
    const probe = JSON.parse(await js(PROBE_EXPR(i), true, 90000));
    probe.recordedAt = new Date().toISOString();
    probe.wallMs = Date.now() - tA;
    records.push(probe);
    fs.appendFileSync(REC_FILE, JSON.stringify(probe) + '\n');
    logLine(`FRAME i=${i} ms=${probe.ms} fetch=${probe.fetch} r0=${probe.r0} after=${probe.afterRenders} drawDelta=${probe.drawDelta} frame=${probe.frame}/${probe.dataFrame} ok=${probe.ok} rafFired=[${probe.rafFiredIdx0},${probe.rafFiredIdx1}) rendersLog=[${probe.rendersLogIdx0},${probe.rendersLogIdx1})`);
  }
  const segWall = Date.now() - tSeg;
  await sleep(2000);
  const dump = JSON.parse(await js(`JSON.stringify((() => { const D = window.__TOURDIAG__, ST = window.__GAME_UI__.state; return { dumpedAt: new Date().toISOString(), origin: D.origin, end: { at: +(performance.now() - D.origin).toFixed(1), frame: ST.frame, dataFrame: ST.dataFrame, renders: ST.renders, lastRenderMs: ST.lastRenderMs, rows: ST.rows ? ST.rows.length : -1, errors: ST.error || null }, probes: D.probes, drawStarts: D.drawStarts, rendersLog: D.rendersLog, rafSched: D.rafSched, rafFired: D.rafFired, errors: D.errors }; })())`));
  const v1 = verifyInputs();
  const out = { hat: 'aoe-w5-r15-tourdiag-replay/1', run: RUN, tag: TAG, startIndex: START, endIndex: END, segWallMs: segWall, initial: s0, inputsAtStart: v0, inputsAtEnd: v1, served, records, cdpEvents: events, dump, finishedAt: new Date().toISOString() };
  const outFile = path.join(RESULTS, `${TAG}-trace-${RUN}.json`);
  fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
  logLine('DONE out=' + outFile + ' segWallMs=' + segWall + ' dumpEnd=' + JSON.stringify(dump.end) + ' inputsEndProblems=' + JSON.stringify(v1.problems));
  console.log('OUT_FILE ' + outFile);
  console.log('REC_FILE ' + REC_FILE);
}

let watchdog = null;
watchdog = setTimeout(() => { logLine('WATCHDOG timeout -> cleanup'); cleanup().finally(() => process.exit(3)); }, Number(opt('watchdog', '420')) * 1000);
try { await main(); } catch (e) { logLine('ERROR ' + (e && e.stack || e)); process.exitCode = 1; } finally { clearTimeout(watchdog); await cleanup(); }
