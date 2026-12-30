#!/usr/bin/env node
// R47 E1b: natural-play probe around a camera jump (frames ~7978..8025).
// Seek to START, press the real Play button, then capture the screen whenever the displayed frame passes TARGET.
// Compare the natural-play screenshot with pure-seek screenshots of the same frame. No change to public/.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const RESULTS = path.join(WORK, 'results');
const SHOTS = path.join(RESULTS, 'shots');
const TMP = path.join(WORK, 'tmp', 'tour');
const LOCK = path.join(GUI, 'work/r47/.chrome-lock');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const START = Number(process.argv[2] || 7970), TARGETS = (process.argv[3] || '8000,8010').split(',').map(Number);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ico': 'image/x-icon' };
const UPSTREAM_ONLY = ['/api/', '/data/', '/assetpack/', '/assetpack-lite/', '/renderpack/', '/stats-assets/', '/end-assets/', '/audio-web/', '/ui/', '/ui-afri/', '/uifonts/', '/sprites/', '/ref/', '/assets/'];
let upstream, proxy, chrome, ws, sessionId = null, nextId = 1, pending = new Map(), profile = '', upPort = 0, origin = '', lockOwned = false;
function tryLock() { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), `r47-tour-e1b-naturalprobe ${new Date().toISOString()} pid=${process.pid}\n`); return true; } catch (_) { return false; } }
function releaseLock() { if (lockOwned) { try { const o = fs.readFileSync(path.join(LOCK, 'owner'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (_) {} lockOwned = false; } }
function cdp(method, params = {}, timeoutMs = 0, browserLevel = false) {
  return new Promise((res, rej) => {
    const id = nextId++; let t = null;
    const e = { res: (v) => { if (t) clearTimeout(t); res(v); }, rej: (er) => { if (t) clearTimeout(t); rej(er); } };
    pending.set(id, e); if (timeoutMs) t = setTimeout(() => { if (pending.get(id) === e) { pending.delete(id); rej(new Error(method + ' timeout')); } }, timeoutMs);
    ws.send(JSON.stringify({ id, method, params, ...(!browserLevel && sessionId ? { sessionId } : {}) }));
  });
}
const js = async (expr, wait = true) => { const r = await cdp('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: wait }, 60000); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
async function shot(name) { const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }, 60000); const b = Buffer.from(r.data, 'base64'); fs.writeFileSync(path.join(SHOTS, name), b); return { file: name, sha256: sha(b), bytes: b.length }; }
let code = 0;
try {
  const t0 = Date.now();
  while (!tryLock()) { if (Date.now() - t0 > 600000) throw new Error('lock timeout'); await sleep(2000); }
  lockOwned = true;
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  let ul = ''; upstream.stdout.on('data', (d) => ul += d); upstream.stderr.on('data', (d) => ul += d);
  while (true) { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(ul); if (m) { upPort = +m[1]; break; } await sleep(100); }
  proxy = http.createServer((req, res) => {
    let p; try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch (_) { p = req.url; }
    let override = null;
    if (!UPSTREAM_ONLY.some((x) => p.startsWith(x)) && (req.method === 'GET' || req.method === 'HEAD')) {
      const rel = (p === '/' || p === '/index.html') ? 'index.html' : p.slice(1); const cand = path.resolve(SNAP, rel);
      if (cand.startsWith(SNAP + path.sep)) { try { if (fs.statSync(cand).isFile()) override = cand; } catch (_) {} }
    }
    if (override) { const b = fs.readFileSync(override); res.writeHead(200, { 'content-type': MIME[path.extname(override).toLowerCase()] || 'application/octet-stream', 'content-length': b.length, 'cache-control': 'no-store' }); res.end(req.method === 'HEAD' ? undefined : b); return; }
    const p2 = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    p2.on('error', () => { try { res.writeHead(502); res.end(); } catch (_) {} });
    req.pipe(p2);
  });
  await new Promise((r) => proxy.listen(0, '127.0.0.1', r));
  origin = `http://127.0.0.1:${proxy.address().port}`;
  const run = new Date().toISOString().replace(/[:.]/g, '-');
  profile = path.join(TMP, 'profile-probe-' + run); const cacheDir = path.join(TMP, 'cache-probe-' + run);
  fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'], { stdio: 'ignore', env: { ...process.env, TMP, TMPDIR: TMP } });
  const devFile = path.join(profile, 'DevToolsActivePort');
  let dev = null; while (!dev) { try { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } catch (_) {} if (!dev) await sleep(100); }
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((r, j) => { ws.addEventListener('open', r, { once: true }); ws.addEventListener('error', j, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }, 15000, true);
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true }, 15000, true)).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
  await cdp('Page.navigate', { url: origin + '/' }, 30000);
  while (true) { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? JSON.stringify(window.__GAME_UI__.api.getState()) : null').catch(() => null); if (s && JSON.parse(s).ready) break; await sleep(250); }
  await sleep(700); await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(800);
  await js(`JSON.stringify(window.__GAME_UI__.api.seekFrame(${START}))`); await sleep(1200);
  // real click on the play button (same as the natural full-play run)
  const rc = JSON.parse(await js(`(() => { const b = document.querySelector('#btn-play').getBoundingClientRect(); return JSON.stringify({x: b.left + b.width/2, y: b.top + b.height/2}); })()`));
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: rc.x, y: rc.y }, 15000);
  await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: rc.x, y: rc.y, button: 'left', clickCount: 1 }, 15000);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: rc.x, y: rc.y, button: 'left', clickCount: 1 }, 15000);
  // move pointer away so the button is not in Hover face
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 960, y: 300 }, 15000);
  const out = { generatedAt: new Date().toISOString(), start: START, targets: TARGETS, shots: [] };
  const left = [...TARGETS];
  const tStart = Date.now();
  while (left.length && Date.now() - tStart < 30000) {
    const s = JSON.parse(await js(`(() => { const ST = window.__GAME_UI__.state; const c = window.__GAME_UI__.api.getCameraState(); return JSON.stringify({ frame: ST.frame, dataFrame: ST.dataFrame, playing: ST.playing, renders: ST.renders, interpT: Math.round(ST.interpT * 1000) / 1000, cam: c.cam, track: c.track, perf: Math.round(performance.now()) }); })()`));
    out.trace = out.trace || []; out.trace.push(s);
    if (s.frame >= left[0]) {
      const T = left.shift();
      const sh = await shot('natural-cam-' + String(T).padStart(4, '0') + '.png');
      const s2 = JSON.parse(await js(`(() => { const ST = window.__GAME_UI__.state; const c = window.__GAME_UI__.api.getCameraState(); return JSON.stringify({ frame: ST.frame, dataFrame: ST.dataFrame, playing: ST.playing, renders: ST.renders, interpT: Math.round(ST.interpT * 1000) / 1000, cam: c.cam, track: c.track, perf: Math.round(performance.now()) }); })()`));
      out.shots.push({ target: T, pre: s, post: s2, shot: sh });
      console.log('PROBE', JSON.stringify({ T, pre: s, post: s2, file: sh.file }));
    }
    await sleep(40);
  }
  if (left.length) console.log('PROBE remaining', left);
  fs.writeFileSync(path.join(RESULTS, 'cam-trace.json'), JSON.stringify(out));
} catch (e) { code = 2; console.error('FATAL', e.stack || e); }
finally {
  try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close', {}, 3000, true), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill('SIGKILL'); } catch (_) {}
  try { upstream?.kill('SIGKILL'); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  releaseLock();
  await sleep(400);
  for (const d of [profile, profile.replace('profile-probe-', 'cache-probe-')]) { try { if (d && fs.existsSync(d)) fs.rmSync(d, { recursive: true, force: true }); } catch (_) {} }
}
process.exit(code);
