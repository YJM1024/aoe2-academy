#!/usr/bin/env node
// R47 E1b follow-up: verify that the 715-pixel difference between natural-paused-1009.png and seek-1009.png
// (bbox 64,1022..93,1051 = the pause button, maxAbs 18) is the button's Hover face caused by the pointer resting
// on #btn-play after the real CDP click, not a rendering difference.
// Method: seek 1009 with pointer at (0,0) -> shot A; dispatch a real mouseMoved to the button centre -> shot B;
// compare B against natural-paused-1009.png and compare A against seek-1009.png.
// Read-only w.r.t. public; frozen snapshot via in-process proxy; fresh headless Chrome; respects .chrome-lock.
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
const FRAME = Number(process.argv[2] || 1009);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ico': 'image/x-icon' };
const UPSTREAM_ONLY = ['/api/', '/data/', '/assetpack/', '/assetpack-lite/', '/renderpack/', '/stats-assets/', '/end-assets/', '/audio-web/', '/ui/', '/ui-afri/', '/uifonts/', '/sprites/', '/ref/', '/assets/'];
let upstream, proxy, chrome, ws, sessionId = null, nextId = 1, pending = new Map(), profile = '', upPort = 0, origin = '', lockOwned = false;
function tryLock() { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), `r47-tour-e1b-hover ${new Date().toISOString()} pid=${process.pid}\n`); return true; } catch (_) { return false; } }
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
  profile = path.join(TMP, 'profile-hover-' + run); const cacheDir = path.join(TMP, 'cache-hover-' + run);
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
  const st = JSON.parse(await js(`JSON.stringify(window.__GAME_UI__.api.seekFrame(${FRAME}))`));
  await sleep(700);
  const out = { generatedAt: new Date().toISOString(), frame: FRAME, shots: [] };
  // A: pointer never moved (default at 0,0 -> no hover)
  out.shots.push({ name: 'nohover', ...(await shot('hovercheck-' + FRAME + '-nohover.png')), btnState: await js(`document.querySelector('#btn-play').dataset.r30state || null`) });
  // B: real mouse move to the centre of the pause button, as the CDP click in the natural run left the pointer there
  const r = await js(`(() => { const b = document.querySelector('#btn-play').getBoundingClientRect(); return JSON.stringify({ x: b.left + b.width / 2, y: b.top + b.height / 2 }); })()`);
  const pt = JSON.parse(r);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: pt.x, y: pt.y }, 15000);
  await sleep(350);
  out.shots.push({ name: 'hover', ...(await shot('hovercheck-' + FRAME + '-hover.png')), btnState: await js(`document.querySelector('#btn-play').dataset.r30state || null`), pointer: pt });
  fs.writeFileSync(path.join(RESULTS, 'hover-check.json'), JSON.stringify(out, null, 2));
  console.log(JSON.stringify(out));
} catch (e) { code = 2; console.error('FATAL', e.stack || e); }
finally {
  try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close', {}, 3000, true), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill('SIGKILL'); } catch (_) {}
  try { upstream?.kill('SIGKILL'); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  releaseLock();
  await sleep(400);
  for (const d of [profile, profile.replace('profile-hover-', 'cache-hover-')]) { try { if (d && fs.existsSync(d)) fs.rmSync(d, { recursive: true, force: true }); } catch (_) {} }
}
process.exit(code);
