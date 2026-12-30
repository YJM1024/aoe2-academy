#!/usr/bin/env node
// W5-R18 GPU / memory baseline harness (read-only w.r.t. production files).
// - Perf mode: fresh Chrome (headed default / headless=new, GPU on/off, extra flags), own temp profile & port,
//   isolated snapshot upstream (own server.mjs --port 0 + snapshot proxy) or --url for a read-only live check.
//   Same gotoFrame(1200) sequence as W5-R16 bench-final; plays --play-ms (default 30 s) at 1x; rAF probe in page.
// - Memory mode: same run, but Chrome *whole process tree* RSS (ps) + CDP JS heap + DOM counters + app state
//   at afterLoad / afterSeek / every --sample-ms during play / afterPause / afterGc / after each --jumps frame /
//   optional post-jump play. Also SystemInfo process CPU per type over the play window.
// Usage:
//   node scripts/bench-gpu.mjs --label hf-gpu-r1 --mode headful --play-ms 30000 --shot shots/hf-gpu-r1.png
//   node scripts/bench-gpu.mjs --label hf-gpu-long --mode headful --play-ms 300000 --sample-ms 10000 --jumps 600,2400,3600,4800,6000,9000 --post-jump-play-ms 30000
//   node scripts/bench-gpu.mjs --label hf-gpu-live --mode headful --url http://127.0.0.1:54420/ --play-ms 30000
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

