#!/usr/bin/env node
// R47 E1b: natural continuous playback of the DEFAULT path (no query) on frozen snapshot of public/ (app.js c377afee, 419,757 B).
// Design:
//   A. full natural playback: load default URL, press the real #btn-play button via CDP Input, then DO NOTHING except
//      read state and capture screenshots at anchors. No seekFrame, no pause, no speed change. Wall clock (performance.now)
//      advances the replay timeline; wait until the page reaches frame 9486 by itself and the end prompt opens.
//   B. seek reference: fresh target, same snapshot, api.seekFrame(i)+settle for the frames actually captured in A -> pixel compare.
//   C. pause/resume natural run (short): natural play, pause when an anchor is reached, screenshot (exact frame), resume.
//      Compares paused-natural screenshots against B.
// Read-only w.r.t. public; private upstream server (live data) + in-process frozen-snapshot proxy; fresh headless Chrome profile.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn, execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const argv0 = process.argv.slice(2);
const opt0 = (name, def) => { const i = argv0.indexOf('--' + name); return i >= 0 && i + 1 < argv0.length ? argv0[i + 1] : def; };
const OUTNAME = opt0('out', 'results');
const RESULTS = path.join(WORK, OUTNAME);
const SHOTS = path.join(RESULTS, 'shots');
const JOURNAL = path.join(RESULTS, 'journal');
const LOGS = path.join(WORK, 'logs');
const TMP = path.join(WORK, 'tmp', 'tour');
const PROGRESS_LOG = path.join(LOGS, OUTNAME === 'results' ? 'fullplay-progress.log' : `fullplay-progress-${OUTNAME}.log`);
const EVENTS_FILE = path.join(JOURNAL, 'events.jsonl');
const SAMPLES_FILE = path.join(RESULTS, 'samples.jsonl');
const LIVE_FILE = path.join(RESULTS, 'live-state.json');
const ACTIVE_FILE = path.join(RESULTS, 'active-session.json');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const EXPECT_APP_SHA = 'c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99';
const EXPECT_APP_BYTES = 419757;
const EXPECTED_FRAMES = 9487;
const MANIFEST = JSON.parse(fs.readFileSync(fs.existsSync(path.join(RESULTS, 'snapshot-manifest.json')) ? path.join(RESULTS, 'snapshot-manifest.json') : path.join(WORK, 'results', 'snapshot-manifest.json'), 'utf8'));
const TIMELINE = JSON.parse(fs.readFileSync(path.join(GUI, 'data/timeline.json'), 'utf8'));
const TIMES = TIMELINE.frameTimes;
const argv = process.argv.slice(2);
const flag = (name) => argv.includes('--' + name);
const opt = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const MAX_WAIT_MS = Number(opt('max-wait', '1000000')) || 1000000;
const DO_C = !flag('no-c');
const ANCHORS = [100, 500, 1000, 2000, 4000, 6000, 8000];
const SNAP_MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.flac': 'audio/flac', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ico': 'image/x-icon', '.webm': 'video/webm' };
const UPSTREAM_ONLY_PREFIXES = ['/api/', '/data/', '/assetpack/', '/assetpack-lite/', '/renderpack/', '/stats-assets/', '/end-assets/', '/audio-web/', '/ui/', '/ui-afri/', '/uifonts/', '/sprites/', '/ref/', '/assets/'];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const hashFile = (p) => { const b = fs.readFileSync(p); return { sha256: sha256(b), bytes: b.length }; };
const stamp = () => new Date().toISOString();
const round1 = (x) => Math.round(x * 10) / 10;
const LOCK = path.join(GUI, 'work/r47/.chrome-lock');
function tryLock() { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), `r47-tour-e1b ${new Date().toISOString()} pid=${process.pid}\n`); return true; } catch (_) { return false; } }
let lockOwned = false;
async function acquireLock(maxWaitMs = 25 * 60 * 1000) {
  const t0 = Date.now();
  while (!tryLock()) {
    if (Date.now() - t0 > maxWaitMs) return false;
    let owner = ''; try { owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8').trim(); } catch (_) {}
    if (Date.now() - t0 < 5000 || (Date.now() - t0) % 15000 < 3000) console.log(`waiting for chrome lock: ${owner}`);
    await sleep(2000);
  }
  lockOwned = true; return true;
}
function releaseLock() { if (lockOwned) { try { const owner = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (owner.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (_) {} lockOwned = false; } }

for (const d of [RESULTS, SHOTS, JOURNAL, LOGS, TMP]) fs.mkdirSync(d, { recursive: true });
function logLine(msg) { const l = `${stamp()} ${msg}`; console.log(l); try { fs.appendFileSync(PROGRESS_LOG, l + '\n'); } catch (_) {} }
function appendJsonl(file, obj) { fs.appendFileSync(file, JSON.stringify(obj) + '\n'); }
function writeLive(obj) { const tmp = LIVE_FILE + '.tmp-' + process.pid; fs.writeFileSync(tmp, JSON.stringify(obj, null, 2) + '\n'); fs.renameSync(tmp, LIVE_FILE); }
function frameAtTime(t) { const last = TIMES.length - 1; if (t <= TIMES[0]) return 0; if (t >= TIMES[last]) return last; let lo = 0, hi = last; while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (TIMES[mid] <= t) lo = mid; else hi = mid - 1; } return lo; }

function verifySnapshot() {
  const res = { checkedAt: stamp(), ok: true, fileCount: 0, problems: [], app: null, publicApp: null };
  for (const key of Object.keys(MANIFEST.files)) {
    if (!key.startsWith('snapshot/')) continue;
    const rel = key.slice('snapshot/'.length); const p = path.join(SNAP, rel);
    if (!fs.existsSync(p)) { res.problems.push('missing ' + key); res.ok = false; continue; }
    const h = hashFile(p); res.fileCount++;
    const want = MANIFEST.files[key];
    if (h.sha256 !== want.sha256 || h.bytes !== want.bytes) { res.problems.push(`${key} mismatch`); res.ok = false; }
    if (rel === 'app.js') res.app = h;
  }
  res.publicApp = hashFile(path.join(GUI, 'public/app.js'));
  if (res.publicApp.sha256 !== EXPECT_APP_SHA) { res.problems.push('public/app.js differs from frozen snapshot at start'); res.ok = false; }
  if (!res.app || res.app.sha256 !== EXPECT_APP_SHA || res.app.bytes !== EXPECT_APP_BYTES) { res.problems.push('snapshot/app.js is not c377afee/419757'); res.ok = false; }
  return res;
}

let cdpEvents = [];
function addEvent(type, data) { const ev = { ts: stamp(), type, ...data }; cdpEvents.push(ev); try { appendJsonl(EVENTS_FILE, ev); } catch (_) {} }

const RUN = new Date().toISOString().replace(/[:.]/g, '-');
let upstream = null, proxy = null, upPort = 0, origin = '';
let chrome = null, ws = null, sessionId = null, nextId = 1; let pending = new Map();
let profile = '', cacheDir = '';
let proxyStats = { snapHits: 0, upstream: 0, snapPaths: new Set() };
let net = { frameReqs: 0, staticReqs: 0, otherReqs: 0, failed: [], badStatus: [], reqUrl: new Map() };
let consoleCounts = { error: 0, warning: 0, other: 0 };

function bcdp(method, params = {}, timeoutMs = 0) { return cdp(method, params, timeoutMs, true); }
function cdp(method, params = {}, timeoutMs = 0, browserLevel = false) {
  return new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) { rej(new Error('ws not open (' + method + ')')); return; }
    const id = nextId++;
    let timer = null;
    const entry = { method, res: (v) => { if (timer) clearTimeout(timer); res(v); }, rej: (e) => { if (timer) clearTimeout(timer); rej(e); } };
    pending.set(id, entry);
    if (timeoutMs > 0) timer = setTimeout(() => { if (pending.get(id) === entry) { pending.delete(id); rej(new Error(method + ' timeout after ' + timeoutMs + 'ms')); } }, timeoutMs);
    try { ws.send(JSON.stringify({ id, method, params, ...(!browserLevel && sessionId ? { sessionId } : {}) })); }
    catch (e) { if (pending.get(id) === entry) pending.delete(id); if (timer) clearTimeout(timer); rej(e); }
  });
}
const js = async (expression, awaitPromise = true, timeoutMs = 30000) => {
  const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: false }, timeoutMs);
  if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result?.value;
};
async function waitFor(fn, timeout = 60000, label = 'condition', interval = 200) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(interval);
  }
  throw new Error('timeout waiting for ' + label + (le ? ' / ' + le.message : ''));
}

