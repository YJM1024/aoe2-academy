// W5-R19 APMB64 GATE — shared helpers (read-only w.r.t. production; own snapshot/proxy/profile only).
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import os from 'node:os';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

// Strip harness proxy env before any client (Node WebSocket / Chrome would route loopback via proxy and hang).
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

export const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(SCRIPT_DIR, '..');            // playback/game-ui/work/w5-r19-apmb64-gate
export const GUI = path.resolve(ROOT, '..', '..');             // playback/game-ui
export const SNAP = path.join(ROOT, 'snapshot');
export const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
export const stage = (m) => console.error('[gate ' + new Date().toISOString().slice(11, 23) + '] ' + m);

export function arg(name, def = null) { const i = process.argv.indexOf('--' + name); return i >= 0 && i + 1 < process.argv.length ? process.argv[i + 1] : def; }
export function flag(name) { return process.argv.includes('--' + name); }

export const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };

export const cpuTimes = () => os.cpus().map((c) => ({ idle: c.times.idle, total: Object.values(c.times).reduce((a, b) => a + b, 0) }));
export function hostCpuPercent(t0, t1) { let idle = 0, total = 0; for (let i = 0; i < t0.length; i++) { const a = t0[i], b = t1[i] || { idle: 0, total: 0 }; idle += b.idle - a.idle; total += b.total - a.total; } return total > 0 ? Math.round((1 - idle / total) * 1000) / 10 : null; }