// Strip harness proxy env before any client (Node WebSocket / Chrome would route loopback via 127.0.0.1:50310 and hang).
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(ROOT, '..', '..');                 // playback/game-ui
const SNAP = path.join(ROOT, 'snapshot');
const RESULTS = path.join(ROOT, 'results'); fs.mkdirSync(RESULTS, { recursive: true });
const TMP = path.join(ROOT, 'tmp', 'bench'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const stage = (m) => console.error('[bench ' + new Date().toISOString().slice(11, 23) + '] ' + m);

const argv = process.argv.slice(2);
const arg = (name, def = null) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const flag = (name) => argv.includes('--' + name);
const LABEL = arg('label', 'run');
const MODE = arg('mode', 'headful');                         // headful | headless
const HEADLESS = MODE === 'headless';
const DISABLE_GPU = flag('disable-gpu');
const EXTRA_FLAGS = (arg('extra-flags', '') || '').split(/\s+/).filter(Boolean);
const APP = path.resolve(arg('app', path.join(SNAP, 'app.js')));
const LIVE_URL = arg('url', null);
const FRAME = Number(arg('frame', 1200));
const TRACE_ID = Number(arg('traceId', 2959));
const PLAY_MS = Number(arg('play-ms', 30000));
const STEADY_SKIP_MS = Number(arg('steady-skip-ms', 5000));
const SAMPLE_MS = Number(arg('sample-ms', 10000));
const JUMPS = (arg('jumps', '') || '').split(',').map((s) => s.trim()).filter(Boolean).map(Number);
const POST_JUMP_PLAY_MS = Number(arg('post-jump-play-ms', 0));
const SHOT = arg('shot', null);
const PIXELS = (arg('pixels', '') || '').split(',').map((x) => x.trim()).filter(Boolean).map(Number);
const PIXEL_DIR = arg('pixel-dir', path.join(ROOT, 'shots', LABEL));
const QUERY_RAW = arg('query', '');
const QUERY = QUERY_RAW && !QUERY_RAW.startsWith('?') ? '?' + QUERY_RAW : QUERY_RAW;
const VIEW_W = 1920, VIEW_H = 1080, DPR = 1;

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const report = {
  schema: 'aoe-w5-r19-fps/1', generated_at: new Date().toISOString(), label: LABEL, loadavgAtStart: os.loadavg(),
  env: { platform: process.platform, arch: process.arch, node: process.version, cpus: os.cpus().length, totalMemBytes: os.totalmem(), hostname: os.hostname() },
  inputs: {
    mode: MODE, headless: HEADLESS, disableGpu: DISABLE_GPU, extraFlags: EXTRA_FLAGS,
    app: APP, appSha256: sha256(fs.readFileSync(APP)),
    indexHtmlSha256: sha256(fs.readFileSync(path.join(SNAP, 'index.html'))),
    appCssSha256: sha256(fs.readFileSync(path.join(SNAP, 'app.css'))),
    uiFontsJsSha256: sha256(fs.readFileSync(path.join(SNAP, 'ui-fonts.js'))),
    serverMjs: path.join(GUI, 'server.mjs'), serverMjsSha256: sha256(fs.readFileSync(path.join(GUI, 'server.mjs'))),
    query: QUERY, frame: FRAME, traceId: TRACE_ID, playMs: PLAY_MS, steadySkipMs: STEADY_SKIP_MS, sampleMs: SAMPLE_MS,
    jumps: JUMPS, postJumpPlayMs: POST_JUMP_PLAY_MS, viewport: { width: VIEW_W, height: VIEW_H, deviceScaleFactor: DPR },
    liveUrl: LIVE_URL,
  },
  consoleErrors: [],
};

const cpuTimes = () => os.cpus().map((c) => ({ idle: c.times.idle, total: Object.values(c.times).reduce((a, b) => a + b, 0) }));
function hostCpuPercent(t0, t1) { let idle = 0, total = 0; for (let i = 0; i < t0.length; i++) { const a = t0[i], b = t1[i] || { idle: 0, total: 0 }; idle += b.idle - a.idle; total += b.total - a.total; } return total > 0 ? Math.round((1 - idle / total) * 1000) / 10 : null; }

let upstream = null, upLog = '';
let proxy = null, origin = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map();
let profileDir = '', cacheDir = '';
function rawSend(sid, method, params = {}) { return new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sid ? { sessionId: sid } : {}) })); }); }
const cdp = (method, params = {}) => rawSend(sessionId, method, params);
const bcdp = (method, params = {}) => rawSend(null, method, params);
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 80000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
function stats(arr) { if (!arr.length) return null; const a = [...arr].sort((x, y) => x - y); const q = (p) => a[Math.min(a.length - 1, Math.floor(p * (a.length - 1)))]; const mean = a.reduce((x, y) => x + y, 0) / a.length; const variance = a.reduce((s, x) => s + (x - mean) ** 2, 0) / a.length; const r = (v) => Math.round(v * 100) / 100; return { n: a.length, min: r(a[0]), p50: r(q(0.5)), p90: r(q(0.9)), p99: r(q(0.99)), max: r(a[a.length - 1]), mean: r(mean), sd: r(Math.sqrt(variance)), over50: a.filter((x) => x > 50).length, over100: a.filter((x) => x > 100).length, over250: a.filter((x) => x > 250).length }; }
function fmtMB(kb) { return Math.round(kb / 1024 * 10) / 10; }