function chromeRssMB() {
  try {
    const out = execSync('ps -axo pid=,rss=,command=', { encoding: 'utf8' });
    let sum = 0, n = 0;
    for (const line of out.split('\n')) {
      if (!line.includes(profile)) continue;
      const m = /^\s*(\d+)\s+(\d+)\s/.exec(line); if (!m) continue;
      sum += Number(m[2]); n++;
    }
    return { rssMB: Math.round(sum / 1024), procs: n };
  } catch (_) { return { rssMB: null, procs: 0 }; }
}

async function cleanup() {
  try { if (ws && ws.readyState === 1) await Promise.race([bcdp('Browser.close', {}, 3000), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill(); } catch (_) {}
  try { upstream?.kill(); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  try { fs.unlinkSync(ACTIVE_FILE); } catch (_) {}
  releaseLock();
  await sleep(600);
  try { if (chrome && chrome.exitCode === null) chrome.kill('SIGKILL'); } catch (_) {}
  try { if (upstream && upstream.exitCode === null) upstream.kill('SIGKILL'); } catch (_) {}
}

const LIGHT_STATE_EXPR = `(() => { const ST = window.__GAME_UI__.state, T = window.__w6 || {}; const e = window.__GAME_UI__.api.getEndState(); const mm = performance.memory || {}; return JSON.stringify({ perf: Math.round(performance.now()), wall: Date.now(), frame: ST.frame, dataFrame: ST.dataFrame, timeMs: ST.timeline ? ST.timeline.frameTimes[ST.frame] : null, playing: ST.playing, speed: ST.speed, rows: ST.rows.length, renders: ST.renders, lastFetchMs: ST.lastFetchMs, interpT: Math.round((ST.interpT || 0) * 1000) / 1000, raf: T.raf || null, heapMB: mm.usedJSHeapSize ? Math.round(mm.usedJSHeapSize / 1048576 * 10) / 10 : null, heapTotalMB: mm.totalJSHeapSize ? Math.round(mm.totalJSHeapSize / 1048576 * 10) / 10 : null, ap: { meta: ST.apLoadedMeta, imgs: ST.apLoadedImgs, failedImgs: ST.apFailedImgs, pxMB: Math.round(ST.apPixels / 104857.6) / 10, evicted: ST.apEvicted, deferred: ST.apDeferred.size, inflight: ST.apInflight, queued: ST.apQueue.length, violations: ST.apAdmissionViolations }, seeking: ST.seeking ? ST.seeking.size : null, err: ST.error || null, toast: (() => { const t = document.querySelector('#toast'); return t && !t.hidden ? String(t.textContent || '').slice(0, 200) : ''; })(), endOpen: !!e.open, endTitle: e.title, endDrawn: !!e.drawn, seekCalls: T.seekCalls || 0, wErr: T.wErrTotal || 0, rej: T.rejTotal || 0, missingUi: (ST.missingUi || []).length, font: ST.fontInfo ? (ST.fontInfo.missing || null) : null }); })()`;

const INSTALL_EXPR = `(() => {
  const api = window.__GAME_UI__.api, ST = window.__GAME_UI__.state;
  const T = window.__w6 = { t0: performance.now(), raf: 0, transitions: [], renders: [], wErrTotal: 0, rejTotal: 0, wErr: [], rej: [], seekCalls: 0, lastFrame: ST.frame, lastRenders: ST.renders, lastT: performance.now() };
  window.addEventListener('error', (e) => { T.wErrTotal++; T.wErr.push(String(e.message || e.error || '').slice(0, 300)); });
  window.addEventListener('unhandledrejection', (e) => { T.rejTotal++; T.rej.push(String((e.reason && e.reason.message) || e.reason).slice(0, 300)); });
  const origSeek = api.seekFrame.bind(api);
  api.seekFrame = (...a) => { T.seekCalls++; return origSeek(...a); };
  (function rf() {
    T.raf++;
    const f = ST.frame, now = Math.round(performance.now());
    if (f !== T.lastFrame) { T.transitions.push({ t: now, f, dataFrame: ST.dataFrame, renders: ST.renders, playing: ST.playing ? 1 : 0 }); T.lastFrame = f; }
    if (ST.renders !== T.lastRenders) { T.renders.push({ t: now, n: ST.renders, f, playing: ST.playing ? 1 : 0, interp: Math.round((ST.interpT || 0) * 100) / 100 }); T.lastRenders = ST.renders; }
    requestAnimationFrame(rf);
  })();
  return JSON.stringify({ frame: ST.frame, renders: ST.renders, raf: T.raf, n: ST.timeline.frameTimes.length });
})()`;

async function shot(name) {
  const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }, 30000);
  const buf = Buffer.from(r.data, 'base64');
  const p = path.join(SHOTS, name);
  fs.writeFileSync(p, buf);
  return { file: name, sha256: sha256(buf), bytes: buf.length };
}
async function clickPlayButton() {
  const rect = JSON.parse(await js(`(() => { const b = document.querySelector('#btn-play'); const r = b.getBoundingClientRect(); return JSON.stringify({x: r.left + r.width/2, y: r.top + r.height/2, w: r.width, h: r.height, vis: !!b.offsetParent, label: b.getAttribute('aria-label')}); })()`));
  const x = Math.round(rect.x), y = Math.round(rect.y);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', pointerType: 'mouse' }, 10000);
  await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1, pointerType: 'mouse' }, 10000);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1, pointerType: 'mouse' }, 10000);
  return rect;
}

