#!/usr/bin/env node
// R32 perf harness: copied from r31/wave1/r31-perf/scripts/bench-r31.mjs; snapshot proxy now serves any file present under snapshot/ (R31 wave2 added mainmenu/** + options-data.js).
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
const GUI = path.resolve(ROOT, '..', '..', '..'); // playback/game-ui (r32 layout: work/r32/perf-fix -> game-ui)
let SNAP; // resolved after argv parsing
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
SNAP = path.resolve(arg('snap', path.join(ROOT, 'snap')));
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
const QUERY_RAW = arg('query', '');
const QUERY = QUERY_RAW && !QUERY_RAW.startsWith('?') ? '?' + QUERY_RAW : QUERY_RAW;
const VIEW_W = 1920, VIEW_H = 1080, DPR = 1;

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const report = {
  schema: 'aoe-w5-r18-gpu-mem-baseline/1', generated_at: new Date().toISOString(), label: LABEL, loadavgAtStart: os.loadavg(),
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
function rawSend(sid, method, params = {}) { return new Promise((res, rej) => { const id = nextId++; const timer = setTimeout(() => { if (pending.has(id)) { pending.delete(id); rej(new Error('cdp timeout ' + method + ' after 30000ms')); } }, 30000); pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method }); try { ws.send(JSON.stringify({ id, method, params, ...(sid ? { sessionId: sid } : {}) })); } catch (e) { clearTimeout(timer); pending.delete(id); rej(e); } }); }
const cdp = (method, params = {}) => rawSend(sessionId, method, params);
const bcdp = (method, params = {}) => rawSend(null, method, params);
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 80000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { if (globalThis.__WS_DEAD__) throw new Error('ws closed before ' + label + (le ? ': ' + le.message : '')); try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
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

async function objectCounts() {
  const protoExpr = { Node: 'Node.prototype', Element: 'Element.prototype', HTMLCanvasElement: 'HTMLCanvasElement.prototype', HTMLImageElement: 'HTMLImageElement.prototype', Path2D: 'Path2D', Float32Array: 'Float32Array.prototype', Float64Array: 'Float64Array.prototype', ArrayBuffer: 'ArrayBuffer.prototype', Map: 'Map.prototype', Set: 'Set.prototype', WeakMap: 'WeakMap.prototype' };
  if (typeof OffscreenCanvas !== 'undefined') protoExpr.OffscreenCanvas = 'OffscreenCanvas.prototype';
  const out = {};
  for (const [k, expr] of Object.entries(protoExpr)) {
    stage('objects ' + k);
    try {
      const p = await cdp('Runtime.evaluate', { expression: expr });
      const oid = p.result?.objectId; if (!oid) continue;
      const q = await cdp('Runtime.queryObjects', { prototypeObjectId: oid });
      const o = q.objects?.objectId;
      if (o) { const c = await cdp('Runtime.callFunctionOn', { objectId: o, functionDeclaration: 'function(){return this.length}', returnByValue: true }); out[k] = c.result?.value ?? null; await cdp('Runtime.releaseObject', { objectId: o }).catch(() => {}); }
      await cdp('Runtime.releaseObject', { objectId: oid }).catch(() => {});
    } catch (e) { out[k] = 'err'; }
  }
  return out;
}

const checkpoints = [];
async function sampleMemory(name, extra = {}) {
  stage('mem ' + name + ' start');
  const t = Date.now();
  let tree = null; try { tree = sampleChromeTree(); } catch (e) { tree = { error: String(e) }; }
  const cp = { name, at: new Date().toISOString(), wall: t, rss: tree, cdp: {}, app: null, host: { loadavg: os.loadavg(), swap: swapInfo() }, ...extra };
  stage('mem ' + name + ' rss-done');
  try { const hu = await cdp('Runtime.getHeapUsage'); cp.cdp.heapUsage = { usedMB: +(hu.usedSize / 1048576).toFixed(2), totalMB: +(hu.totalSize / 1048576).toFixed(2), embedderUsedMB: +(hu.embedderHeapUsedSize / 1048576).toFixed(2), backingStorageMB: +(hu.backingStorageSize / 1048576).toFixed(2) }; } catch (e) { cp.cdp.heapUsageError = String(e).slice(0, 200); }
  try { cp.cdp.dom = await cdp('Memory.getDOMCounters'); } catch (e) { cp.cdp.domError = String(e).slice(0, 200); }
  stage('mem ' + name + ' dom-done');
  try {
    const m = await cdp('Performance.getMetrics'); const pick = {}; for (const x of m.metrics || []) if (['JSHeapUsedSize', 'JSHeapTotalSize', 'Nodes', 'Documents', 'JSEventListeners', 'Frames', 'LayoutCount', 'RecalcStyleCount', 'ScriptDuration', 'TaskDuration', 'Timestamp', 'ProcessTime', 'ThreadTime'].includes(x.name)) pick[x.name] = x.value;
    if (pick.JSHeapUsedSize !== undefined) { pick.JSHeapUsedMB = +(pick.JSHeapUsedSize / 1048576).toFixed(2); pick.JSHeapTotalMB = +(pick.JSHeapTotalSize / 1048576).toFixed(2); }
    cp.cdp.perf = pick;
  } catch (e) { cp.cdp.perfError = String(e).slice(0, 200); }
  stage('mem ' + name + ' perf-done');
  try {
    cp.audio = await js(`(() => { const api = window.__GAME_UI__.api; const out = { music: null, sfx: !!window.__R30_SFX__, musicApi: !!window.__R30_MUSIC__, voice: !!window.__VOICE__ }; try { out.music = api.getMusicState(); } catch (e) { out.musicError = String(e); } try { const v = window.__VOICE__; out.voiceLog = v && v.audio && Array.isArray(v.audio.log) ? v.audio.log.slice(-20) : null; } catch (e) {} return out; })()`);
  } catch (e) { cp.audioError = String(e).slice(0, 200); }
  try {
    cp.app = await js(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, frame: s.frame, playing: s.playing, rows: s.rows, renders: s.renders, heap: s.heap, ap: { loadedImgs: s.ap.loadedImgs, loadedCount: s.ap.loadedCount, failedImgs: s.ap.failedImgs, failedMeta: s.ap.failedMeta, pixelsMB: s.ap.pixelsMB, peakPixelsMB: s.ap.peakPixelsMB, evicted: s.ap.evicted, inflight: s.ap.inflight, queued: s.ap.queued, peakLiveCount: s.ap.peakLiveCount, mainPixelsMB: s.ap.mainPixelsMB, auxPixelsMB: s.ap.auxPixelsMB, scratchMB: s.ap.scratchMB, scratchPeakMB: s.ap.scratchPeakMB, baseUsable: s.ap.baseUsable, liteUsable: s.ap.liteUsable, litePixelsMB: s.ap.litePixelsMB, liteLoaded: s.ap.liteLoaded, liteLoading: s.ap.liteLoading, liteLayers: s.ap.liteLayers }, rows: s.rows, chat: s.chat, logEntries: s.logEntries }; })()`);
  } catch (e) { cp.appError = String(e).slice(0, 200); }
  stage('mem ' + name + ' app-done');
  try { cp.cdp.objects = await objectCounts(); } catch (e) { cp.cdp.objectsError = String(e).slice(0, 200); }
  stage('mem ' + name + ' objects-done');
  try { cp.page = await js(`(() => { const cs = [...document.querySelectorAll('canvas')]; return { canvases: cs.length, canvasesWithCtx2d: cs.filter((c) => { try { return !!c.width && !!c.getContext('2d'); } catch (e) { return false; } }).length, imgs: document.images.length, scripts: document.scripts.length, heap: performance.memory ? { used: performance.memory.usedJSHeapSize, total: performance.memory.totalJSHeapSize, limit: performance.memory.jsHeapSizeLimit } : null }; })()`); } catch (e) { cp.pageError = String(e).slice(0, 200); }
  try {
    const rp = (cp.rss.procs || []).filter((p) => p.type === 'renderer').sort((a, b) => b.rssMB - a.rssMB)[0];
    if (rp) { const t0 = Date.now(); const txt = execFileSync('footprint', ['-p', String(rp.pid)], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'] }); cp.footprint = { pid: rp.pid, ms: Date.now() - t0, text: txt.split('\n').slice(1, 30).join('\n') }; }
  } catch (e) { cp.footprintError = String(e).slice(0, 200); }
  stage('mem ' + name + ' done ' + (Date.now() - t) + 'ms');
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

try {
  fs.mkdirSync(path.join(TMP, 'crash'), { recursive: true });
  if (!LIVE_URL) {
    // 1) isolated upstream game-ui server (port 0, read-only data)
    upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'up'), TMPDIR: path.join(TMP, 'up') } });
    upstream.stdout.on('data', (d) => { upLog += d.toString(); });
    upstream.stderr.on('data', (d) => { upLog += d.toString(); });
    await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { report.upstream = { port: Number(m[1]), pid: upstream.pid }; return true; } return false; }, 15000, 'upstream port');
    const upPort = report.upstream.port; stage('upstream ' + upPort);
    // 2) snapshot proxy: /app.js + snapshot index/css/ui-fonts; everything else -> upstream
    proxy = http.createServer((req, res) => {
      const u = new URL(req.url, 'http://x');
      // R32: snapshot covers every front-end file that changed in R31 wave2 (app.js/app.css/index.html, options-data.js, mainmenu/**); serve any snapshot file by path, fall back to upstream for the rest.
      let override = null;
      if (u.pathname === '/' || u.pathname === '/index.html') override = path.join(SNAP, 'index.html');
      else if (u.pathname === '/app.js') override = APP;
      else { const cand = path.resolve(SNAP, '.' + decodeURIComponent(u.pathname)); if ((cand === SNAP || cand.startsWith(SNAP + path.sep)) && fs.existsSync(cand) && fs.statSync(cand).isFile()) override = cand; }
      if (override && req.method === 'GET') { let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); } res.writeHead(200, { 'content-type': MIME[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' }); return res.end(body); }
      const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
      p.on('error', (e) => { res.writeHead(502); res.end(String(e)); }); req.pipe(p);
    });
    await new Promise((res) => proxy.listen(0, '127.0.0.1', res));
    origin = `http://127.0.0.1:${proxy.address().port}`;
    report.origin = origin; report.url = origin + '/' + QUERY;
  } else {
    origin = LIVE_URL.replace(/\/$/, ''); report.origin = origin; report.url = origin + '/' + QUERY; report.live = true;
    // record what the live viewer serves (read-only GETs) to prove hash parity
    try {
      const get = (p) => new Promise((res, rej) => { const rq = http.get(origin + p, (r) => { const ch = []; r.on('data', (d) => ch.push(d)); r.on('end', () => res(Buffer.concat(ch))); }); rq.on('error', rej); rq.setTimeout(8000, () => { rq.destroy(new Error('timeout ' + p)); }); });
      const liveApp = await get('/app.js'); const liveIndex = await get('/'); const liveCss = await get('/app.css');
      report.liveAssets = { appBytes: liveApp.length, appSha256: sha256(liveApp), indexSha256: sha256(liveIndex), appCssSha256: sha256(liveCss) };
    } catch (e) { report.liveAssetsError = String(e); }
  }
  stage('origin ' + report.url);

  // 3) fresh Chrome (own temp profile; never the user's profile)
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  profileDir = path.join(TMP, `profile-${LABEL}-${RUN}`); cacheDir = path.join(TMP, `cache-${LABEL}-${RUN}`); fs.mkdirSync(profileDir, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const base = ['--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', `--window-size=${VIEW_W},${VIEW_H}`, '--window-position=0,0', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profileDir}`, `--disk-cache-dir=${cacheDir}`, '--crash-dumps-dir=' + path.join(TMP, 'crash')];
  const args = [...(HEADLESS ? ['--headless=new'] : []), ...(DISABLE_GPU ? ['--disable-gpu'] : []), ...EXTRA_FLAGS, ...base, 'about:blank'];
  report.inputs.chromeArgs = args; report.inputs.profileDir = profileDir;
  report.chromeVersion = (await new Promise((res) => { const p = spawn(CHROME, ['--version']); let s = ''; p.stdout.on('data', (d) => s += d); p.on('close', () => res(s.trim())); }));
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'crash'), TMPDIR: path.join(TMP, 'crash') } });
  let errBuf = ''; chrome.stderr.on('data', (d) => { if (errBuf.length < 8000) errBuf += d.toString(); const t = d.toString(); if (/crash|Error|error|fatal|FATAL|OOM|oom/.test(t)) stage('chrome-err: ' + t.trim().slice(0, 300)); });
  chrome.on('exit', (code, sig) => stage('chrome exit code=' + code + ' sig=' + sig + ' at=' + new Date().toISOString().slice(11, 23)));
  report.chromePid = chrome.pid;
  const devFile = path.join(profileDir, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('close', (ev) => { globalThis.__WS_DEAD__ = true; try { report.chromeStderr = errBuf.slice(-4000); } catch (e) {} report.wsClosed = { at: new Date().toISOString(), code: ev.code, reason: String(ev.reason || ''), pending: pending.size }; console.error('W5R18 WS CLOSED code=' + ev.code + ' pending=' + pending.size); for (const [id, p] of [...pending]) { pending.delete(id); try { p.rej(new Error('ws closed (code ' + ev.code + ') while awaiting ' + p.method)); } catch (e) {} } });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') report.consoleErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'warning') { report.consoleWarnings = report.consoleWarnings || []; if (report.consoleWarnings.length < 100) report.consoleWarnings.push('console.warn: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); }
  });
  stage('ws open pid=' + chrome.pid);

  // browser-level GPU facts
  try { report.browserVersion = await bcdp('Browser.getVersion'); } catch (e) { report.browserVersionError = String(e).slice(0, 200); }
  try { report.gpu = gpuSummary(await bcdp('SystemInfo.getInfo')); } catch (e) { report.gpuError = String(e).slice(0, 300); }
  stage('gpu ' + JSON.stringify(report.gpu?.devices?.[0]?.deviceString || report.gpuError || null));

  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Performance']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: VIEW_W, height: VIEW_H, deviceScaleFactor: DPR, mobile: false });

  // WebGL renderer on a scratch canvas in this target (same GPU process as the page)
  report.webgl = await js(`(() => { const c = document.createElement('canvas'); const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return { ok: false }; const ext = gl.getExtension('WEBGL_debug_renderer_info'); return { ok: true, unmaskedVendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : null, unmaskedRenderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null, vendor: gl.getParameter(gl.VENDOR), renderer: gl.getParameter(gl.RENDERER), version: gl.getParameter(gl.VERSION) }; })()`);
  // chrome://gpu text, best effort (separate target, closed immediately)
  try {
    const g = await bcdp('Target.createTarget', { url: 'chrome://gpu/' });
    const gs = (await bcdp('Target.attachToTarget', { targetId: g.targetId, flatten: true })).sessionId;
    await sleep(3000);
    const ev = await rawSend(gs, 'Runtime.evaluate', { returnByValue: true, expression: `(() => { const parts = []; const seen = new Set(); const walk = (n) => { if (!n || seen.has(n)) return; seen.add(n); if (n.nodeType === 3) { const t = (n.textContent || '').trim(); if (t) parts.push(t); return; } if (n.shadowRoot) for (const c of n.shadowRoot.childNodes) walk(c); for (const c of n.childNodes) walk(c); }; walk(document.documentElement); return parts.join('\\n').slice(0, 30000); })()` });
    report.chromeGpuText = (ev.result?.value || '').slice(0, 30000);
    await bcdp('Target.closeTarget', { targetId: g.targetId }).catch(() => {});
    stage('chrome://gpu text len ' + report.chromeGpuText.length);
  } catch (e) { report.chromeGpuError = String(e).slice(0, 300); }

  // 4) load the viewer
  await cdp('Page.navigate', { url: report.url }); stage('navigate ' + report.url);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  stage('ready');
  report.windowMetrics = await js(`({ inner: [innerWidth, innerHeight], dpr: devicePixelRatio, screen: [screen.width, screen.height, screen.availWidth, screen.availHeight], outer: [outerWidth, outerHeight], visibility: document.visibilityState, hasFocus: document.hasFocus() })`);
  await sleep(700); await api('waitAssets', 20000); await sleep(250);
  report.timeline = { totalMs: 0 }; try { report.timeline = { frameCount: (await api('getState')).frameCount }; } catch (e) {}
  await sampleMemory('afterLoad', { note: 'ready + waitAssets, before seekFrame(1200)' });

  // 5) gotoFrame(1200) sequence identical to W5-R16 bench-final
  const tSeek0 = Date.now();
  await api('seekFrame', FRAME); await sleep(120); await api('apReset'); await sleep(300); await api('cameraReset'); await sleep(300); await api('waitAssets', 20000); await sleep(350);
  report.gotoFrameMs = Date.now() - tSeek0; stage('gotoFrame ' + report.gotoFrameMs + 'ms');
  await sampleMemory('afterSeek', { note: 'gotoFrame(1200)+apReset+cameraReset+waitAssets' });
  if (SHOT) {
    await sleep(300);
    const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    const buf = Buffer.from(r.data, 'base64'); const out = path.isAbsolute(SHOT) ? SHOT : path.join(ROOT, SHOT);
    fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, buf);
    report.shot = { file: out, bytes: buf.length, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: sha256(buf) };
  }

  const snapshotRaw = () => js(`(() => { const s = window.__GAME_UI__.api.getState(); return { frame: s.frame, timeMs: s.timeMs, rows: s.rows, dataFrame: s.dataFrame, playing: s.playing, renders: s.renders, renderMsAvg: s.renderMsAvg, lastRenderMs: s.lastRenderMs, renderMsTotal: s.renderMsTotal, renderTotalMs: s.renderTotalMs, renderTotalMsAvg: s.renderTotalMsAvg, lastRenderTotalMs: s.lastRenderTotalMs, minimapMs: s.minimapMs, lastMinimapMs: s.lastMinimapMs, minimapMsAvg: s.minimapMsAvg, heap: s.heap, ap: { loadedImgs: s.ap.loadedImgs, loadedCount: s.ap.loadedCount, pixelsMB: s.ap.pixelsMB, peakPixelsMB: s.ap.peakPixelsMB, evicted: s.ap.evicted, failedImgs: s.ap.failedImgs, failedMeta: s.ap.failedMeta, inflight: s.ap.inflight, queued: s.ap.queued, baseUsable: s.ap.baseUsable, liteUsable: s.ap.liteUsable, litePixelsMB: s.ap.litePixelsMB, liteEnabled: s.ap.liteEnabled, liteLoaded: s.ap.liteLoaded, liteLayers: s.ap.liteLayers, decayLite: s.ap.decayLite, layerDraws: s.ap.layerDraws, layerWanted: s.ap.layerWanted, layerNotReady: s.ap.layerNotReady, scheduler: s.ap.scheduler }, interp: window.__GAME_UI__.api.getInterpState(), errors: s.errors }; })()`);
  const sBefore = await snapshotRaw(); report.before = sBefore; stage('before renders=' + sBefore.renders + ' frame=' + sBefore.frame);

  // R34 perf: per-call timing of the R33 color/light module (wraps window.R33_LIGHT methods seen by app.js).
  report.r33 = await js(`(() => {
    const L = window.R33_LIGHT;
    const out = { present: !!L, applyCalls: 0, applyMs: 0, postCalls: 0, postMs: 0, applyList: [], postList: [], firstCallMs: null, errors: [] };
    window.__R34_LIGHTSTAT__ = out;
    if (!L) return { present: false };
    const wrap = (name) => {
      const orig = L[name];
      if (typeof orig !== 'function') return;
      L[name] = function () {
        const t0 = performance.now();
        try { return orig.apply(this, arguments); }
        finally {
          const d = performance.now() - t0;
          if (name === 'apply') { out.applyCalls++; out.applyMs += d; out.applyList.push(Math.round(d * 100) / 100); if (out.firstCallMs === null) out.firstCallMs = Math.round(d * 100) / 100; }
          else { out.postCalls++; out.postMs += d; out.postList.push(Math.round(d * 100) / 100); }
        }
      };
    };
    wrap('apply'); wrap('applyPost');
    out.wrapped = true;
    out.firstCallMs = L && L.apply && L.apply.cache ? L.apply.cache.ms : null;
    out.texels = L && L.apply && L.apply.cache && L.apply.cache.lm ? (L.apply.cache.lm.OW + 'x' + L.apply.cache.lm.OH) : null;
    return { present: true, wrapped: true, firstCallMs: out.firstCallMs, texels: out.texels };
  })()`);
  stage('r33 instrument ' + JSON.stringify(report.r33));
  const PRE_EVAL = arg('pre-eval', '');
  if (PRE_EVAL) { report.preEvalResult = await js(PRE_EVAL); stage('pre-eval done'); }
  const SHOT2 = arg('shot2', null);
  if (SHOT2) { await sleep(300); const r2 = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf2 = Buffer.from(r2.data, 'base64'); const out2 = path.isAbsolute(SHOT2) ? SHOT2 : path.join(ROOT, SHOT2); fs.mkdirSync(path.dirname(out2), { recursive: true }); fs.writeFileSync(out2, buf2); report.shot2 = { file: out2, bytes: buf2.length, sha256: sha256(buf2) }; stage('shot2 saved ' + out2); }

  // 6) probe + play window
  await js(`(() => { const P = window.__W5R18PROBE__ = { on: true, frames: [] }; const loop = (t) => { if (!P.on) return; const S = window.__GAME_UI__.state; P.frames.push({ t, w: Date.now(), playing: !!S.playing, frame: S.frame, tt: S.interpT || 0, active: !!(S.interpEnabled && S.playing && S.interpT > 0 && S.interpLook && S.interpLook.frame === S.frame + 1 && S.dataFrame === S.frame) }); requestAnimationFrame(loop); }; requestAnimationFrame(loop); return true; })()`);
  await api('startInterpTrace', TRACE_ID, 20000);
  await sampleMemory('prePlay', { note: 'probe installed, trace started, immediately before play' });
  let procBefore = null; try { procBefore = await bcdp('SystemInfo.getProcessInfo'); } catch (e) {}
  const host0 = cpuTimes(); const wall0 = Date.now(); const loadBeforePlay = os.loadavg();
  const playInfo = await js(`(() => { const t = performance.now(); const w0 = Date.now(); window.__GAME_UI__.api.play(); return { playCallPageMs: performance.now(), tBefore: t, wallPlay: w0, composeBefore: (window.R42_COMPOSE && window.R42_COMPOSE.state) ? JSON.parse(JSON.stringify(window.R42_COMPOSE.state.stats)) : null, composeOnBefore: window.R42_COMPOSE ? window.R42_COMPOSE.on : null, composeCallsBefore: window.__GAME_UI__.state.composeCalls || 0 }; })()`);
  stage('playing');
  const samplesDuring = [];
  const tPlayStart = Date.now();
  if (SAMPLE_MS > 0) {
    let nextSampleAt = SAMPLE_MS;
    while (Date.now() - tPlayStart < PLAY_MS) {
      const remaining = PLAY_MS - (Date.now() - tPlayStart);
      const wait = Math.min(remaining, Math.max(0, nextSampleAt - (Date.now() - tPlayStart)));
      if (wait > 0) await sleep(Math.min(wait, 500)); else { const cp = await sampleMemory('play_' + (nextSampleAt / 1000) + 's', { playElapsedMs: Date.now() - tPlayStart }); samplesDuring.push(cp); nextSampleAt += SAMPLE_MS; }
      if (Date.now() - tPlayStart >= nextSampleAt && Date.now() - tPlayStart >= PLAY_MS) break;
      if (nextSampleAt > PLAY_MS) { await sleep(PLAY_MS - (Date.now() - tPlayStart)); break; }
    }
  } else await sleep(PLAY_MS);
  // make sure we actually spent PLAY_MS (sampling adds overhead)
  while (Date.now() - tPlayStart < PLAY_MS) await sleep(Math.min(200, PLAY_MS - (Date.now() - tPlayStart)));
  const pauseInfo = await js(`(() => { const ms = performance.now(); const w1 = Date.now(); window.__GAME_UI__.api.pause(); const s = window.__GAME_UI__.api.getState(); return { pauseMs: ms, wallPause: w1, composeAfter: (window.R42_COMPOSE && window.R42_COMPOSE.state) ? JSON.parse(JSON.stringify(window.R42_COMPOSE.state.stats)) : null, composeLast: (window.R42_COMPOSE && window.R42_COMPOSE.state.last) || null, composeCallsAfter: window.__GAME_UI__.state.composeCalls || 0, composeErr: (window.R42_COMPOSE && window.R42_COMPOSE.state.err) || null, atPause: { frame: s.frame, timeMs: s.timeMs, renders: s.renders, renderMsAvg: s.renderMsAvg, renderMsTotal: s.renderMsTotal, renderTotalMs: s.renderTotalMs, minimapMs: s.minimapMs, rows: s.rows, playing: s.playing, dataFrame: s.dataFrame, heap: s.heap } }; })()`);
  report.windowMs = Date.now() - wall0; report.hostCpuPercentWindow = hostCpuPercent(host0, cpuTimes()); report.loadavgBeforePlay = loadBeforePlay;
  stage('paused windowMs=' + report.windowMs);
  let procAfter = null; try { procAfter = await bcdp('SystemInfo.getProcessInfo'); } catch (e) {}
  report.processCpuPlayWindow = { ...procCpuDelta(procBefore, procAfter), windowSec: Math.round(report.windowMs / 10) / 100 };
  if (report.processCpuPlayWindow.windowSec > 0) { const cores = {}; for (const [k, v] of Object.entries(report.processCpuPlayWindow.byType)) cores[k] = Math.round(v / report.processCpuPlayWindow.windowSec * 100) / 100; report.processCpuPlayWindow.coresByType = cores; }
  await sleep(500);
  const sAfter = await snapshotRaw(); report.after = sAfter;
  const trace = await api('getInterpTrace');
  const probe = await js(`(() => { const P = window.__W5R18PROBE__; P.on = false; return { frames: P.frames }; })()`);
  const r34raw = await js(`(() => { const o = window.__R34_LIGHTSTAT__; if (o) o.on = false; return o; })()`);
  try { const pd = await js(`(() => window.__MAPDATAURL__ || null)()`); if (pd) { const outd = path.join(ROOT, 'shots', LABEL + '-mapcanvas.png'); fs.writeFileSync(outd, Buffer.from(pd.split(',')[1], 'base64')); report.mapCanvasFile = outd; stage('mapcanvas dumped ' + outd); } } catch (e) { stage('mapcanvas dump fail ' + String(e).slice(0,150)); }
  report.cmpFinal = await js(`(() => { const c = window.__CMP__; if (!c) return null; return { calls: c.calls, apply: c.apply, post: c.post, err: c.err || null, errPost: c.errPost || null, applyPath: c.applyPath, postPath: c.postPath, state: window.R33_LIGHT && window.R33_LIGHT._state ? window.R33_LIGHT._state() : null }; })()`);
  if (r34raw) {
    const sum = (a) => a.reduce((x, y) => x + y, 0);
    const q = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * (s.length - 1)))]; };
    const pack = (list, total) => ({ calls: list.length, totalMs: Math.round(total * 10) / 10, perCallMeanMs: list.length ? Math.round(total / list.length * 100) / 100 : null, p50: q(list, 0.5), p90: q(list, 0.9), p99: q(list, 0.99), max: list.length ? Math.max(...list) : null, min: list.length ? Math.min(...list) : null });
    report.r33Light = { present: r34raw.present, wrapped: r34raw.wrapped, buildMs: r34raw.firstCallMs, texels: r34raw.texels, apply: pack(r34raw.applyList || [], r34raw.applyMs || 0), applyPost: pack(r34raw.postList || [], r34raw.postMs || 0) };
    report.r33Light.rawSamples = { apply: (r34raw.applyList || []).slice(0, 50), post: (r34raw.postList || []).slice(0, 50) };
  }
  stage('collected');

  // ---- derive perf metrics --------------------------------------------------------------------------
  const pStart = playInfo.playCallPageMs, pEnd = pauseInfo.pauseMs;
  const inWin = probe.frames.filter((f) => f.t >= pStart && f.t <= pEnd);
  const allIntervals = []; for (let i = 1; i < inWin.length; i++) allIntervals.push(inWin[i].t - inWin[i - 1].t);
  const steadyFrames = inWin.filter((f) => f.t >= pStart + STEADY_SKIP_MS);
  const steadyIntervals = []; for (let i = 1; i < steadyFrames.length; i++) steadyIntervals.push(steadyFrames[i].t - steadyFrames[i - 1].t);
  const pageWinMs = pEnd - pStart;
  const wallWinMs = (pauseInfo.wallPause || 0) - (playInfo.wallPlay || 0);
  // R42-perf-recheck: page performance.now() and Node Date.now() must advance together; any lost wall time
  // inside the play window is a machine stall (e.g. display sleep / process freeze) that invalidates the arm.
  const lastW = inWin.length ? inWin[inWin.length - 1].w : 0, firstW = inWin.length ? inWin[0].w : 0;
  const steadyWallMs = (steadyFrames.length > 1) ? (steadyFrames[steadyFrames.length - 1].w - steadyFrames[0].w) : 0;
  const steadyIntervalsWall = []; for (let i = 1; i < steadyFrames.length; i++) steadyIntervalsWall.push(steadyFrames[i].w - steadyFrames[i - 1].w);
  const bigStalls = []; for (let i = 1; i < probe.frames.length; i++) { const dW = probe.frames[i].w - probe.frames[i - 1].w, dP = probe.frames[i].t - probe.frames[i - 1].t; if (dW - dP > 50) bigStalls.push({ atWall: probe.frames[i].w, dW: Math.round(dW), dP: Math.round(dP) }); }
  const buckets = []; const bucketS = 5;
  for (let b = 0; b * bucketS * 1000 < pageWinMs; b++) { const lo = pStart + b * bucketS * 1000, hi = Math.min(pEnd, lo + bucketS * 1000); const fr = inWin.filter((f) => f.t >= lo && f.t < hi); const iv = []; for (let i = 1; i < fr.length; i++) iv.push(fr[i].t - fr[i - 1].t); buckets.push({ fromS: b * bucketS, toS: Math.round((hi - pStart) / 100) / 10, frames: fr.length, active: fr.filter((f) => f.active).length, fps: Math.round((fr.length / Math.max(1, hi - lo) * 1000) * 100) / 100, intervals: stats(iv) }); }
  const playingTrace = trace.filter((s) => s.ms <= pEnd);
  const activeTrace = playingTrace.filter((s) => s.active === true && s.x !== null && s.x !== undefined && s.t > 0 && s.t < 1);
  const playingProbe = inWin.filter((f) => f.playing);
  report.perf = {
    pageWindowMs: Math.round(pageWinMs * 10) / 10, wallWindowMs: report.windowMs, steadySkipMs: STEADY_SKIP_MS,
    clock: {
      wallPlayWindowMs: wallWinMs, pagePlayWindowMs: Math.round(pageWinMs * 10) / 10,
      lostToWallMs: Math.round((wallWinMs - pageWinMs) * 10) / 10,
      probeFirstWall: firstW, probeLastWall: lastW, probeSpanWallMs: lastW - firstW,
      steadyWallMs: Math.round(steadyWallMs), wallFpsSteady: steadyWallMs > 0 ? Math.round(((steadyFrames.length - 1) / (steadyWallMs / 1000)) * 100) / 100 : null,
      steadyIntervalsWall: stats(steadyIntervalsWall),
      stalls: bigStalls.slice(0, 20), stallCount: bigStalls.length,
    },
    compose: {
      available: !!(playInfo.composeBefore), on: playInfo.composeOnBefore || false,
      before: playInfo.composeBefore, after: pauseInfo.composeAfter,
      deltaFrames: pauseInfo.composeAfter && playInfo.composeBefore ? pauseInfo.composeAfter.frames - playInfo.composeBefore.frames : null,
      deltaMs: pauseInfo.composeAfter && playInfo.composeBefore ? Math.round((pauseInfo.composeAfter.ms - playInfo.composeBefore.ms) * 100) / 100 : null,
      perFrameMs: (pauseInfo.composeAfter && playInfo.composeBefore && pauseInfo.composeAfter.frames - playInfo.composeBefore.frames > 0)
        ? Math.round(((pauseInfo.composeAfter.ms - playInfo.composeBefore.ms) / (pauseInfo.composeAfter.frames - playInfo.composeBefore.frames)) * 1000) / 1000 : null,
      last: pauseInfo.composeLast, callsBefore: playInfo.composeCallsBefore, callsAfter: pauseInfo.composeCallsAfter,
      deltaCalls: (pauseInfo.composeCallsAfter || 0) - (playInfo.composeCallsBefore || 0), err: pauseInfo.composeErr || null,
    },
    raf: {
      callbacksInWindow: inWin.length, playingCallbacks: playingProbe.length,
      intervals: stats(allIntervals), steadyIntervals: stats(steadyIntervals),
      observedFpsOverall: pageWinMs > 0 ? Math.round((inWin.length / (pageWinMs / 1000)) * 100) / 100 : null,
      observedFpsSteady: steadyFrames.length > 1 ? Math.round(((steadyFrames.length - 1) / ((steadyFrames[steadyFrames.length - 1].t - steadyFrames[0].t) / 1000)) * 100) / 100 : null,
      steadyFpsFromP50: stats(steadyIntervals) ? Math.round(100000 / stats(steadyIntervals).p50) / 100 : null,
      activeRafCallbacks: inWin.filter((f) => f.active).length, activeRafRate: inWin.length ? Math.round(inWin.filter((f) => f.active).length / inWin.length * 1e4) / 1e4 : null,
      buckets,
    },
    interp: {
      traceN: trace.length, playingDraws: playingTrace.length, activeDraws: activeTrace.length,
      activePaintRate: playingTrace.length ? Math.round(activeTrace.length / playingTrace.length * 1e4) / 1e4 : null,
      activeFrames: [...new Set(activeTrace.map((s) => s.frame))],
      fallbackReasons: { noLook: playingTrace.filter((s) => s.look === null).length, tZero: playingTrace.filter((s) => s.look !== null && !(s.t > 0)).length, active: activeTrace.length, other: playingTrace.length - activeTrace.length - playingTrace.filter((s) => s.look === null).length - playingTrace.filter((s) => s.look !== null && !(s.t > 0)).length },
    },
    frames: { before: sBefore.frame, atPause: pauseInfo.atPause.frame, advance: pauseInfo.atPause.frame - sBefore.frame, timeMsBefore: sBefore.timeMs, timeMsAtPause: pauseInfo.atPause.timeMs, contentAdvanceMs: pauseInfo.atPause.timeMs - sBefore.timeMs },
  };
  // trace fields for audit: keep compact trace rows (frame, ms, active, t, look)
  report.perf.trace = trace.map((s) => ({ frame: s.frame, ms: Math.round(s.ms * 10) / 10, active: s.active, t: s.t, look: s.look === null ? null : s.look?.frame ?? s.look, x: s.x === null || s.x === undefined ? null : 1 }));
  // draw counters: at-pause minus before (exclude the pause repaint)
  const dRenders = pauseInfo.atPause.renders - sBefore.renders;
  const rawDT = pauseInfo.atPause.renderTotalMs - sBefore.renderTotalMs;
  const rawLegacy = pauseInfo.atPause.renderMsTotal - sBefore.renderMsTotal;
  const rawMinimap = pauseInfo.atPause.minimapMs - sBefore.minimapMs;
  const rr = (v) => Math.round(v * 1000) / 1000;
  report.render = {
    rendersBefore: sBefore.renders, rendersAtPause: pauseInfo.atPause.renders, drawsInWindow: dRenders, rendersAfterPauseRepaint: sAfter.renders - pauseInfo.atPause.renders,
    drawsPerSec: pageWinMs > 0 ? Math.round((dRenders / (pageWinMs / 1000)) * 100) / 100 : null,
    trueDrawMsInWindow: rr(rawDT), trueDrawMsPerDraw: dRenders > 0 ? rr(rawDT / dRenders) : null,
    legacyPreMinimapMsInWindow: rr(rawLegacy), legacyPreMinimapMsPerDraw: dRenders > 0 ? rr(rawLegacy / dRenders) : null,
    minimapMsInWindow: rr(rawMinimap), minimapMsPerDraw: dRenders > 0 ? rr(rawMinimap / dRenders) : null,
    renderTotalMsAvgAtPause: pauseInfo.atPause.renderTotalMsAvg, renderMsAvgAtPause: pauseInfo.atPause.renderMsAvg,
    note: 'trueDraw = renderTotalMs delta at pause (full draw incl. minimap); legacyPreMinimap = renderMsTotal delta; reads in one eval immediately after pause() so the pause repaint is excluded.',
  };
  report.afterPause = { renders: sAfter.renders };

  // 7) memory: afterPause, afterGc
  await sampleMemory('afterPause', { note: '500ms after pause (incl. 1 pause repaint)' });
  try {
    const gcSession = await cdp('HeapProfiler.enable').then(() => true).catch(() => false);
    if (gcSession) await cdp('HeapProfiler.collectGarbage');
    await sleep(600);
    await sampleMemory('afterGc', { note: 'after HeapProfiler.collectGarbage + 600ms' });
  } catch (e) { report.gcError = String(e).slice(0, 200); }

  // 8) jump series (memory: after jumping around; do NOT apReset so it mirrors user navigation)
  if (JUMPS.length) {
    report.jumps = [];
    for (const f of JUMPS) {
      const t0 = Date.now();
      try {
        await api('seekFrame', f);
        let wa = null; try { wa = await api('waitAssets', 20000); } catch (e) { wa = { error: String(e).slice(0, 200) }; }
        await sleep(700);
        const st = await api('getState');
        const cp = await sampleMemory('jump_' + f, { jumpTarget: f, jumpMs: Date.now() - t0, waitAssetsOk: wa && wa.ok });
        report.jumps.push({ target: f, elapsedMs: Date.now() - t0, frame: st.frame, rows: st.rows, timeMs: st.timeMs, waitAssetsOk: wa && wa.ok, rssMB: cp.rss?.totalRssMB, jsHeapMB: cp.cdp?.heapUsage?.usedMB, renders: st.renders });
      } catch (e) { report.jumps.push({ target: f, error: String(e).slice(0, 300) }); }
    }
    if (POST_JUMP_PLAY_MS > 0) {
      await js(`(() => { const P = window.__W5R18PROBE__ = { on: true, frames: [] }; const loop = (t) => { if (!P.on) return; const S = window.__GAME_UI__.state; P.frames.push({ t, playing: !!S.playing, frame: S.frame }); requestAnimationFrame(loop); }; requestAnimationFrame(loop); return true; })()`);
      const w0 = Date.now(); await api('play'); stage('post-jump play ' + POST_JUMP_PLAY_MS + 'ms');
      const end = Date.now() + POST_JUMP_PLAY_MS; let next = SAMPLE_MS || 10000; const pjSamples = [];
      while (Date.now() < end) { await sleep(Math.min(500, Math.max(0, end - Date.now()))); if (Date.now() - w0 >= next && Date.now() < end) { pjSamples.push(await sampleMemory('postJumpPlay_' + Math.round((Date.now() - w0) / 1000) + 's', { playElapsedMs: Date.now() - w0 })); next += SAMPLE_MS || 10000; } }
      const pjPause = await js(`(() => { const ms = performance.now(); window.__GAME_UI__.api.pause(); const s = window.__GAME_UI__.api.getState(); return { pauseMs: ms, frame: s.frame, timeMs: s.timeMs, renders: s.renders, renderTotalMs: s.renderTotalMs, renderMsTotal: s.renderMsTotal, minimapMs: s.minimapMs }; })()`);
      const pf = await js(`(() => { const P = window.__W5R18PROBE__; P.on = false; return P.frames; })()`);
      const pv = pf.filter((x) => x.playing); const piv = []; for (let i = 1; i < pv.length; i++) piv.push(pv[i].t - pv[i - 1].t);
      report.postJumpPlay = { wallMs: Date.now() - w0, frameAdvance: pjPause.frame - (report.jumps.length ? report.jumps[report.jumps.length - 1].frame ?? 0 : 0), raf: stats(piv), playingCallbacks: pv.length, draws: pjPause.renders - (report.after.renders || 0) };
      await sleep(500); await sampleMemory('postJumpPlayEnd');
    }
  }

  report.memory = { checkpoints, snap: SNAP };
  report.loadavgAtEnd = os.loadavg(); report.finishedAt = new Date().toISOString();
  report.hostCpuAtEnd = hostCpuPercent(host0, cpuTimes());
  console.log('W5R18CLOCK', LABEL, 'wall', report.perf.clock.wallPlayWindowMs, 'page', report.perf.clock.pagePlayWindowMs, 'lost', report.perf.clock.lostToWallMs, 'stalls', report.perf.clock.stallCount, 'wallFps', report.perf.clock.wallFpsSteady, 'composeDeltaMs', report.perf.compose.deltaMs, 'composePerFrame', report.perf.compose.perFrameMs);
  console.log('W5R18', LABEL, 'mode', MODE, 'disableGpu', DISABLE_GPU, '| raf n', report.perf.raf.intervals?.n, 'p50', report.perf.raf.intervals?.p50, 'p90', report.perf.raf.intervals?.p90, '| steady p50', report.perf.raf.steadyIntervals?.p50, 'p90', report.perf.raf.steadyIntervals?.p90, 'fps', report.perf.raf.observedFpsSteady, '| draws', dRenders, '=', report.render.drawsPerSec + '/s', 'activePaint', report.perf.interp.activePaintRate, '| trueDraw ms/draw', report.render.trueDrawMsPerDraw, 'minimap', report.render.minimapMsPerDraw, '| rss afterSeek', checkpoints.find((c) => c.name === 'afterSeek')?.rss?.totalRssMB, 'MB, afterPause', checkpoints.find((c) => c.name === 'afterPause')?.rss?.totalRssMB, '| loadstart', report.loadavgAtStart[0], 'end', report.loadavgAtEnd[0]);
} catch (e) {
  report.fatal = String(e?.stack || e); report.consoleErrors.push(report.fatal.slice(0, 500)); console.error('W5R18 BENCH ERROR:', e?.stack || e);
} finally {
  try { if (ws) await Promise.race([bcdp('Browser.close'), sleep(1800)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(1200); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} await sleep(300); } } }
  // belt & braces: any process still carrying our unique profile dir
  try { if (profileDir) for (const r of psRows()) if (r.args.includes(profileDir) && r.pid !== process.pid) { try { process.kill(r.pid, 'SIGTERM'); } catch (_) {} } } catch (_) {}
  await sleep(300);
  try { proxy?.close(); } catch (_) {}
  if (upstream) { try { upstream.kill('SIGKILL'); } catch (_) {} const t = Date.now(); while (upstream.exitCode === null && upstream.signalCode === null && Date.now() - t < 4000) await sleep(100); }
  report.finishedAt = report.finishedAt || new Date().toISOString(); report.loadavgAtEnd = report.loadavgAtEnd || os.loadavg();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('W5R18 report ->', out);
  process.exit(report.fatal ? 1 : 0);
}