// --- whole Chrome process tree RSS (macOS ps; RSS is KiB) -----------------------------------------------
function psRows() {
  const out = execFileSync('ps', ['-axo', 'pid=,ppid=,rss=,%cpu=,args='], { encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
  const rows = [];
  for (const line of out.split('\n')) { const m = /^\s*(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+(.*)$/.exec(line); if (m) rows.push({ pid: +m[1], ppid: +m[2], rssKB: +m[3], cpu: +m[4], args: m[5] }); }
  return rows;
}
function classifyProc(args) {
  if (/chrome_crashpad_handler/.test(args)) return 'crashpad';
  if (/--type=renderer\b/.test(args)) return 'renderer';
  if (/--type=gpu-process\b/.test(args)) return 'gpu';
  if (/--type=utility\b/.test(args)) { const m = /--utility-sub-type=([^\s]+)/.exec(args); return 'utility:' + (m ? m[1].split('.').pop() : '?'); }
  if (/--type=zygote\b/.test(args)) return 'zygote';
  if (/--type=ppapi\b/.test(args)) return 'ppapi';
  if (/--type=([\w-]+)/.test(args)) return RegExp.$1;
  return 'browser';
}
function sampleChromeTree() {
  const rows = psRows();
  const byPid = new Map(rows.map((r) => [r.pid, r]));
  const children = new Map();
  for (const r of rows) { if (!children.has(r.ppid)) children.set(r.ppid, []); children.get(r.ppid).push(r.pid); }
  const set = new Set();
  const rootPid = chrome?.pid;
  if (rootPid) { const st = [rootPid]; while (st.length) { const p = st.pop(); if (set.has(p)) continue; set.add(p); for (const c of children.get(p) || []) st.push(c); } }
  // safety net: any process whose command line carries our unique profile dir (covers re-parented helpers)
  if (profileDir) for (const r of rows) if (r.args.includes(profileDir)) set.add(r.pid);
  const byType = {}, procs = [];
  let totalKB = 0;
  for (const pid of [...set].sort((a, b) => a - b)) {
    const r = byPid.get(pid); if (!r) continue;
    const type = classifyProc(r.args);
    totalKB += r.rssKB;
    const g = byType[type] || (byType[type] = { count: 0, rssMB: 0 });
    g.count++; g.rssMB += r.rssKB;
    procs.push({ pid, ppid: r.ppid, type, rssMB: fmtMB(r.rssKB), cpuPct: r.cpu });
  }
  for (const k of Object.keys(byType)) byType[k].rssMB = fmtMB(byType[k].rssMB);
  return { rootPid: rootPid || null, count: procs.length, totalRssMB: fmtMB(totalKB), byType, procs };
}
function swapInfo() { try { return execFileSync('sysctl', ['-n', 'vm.swapusage'], { encoding: 'utf8' }).trim(); } catch (e) { return null; } }

const checkpoints = [];
async function sampleMemory(name, extra = {}) {
  const t = Date.now();
  let tree = null; try { tree = sampleChromeTree(); } catch (e) { tree = { error: String(e) }; }
  const cp = { name, at: new Date().toISOString(), wall: t, rss: tree, cdp: {}, app: null, host: { loadavg: os.loadavg(), swap: swapInfo() }, ...extra };
  try { const hu = await cdp('Runtime.getHeapUsage'); cp.cdp.heapUsage = { usedMB: +(hu.usedSize / 1048576).toFixed(2), totalMB: +(hu.totalSize / 1048576).toFixed(2), embedderUsedMB: +(hu.embedderHeapUsedSize / 1048576).toFixed(2), backingStorageMB: +(hu.backingStorageSize / 1048576).toFixed(2) }; } catch (e) { cp.cdp.heapUsageError = String(e).slice(0, 200); }
  try { cp.cdp.dom = await cdp('Memory.getDOMCounters'); } catch (e) { cp.cdp.domError = String(e).slice(0, 200); }
  try {
    const m = await cdp('Performance.getMetrics'); const pick = {}; for (const x of m.metrics || []) if (['JSHeapUsedSize', 'JSHeapTotalSize', 'Nodes', 'Documents', 'JSEventListeners', 'Frames', 'LayoutCount', 'RecalcStyleCount', 'ScriptDuration', 'TaskDuration', 'Timestamp', 'ProcessTime', 'ThreadTime'].includes(x.name)) pick[x.name] = x.value;
    if (pick.JSHeapUsedSize !== undefined) { pick.JSHeapUsedMB = +(pick.JSHeapUsedSize / 1048576).toFixed(2); pick.JSHeapTotalMB = +(pick.JSHeapTotalSize / 1048576).toFixed(2); }
    cp.cdp.perf = pick;
  } catch (e) { cp.cdp.perfError = String(e).slice(0, 200); }
  try {
    cp.app = await js(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, frame: s.frame, playing: s.playing, rows: s.rows, renders: s.renders, heap: s.heap, ap: { loadedImgs: s.ap.loadedImgs, loadedCount: s.ap.loadedCount, failedImgs: s.ap.failedImgs, failedMeta: s.ap.failedMeta, pixelsMB: s.ap.pixelsMB, peakPixelsMB: s.ap.peakPixelsMB, evicted: s.ap.evicted, inflight: s.ap.inflight, queued: s.ap.queued, peakLiveCount: s.ap.peakLiveCount, mainPixelsMB: s.ap.mainPixelsMB, auxPixelsMB: s.ap.auxPixelsMB, scratchMB: s.ap.scratchMB, scratchPeakMB: s.ap.scratchPeakMB, baseUsable: s.ap.baseUsable, liteUsable: s.ap.liteUsable, litePixelsMB: s.ap.litePixelsMB, liteLoaded: s.ap.liteLoaded, liteLoading: s.ap.liteLoading, liteLayers: s.ap.liteLayers }, rows: s.rows, chat: s.chat, logEntries: s.logEntries }; })()`);
  } catch (e) { cp.appError = String(e).slice(0, 200); }
  checkpoints.push(cp);
  return cp;
}

function procCpuDelta(before, after) {
  const map = new Map((before?.processInfo || []).map((p) => [p.id, p]));
  const deltas = (after?.processInfo || []).map((p) => { const b = map.get(p.id); return { id: p.id, type: p.type, cpuSec: Math.round((p.cpuTime - (b ? b.cpuTime : 0)) * 1000) / 1000 }; }).filter((d) => d.cpuSec > 0.02).sort((a, b) => b.cpuSec - a.cpuSec);
  const byType = {}; for (const d of deltas) byType[d.type] = Math.round(((byType[d.type] || 0) + d.cpuSec) * 1000) / 1000;
  return { deltas, byType };
}

function gpuSummary(si) {
  if (!si) return null;
  const g = si.gpu || {}; const aux = g.auxAttributes || {};
  return {
    modelName: si.modelName, modelVersion: si.modelVersion,
    devices: g.devices || [], featureStatus: g.featureStatus || {}, driverBugWorkarounds: g.driverBugWorkarounds || [],
    auxAttributes: { displayType: aux.displayType, glVendor: aux.glVendor, glRenderer: aux.glRenderer, glVersion: aux.glVersion, directRenderingVersion: aux.directRenderingVersion, canSupportThreadedTextureMailbox: aux.canSupportThreadedTextureMailbox },
    commandLine: si.commandLine ? String(si.commandLine).slice(0, 2500) : null,
  };
}

// === W5-R19 follow-up: segmented + strided traversal harness (headless=new, GPU on, same flags as baseline).
// Visits frames in ascending order: dense segments (--segments a-b,c-d) plus every --stride-th frame of the
// whole replay. Per visited frame: await api.seekFrame(i); record frame/dataFrame/rows/drawDelta/errors &
// wall ms. Periodic probes: selection (selectEntity on a real row -> renders increment -> clearSelection),
// manual camera move (anchor camera params -> renders increment -> cameraReset), and memory sampling
// (whole Chrome process-tree RSS via ps + CDP heap/DOM/perf + app state ap/cache counters).
// Writes results/<label>.json (+ periodic results/<label>.progress.json).
const SEGMENTS = (arg('segments', '') || '').split(',').map((x) => x.trim()).filter(Boolean).map((s) => { const [a, b] = s.split('-').map(Number); return { from: a, to: b }; });
const STRIDE = Number(arg('stride', 15));
const SELECT_EVERY = Number(arg('select-every', 25));
const CAM_EVERY = Number(arg('cam-every', 41));
const MEM_EVERY = Number(arg('mem-every', 40));
const TOTAL = Number(arg('total-frames', 9487));
const CAMS = [[183.16597694014652, -6.479364716570556, 1.000009883903766], [204.58287867197785, -10.395887679807455, 1.0000110678108556], [165.00003856111596, -25.9792193607024, 0.9999908587379048]];
const frameSet = new Set();
for (const sg of SEGMENTS) for (let i = Math.max(0, sg.from); i <= Math.min(TOTAL - 1, sg.to); i++) frameSet.add(i);
if (STRIDE > 0) for (let i = 0; i < TOTAL; i += STRIDE) frameSet.add(i);
const FRAMES = [...frameSet].sort((a, b) => a - b);
report.framesTotal = TOTAL; report.segments = SEGMENTS; report.stride = STRIDE; report.selectEvery = SELECT_EVERY; report.camEvery = CAM_EVERY; report.memEvery = MEM_EVERY; report.framesPlanned = FRAMES.length;

try {
  fs.mkdirSync(path.join(TMP, 'crash'), { recursive: true });
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'up'), TMPDIR: path.join(TMP, 'up') } });
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { report.upstream = { port: Number(m[1]), pid: upstream.pid }; return true; } return false; }, 15000, 'upstream port');
  const upPort = report.upstream.port;
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const override = u.pathname === '/app.js' ? APP : (u.pathname === '/' || u.pathname === '/index.html') ? path.join(SNAP, 'index.html') : u.pathname === '/app.css' ? path.join(SNAP, 'app.css') : u.pathname === '/ui-fonts.js' ? path.join(SNAP, 'ui-fonts.js') : null;
    if (override && req.method === 'GET') { let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); } res.writeHead(200, { 'content-type': MIME[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' }); return res.end(body); }
    const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    p.on('error', (e) => { res.writeHead(502); res.end(String(e)); }); req.pipe(p);
  });
  await new Promise((res) => proxy.listen(0, '127.0.0.1', res));
  origin = `http://127.0.0.1:${proxy.address().port}`;
  report.origin = origin; report.url = origin + '/' + (QUERY || '');
  stage('origin ' + report.url);
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  profileDir = path.join(TMP, `profile-${LABEL}-${RUN}`); cacheDir = path.join(TMP, `cache-${LABEL}-${RUN}`); fs.mkdirSync(profileDir, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const base = ['--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', `--window-size=${VIEW_W},${VIEW_H}`, '--window-position=0,0', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profileDir}`, `--disk-cache-dir=${cacheDir}`, '--crash-dumps-dir=' + path.join(TMP, 'crash')];
  const args = [...(HEADLESS ? ['--headless=new'] : []), ...(DISABLE_GPU ? ['--disable-gpu'] : []), ...EXTRA_FLAGS, ...base, 'about:blank'];
  report.inputs.chromeArgs = args;
  report.chromeVersion = (await new Promise((res) => { const p = spawn(CHROME, ['--version']); let s = ''; p.stdout.on('data', (d) => s += d); p.on('close', () => res(s.trim())); }));
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'crash'), TMPDIR: path.join(TMP, 'crash') } });
  report.chromePid = chrome.pid;
  const devFile = path.join(profileDir, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') report.consoleErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  });
  stage('ws open pid=' + chrome.pid);
  try { report.gpu = gpuSummary(await bcdp('SystemInfo.getInfo')); } catch (e) { report.gpuError = String(e).slice(0, 300); }
  stage('gpu ' + JSON.stringify(report.gpu?.devices?.[0]?.deviceString || report.gpuError || null));
  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Performance']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: VIEW_W, height: VIEW_H, deviceScaleFactor: DPR, mobile: false });
  report.webgl = await js(`(() => { const c = document.createElement('canvas'); const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return { ok: false }; const ext = gl.getExtension('WEBGL_debug_renderer_info'); return { ok: true, unmaskedRenderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null, renderer: gl.getParameter(gl.RENDERER) }; })()`);
  await cdp('Page.navigate', { url: report.url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  stage('ready');
  await sleep(700); await api('waitAssets', 20000); await sleep(250);
  await js(`(() => { const T = window.__W5T = { wErr: 0, rej: 0, wErrTail: [], rejTail: [] }; window.addEventListener('error', (e) => { T.wErr++; if (T.wErrTail.length < 20) T.wErrTail.push(String(e.message || e).slice(0, 200)); }); window.addEventListener('unhandledrejection', (e) => { T.rej++; if (T.rejTail.length < 20) T.rejTail.push(String((e.reason && e.reason.message) || e.reason || e).slice(0, 200)); }); return true; })()`);
  await sampleMemory('afterLoad', { note: 'ready + waitAssets' });

  const perFrame = [];
  const selects = [], cams = [], memSamples = [];
  let failed = 0, drawZero = 0, errCount = 0;
  const tAll = Date.now();
  const progressFile = path.join(RESULTS, LABEL + '.progress.json');
  for (let k = 0; k < FRAMES.length; k++) {
    const i = FRAMES[k];
    let r = null;
    try {
      r = await js(`(async () => { const G = window.__GAME_UI__; const T = window.__W5T; const st = G.state; const r0 = st.renders; const t0 = performance.now(); let err = null; try { await G.api.seekFrame(${i}); } catch (e) { err = String((e && e.message) || e).slice(0, 240); } const ms = Math.round((performance.now() - t0) * 10) / 10; const s2 = G.state; return { frame: s2.frame, dataFrame: s2.dataFrame, rows: (s2.rows || []).length, renders: s2.renders, drawDelta: s2.renders - r0, ms, err, wErr: T.wErr, rej: T.rej }; })()`);
    } catch (e) {
      r = { frame: null, dataFrame: null, rows: 0, renders: null, drawDelta: 0, ms: 0, err: 'cdp: ' + String(e).slice(0, 200), wErr: null, rej: null };
    }
    const ok = r.err === null && r.frame === i && r.dataFrame === i && r.rows > 0 && r.drawDelta > 0;
    if (!ok) failed++;
    if (r.drawDelta === 0) drawZero++;
    if (r.err) errCount++;
    perFrame.push({ i, ms: r.ms, rows: r.rows, drawDelta: r.drawDelta, ok, frame: r.frame, dataFrame: r.dataFrame, err: r.err, renders: r.renders });
    // selection probe
    if (SELECT_EVERY > 0 && k % SELECT_EVERY === 0) {
      try {
        const sp = await js(`(async () => { const G = window.__GAME_UI__; const st = G.state; const rr = (st.rows || []).slice(); if (!rr.length) return { none: true }; const pick = rr[Math.max(0, Math.floor(rr.length / 3))]; const r0 = st.renders; G.api.selectEntity(pick.i); await new Promise((r) => setTimeout(r, 140)); const s = G.state; const sat = G.api.getState(); const out = { i: ${i}, picked: pick.i, kind: pick.kind ?? null, team: pick.team ?? null, selectedId: s.selectedId, rendersBefore: r0, rendersAfter: s.renders, drawDelta: s.renders - r0, selVisible: !!document.querySelector('#selection') && !document.querySelector('#selection').hidden, rowFound: !!s.rows.find((x) => x.i === pick.i) }; G.api.clearSelection(); await new Promise((r) => setTimeout(r, 90)); out.selectedAfterClear = G.state.selectedId; return out; })()`);
        selects.push(sp);
      } catch (e) { selects.push({ i, error: String(e).slice(0, 200) }); }
    }
    // camera move probe
    if (CAM_EVERY > 0 && k % CAM_EVERY === 0) {
      try {
        const cam = CAMS[k % CAMS.length];
        const cp = await js(`(async () => { const G = window.__GAME_UI__; const r0 = G.state.renders; G.api.setManualCamera(${cam[0]}, ${cam[1]}, ${cam[2]}); await new Promise((r) => setTimeout(r, 160)); const cs = G.api.getCameraState(); const s = G.state; const out = { i: ${i}, target: [${cam[0]}, ${cam[1]}, ${cam[2]}], cam: { u: cs.cam.u, v: cs.cam.v, s: cs.cam.s }, manual: cs.manual, rendersBefore: r0, rendersAfter: s.renders, drawDelta: s.renders - r0 }; G.api.cameraReset(); await new Promise((r) => setTimeout(r, 100)); return out; })()`);
        cams.push(cp);
      } catch (e) { cams.push({ i, error: String(e).slice(0, 200) }); }
    }
    if (MEM_EVERY > 0 && (k % MEM_EVERY === 0 || k === FRAMES.length - 1)) {
      try {
        const cp = await sampleMemory('tour_' + i, { visited: k + 1 });
        const w5 = cp.app ? { rss: cp.rss?.totalRssMB, renderer: cp.rss?.byType?.renderer?.rssMB || 0, gpu: cp.rss?.byType?.gpu?.rssMB || 0, heapMB: cp.cdp?.heapUsage?.usedMB, apPixelsMB: cp.app.ap?.pixelsMB, apPeakPixelsMB: cp.app.ap?.peakPixelsMB, evicted: cp.app.ap?.evicted } : null;
        let wc = null; try { wc = await js(`(() => { const st = window.__GAME_UI__.state; return { cellCacheSize: st.apCellCache ? st.apCellCache.size : null, cellCacheBytes: st.apCellCacheBytes ?? null, tintCacheSize: st.apTintCache ? st.apTintCache.size : null, renders: st.renders, wErr: window.__W5T.wErr, rej: window.__W5T.rej }; })()`); } catch (e) {}
        const mrec = { visited: k + 1, frame: i, at: cp.at, rssTotal: cp.rss?.totalRssMB, renderer: cp.rss?.byType?.renderer?.rssMB, gpu: cp.rss?.byType?.gpu?.rssMB, browser: cp.rss?.byType?.browser?.rssMB, count: cp.rss?.count, heapMB: cp.cdp?.heapUsage?.usedMB, loadavg: cp.host?.loadavg, w5: wc };
        memSamples.push(mrec); report.memoryCheckpoints = report.memoryCheckpoints || []; report.memoryCheckpoints.push(cp);
      } catch (e) { memSamples.push({ visited: k + 1, frame: i, error: String(e).slice(0, 200) }); }
    }
    if (k % 25 === 0) {
      stage('tour ' + (k + 1) + '/' + FRAMES.length + ' f=' + i + ' fails=' + failed + ' drawZero=' + drawZero + ' elapsed=' + Math.round((Date.now() - tAll) / 1000) + 's load=' + os.loadavg()[0]);
      try { fs.writeFileSync(progressFile, JSON.stringify({ done: k + 1, planned: FRAMES.length, failed, drawZero, at: new Date().toISOString(), loadavg: os.loadavg(), last: perFrame.slice(-5) })); } catch (e) {}
    }
  }
  report.visited = perFrame.length;
  report.okCount = perFrame.filter((x) => x.ok).length;
  report.failedCount = failed; report.drawZeroCount = drawZero; report.seekErrorCount = errCount;
  report.failures = perFrame.filter((x) => !x.ok).slice(0, 40);
  const ms = perFrame.map((x) => x.ms).sort((a, b) => a - b);
  const q = (p) => ms[Math.min(ms.length - 1, Math.floor(p * (ms.length - 1)))];
  report.timing = { totalWallMs: Date.now() - tAll, seekMsSum: Math.round(ms.reduce((a, b) => a + b, 0)), avgMs: Math.round(ms.reduce((a, b) => a + b, 0) / Math.max(1, ms.length) * 10) / 10, p50Ms: q(0.5), p90Ms: q(0.9), p95Ms: q(0.95), p99Ms: q(0.99), maxMs: ms[ms.length - 1] };
  report.perFrame = perFrame; report.selectProbes = selects; report.camProbes = cams; report.memSamples = memSamples;
  report.wErrors = await js(`(() => ({ wErr: window.__W5T.wErr, rej: window.__W5T.rej, wErrTail: window.__W5T.wErrTail, rejTail: window.__W5T.rejTail }))()`);
  report.finalState = await js(`(() => { const s = window.__GAME_UI__.state; const gs = window.__GAME_UI__.api.getState(); return { frame: s.frame, dataFrame: s.dataFrame, rows: s.rows.length, renders: s.renders, selectedId: s.selectedId, errors: s.errors, ap: { pixelsMB: gs.ap.pixelsMB, peakPixelsMB: gs.ap.peakPixelsMB, peakLiveCount: gs.ap.peakLiveCount, evicted: gs.ap.evicted, failedImgs: gs.ap.failedImgs, peakCommittedMB: gs.ap.peakCommittedMB, peakTotalMB: gs.ap.peakTotalMB }, w5: { cellCacheSize: s.apCellCache ? s.apCellCache.size : null, cellCacheBytes: s.apCellCacheBytes ?? null, tintCacheSize: s.apTintCache ? s.apTintCache.size : null } }; })()`);
  try { await cdp('HeapProfiler.collectGarbage'); } catch (e) {}
  await sleep(400);
  const gcCp = await sampleMemory('afterGc', { note: 'after traversal + collectGarbage' });
  const rssArr = memSamples.filter((m) => typeof m.rssTotal === 'number');
  const peak = (arr, key) => arr.reduce((m, x) => Math.max(m, x[key] || 0), 0);
  report.memoryPeaks = { maxRssTotalMB: peak(rssArr, 'rssTotal'), atFrame: (rssArr.find((x) => x.rssTotal === peak(rssArr, 'rssTotal')) || {}).frame, maxRendererMB: peak(rssArr, 'renderer'), maxGpuMB: peak(rssArr, 'gpu'), maxHeapMB: peak(rssArr, 'heapMB'), maxCellCacheBytes: peak(rssArr.map((x) => ({ v: x.w5 ? x.w5.cellCacheBytes || 0 : 0 })), 'v'), maxTintCacheSize: peak(rssArr.map((x) => ({ v: x.w5 ? x.w5.tintCacheSize || 0 : 0 })), 'v'), afterGcRssTotalMB: gcCp.rss?.totalRssMB, afterGcHeapMB: gcCp.cdp?.heapUsage?.usedMB };
  report.consoleErrors = report.consoleErrors; report.loadavgAtEnd = os.loadavg();
  report.checks = { allVisitedOk: failed === 0 && drawZero === 0, exceptions: report.consoleErrors.filter((x) => x.startsWith('exception')).length, wErr: report.wErrors.wErr, rej: report.wErrors.rej };
  console.log('W5R19-TRAVERSE', LABEL, 'visited', report.visited, '/', TOTAL, 'ok', report.okCount, 'failed', failed, 'drawZero', drawZero, 'seekErr', errCount, 'selProbes', selects.length, 'camProbes', cams.length, 'timing', JSON.stringify(report.timing), 'peaks', JSON.stringify(report.memoryPeaks), 'exceptions', report.checks.exceptions, 'wErr', report.wErrors.wErr, 'rej', report.wErrors.rej);
} catch (e) {
  report.fatal = String(e?.stack || e); console.error('W5R19 TRAVERSE ERROR:', e?.stack || e);
} finally {
  try { if (ws) await Promise.race([bcdp('Browser.close'), sleep(1800)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(1200); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} await sleep(300); } } }
  try { if (profileDir) for (const r of psRows()) if (r.args.includes(profileDir) && r.pid !== process.pid) { try { process.kill(r.pid, 'SIGTERM'); } catch (_) {} } } catch (_) {}
  await sleep(300);
  try { proxy?.close(); } catch (_) {}
  if (upstream) { try { upstream.kill('SIGKILL'); } catch (_) {} const t = Date.now(); while (upstream.exitCode === null && upstream.signalCode === null && Date.now() - t < 4000) await sleep(100); }
  report.finishedAt = new Date().toISOString(); report.loadavgAtEnd = report.loadavgAtEnd || os.loadavg();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('W5R19 traverse report ->', out);
  process.exit(report.fatal ? 1 : 0);
}