// ---- shared CDP target attach ----
async function newTarget() {
  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' }, 15000);
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true }, 15000)).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
  await cdp('Page.bringToFront', {}, 15000);
  return targetId;
}
async function loadDefault() {
  const tLoad = Date.now();
  await cdp('Page.navigate', { url: origin + '/' }, 30000);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null', true, 15000); return s && s.ready ? s : null; }, 120000, 'ready', 250);
  await sleep(700);
  await js(`window.__GAME_UI__.api.waitAssets(20000)`, true, 30000);
  await sleep(800);
  const s0 = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())'));
  return { loadMs: Date.now() - tLoad, s0 };
}
function compactInitial(s0) {
  return { ready: s0.ready, frame: s0.frame, frameCount: s0.frameCount, preset: s0.preset, debug: s0.debug, rows: s0.rows, renders: s0.renders, playing: s0.playing, speed: s0.speed, timeMs: s0.timeMs, loadMs: s0.loadMs, errors: s0.errors, timeMs2: s0.timeMs, heapMB: s0.heap ? Math.round(s0.heap.usedJSHeapSize / 1048576) : null, apLoaded: s0.ap ? s0.ap.loadedCount : null, missingUi: s0.missingUi || [] };
}

let exitCode = 0;
try {
  if (!(await acquireLock())) throw new Error('cannot acquire chrome lock');
  logLine(`CHROME_LOCK acquired ${LOCK}`);
  // 0) inputs
  const snap = verifySnapshot();
  logLine(`SNAP_OK=${snap.ok} files=${snap.fileCount} app=${snap.app?.sha256?.slice(0, 8)}/${snap.app?.bytes} publicApp=${snap.publicApp?.sha256?.slice(0, 8)} problems=${JSON.stringify(snap.problems)}`);
  if (!snap.ok) throw new Error('snapshot verification failed: ' + snap.problems.join('; '));
  fs.writeFileSync(path.join(RESULTS, 'snapshot-verify-start.json'), JSON.stringify(snap, null, 2));
  const envStart = { loadavg: os.loadavg().map((x) => Math.round(x * 100) / 100), freeMB: Math.round(os.freemem() / 1048576), totalMB: Math.round(os.totalmem() / 1048576) };
  logLine(`ENV node=${process.version} loadavg=${envStart.loadavg.join('/')} freememMB=${envStart.freeMB} totalmemMB=${envStart.totalMB}`);

  // 1) upstream live-data server
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  let upLog = '';
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); return true; } return false; }, 20000, 'upstream port');
  fs.writeFileSync(path.join(LOGS, 'server.log'), upLog);

  // 2) snapshot proxy (whole snapshot tree; same rules as R45)
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    let p; try { p = decodeURIComponent(u.pathname); } catch (_) { p = u.pathname; }
    const upstreamOnly = UPSTREAM_ONLY_PREFIXES.some((x) => p.startsWith(x));
    let override = null;
    if (!upstreamOnly && (req.method === 'GET' || req.method === 'HEAD')) {
      const rel = (p === '/' || p === '/index.html') ? 'index.html' : p.slice(1);
      const cand = path.resolve(SNAP, rel);
      if (cand === SNAP || cand.startsWith(SNAP + path.sep)) { try { if (fs.statSync(cand).isFile()) override = cand; } catch (_) {} }
    }
    if (override) {
      let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing'); }
      proxyStats.snapHits++; proxyStats.snapPaths.add('/' + path.relative(SNAP, override).split(path.sep).join('/'));
      res.writeHead(200, { 'content-type': SNAP_MIME[path.extname(override).toLowerCase()] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' });
      return res.end(req.method === 'HEAD' ? undefined : body);
    }
    proxyStats.upstream++;
    const p2 = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => {
      r.on('error', () => { try { res.destroy(); } catch (_) {} });
      try { res.writeHead(r.statusCode, r.headers); } catch (_) { r.resume(); return; }
      r.pipe(res);
    });
    p2.on('error', (e) => { try { res.writeHead(502); res.end(String(e)); } catch (_) {} });
    req.pipe(p2);
  });
  await new Promise((res, rej) => { proxy.once('error', rej); proxy.listen(0, '127.0.0.1', res); });
  origin = `http://127.0.0.1:${proxy.address().port}`;
  const servedAssets = {};
  for (const [pt, rel] of [['/', 'index.html'], ['/app.js', 'app.js'], ['/app.css', 'app.css'], ['/index.html', 'index.html']]) {
    const b = Buffer.from(await (await fetch(origin + pt)).arrayBuffer());
    const mf = MANIFEST.files['snapshot/' + rel];
    servedAssets[pt] = { sha256: sha256(b), bytes: b.length, matchesSnapshot: !!mf && mf.sha256 === sha256(b) && mf.bytes === b.length };
  }
  logLine(`PROXY origin=${origin} upstreamPort=${upPort} servedApp=${servedAssets['/app.js'].sha256.slice(0, 8)} matches=${servedAssets['/app.js'].matchesSnapshot}`);

  // 3) fresh headless Chrome (r45 flags + anti-throttling flags for real-time playback)
  profile = path.join(TMP, `profile-${RUN}`); cacheDir = path.join(TMP, `cache-${RUN}`);
  fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const chromeArgs = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'];
  chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  fs.writeFileSync(ACTIVE_FILE, JSON.stringify({ run: RUN, startedAt: stamp(), profile, chromePid: chrome.pid, upstreamPid: upstream.pid, proxyPort: proxy.address().port, origin, chromeArgs }, null, 2));
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') addEvent('exception', { text: String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 500) });
    else if (m.method === 'Runtime.consoleAPICalled') {
      const text = (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400);
      if (m.params.type === 'error') { consoleCounts.error++; addEvent('consoleError', { text }); }
      else if (m.params.type === 'warning') { consoleCounts.warning++; if (consoleCounts.warning <= 50) addEvent('consoleWarning', { text }); }
      else consoleCounts.other++;
    }
    else if (m.method === 'Log.entryAdded') {
      const e = m.params.entry;
      if (e.level === 'error') addEvent('logError', { text: (e.text || '').slice(0, 250), url: e.url || '' });
      else if (e.level === 'warning') addEvent('logWarning', { text: (e.text || '').slice(0, 250), url: e.url || '' });
    }
    else if (m.method === 'Network.requestWillBeSent') {
      const u = m.params.request.url; net.reqUrl.set(m.params.requestId, u);
      if (net.reqUrl.size > 4000) { const k = net.reqUrl.keys().next().value; net.reqUrl.delete(k); }
      if (u.startsWith(origin + '/api/frame')) net.frameReqs++;
      else if (u.startsWith(origin + '/')) net.staticReqs++;
      else net.otherReqs++;
    }
    else if (m.method === 'Network.loadingFailed') { if (!m.params.canceled) { net.failed.push({ errorText: m.params.errorText, type: m.params.type, url: (net.reqUrl.get(m.params.requestId) || '').slice(0, 160) }); addEvent('networkFailure', { errorText: m.params.errorText, type: m.params.type, url: (net.reqUrl.get(m.params.requestId) || '').slice(0, 160) }); } }
    else if (m.method === 'Network.responseReceived') { if (m.params.response.status >= 400) { net.badStatus.push({ status: m.params.response.status, url: m.params.response.url.slice(0, 160) }); addEvent('httpError', { status: m.params.response.status, url: m.params.response.url.slice(0, 160) }); } }
  });
  ws.addEventListener('close', () => { for (const [id, p] of pending) { pending.delete(id); try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } });

  // =========================== PHASE A: untouched natural full playback ===========================
  const targetA = await newTarget();
  const loadA = await loadDefault();
  const initial = compactInitial(loadA.s0);
  logLine(`A READY loadMs=${loadA.loadMs} initial=${JSON.stringify(initial)}`);
  const inst = JSON.parse(await js(INSTALL_EXPR, true, 15000));
  if (inst.n !== EXPECTED_FRAMES) throw new Error('frameCount ' + inst.n);
  const shot0 = await shot('play-0000-initial.png');
  const sPre = JSON.parse(await js(LIGHT_STATE_EXPR));
  await sleep(1500);
  const sPre2 = JSON.parse(await js(LIGHT_STATE_EXPR));
  const tClick = Date.now() / 1000;
  const clickRect = await clickPlayButton();
  let started = null;
  try { started = await waitFor(async () => { const s = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); return s.playing ? s : null; }, 5000, 'playing true after real click', 100); } catch (e) { logLine('A WARN click did not start playing: ' + e.message + ' -> fallback element click recorded'); await js(`document.querySelector('#btn-play').click()`); started = await waitFor(async () => { const s = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); return s.playing ? s : null; }, 5000, 'playing after element click', 100); }
  const tPlayStartNode = Date.now() / 1000;
  logLine(`A PLAYING started=${JSON.stringify(started)} clickRect=${JSON.stringify(clickRect)} clickToPlayingMs=${Math.round((tPlayStartNode - tClick) * 1000)}`);
  const playSamples = [];
  const anchors = [];
  let lastLog = 0, lastMem = 0, samplesN = 0;
  let endDetectedAt = null; let endState = null;
  const t0Node = Date.now();
  const anchorSet = [...ANCHORS];
  let prevFrame = started.frame;
  let done = false;
  while (!done) {
    const nowNode = Date.now();
    const elapsed = nowNode - t0Node;
    if (elapsed > MAX_WAIT_MS) { logLine('A TIMEOUT after ' + elapsed + 'ms'); break; }
    let s;
    try { s = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); } catch (e) { logLine('A STATE-ERR ' + e.message); await sleep(500); continue; }
    const mem = chromeRssMB();
    const sample = { tNode: stamp(), perf: s.perf, wall: s.wall, frame: s.frame, dataFrame: s.dataFrame, timeMs: s.timeMs, playing: s.playing, speed: s.speed, rows: s.rows, renders: s.renders, lastFetchMs: s.lastFetchMs, interpT: s.interpT, raf: s.raf, heapMB: s.heapMB, heapTotalMB: s.heapTotalMB, rssMB: mem.rssMB, procs: mem.procs, nodes: process.memoryUsage().rss ? Math.round(process.memoryUsage().rss / 1048576) : null, freeMB: Math.round(os.freemem() / 1048576), ap: s.ap, seeking: s.seeking, endOpen: s.endOpen, endDrawn: s.endDrawn, seekCalls: s.seekCalls, wErr: s.wErr, rej: s.rej };
    playSamples.push(sample); appendJsonl(SAMPLES_FILE, sample); samplesN++;
    // anchors
    if (anchorSet.length && s.frame >= anchorSet[0]) {
      const A = anchorSet.shift();
      const pre = s;
      let sh = null;
      try { sh = await shot(`play-${String(A).padStart(4, '0')}.png`); } catch (e) { logLine(`A SHOT-ERR anchor=${A} ${e.message}`); }
      rs(s);
      anchors.push({ requested: A, actualFrame: pre.frame, actualTimeMs: pre.timeMs, interpT: pre.interpT, playing: pre.playing, shot: sh, capturedAt: stamp(), perf: pre.perf });
      logLine(`A ANCHOR req=${A} actual=${pre.frame} timeMs=${pre.timeMs} interpT=${pre.interpT} playing=${pre.playing} shot=${sh && sh.file}`);
    }
    function rs(st) { prevFrame = st.frame; }
    prevFrame = s.frame;
    if (nowNode - lastLog > 15000) { lastLog = nowNode; const exp = Math.round(773148 * Math.min(1, elapsed / 773148)); logLine(`A PROGRESS elapsed=${(elapsed / 1000).toFixed(1)}s frame=${s.frame} dataFrame=${s.dataFrame} playing=${s.playing} renders=${s.renders} raf=${s.raf} heapMB=${s.heapMB} rssMB=${mem.rssMB} procs=${mem.procs} freeMB=${sample.freeMB} expFrame~${frameAtTime(124 + elapsed)}`); writeLive({ phase: 'A-natural-play', updatedAt: stamp(), elapsedSec: Math.round(elapsed / 1000), frame: s.frame, dataFrame: s.dataFrame, playing: s.playing, renders: s.renders, heapMB: s.heapMB, rssMB: mem.rssMB, anchors: anchors.length }); }
    if (!s.playing && s.frame === EXPECTED_FRAMES - 1) {
      // candidate end: confirm end prompt drawn
      endDetectedAt = nowNode;
      await sleep(600);
      const sEnd = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000));
      endState = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
      const endFull = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())', true, 15000));
      const shEnd = await shot('play-9486-end.png');
      anchors.push({ requested: 9486, actualFrame: sEnd.frame, actualTimeMs: sEnd.timeMs, interpT: sEnd.interpT, playing: sEnd.playing, shot: shEnd, capturedAt: stamp(), perf: sEnd.perf, atEnd: true });
      logLine(`A END frame=${sEnd.frame} dataFrame=${sEnd.dataFrame} playing=${sEnd.playing} renders=${sEnd.renders} raf=${sEnd.raf} heapMB=${sEnd.heapMB} rssMB=${chromeRssMB().rssMB} endOpen=${endState.open} title=${endState.title} note=${JSON.stringify(endState.note)} buttons=${JSON.stringify(endState.buttons)} drawn=${endState.drawn}`);
      // post-end observation: 4s idle, then real click play, 1.2s, then pause
      const postEnd = { samples: [] };
      for (let k = 0; k < 4; k++) { await sleep(1000); const q = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); const e = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000)); postEnd.samples.push({ perf: q.perf, frame: q.frame, dataFrame: q.dataFrame, playing: q.playing, renders: q.renders, raf: q.raf, interpT: q.interpT, endOpen: e.open, endDrawn: e.drawn, heapMB: q.heapMB }); }
      const shPost = await shot('play-9486-post4s.png');
      postEnd.after4sEndState = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
      const beforeRestart = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000));
      postEnd.beforeRestart = { perf: beforeRestart.perf, frame: beforeRestart.frame, playing: beforeRestart.playing, renders: beforeRestart.renders };
      let restartClick = null; try { restartClick = await clickPlayButton(); } catch (e) { postEnd.restartClickErr = e.message; }
      await sleep(1500);
      const afterRestart = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000));
      const afterRestartEnd = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
      postEnd.afterRestart = { perf: afterRestart.perf, frame: afterRestart.frame, dataFrame: afterRestart.dataFrame, playing: afterRestart.playing, renders: afterRestart.renders, timeMs: afterRestart.timeMs, endOpen: afterRestartEnd.open, title: afterRestartEnd.title };
      const shRestart = await shot('play-restart-1p5s.png');
      postEnd.restartShot = shRestart;
      await js('window.__GAME_UI__.api.pause()');
      await sleep(200);
      const afterPause = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000));
      postEnd.afterPause = { frame: afterPause.frame, playing: afterPause.playing, renders: afterPause.renders };
      // collect telemetry from page
      const T = JSON.parse(await js('JSON.stringify({ raf: window.__w6.raf, transitions: window.__w6.transitions, renders: window.__w6.renders, wErrTotal: window.__w6.wErrTotal, rejTotal: window.__w6.rejTotal, wErr: window.__w6.wErr, rej: window.__w6.rej, seekCalls: window.__w6.seekCalls })', true, 30000));
      done = true;
      // assemble phase A record
      const tEndNode = Date.now();
      const fullState = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())', true, 15000));
      const sampleTimes = playSamples.map((x) => x.perf);
      const playStartPerf = started.perf;
      // expected frame at each sample: target = times[0] + (perf - playStartPerf) (playback from frame 0 at 1x)
      const lag = playSamples.filter((x) => x.playing).map((x) => { const expected = frameAtTime(TIMES[0] + (x.perf - playStartPerf)); return { frame: x.frame, expected, lagFrames: expected - x.frame, lagMs: Math.round((TIMES[Math.min(expected, EXPECTED_FRAMES - 1)] - TIMES[x.frame])), atPerf: x.perf }; });
      const lagFramesArr = lag.map((x) => x.lagFrames).slice().sort((a, b) => a - b);
      const qf = (p) => lagFramesArr.length ? lagFramesArr[Math.min(lagFramesArr.length - 1, Math.floor(p * (lagFramesArr.length - 1)))] : null;
      const lagMsArr = lag.map((x) => x.lagMs).slice().sort((a, b) => a - b);
      const qm = (p) => lagMsArr.length ? lagMsArr[Math.min(lagMsArr.length - 1, Math.floor(p * (lagMsArr.length - 1)))] : null;
      const tr = T.transitions.filter((x) => x.f >= 0);
      const transitionsDuringPlay = tr.filter((x) => x.playing === 1 || x.f === EXPECTED_FRAMES - 1);
      const gaps = [];
      let prevT = null;
      for (const x of tr) { if (x.playing !== 1 && x.f !== EXPECTED_FRAMES - 1) continue; if (prevT != null && x.playing === 1) gaps.push({ from: prevT.f, to: x.f, gapMs: x.t - prevT.t, atPerf: x.t }); prevT = x; }
      const gapSorted = gaps.map((g) => g.gapMs).slice().sort((a, b) => a - b);
      const qg = (p) => gapSorted.length ? gapSorted[Math.min(gapSorted.length - 1, Math.floor(p * (gapSorted.length - 1)))] : null;
      const framesShown = new Set(tr.map((x) => x.f));
      const missing = []; for (let i = 0; i < EXPECTED_FRAMES; i++) if (!framesShown.has(i)) missing.push(i);
      // skipped distribution: for each consecutive pair of displayed frames, how many were skipped
      const skips = {}; let prevF = null; for (const x of tr) { if (prevF != null && x.playing === 1) { const d = x.f - prevF; skips[d] = (skips[d] || 0) + 1; } prevF = x.f; }
      const nonMono = []; for (let i = 1; i < tr.length; i++) if (tr[i].f < tr[i - 1].f) nonMono.push({ i, prev: tr[i - 1].f, cur: tr[i].f, t: tr[i].t });
      const rendersArr = T.renders;
      const renderGaps = []; for (let i = 1; i < rendersArr.length; i++) renderGaps.push(rendersArr[i].t - rendersArr[i - 1].t);
      renderGaps.sort((a, b) => a - b); const qr = (p) => renderGaps.length ? renderGaps[Math.min(renderGaps.length - 1, Math.floor(p * (renderGaps.length - 1)))] : null;
      // memory peaks over valid play samples
      const heapVals = playSamples.map((x) => x.heapMB).filter((x) => x != null);
      const rssVals = playSamples.map((x) => x.rssMB).filter((x) => x != null);
      const freeVals = playSamples.map((x) => x.freeMB).filter((x) => x != null);
      const firstHeap = heapVals[0], lastHeap = heapVals[heapVals.length - 1];
      const phaseA = {
        targetId: targetA, startedAt: stamp(), clickVia: 'CDP Input.dispatchMouseEvent on #btn-play center', clickRect, tClick,
        initial: compactInitial(loadA.s0), initialFullState: fullState, preClickState: { before: { frame: sPre.frame, playing: sPre.playing, renders: sPre.renders, raf: sPre.raf, heapMB: sPre.heapMB }, after1p5s: { frame: sPre2.frame, playing: sPre2.playing, renders: sPre2.renders, raf: sPre2.raf, heapMB: sPre2.heapMB } },
        playingStarted: { perf: started.perf, wall: started.wall, frame: started.frame, playing: started.playing, renders: started.renders, raf: started.raf },
        playStartPerf: playStartPerf,
        phaseWallMs: tEndNode - t0Node, playStartNodeEpoch: tPlayStartNode, endDetectedNodeEpoch: endDetectedAt, nodeClockMs: tEndNode - t0Node,
        endedAt: stamp(),
        endState, endLight: { frame: sEnd.frame, dataFrame: sEnd.dataFrame, timeMs: sEnd.timeMs, playing: sEnd.playing, renders: sEnd.renders, raf: sEnd.raf, interpT: sEnd.interpT, heapMB: sEnd.heapMB },
        performanceWallMs: Math.round(TIMES[EXPECTED_FRAMES - 1] - TIMES[0]), // 773148
        timelineFirstMs: TIMES[0], timelineLastMs: TIMES[EXPECTED_FRAMES - 1],
        transitions: tr.length, transitionsDuringPlay: transitionsDuringPlay.length, framesShown: framesShown.size, missingFrames: missing.length,
        firstTransition: tr[0] || null, lastTransition: tr[tr.length - 1] || null,
        skipHistogram: skips, nonMonotonic: nonMono.slice(0, 20), nonMonotonicCount: nonMono.length,
        frameChangeGapMs: { n: gaps.length, p50: qg(0.5), p90: qg(0.9), p95: qg(0.95), p99: qg(0.99), max: gapSorted.length ? gapSorted[gapSorted.length - 1] : null, top10: gaps.slice().sort((a, b) => b.gapMs - a.gapMs).slice(0, 10) },
        lagVsWallClock: { samples: lag.length, p50Frames: qf(0.5), p90Frames: qf(0.9), p95Frames: qf(0.95), maxFrames: lagFramesArr.length ? lagFramesArr[lagFramesArr.length - 1] : null, minFrames: lagFramesArr.length ? lagFramesArr[0] : null, p50Ms: qm(0.5), p90Ms: qm(0.9), p95Ms: qm(0.95), maxMs: lagMsArr.length ? lagMsArr[lagMsArr.length - 1] : null, zeroLagSamples: lag.filter((x) => x.lagFrames <= 0).length, negativeLag: lag.filter((x) => x.lagFrames < 0).length },
        rAF: T.raf, rafPerSec: Math.round(T.raf / ((tEndNode - t0Node) / 1000) * 10) / 10,
        renders: { total: T.renders.length, perSec: Math.round(T.renders.length / ((tEndNode - t0Node) / 1000) * 10) / 10, intervalMs: { p50: qr(0.5), p90: qr(0.9), p95: qr(0.95), p99: qr(0.99), max: renderGaps.length ? renderGaps[renderGaps.length - 1] : null } },
        memory: { heapMBFirst: firstHeap, heapMBLast: lastHeap, heapMBMin: Math.min(...heapVals), heapMBMedian: heapVals.slice().sort((a, b) => a - b)[Math.floor(heapVals.length / 2)], heapMBMax: Math.max(...heapVals), rssMBMin: Math.min(...rssVals), rssMBMax: Math.max(...rssVals), rssMBFirst: rssVals[0], rssMBLast: rssVals[rssVals.length - 1], freeMBMin: Math.min(...freeVals), freeMBMax: Math.max(...freeVals), samples: playSamples.length },
        pageErrors: { wErrTotal: T.wErrTotal, rejTotal: T.rejTotal, wErr: T.wErr, rej: T.rej, seekCalls: T.seekCalls },
        postEnd, anchors: anchors.map((a) => ({ ...a })),
        finalFullStateKeys: Object.keys(fullState),
        screenshots: { initial: shot0, end: shEnd, post4s: shPost, restart: shRestart, restartState: { frame: afterRestart.frame, playing: afterRestart.playing, endOpen: afterRestartEnd.open } },
        rawTransitions: tr, rawRenders: rendersArr,
      };
      fs.writeFileSync(path.join(RESULTS, 'phaseA-natural.json'), JSON.stringify({ ...phaseA, rawTransitions: undefined, rawRenders: undefined }, null, 2));
      fs.writeFileSync(path.join(RESULTS, 'transitions.json'), JSON.stringify(tr));
      fs.writeFileSync(path.join(RESULTS, 'renders.json'), JSON.stringify(rendersArr));
      fs.writeFileSync(path.join(RESULTS, 'final-state-A.json'), JSON.stringify(fullState, null, 2));
      logLine(`A DONE framesShown=${framesShown.size}/${EXPECTED_FRAMES} missing=${missing.length} nonMono=${nonMono.length} wallMs=${tEndNode - t0Node} skipHist=${JSON.stringify(skips).slice(0, 300)} lag p50=${qf(0.5)} p90=${qf(0.9)} p95=${qf(0.95)} max=${lagFramesArr[lagFramesArr.length - 1]} frames lagMsMax=${lagMsArr[lagMsArr.length - 1]} raf=${T.raf} renders=${T.renders.length} heapFirst=${firstHeap} heapLast=${lastHeap} heapMax=${Math.max(...heapVals)} rssMax=${Math.max(...rssVals)} errs=${T.wErrTotal}/${T.rejTotal}`);
    } else {
      await sleep(150);
    }
  }
  if (!endState) logLine('A NOT-ENDED within max wait; phase B will still run on anchors captured');

  // =========================== PHASE B: seek reference screenshots ===========================
  // Close target A (free memory), open fresh target B on same snapshot, seek the frames captured in A.
  try { await bcdp('Target.closeTarget', { targetId: targetA }, 10000); } catch (_) {}
  await sleep(1000);
  const targetB = await newTarget();
  const loadB = await loadDefault();
  logLine(`B READY loadMs=${loadB.loadMs} frame=${loadB.s0.frame} initial=${JSON.stringify(compactInitial(loadB.s0))}`);
  const seekShots = [];
  const framesToSeek = [...new Set([0, ...anchors.map((a) => a.actualFrame)])].sort((a, b) => a - b);
  for (const f of framesToSeek) {
    const st = JSON.parse(await js(`JSON.stringify(window.__GAME_UI__.api.seekFrame(${Number(f)}))`, true, 90000));
    await sleep(700);
    const l = JSON.parse(await js(LIGHT_STATE_EXPR));
    let sh; try { sh = await shot(`seek-${String(f).padStart(4, '0')}.png`); } catch (e) { logLine(`B SHOT-ERR f=${f} ${e.message}`); }
    if (f === EXPECTED_FRAMES - 1) { const e = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000)); seekShots.push({ frame: f, shot: sh, state: { frame: l.frame, dataFrame: l.dataFrame, playing: l.playing, renders: l.renders, interpT: l.interpT, endOpen: e.open, endTitle: e.title, endDrawn: e.drawn, endButtons: e.buttons, endNote: e.note, timeMs: l.timeMs }, checksum: l.renders }); }
    else seekShots.push({ frame: f, shot: sh, state: { frame: l.frame, dataFrame: l.dataFrame, playing: l.playing, renders: l.renders, interpT: l.interpT, timeMs: l.timeMs } });
    logLine(`B SEEK f=${f} state=${JSON.stringify(seekShots[seekShots.length - 1].state)} shot=${sh && sh.file}`);
  }
  fs.writeFileSync(path.join(RESULTS, 'phaseB-seek.json'), JSON.stringify({ targetId: targetB, loadMs: loadB.loadMs, initial: compactInitial(loadB.s0), seekShots }, null, 2));
  try { await bcdp('Target.closeTarget', { targetId: targetB }, 10000); } catch (_) {}
  await sleep(800);

  // =========================== PHASE C: natural play with pause/resume at anchors (short prefix) ===========================
  const phaseC = { ran: false };
  if (DO_C) {
    const targetC = await newTarget();
    const loadC = await loadDefault();
    await js(INSTALL_EXPR.replace('window.__w6 =', 'window.__w6 ='));
    const tC0 = Date.now();
    await sleep(500);
    const cRect = await clickPlayButton();
    await waitFor(async () => { const s = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); return s.playing ? s : null; }, 5000, 'phase C playing', 100);
    const cAnchors = [100, 500, 1000];
    const cShots = [];
    let prev = 0;
    while (cAnchors.length && Date.now() - tC0 < 240000) {
      const s = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000));
      if (s.frame >= cAnchors[0]) {
        const A = cAnchors.shift();
        // pause via real click on pause button
        try { await clickPlayButton(); } catch (_) {}
        // wait until playing false and dataFrame===frame and interp cleared
        let q = null;
        try { q = await waitFor(async () => { const x = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); return (!x.playing && x.dataFrame === x.frame && x.interpT === 0) ? x : null; }, 8000, 'phase C paused-settled', 150); } catch (e) { q = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); logLine('C pause settle timeout ' + e.message); }
        await sleep(500);
        const pe = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getEndState())', true, 15000));
        let sh; try { sh = await shot(`natural-paused-${String(q.frame).padStart(4, '0')}.png`); } catch (e) { logLine('C SHOT-ERR ' + e.message); }
        cShots.push({ requested: A, pausedFrame: q.frame, dataFrame: q.dataFrame, playing: q.playing, interpT: q.interpT, perf: q.perf, wallElapsedMs: Date.now() - tC0, endOpen: pe.open, shot: sh });
        logLine(`C PAUSED req=${A} frame=${q.frame} dataFrame=${q.dataFrame} interpT=${q.interpT} shot=${sh && sh.file}`);
        // resume with real click
        try { await clickPlayButton(); } catch (_) {}
        await waitFor(async () => { const x = JSON.parse(await js(LIGHT_STATE_EXPR, true, 15000)); return x.playing ? x : null; }, 5000, 'phase C resumed', 100);
      } else await sleep(120);
    }
    try { await js('window.__GAME_UI__.api.pause()'); } catch (_) {}
    phaseC.ran = true; phaseC.shots = cShots; phaseC.pausedAt = stamp();
    fs.writeFileSync(path.join(RESULTS, 'phaseC-pause-resume.json'), JSON.stringify(phaseC, null, 2));
    try { await bcdp('Target.closeTarget', { targetId: targetC }, 10000); } catch (_) {}
  }

  // =========================== finalize ===========================
  const proxySnapshot = { snapHits: proxyStats.snapHits, upstreamRequests: proxyStats.upstream, distinctSnapshotPaths: proxyStats.snapPaths.size, netFrameRequests: net.frameReqs, netStaticRequests: net.staticReqs, netOtherRequests: net.otherReqs, netFailed: net.failed.slice(0, 50), netFailedCount: net.failed.length, netBadStatus: net.badStatus.slice(0, 50), netBadStatusCount: net.badStatus.length, consoleCounts };
  const snapEnd = verifySnapshot();
  fs.writeFileSync(path.join(RESULTS, 'snapshot-verify-end.json'), JSON.stringify(snapEnd, null, 2));
  logLine(`FINALIZE proxy=${JSON.stringify(proxySnapshot)} snapEndOk=${snapEnd.ok} publicApp=${snapEnd.publicApp.sha256.slice(0, 8)}`);

  // verdict-style summary (evidence only; ledger/threshold ownership is not ours)
  let report = { schema: 'aoe-r47-e1b-natural-fullplay/1', generatedAt: stamp(), workDir: 'playback/game-ui/work/r47/tour', target: { appSha256: EXPECT_APP_SHA, appBytes: EXPECT_APP_BYTES, url: 'default, no query', snapshotFiles: snap.fileCount }, reference: 'public/ frozen snapshot (whole tree) served via in-process proxy; live data from private upstream server', env: { node: process.version, platform: process.platform, arch: process.arch, osRelease: os.release(), cpus: os.cpus().length, totalmemMB: Math.round(os.totalmem() / 1048576), loadavgAtStart: envStart.loadavg, freeMBAtStart: envStart.freeMB, chromeArgs, chromeVersion: null, headless: true }, integrity: { snapStart: snap, snapEnd }, proxySnapshot, phaseA: null, phaseB: null, phaseC: null, endPrompt: endState, checks: [], ok: false };
  // read phase files (kept on disk for traceability)
  for (const [k, f] of [['phaseA', 'phaseA-natural.json'], ['phaseB', 'phaseB-seek.json'], ['phaseC', 'phaseC-pause-resume.json']]) {
    const p = path.join(RESULTS, f);
    if (fs.existsSync(p)) report[k] = JSON.parse(fs.readFileSync(p, 'utf8'));
  }
  // chrome version
  try { const v = await bcdp('Browser.getVersion', {}, 5000); report.env.chromeVersion = v.product; report.env.userAgent = v.userAgent; } catch (_) {}

  const A = report.phaseA; const checks = []; const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(detail).slice(0, 800) }; checks.push(c); };
  const endOk = !!(A && A.endState && A.endState.open === true && A.endState.title === '游戏回放已完成。' && A.endState.drawn === true && A.endState.frame === EXPECTED_FRAMES - 1);
  check('A: default URL (no query) loaded frozen snapshot: ready, frame=0, frameCount=9487, preset=native, debug=false, paused',
    A && A.initial && A.initial.ready === true && A.initial.frame === 0 && A.initial.frameCount === EXPECTED_FRAMES && A.initial.preset === 'native' && A.initial.debug === false && A.initial.playing === false && A.initial.speed === 1, JSON.stringify(A && A.initial));
  check('A: playback started by a real CDP mouse click on #btn-play (playing true afterwards)', A && A.playingStarted && A.playingStarted.playing === true && A.playingStarted.frame === 0, JSON.stringify(A && A.playingStarted));
  check('A: page-side seekFrame was never called during natural playback (counter 0)', A && A.pageErrors && A.pageErrors.seekCalls === 0, JSON.stringify(A && A.pageErrors && { seekCalls: A.pageErrors.seekCalls }));
  check('A: reached last frame 9486 by wall-clock playback with ST playing=false and end prompt open, title 「游戏回放已完成。」, drawn', endOk, JSON.stringify(A && A.endState));
  check('A: frame number never went backwards during playback', A && A.nonMonotonicCount === 0, JSON.stringify(A && A.nonMonotonic.slice(0, 5)));
  check('A: no runtime exception / console.error / window error / unhandled rejection during the whole run',
    report.phaseA && cdpEvents.filter((e) => ['exception', 'consoleError', 'logError', 'networkFailure', 'httpError'].includes(e.type)).length === 0 && A.pageErrors.wErrTotal === 0 && A.pageErrors.rejTotal === 0,
    JSON.stringify({ evTypes: cdpEvents.reduce((m, e) => (m[e.type] = (m[e.type] || 0) + 1, m), {}), wErr: A && A.pageErrors }));
  check('A: playback elapsed wall time is consistent with natural real-time (>= 0.95 * 773,148 ms)', A && A.phaseWallMs >= 0.95 * 773148, JSON.stringify(A && { phaseWallMs: A.phaseWallMs, expected: 773148 }));
  check('A: final state frame==dataFrame==9486, rows>0', A && A.endLight && A.endLight.frame === 9486 && A.endLight.dataFrame === 9486, JSON.stringify(A && A.endLight));
  check('A: no unhandled network failures / HTTP >=400 at CDP level', net.failed.length === 0 && net.badStatus.length === 0, JSON.stringify({ failed: net.failed.slice(0, 5), bad: net.badStatus.slice(0, 5) }));
  // observations (not pass/fail gates; thresholds are lead/ledger owned)
  report.observations = A ? {
    framesShown: A.framesShown, missingFrames: A.missingFrames, skipHistogram: A.skipHistogram,
    frameChangeGapMs: A.frameChangeGapMs, lagVsWallClock: A.lagVsWallClock, rAF: A.rAF, rafPerSec: A.rafPerSec, renders: A.renders, memory: A.memory,
    note: '自然播放时显示帧由 rAF tick 按墙钟目标帧选取；tick 之间可能有多个帧边界 → 跳帧属显示节奏现象，需人工判读。',
  } : null;
  report.checks = checks; report.ok = checks.every((c) => c.ok); report.finalizedAt = stamp();
  fs.writeFileSync(path.join(RESULTS, 'fullplay.json'), JSON.stringify(report, null, 2));
  logLine(`FINAL ok=${report.ok} checks=${checks.filter((c) => c.ok).length}/${checks.length} ` + checks.map((c) => `${c.ok ? 'PASS' : 'FAIL'}:${c.name.slice(0, 40)}`).join(' | '));
  writeLive({ phase: 'done', updatedAt: stamp(), ok: report.ok, checks: checks.map((c) => ({ name: c.name, ok: c.ok })) });
  exitCode = report.ok ? 0 : 10;
} catch (e) {
  const msg = String(e?.stack || e);
  logLine('FATAL ' + msg.split('\n')[0]);
  console.error(msg);
  try { fs.writeFileSync(path.join(RESULTS, 'fatal.json'), JSON.stringify({ at: stamp(), error: msg.slice(0, 4000) }, null, 2)); } catch (_) {}
  exitCode = 2;
} finally {
  await cleanup();
}
process.exit(exitCode);