export function psRows() {
  const out = execFileSync('ps', ['-axo', 'pid=,ppid=,rss=,%cpu=,args='], { encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
  const rows = [];
  for (const line of out.split('\n')) { const m = /^\s*(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+(.*)$/.exec(line); if (m) rows.push({ pid: +m[1], ppid: +m[2], rssKB: +m[3], cpu: +m[4], args: m[5] }); }
  return rows;
}
export function classifyProc(args) {
  if (/chrome_crashpad_handler/.test(args)) return 'crashpad';
  if (/--type=renderer\b/.test(args)) return 'renderer';
  if (/--type=gpu-process\b/.test(args)) return 'gpu';
  if (/--type=utility\b/.test(args)) { const m = /--utility-sub-type=([^\s]+)/.exec(args); return 'utility:' + (m ? m[1].split('.').pop() : '?'); }
  if (/--type=zygote\b/.test(args)) return 'zygote';
  if (/--type=ppapi\b/.test(args)) return 'ppapi';
  if (/--type=([\w-]+)/.test(args)) return RegExp.$1;
  return 'browser';
}
export function fmtMB(kb) { return Math.round(kb / 1024 * 10) / 10; }
export function sampleChromeTree(rootPid, profileDir) {
  const rows = psRows();
  const byPid = new Map(rows.map((r) => [r.pid, r]));
  const children = new Map();
  for (const r of rows) { if (!children.has(r.ppid)) children.set(r.ppid, []); children.get(r.ppid).push(r.pid); }
  const set = new Set();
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
export function swapInfo() { try { return execFileSync('sysctl', ['-n', 'vm.swapusage'], { encoding: 'utf8', maxBuffer: 1024 }).trim(); } catch (e) { return null; } }

// Isolated origin: own upstream server.mjs on port 0 + snapshot proxy. /app.js comes from appPath.
export async function startOrigin(appPath, tmpBase) {
  const upTmp = path.join(tmpBase, 'up'); fs.mkdirSync(upTmp, { recursive: true });
  let upLog = '';
  const upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP: upTmp, TMPDIR: upTmp } });
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  let upPort = null;
  { const t = Date.now(); while (Date.now() - t < 15000) { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); break; } await sleep(100); } }
  if (!upPort) { try { upstream.kill('SIGKILL'); } catch (_) {} throw new Error('upstream port not found: ' + upLog.slice(0, 300)); }
  // ENV-WORKAROUND 2026-12-22T23:20+08 (documented in report): machine loopback throughput collapsed to
  // ~130-200 KB/s, so the gate proxy gzips large JSON /data/* responses (and override files) when the
  // client advertises gzip. Both arms identical. Not a production setting; boot/load timings are exploratory.
  const zlib = await import('node:zlib');
  const gzStats = { rawBytes: 0, gzBytes: 0, responses: 0, plainBytes: 0, plainResponses: 0 };
  const proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const wantsGz = /\bgzip\b/.test(String(req.headers['accept-encoding'] || ''));
    const override = u.pathname === '/app.js' ? appPath : (u.pathname === '/' || u.pathname === '/index.html') ? path.join(SNAP, 'index.html') : u.pathname === '/app.css' ? path.join(SNAP, 'app.css') : u.pathname === '/ui-fonts.js' ? path.join(SNAP, 'ui-fonts.js') : null;
    if (override && req.method === 'GET') { let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); } const h = { 'content-type': MIME[path.extname(override)] || 'application/octet-stream', 'cache-control': 'no-store' }; if (wantsGz && body.length > 16384) { const gz = zlib.gzipSync(body); h['content-encoding'] = 'gzip'; h['content-length'] = gz.length; gzStats.rawBytes += body.length; gzStats.gzBytes += gz.length; gzStats.responses++; res.writeHead(200, h); return res.end(gz); } h['content-length'] = body.length; gzStats.plainBytes += body.length; gzStats.plainResponses++; res.writeHead(200, h); return res.end(body); }
    // ENV-WORKAROUND 2 (same incident, ADDENDUM B): loopback is throttled, so every static file that upstream
    // server.mjs would serve from disk is served read-only here from the same directory (same bytes; routes mirror
    // server.mjs). Both arms identical. /api/* (computed JSON) and /audio-web/* still go through upstream.
    if (req.method === 'GET' || req.method === 'HEAD') {
      const AOEROOT = path.resolve(GUI, '..', '..');
      const routes = [
        ['/data/', path.join(GUI, 'data')],
        ['/assetpack/', path.join(AOEROOT, 'playback', 'assetpack')],
        ['/assetpack-lite/', path.join(AOEROOT, 'playback', 'assetpack-lite')],
        ['/renderpack/', path.join(AOEROOT, 'playback', 'renderpack')],
        ['/stats-assets/', path.join(AOEROOT, 'playback', 'ui-review', 'stats-assets')],
        ['/end-assets/', path.join(AOEROOT, 'playback', 'ui-review', 'end-assets')],
        ['/ui/', path.join(AOEROOT, 'playback', 'ui', 'extracted', 'materials')],
        ['/ui-afri/', path.join(GUI, 'data', 'ui-afri')],
        ['/sprites/', path.join(AOEROOT, 'playback', 'web')],
        ['/ref/', path.join(AOEROOT, 'playback', 'reference', 'game')],
        ['/assets/', path.join(AOEROOT, 'playback', 'assets', 'extracted')],
        ['/uifonts/', path.join(AOEROOT, 'playback', 'ui', 'extracted', 'fonts')],
      ];
      const route = routes.find(([pre]) => u.pathname.startsWith(pre));
      if (route) {
        const rel = decodeURIComponent(u.pathname.slice(route[0].length));
        const full = path.resolve(route[1], rel);
        if (full !== route[1] && !full.startsWith(route[1] + path.sep)) { res.writeHead(400); return res.end('bad path'); }
        let buf; try { buf = fs.readFileSync(full); } catch (e) { res.writeHead(404); return res.end('not found'); }
        const ext = path.extname(full).toLowerCase();
        const type = MIME[ext] || ({ '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.gif': 'image/gif', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.bin': 'application/octet-stream', '.txt': 'text/plain; charset=utf-8', '.ico': 'image/x-icon' }[ext] || 'application/octet-stream');
        const h = { 'content-type': type, 'cache-control': 'no-cache', 'x-content-type-options': 'nosniff' };
        const compressible = wantsGz && (ext === '.json' || ext === '.js' || ext === '.css' || ext === '.html' || ext === '.svg' || ext === '.txt');
        if (compressible && buf.length > 8192) { const gz = zlib.gzipSync(buf, { level: 6 }); h['content-encoding'] = 'gzip'; h['content-length'] = gz.length; gzStats.rawBytes += buf.length; gzStats.gzBytes += gz.length; gzStats.responses++; res.writeHead(200, h); return res.end(req.method === 'HEAD' ? undefined : gz); }
        h['content-length'] = buf.length; gzStats.plainBytes += buf.length; gzStats.plainResponses++;
        res.writeHead(200, h); return res.end(req.method === 'HEAD' ? undefined : buf);
      }
    }
    const gzEligible = wantsGz && u.pathname.startsWith('/api/');
    const fwdHeaders = { ...req.headers, host: '127.0.0.1:' + upPort };
    if (gzEligible) delete fwdHeaders['accept-encoding'];
    const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: fwdHeaders }, (r) => {
      if (gzEligible && r.statusCode === 200 && !r.headers['content-encoding'] && String(r.headers['content-type'] || '').includes('json')) {
        const ch = []; r.on('data', (d) => ch.push(d)); r.on('end', () => { const buf = Buffer.concat(ch); const gz = zlib.gzipSync(buf, { level: 6 }); const h = { ...r.headers, 'content-encoding': 'gzip', 'content-length': gz.length }; delete h['transfer-encoding']; res.writeHead(200, h); res.end(gz); gzStats.rawBytes += buf.length; gzStats.gzBytes += gz.length; gzStats.responses++; });
        return;
      }
      res.writeHead(r.statusCode, r.headers); r.pipe(res);
      r.on('end', () => { gzStats.plainResponses++; });
    });
    p.on('error', (e) => { res.writeHead(502); res.end(String(e)); }); req.pipe(p);
  });
  await new Promise((res) => proxy.listen(0, '127.0.0.1', res));
  const origin = `http://127.0.0.1:${proxy.address().port}`;
  // read-back verification: what the proxy actually serves for /app.js
  const served = await new Promise((res, rej) => { const rq = http.get(origin + '/app.js', (r) => { const ch = []; r.on('data', (d) => ch.push(d)); r.on('end', () => res(Buffer.concat(ch))); }); rq.on('error', rej); });
  const info = { origin, upstreamPort: upPort, upstreamPid: upstream.pid, servedAppBytes: served.length, servedAppSha256: sha256(served), requestedApp: appPath, requestedAppSha256: sha256(fs.readFileSync(appPath)), gzStats };
  const close = async () => { try { proxy.close(); } catch (_) {} try { upstream.kill('SIGKILL'); } catch (_) {} const t = Date.now(); while (upstream.exitCode === null && upstream.signalCode === null && Date.now() - t < 4000) await sleep(100); };
  return { origin, info, close };
}

