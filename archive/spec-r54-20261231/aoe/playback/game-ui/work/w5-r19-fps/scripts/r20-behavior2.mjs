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
import zlib from 'node:zlib';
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
const MODE = 'headless';                                     // W5-R19 HARD RULE: always headless=new (user forbids headed/visible Chrome)
const HEADLESS = true;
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

// === W5-R20: production-default behavior probe (headless=new only). Reads specs18, seeks hd-01/hd-18,
// checks DOM rt/HUD/selection/resources/fonts/errors, opt2 cell+tint cache hit/switch/reload-clear, and
// writes results/<label>.json. Same snapshot proxy (gzip/static transport adaptation) as anchors.mjs.
const SPECS_FILE = path.resolve(arg('anchors', path.join(ROOT, '..', 'w5-r12-hud-regression', 'scripts', 'specs18.json')));
let SPECS = JSON.parse(fs.readFileSync(SPECS_FILE, 'utf8'));
const ONLY = (arg('only', '') || '').split(',').map((s) => s.trim()).filter(Boolean);
if (ONLY.length) SPECS = SPECS.filter((a) => ONLY.includes(a.name));
const OUTDIR = path.resolve(arg('outdir', path.join(ROOT, 'shots', 'anchors-' + LABEL)));
const VIEWLOCK = flag('viewlock');
const SELECT = flag('select');
const WARM_EACH = flag('warm-each');
report.specsFile = SPECS_FILE; report.specsSha256 = sha256(fs.readFileSync(SPECS_FILE)); report.specs = SPECS;
report.viewlock = VIEWLOCK; report.select = SELECT; report.outdir = OUTDIR;