export function gpuSummary(si) {
  if (!si) return null;
  const g = si.gpu || {}; const aux = g.auxAttributes || {};
  return {
    modelName: si.modelName, modelVersion: si.modelVersion,
    devices: g.devices || [], featureStatus: g.featureStatus || {}, driverBugWorkarounds: g.driverBugWorkarounds || [],
    auxAttributes: { displayType: aux.displayType, glVendor: aux.glVendor, glRenderer: aux.glRenderer, glVersion: aux.glVersion, directRenderingVersion: aux.directRenderingVersion, canSupportThreadedTextureMailbox: aux.canSupportThreadedTextureMailbox },
    commandLine: si.commandLine ? String(si.commandLine).slice(0, 2500) : null,
  };
}

// Fresh headless=new Chrome (GPU on), fresh profile+cache, CDP over DevToolsActivePort.
export async function startChrome({ label, tmpBase, viewportW = 1920, viewportH = 1080 }) {
  const run = new Date().toISOString().replace(/[:.]/g, '-');
  const profileDir = path.join(tmpBase, `profile-${label}-${run}`);
  const cacheDir = path.join(tmpBase, `cache-${label}-${run}`);
  const crashDir = path.join(tmpBase, 'crash'); fs.mkdirSync(crashDir, { recursive: true });
  fs.mkdirSync(profileDir, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const base = ['--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', `--window-size=${viewportW},${viewportH}`, '--window-position=0,0', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profileDir}`, `--disk-cache-dir=${cacheDir}`, '--crash-dumps-dir=' + crashDir];
  const args = ['--headless=new', ...base, 'about:blank'];
  const chromeVersion = await new Promise((res) => { const p = spawn(CHROME, ['--version']); let s = ''; p.stdout.on('data', (d) => s += d); p.on('close', () => res(s.trim())); });
  const chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP: crashDir, TMPDIR: crashDir } });
  let errBuf = ''; chrome.stderr.on('data', (d) => { if (errBuf.length < 8000) errBuf += d.toString(); });
  const devFile = path.join(profileDir, 'DevToolsActivePort');
  let dev = null;
  { const t = Date.now(); while (Date.now() - t < 30000) { if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) { dev = { port: +l[0], path: l[1] }; break; } } await sleep(100); } }
  if (!dev) { try { chrome.kill('SIGKILL'); } catch (_) {} throw new Error('DevToolsActivePort timeout'); }
  const ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  let nextId = 1; const pending = new Map(); const consoleErrors = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') consoleErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') consoleErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  });
  let sessionId = null;
  const rawSend = (sid, method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sid ? { sessionId: sid } : {}) })); });
  const cdp = (method, params = {}) => rawSend(sessionId, method, params);
  const bcdp = (method, params = {}) => rawSend(null, method, params);
  const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
  const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
  async function waitFor(fn, timeout = 90000, label2 = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label2 + (le ? ': ' + le.message : '')); }

  // attach to a new page target
  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Performance']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: viewportW, height: viewportH, deviceScaleFactor: 1, mobile: false });

  const ctx = { chrome, ws, cdp, bcdp, js, api, waitFor, consoleErrors, profileDir, cacheDir, args, chromeVersion, chromePid: chrome.pid, get sessionId() { return sessionId; }, errBuf: () => errBuf };

  ctx.close = async () => {
    try { await Promise.race([bcdp('Browser.close'), sleep(1800)]); } catch (_) {}
    try { ws.close(); } catch (_) {}
    if (chrome.exitCode === null && chrome.signalCode === null) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); }
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(1200); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} await sleep(300); } }
    // belt & braces: any process still carrying our unique profile dir
    try { for (const r of psRows()) if (r.args.includes(profileDir) && r.pid !== process.pid) { try { process.kill(r.pid, 'SIGTERM'); } catch (_) {} } } catch (_) {}
    await sleep(300);
  };
  return ctx;
}

export async function readGpu(ctx) {
  const out = {};
  try { out.browserVersion = await ctx.bcdp('Browser.getVersion'); } catch (e) { out.browserVersionError = String(e).slice(0, 200); }
  try { out.gpu = gpuSummary(await ctx.bcdp('SystemInfo.getInfo')); } catch (e) { out.gpuError = String(e).slice(0, 300); }
  try {
    out.webgl = await ctx.js(`(() => { const c = document.createElement('canvas'); const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return { ok: false }; const ext = gl.getExtension('WEBGL_debug_renderer_info'); return { ok: true, unmaskedVendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : null, unmaskedRenderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null, vendor: gl.getParameter(gl.VENDOR), renderer: gl.getParameter(gl.RENDERER), version: gl.getParameter(gl.VERSION) }; })()`);
  } catch (e) { out.webglError = String(e).slice(0, 200); }
  return out;
}