try {
  fs.mkdirSync(OUTDIR, { recursive: true });
  fs.mkdirSync(path.join(TMP, 'crash'), { recursive: true });
  // 1) isolated upstream + snapshot proxy (same as bench-gpu.mjs)
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: path.join(TMP, 'up'), TMPDIR: path.join(TMP, 'up') } });
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { report.upstream = { port: Number(m[1]), pid: upstream.pid }; return true; } return false; }, 15000, 'upstream port');
  const upPort = report.upstream.port;
  // ---- W5-R19 transport adaptation (session-local only; content byte-identical to server.mjs) ----
  // Host loopback TCP became throttled to ~38 KB/s during this session; boot pulls ~25 MB of /data JSON.
  // Static files are served from the same disk paths the upstream server uses, gzip-encoded when the client
  // accepts it; /api/* responses are relayed from upstream (identity) and gzip-encoded back to Chrome.
  const REPO = path.resolve(GUI, '..', '..');
  const STATIC_ROOTS = [
    ['/data/', path.join(GUI, 'data')],
    ['/assetpack/', path.join(REPO, 'playback', 'assetpack')],
    ['/assetpack-lite/', path.join(REPO, 'playback', 'assetpack-lite')],
    ['/renderpack/', path.join(REPO, 'playback', 'renderpack')],
    ['/stats-assets/', path.join(REPO, 'playback', 'ui-review', 'stats-assets')],
    ['/end-assets/', path.join(REPO, 'playback', 'ui-review', 'end-assets')],
    ['/ui/', path.join(REPO, 'playback', 'ui', 'extracted', 'materials')],
    ['/ui-afri/', path.join(GUI, 'data', 'ui-afri')],
    ['/sprites/', path.join(REPO, 'playback', 'web')],
    ['/ref/', path.join(REPO, 'playback', 'reference', 'game')],
    ['/assets/', path.join(REPO, 'playback', 'assets', 'extracted')],
    ['/uifonts/', path.join(REPO, 'playback', 'ui', 'extracted', 'fonts')],
  ];
  const MIME2 = { '.json': 'application/json; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.html': 'text/html; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.bin': 'application/octet-stream', '.ttf': 'font/ttf', '.woff': 'font/woff', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.webm': 'video/webm', '.mp4': 'video/mp4', '.txt': 'text/plain; charset=utf-8', '.ico': 'image/x-icon' };
  const GZ_EXT = new Set(['.json', '.js', '.mjs', '.css', '.html', '.svg', '.txt', '.ttf', '.woff', '.woff2']);
  const transport = { staticHits: 0, staticGz: 0, staticRawBytes: 0, staticSentBytes: 0, apiForwarded: 0, apiGz: 0, apiRawBytes: 0, apiSentBytes: 0, staticMisses: [] };
  report.transport = transport;
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const override = u.pathname === '/app.js' ? APP : (u.pathname === '/' || u.pathname === '/index.html') ? path.join(SNAP, 'index.html') : u.pathname === '/app.css' ? path.join(SNAP, 'app.css') : u.pathname === '/ui-fonts.js' ? path.join(SNAP, 'ui-fonts.js') : null;
    if (override && req.method === 'GET') { let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); } res.writeHead(200, { 'content-type': MIME[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' }); return res.end(body); }
    if (req.method === 'GET') {
      for (const [pre, dir] of STATIC_ROOTS) {
        if (!u.pathname.startsWith(pre)) continue;
        let rel; try { rel = decodeURIComponent(u.pathname.slice(pre.length)); } catch (e) { break; }
        if (rel.includes('\0')) break;
        const file = path.resolve(dir, rel);
        if (file !== dir && !file.startsWith(dir + path.sep)) break;
        fs.stat(file, (serr, st) => {
          if (serr || !st.isFile()) { transport.staticMisses.push(u.pathname); return forward(); }
          fs.readFile(file, (err, buf) => {
            if (err) { res.writeHead(404, { 'content-type': 'text/plain' }); return res.end('not found'); }
            const ext = path.extname(file).toLowerCase();
            let body = buf; const h = { 'content-type': MIME2[ext] || 'application/octet-stream', 'cache-control': 'no-store' };
            const ae = String(req.headers['accept-encoding'] || '');
            if (GZ_EXT.has(ext) && /\bgzip\b/.test(ae) && buf.length > 512) { body = zlib.gzipSync(buf, { level: 5 }); h['content-encoding'] = 'gzip'; h['vary'] = 'Accept-Encoding'; transport.staticGz++; }
            h['content-length'] = body.length; transport.staticHits++; transport.staticRawBytes += buf.length; transport.staticSentBytes += body.length;
            res.writeHead(200, h); res.end(body);
          });
        });
        return;
      }
    }
    forward();
    function forward() {
      transport.apiForwarded++;
      const fwdHeaders = { ...req.headers, host: '127.0.0.1:' + upPort, 'accept-encoding': 'identity' };
      const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: fwdHeaders }, (r) => {
        const chunks = []; r.on('data', (c) => chunks.push(c));
        r.on('end', () => {
          const b = Buffer.concat(chunks); const ct = String(r.headers['content-type'] || ''); const ae = String(req.headers['accept-encoding'] || '');
          let out = b; const h = { ...r.headers }; delete h['transfer-encoding']; delete h['connection']; delete h['content-encoding'];
          if (r.statusCode === 200 && /(json|javascript|css|text\/html|svg)/.test(ct) && /\bgzip\b/.test(ae) && b.length > 512) { out = zlib.gzipSync(b, { level: 5 }); h['content-encoding'] = 'gzip'; h['vary'] = 'Accept-Encoding'; transport.apiGz++; }
          h['content-length'] = out.length; transport.apiRawBytes += b.length; transport.apiSentBytes += out.length;
          res.writeHead(r.statusCode, h); res.end(out);
        });
      });
      p.on('error', (e) => { res.writeHead(502); res.end(String(e)); }); req.pipe(p);
    }
  });
  await new Promise((res) => proxy.listen(0, '127.0.0.1', res));
  origin = `http://127.0.0.1:${proxy.address().port}`;
  report.origin = origin; report.url = origin + '/' + (QUERY || '');
  stage('origin ' + report.url);

  // 2) fresh Chrome, same base flags as bench-gpu.mjs
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  profileDir = path.join(TMP, `profile-${LABEL}-${RUN}`); cacheDir = path.join(TMP, `cache-${LABEL}-${RUN}`); fs.mkdirSync(profileDir, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const base = ['--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', `--window-size=${VIEW_W},${VIEW_H}`, '--window-position=0,0', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profileDir}`, `--disk-cache-dir=${cacheDir}`, '--crash-dumps-dir=' + path.join(TMP, 'crash')];
  const args = [...(HEADLESS ? ['--headless=new'] : []), ...(DISABLE_GPU ? ['--disable-gpu'] : []), ...EXTRA_FLAGS, ...base, 'about:blank'];
  // W5-R19 HARD GUARD: refuse to spawn Chrome without --headless=new (no headed/visible windows, ever).
  if (!HEADLESS || !args.includes('--headless=new')) throw new Error('REFUSING to spawn Chrome without --headless=new: ' + JSON.stringify(args));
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
  try { report.browserVersion = await bcdp('Browser.getVersion'); } catch (e) {}
  try { report.gpu = gpuSummary(await bcdp('SystemInfo.getInfo')); } catch (e) { report.gpuError = String(e).slice(0, 300); }
  stage('gpu ' + JSON.stringify(report.gpu?.devices?.[0]?.deviceString || report.gpuError || null));
  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Performance']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: VIEW_W, height: VIEW_H, deviceScaleFactor: DPR, mobile: false });
  report.webgl = await js(`(() => { const c = document.createElement('canvas'); const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return { ok: false }; const ext = gl.getExtension('WEBGL_debug_renderer_info'); return { ok: true, unmaskedRenderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null, renderer: gl.getParameter(gl.RENDERER) }; })()`);

  // 3) load the viewer
  await cdp('Page.navigate', { url: report.url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 420000, 'ready');
  stage('ready');
  await sleep(700); await api('waitAssets', 20000); await sleep(250);
  report.windowMetrics = await js(`({ inner: [innerWidth, innerHeight], dpr: devicePixelRatio, visibility: document.visibilityState })`);

  // === W5-R20: production-default behavior probe (headless=new only; snapshot proxy serving prod public/app.js) ===
  const reportT0 = Date.now();
  const checks = []; const skipped = [];
  const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(detail).slice(0, 400) }; checks.push(c); stage((ok ? 'PASS ' : 'FAIL ') + name + ' ' + c.detail); return c; };
  const snapExpr = `(() => {
    const G = window.__GAME_UI__; const s = G.state; const a = G.api; const gs = a.getState();
    let rt = null; try { rt = a.getRecordTable(); } catch (e) { rt = { error: String(e) }; }
    let res = null; try { res = a.getVisibleResources(); } catch (e) { res = { error: String(e) }; }
    let lg = null; try { lg = a.getLogsAt(s.frame); } catch (e) { lg = { error: String(e) }; }
    let ch = []; try { ch = a.getChatAt(s.frame) || []; } catch (e) {}
    const sel = document.querySelector('#selection');
    const selRect = sel ? (() => { const r = sel.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; })() : null;
    let fs = null; try { fs = a.getFrameStats(); } catch (e) {}
    let cs = null; try { cs = a.getCameraState(); } catch (e) {}
    return {
      frame: s.frame, dataFrame: s.dataFrame, rows: (s.rows || []).length, renders: s.renders, selectedId: s.selectedId ?? null, errors: s.errors || null,
      rt, res, logs: lg ? { stats: lg.stats || null, entries: (lg.entries || []).map((e) => e.text), banner: lg.banner ? lg.banner.text : null } : null,
      chat: ch.map((c) => ({ text: c.text })),
      sel: { visible: !!sel && !sel.hidden, text: sel ? String(sel.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 600) : null, rect: selRect, htmlLen: sel ? sel.innerHTML.length : 0 },
      dom: { map: !!document.querySelector('#map'), minimap: !!document.querySelector('#minimap'), hudtext: !!document.querySelector('#hudtext'), recordTable: !!document.querySelector('#record-table'), selection: !!sel, canvasCount: document.querySelectorAll('canvas').length },
      fonts: document.fonts ? { status: document.fonts.status, size: document.fonts.size } : null,
      vis: { inner: [innerWidth, innerHeight], visibility: document.visibilityState },
      ap: gs.ap ? { loadedImgs: gs.ap.loadedImgs, loadedCount: gs.ap.loadedCount, failedImgs: gs.ap.failedImgs, failedMeta: gs.ap.failedMeta, pixelsMB: gs.ap.pixelsMB, evicted: gs.ap.evicted, inflight: gs.ap.inflight, queued: gs.ap.queued, baseUsable: gs.ap.baseUsable, liteUsable: gs.ap.liteUsable, liteLoaded: gs.ap.liteLoaded, liteLayers: gs.ap.liteLayers, litePixelsMB: gs.ap.litePixelsMB } : null,
      cache: { cellSize: s.apCellCache && typeof s.apCellCache.size === 'number' ? s.apCellCache.size : null, cellBytes: s.apCellCacheBytes ?? null, tintSize: s.apTintCache && typeof s.apTintCache.size === 'number' ? s.apTintCache.size : null, tintCalls: s.apLiteTintCalls ?? null, tintPixels: s.apLiteTintPixels ?? null, tintMs: s.apLiteTintMs ?? null, tintPeakBytes: s.apTintPeakBytes ?? null, layerDraws: s.apLayerDraws ?? null },
      cam: cs ? { u: cs.cam.u, v: cs.cam.v, s: cs.cam.s, manual: cs.manual, enabled: cs.enabled, zoom: cs.zoom } : null,
      frameStats: fs ? { candidates: fs.candidates, drawables: fs.drawables, apDrawables: fs.apDrawables, apBaseDrawables: fs.apBaseDrawables, apLiteDrawables: fs.apLiteDrawables, apPlayerUsed: fs.apPlayerUsed, apShadowUsed: fs.apShadowUsed, apLitePlayerUsed: fs.apLitePlayerUsed, apLitePlayerTintCalls: fs.apLitePlayerTintCalls, apLitePlayerTintPixels: fs.apLitePlayerTintPixels, markers: fs.markers, markersDrawn: fs.markersDrawn, apLayerCompositeCalls: fs.apLayerCompositeCalls } : null,
    };
  })()`;
  const snap = () => js(snapExpr);
  const obs = {};
  try {
    const A = (n) => SPECS.find((x) => x.name === n);
    const a01 = A('hd-01'), a18 = A('hd-18');
    if (!a01 || !a18) throw new Error('specs missing hd-01/hd-18');
    const shotHash = async () => { const r = await cdp('Page.captureScreenshot', { format: 'png' }); return sha256(Buffer.from(r.data, 'base64')); };
    const sigOf = (s) => [s.frame, s.renders, s.ap.loadedImgs, s.ap.loadedCount, s.ap.liteLoaded, s.cache.cellSize, s.cache.tintSize, s.cache.tintCalls, s.cache.tintPixels, s.cache.cellBytes].join('|');
    const settle = async (maxMs = 25000) => {
      const t = Date.now(); let prev = null, stable = 0;
      while (Date.now() - t < maxMs) {
        const s = await snap(); const sig = sigOf(s);
        if (sig === prev) { stable++; if (stable >= 4) return s; } else { stable = 0; prev = sig; }
        await sleep(300);
      }
      return await snap();
    };
    const coreOf = (s) => ({ frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, rt: s.rt, res: s.res, logs: s.logs, chat: s.chat,
      ap: { loadedImgs: s.ap.loadedImgs, loadedCount: s.ap.loadedCount, failedImgs: s.ap.failedImgs, failedMeta: s.ap.failedMeta, pixelsMB: s.ap.pixelsMB, baseUsable: s.ap.baseUsable, liteUsable: s.ap.liteUsable, liteLoaded: s.ap.liteLoaded },
      cam: s.cam, dom: s.dom, fonts: s.fonts, errors: s.errors });
    const eqCore = (a, b) => JSON.stringify(coreOf(a)) === JSON.stringify(coreOf(b));

    // --- 1) load at anchor hd-01 (SPECS frame; anchors.mjs hd-01 = 1425) ---
    await api('clearSelection');
    await api('pause');
    await api('setManualCamera', a01.u, a01.v, a01.s);
    await api('seekFrame', a01.frame); await api('waitAssets', 20000);
    const s1 = await settle(); obs.a01 = s1; obs.a01Core = coreOf(s1);
    report.specFrames = { hd01: a01.frame, hd01cam: { u: a01.u, v: a01.v, s: a01.s }, hd18: a18.frame, hd18cam: { u: a18.u, v: a18.v, s: a18.s } };
    check('load.ready+assets@hd-01', s1.frame === a01.frame && s1.dataFrame === a01.frame && s1.rows > 0 && s1.ap.loadedImgs > 0 && s1.playing === false, `frame=${s1.frame} dataFrame=${s1.dataFrame} rows=${s1.rows} loadedImgs=${s1.ap.loadedImgs}`);
    check('resources.noFailures', s1.ap && s1.ap.failedImgs === 0 && s1.ap.failedMeta === 0 && s1.ap.loadedImgs > 0, JSON.stringify({ loaded: s1.ap?.loadedImgs, loadedCount: s1.ap?.loadedCount, failed: s1.ap?.failedImgs, failedMeta: s1.ap?.failedMeta }));
    check('fonts.loaded', s1.fonts && s1.fonts.status === 'loaded', JSON.stringify(s1.fonts));
    check('dom.surfaces', s1.dom.map && s1.dom.minimap && s1.dom.hudtext && s1.dom.recordTable && s1.dom.selection, JSON.stringify(s1.dom));
    check('rt.visible+8rows', s1.rt && s1.rt.visible === true && s1.rt.rows && s1.rt.rows.length === 8, `visible=${s1.rt?.visible} rows=${s1.rt?.rows?.length} first=${s1.rt?.rows?.[0]?.name}`);
    check('hud.resources', s1.res && s1.res.text && Object.values(s1.res.text).every((v) => v !== null && v !== undefined && v !== ''), JSON.stringify(s1.res?.text));
    check('logs.entries', s1.logs && s1.logs.entries && s1.logs.entries.length > 0, `n=${s1.logs?.entries?.length} banner=${String(s1.logs?.banner).slice(0, 30)}`);
    check('errors.none', s1.errors === null || s1.errors === undefined || (Array.isArray(s1.errors) && s1.errors.length === 0), JSON.stringify(s1.errors || null));

    // --- 2) selection: api.selectEntity(mid row) -> selectedId + #map redraw + UI change (screenshot hash); switch row; clear ---
    const pick = await js(`(() => { const st = window.__GAME_UI__.state; const rr = (st.rows || []).slice(); if (!rr.length) return null; const p = rr[Math.max(0, Math.floor(rr.length / 3))]; return { i: p.i, kind: p.kind ?? null, team: p.team ?? null }; })()`);
    const pick2 = await js(`(() => { const st = window.__GAME_UI__.state; const rr = (st.rows || []).slice(); const p = rr[Math.min(rr.length - 1, Math.floor(rr.length * 2 / 3))]; return p ? { i: p.i, kind: p.kind ?? null, team: p.team ?? null } : null; })()`);
    if (!pick) throw new Error('no rows at hd-01');
    const sh0 = await shotHash();
    await api('selectEntity', pick.i); await sleep(500);
    const selOn = await snap(); const sh1 = await shotHash();
    obs.selection = { pick, pick2, shotBefore: sh0, shotAfter: sh1, on: selOn };
    check('selection.select', selOn.selectedId === pick.i && sh1 !== sh0, `id=${selOn.selectedId}/${pick.i} shotChanged=${sh1 !== sh0} renders ${s1.renders}->${selOn.renders}`);
    if (pick2 && pick2.i !== pick.i) {
      await api('selectEntity', pick2.i); await sleep(450);
      const selOn2 = await snap(); const sh2 = await shotHash();
      obs.selection.on2 = selOn2;
      check('selection.switchRow', selOn2.selectedId === pick2.i && sh2 !== sh1, `id=${selOn2.selectedId}/${pick2.i} shotChanged=${sh2 !== sh1}`);
    }
    await api('clearSelection'); await sleep(350);
    const selOff = await snap(); obs.selection.off = selOff;
    check('selection.clear', selOff.selectedId === null, `id=${selOff.selectedId}`);
    // re-seek same frame to restore pure state
    await api('seekFrame', a01.frame); await api('waitAssets', 20000); await sleep(350);
    const w0 = await settle();

    // --- 3) opt2 cell/tint cache: built -> same-frame hit -> camera move hit -> far switch -> back hit -> reload clears ---
    const hasCache = w0.cache.cellSize !== null;
    report.cacheFeaturePresent = hasCache;
    if (!hasCache) { skipped.push('cache.* (app has no apCellCache — stock snapshot)'); }
    else {
      check('cache.built@hd-01', w0.cache.cellSize > 0 && w0.cache.tintCalls > 0 && w0.cache.tintSize > 0, JSON.stringify(w0.cache));
      check('cache.bounds@hd-01', w0.cache.cellBytes <= 33554432 && w0.cache.tintSize <= 1536, `cellBytes=${w0.cache.cellBytes} tintSize=${w0.cache.tintSize}`);
      // 3a) same frame/camera forced redraw -> no new cell/tint work
      const rBefore = w0.renders;
      await api('seekFrame', a01.frame); await sleep(300);
      let s2 = await snap();
      if (s2.renders === rBefore) { await api('setManualCamera', a01.u, a01.v, a01.s); await sleep(350); s2 = await snap(); }
      obs.sameFrameRedraw = s2;
      check('cache.hit.sameFrame', s2.renders > rBefore && s2.cache.cellSize === w0.cache.cellSize && s2.cache.tintCalls === w0.cache.tintCalls && s2.cache.tintSize === w0.cache.tintSize, `renders ${rBefore}->${s2.renders} cell ${w0.cache.cellSize}->${s2.cache.cellSize} tintCalls ${w0.cache.tintCalls}->${s2.cache.tintCalls} tintSize ${w0.cache.tintSize}->${s2.cache.tintSize}`);
      // 3b) camera change (zoom in slightly + tiny pan) -> canvas redraws; already-drawn entities reuse cells/tints
      await api('setManualCamera', a01.u + 4, a01.v + 2, 1.02); await sleep(500);
      const s3 = await snap(); obs.camShift = s3;
      check('cache.hit.cameraMove', s3.renders > s2.renders && s3.cache.cellSize <= w0.cache.cellSize + 8 && s3.cache.tintCalls <= w0.cache.tintCalls + 4, `renders ${s2.renders}->${s3.renders} cell ${w0.cache.cellSize}->${s3.cache.cellSize} tintCalls ${w0.cache.tintCalls}->${s3.cache.tintCalls}`);
      await api('setManualCamera', a01.u, a01.v, a01.s); await sleep(350);
      // 3c) far anchor switch
      await api('seekFrame', a18.frame); await api('waitAssets', 20000);
      const s5 = await settle(); obs.a18 = s5;
      check('switch.far@hd-18', s5.frame === a18.frame && s5.dataFrame === a18.frame && s5.rt && s5.rt.visible === true && s5.rt.rows.length === 8 && s5.cache.tintCalls >= s3.cache.tintCalls, `frame=${s5.frame} tintCalls ${s3.cache.tintCalls}->${s5.cache.tintCalls} tintSize=${s5.cache.tintSize} cellSize=${s5.cache.cellSize}`);
      check('switch.bounds', s5.cache.cellBytes <= 33554432 && s5.cache.tintSize <= 1536, `cellBytes=${s5.cache.cellBytes} tintSize=${s5.cache.tintSize}`);
      // 3d) back to hd-01: same rows (no stale state), no new cell/tint work (cache hit)
      await api('setManualCamera', a01.u, a01.v, a01.s);
      await api('seekFrame', a01.frame); await api('waitAssets', 20000);
      const s6 = await settle(); obs.back01 = s6;
      check('switch.back.rtEqual', JSON.stringify(s6.rt) === JSON.stringify(w0.rt) && s6.frame === a01.frame, `rtEq=${JSON.stringify(s6.rt) === JSON.stringify(w0.rt)} frame=${s6.frame}`);
      check('switch.back.cacheHit', s6.cache.tintCalls === s5.cache.tintCalls && s6.cache.cellSize === s5.cache.cellSize, `cell ${s5.cache.cellSize}->${s6.cache.cellSize} tintCalls ${s5.cache.tintCalls}->${s6.cache.tintCalls} tintSize ${s5.cache.tintSize}->${s6.cache.tintSize}`);
      check('switch.back.obsEqual', eqCore(s6, s1), `coreEq=${eqCore(s6, s1)}`);
    }

    // --- 4) reload = fresh document: cache cleared, rebuilt after seek, behavior intact ---
    await cdp('Page.reload', { ignoreCache: false });
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors && String(s.errors).length) throw new Error('page error ' + s.errors); return null; }, 300000, 'reload ready');
    stage('reloaded ready');
    await sleep(700); await api('waitAssets', 20000); await sleep(300);
    try { await api('pause'); } catch (e) {}
    const r0 = await snap(); obs.reloadCleared = r0;
    if (hasCache) check('reload.cacheCleared', r0.cache.cellSize === null && (r0.cache.tintCalls === null || r0.cache.tintCalls === 0), JSON.stringify(r0.cache));
    await api('clearSelection');
    await api('setManualCamera', a01.u, a01.v, a01.s);
    await api('seekFrame', a01.frame); await api('waitAssets', 20000);
    const r1 = await settle(); obs.reloadRebuilt = r1; obs.reloadCore = coreOf(r1);
    check('reload.works', r1.frame === a01.frame && r1.rt && r1.rt.visible === true && JSON.stringify(r1.rt.rows) === JSON.stringify(w0.rt.rows), `frame=${r1.frame} rows=${r1.rt?.rows?.length} rtEq=${JSON.stringify(r1.rt?.rows) === JSON.stringify(w0.rt.rows)}`);
    if (hasCache) check('reload.rebuilt', r1.cache.cellSize > 0 && r1.cache.tintCalls > 0, JSON.stringify(r1.cache));
    check('reload.obsEqual', eqCore(r1, s1), `coreEq=${eqCore(r1, s1)}`);

    report.obs = obs;
    report.checks = checks; report.skipped = skipped;
    report.loadavgBeforeProbe = reportT0 ? null : os.loadavg();
    report.checksPassed = checks.filter((c) => c.ok).length; report.checksTotal = checks.length;
    console.log('W5R20-BEHAVIOR', LABEL, 'passed', report.checksPassed + '/' + report.checksTotal, 'skipped', skipped.length, 'errors', report.consoleErrors.length);
  } catch (e) {
    report.obs = obs; report.checks = checks;
    throw e;
  }

} catch (e) {
  report.fatal = String(e?.stack || e); console.error('W5R20 BEHAVIOR ERROR:', e?.stack || e);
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
  console.log('W5R20 behavior report ->', out);
  process.exit(report.fatal ? 1 : 0);
}
