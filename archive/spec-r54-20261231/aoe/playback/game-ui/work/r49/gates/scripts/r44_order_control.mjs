#!/usr/bin/env node
// W5-R25 bounded regression (adapted from w3-r24-hud-repair/scripts/r24_smoke.mjs): smoke + REAL input regression for the PRODUCTION R24 default snapshot,
// plus the ?r19=none fallback. Everything via real CDP Input.dispatchMouseEvent / dispatchKeyEvent on a headless
// Chrome (--headless=new), private ephemeral server.mjs + loopback gzip transport. No N=9 perf gate, no full 9487 sweep.
// R25 promotion gate adaptation (w5-r25-promotion-gate): SNAP = snapshot-new (R25 promoted public/); 47 original R24 checks kept verbatim
// except hash labels; added part G (mainmenu default entry + ?mainmenu=0 kill switch) and H (stats 5 tabs + tab4 research% star gone).
// Output: results/r25-smoke.json, shots/cand/smoke-*.png, logs/r25-smoke-*.log
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport-order.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..', 'order');
const TAG = process.env.R44_C3_TAG || ''; // 'c377afee' -> results/r44-order-control-c377afee.json, shots-c377afee/cand/
const OUT_VERSION = process.env.R44_ORDER_VERSION || 'c377afee';
const GUI = path.resolve(SCRIPT_DIR, '..', '..', '..', '..');
const SNAP = path.resolve(SCRIPT_DIR, '..', 'tmp', 'snap');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const report = { schema: 'w5-r28-hud-gate/order-control/1', generatedAt: new Date().toISOString(), variant: TAG ? 'r44-order-control-' + TAG : 'r44-order-control', checks: [], measurements: {}, phases: [], network: {}, exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], shotFiles: [] };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 900) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 260)}]`); return ok; };
let phase = 'init';
const phaseMark = (label) => { phase = label; report.phases.push({ label, at: new Date().toISOString() }); };

const LOCKDIR = path.resolve(GUI, 'work', 'r49', '.chrome-lock');
const pidAlive = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return false; } };
async function acquireLock() {
  if (process.env.R49_LOCK_HELD === '1') { console.log('[lock] held by r49-gates wrapper (R49_LOCK_HELD=1), not re-acquiring', LOCKDIR); return { release: () => {} }; }
  for (let attempt = 1; attempt <= 240; attempt++) {
    try {
      fs.mkdirSync(LOCKDIR);
      const claim = path.join(LOCKDIR, 'owner-r44-order.json');
      fs.writeFileSync(claim, JSON.stringify({ by: 'r44-order', pid: process.pid, at: new Date().toISOString(), attempt }, null, 1));
      console.log('[lock] acquired attempt', attempt);
      return { release: () => { try { fs.unlinkSync(claim); } catch (_) {} try { fs.rmdirSync(LOCKDIR); console.log('[lock] released'); } catch (e) {} } };
    } catch (e) {
      if (e.code !== 'EEXIST') throw e;
      let stale = false;
      try { const files = fs.readdirSync(LOCKDIR).filter((f) => /^owner-.*\.json$/.test(f)); const alive = files.filter((f) => { try { const j = JSON.parse(fs.readFileSync(path.join(LOCKDIR, f), 'utf8')); return j.pid && pidAlive(j.pid); } catch (_) { return false; } }); if (files.length && alive.length === 0) stale = true; } catch (_) { stale = true; }
      if (stale) { console.log('[lock] stale — reclaiming'); try { for (const f of fs.readdirSync(LOCKDIR)) fs.unlinkSync(path.join(LOCKDIR, f)); fs.rmdirSync(LOCKDIR); } catch (_) {} await sleep(1500); continue; }
      if (attempt % 10 === 1) console.log('[lock] busy', attempt);
      await sleep(30000);
    }
  }
  throw new Error('order control: could not acquire Chrome lock');
}
let lock = null;
let server = null, serverLog = '', upPort = 0, transport = null, transportBase = null, origin = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', chromeArgs = [];
const reqUrl = new Map();
let ev, api, state, dom, shot, mouseClick, keyPress, goto, waitFor;

function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 120000 : 45000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }

try {
  lock = await acquireLock();
  // ---------- hashes ----------
  const hashFiles = ['public/app.js', 'public/index.html', 'public/app.css', 'public/ui-fonts.js', 'server.mjs', 'data/ui-fonts.json'];
  report.hashes = {}; for (const f of hashFiles) { const p = path.join(GUI, f); report.hashes[f] = { sha256: sha(p), bytes: fs.statSync(p).size }; }
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) report.hashes['snapshot-r44/' + f] = { sha256: sha(path.join(SNAP, f)), bytes: fs.statSync(path.join(SNAP, f)).size };

  // ---------- private server + loopback transport ----------
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  const waitForLocal = async (fn, timeout, label) => { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(150); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); };
  await waitForLocal(() => upPort > 0, 15000, 'upstream port');
  transport = await startTransport({ GUI, upPort, app: path.join(SNAP, 'app.js'), snap: SNAP });
  origin = transport.origin;
  report.upstream = { pid: server.pid, port: upPort }; report.origin = origin;
  const servedApp = Buffer.from(await (await fetch(origin + '/app.js')).arrayBuffer());
  report.hashes['served:/app.js'] = { sha256: shaBuf(servedApp), bytes: servedApp.length };
  check('transport serves current public app.js identical to R44 snapshot (sha ' + OUT_VERSION + '…, current default)', report.hashes['served:/app.js'].sha256 === report.hashes['snapshot-r44/app.js'].sha256 && report.hashes['snapshot-r44/app.js'].sha256.startsWith(OUT_VERSION) && report.hashes['served:/app.js'].sha256 === report.hashes['public/app.js'].sha256, report.hashes['served:/app.js']);
  const servedRoot = Buffer.from(await (await fetch(origin + '/')).arrayBuffer());
  report.hashes['served:/index.html'] = { sha256: shaBuf(servedRoot), bytes: servedRoot.length };
  check('transport serves index.html identical to R44 snapshot index.html', report.hashes['served:/index.html'].sha256 === report.hashes['snapshot-r44/index.html'].sha256, report.hashes['served:/index.html']);

  // ---------- headless Chrome ----------
  const tmp = path.join(WORK, 'tmp', 'chrome-smoke'); fs.mkdirSync(tmp, { recursive: true });
  profileDir = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  chromeArgs = ['--headless=new', '--no-proxy-server', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'];
  if (!chromeArgs.includes('--headless=new')) throw new Error('REFUSING smoke without --headless=new');
  chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profileDir, 'DevToolsActivePort');
  const dev = await waitForLocal(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  report.chromePid = chrome.pid; report.headless = true;
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (evt) => {
    const m = JSON.parse(typeof evt.data === 'string' ? evt.data : Buffer.from(evt.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.sessionId && sessionId && m.sessionId !== sessionId) return;
    const p = m.params || {};
    if (m.method === 'Runtime.exceptionThrown') report.exceptions.push({ phase, text: String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600) });
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') report.consoleErrors.push({ phase, text: (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500) });
    else if (m.method === 'Log.entryAdded' && p.entry?.level === 'error') report.logErrors.push({ phase, text: (p.entry.text || '').slice(0, 250), url: (p.entry.url || '').replace(origin, '') });
    else if (m.method === 'Network.requestWillBeSent') reqUrl.set(p.requestId, p.request.url);
    else if (m.method === 'Network.responseReceived') { const r = { phase, url: (p.response?.url || '').replace(origin, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type }; if (r.status >= 400) report.httpErrors.push(r); (report.network.responses = report.network.responses || []).push(r); }
    else if (m.method === 'Network.loadingFailed') { const f = { phase, url: (reqUrl.get(p.requestId) || '').replace(origin, ''), errorText: p.errorText, type: p.type, canceled: !!p.canceled }; (report.network.failures = report.network.failures || []).push(f); }
  });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
  await cdp('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

  ev = async (expression, awaitPromise = false) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 100)); return r.result?.value; };
  api = (method, ...a) => ev(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  state = () => ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, speed: s.speed, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, timeMs: s.timeMs, renders: s.renders, errors: s.errors || null, preset: s.preset, debug: s.debug, frameCount: s.frameCount, hudVisibility: s.hudVisibility, cam: s.cam && s.cam.cam, cameraManual: !!(s.cam && s.cam.manual), interpEnabled: !!s.interpEnabled, statsOpen: s.statsOpen, endOpen: s.endOpen }; })()`);
  dom = () => ev(`(() => {
    const info = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { id: el.id || null, tag: el.tagName, cls: String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')), rect: { x: Math.round(r.x * 100) / 100, y: Math.round(r.y * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 }, display: cs.display, visible: !!el.offsetParent, title: el.title || null, aria: el.getAttribute && el.getAttribute('aria-label'), src: el.getAttribute && el.getAttribute('src'), naturalWidth: el.naturalWidth === undefined ? null : el.naturalWidth }; };
    const pb = document.querySelector('#btn-play'); const r = pb.getBoundingClientRect();
    return {
      title: document.title, inner: { w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio }, query: location.search,
      r19: window.__R19__ || null,
      play: info(pb), playIcon: info(document.querySelector('#play-icon')), playGo: info(document.querySelector('#btn-play-go')),
      speeds: [...document.querySelectorAll('.speed-btn')].map((b) => ({ speed: b.dataset.speed, on: b.classList.contains('on'), ...info(b), img: info(b.querySelector('img')) })),
      seekbar: info(document.querySelector('#seekbar')), seekbarDisplay: getComputedStyle(document.querySelector('#seekbar')).display,
      speedGroupButtons: [...document.querySelectorAll('#speed-group button')].map((b) => ({ speed: b.dataset.speed, visible: !!b.offsetParent, display: getComputedStyle(b).display })),
      clockSpeed: document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null,
      clockState: document.querySelector('#clock-state') ? document.querySelector('#clock-state').textContent : null,
      active: document.activeElement ? { tag: document.activeElement.tagName, id: document.activeElement.id || null, cls: String(document.activeElement.className || '') } : null
    };
  })()`);
  shot = async (name) => { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); const f = path.join(WORK, TAG ? 'shots-' + TAG : 'shots', 'cand', name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); report.shotFiles.push({ file: path.relative(WORK, f), bytes: b.length, sha256: shaBuf(b), phase }); return f; };
  waitFor = async (fn, timeout = 8000, label = 'condition') => { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(120); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); };
  goto = async (url, label) => {
    phaseMark(label);
    await cdp('Page.navigate', { url });
    try { await cdp('Page.bringToFront'); } catch (_) {}
    await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
    const tw = Date.now(); let fw = null;
    while (Date.now() - tw < 180000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(500); }
    await api('waitAssets', 20000);
    { const tq = Date.now(); let last = ''; let stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await ev(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
    await sleep(500);
    return { fontWaitMs: Date.now() - tw, fonts: fw };
  };
  mouseClick = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(50); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60); };
  const KEYS = { Escape: ['Escape', 27, 53], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], '[': ['BracketLeft', 219, 33], ']': ['BracketRight', 221, 30], ' ': ['Space', 32, 49], ArrowRight: ['ArrowRight', 39, 124], ArrowLeft: ['ArrowLeft', 37, 123], r: ['KeyR', 82, 15], s: ['KeyS', 83, 1], End: ['End', 35, 119], Home: ['Home', 36, 115] };
  keyPress = async (k) => { const [code, vk, nvk] = KEYS[k]; const charKey = k === '[' || k === ']' || k === ' ' || k === 'r' || k === 's'; const extra = charKey ? { text: k, unmodifiedText: k } : {}; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, ...extra }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk }); await sleep(70); };
  const clickSpeed = async (sp) => { const d = await dom(); const b = d.speeds.find((s) => s.speed === String(sp)); if (!b) throw new Error('no visible speed button ' + sp); const x = b.rect.x + b.rect.w / 2, y = b.rect.y + b.rect.h / 2; const hit = await ev(`(() => { const e = document.elementFromPoint(${x}, ${y}); return e ? { tag: e.tagName, id: e.id || null, cls: String(e.className || ''), speed: e.dataset ? (e.dataset.speed || null) : null, parentSpeed: e.parentElement && e.parentElement.dataset ? (e.parentElement.dataset.speed || null) : null } : null; })()`); await mouseClick(x, y); await sleep(180); const d2 = await dom(); const s = await state(); return { clickedSpeed: sp, x, y, hit, state: { playing: s.playing, speed: s.speed, frame: s.frame }, clock: d2.clockSpeed, on: d2.speeds.filter((b) => b.on).map((b) => b.speed), img: d2.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src, naturalWidth: (b.img || {}).naturalWidth, title: b.title })), playIcon: (d2.playIcon || {}).src }; };
  const clickPlay = async (which = '#btn-play') => { const d = await dom(); const b = which === '#btn-play-go' ? d.playGo : d.play; if (!b) throw new Error('missing ' + which); const x = b.rect.x + b.rect.w / 2, y = b.rect.y + b.rect.h / 2; await mouseClick(x, y); return { which, x, y }; };
  const settle = async () => { const s = await state(); if (s.playing) { await clickPlay('#btn-play'); await sleep(250); } };
  // NOTE: clicking visible 1× while already at 1× is the 0.5× toggle (R24). ensureSpeed never clicks when already there.
  const ensureSpeed = async (target) => { const s = await state(); if (s.speed === target) return { before: s.speed, clicked: false }; await clickSpeed(target === 1 ? 1 : target); const s2 = await state(); if (s2.speed !== target) throw new Error('ensureSpeed(' + target + ') failed: at ' + s2.speed); return { before: s.speed, clicked: true }; };
  const round = (x, n = 4) => Math.round(x * 10 ** n) / 10 ** n;
  // page-side playback-rate probe: dt and timeline advance are both measured inside the page with performance.now(),
  // so a slow CDP round-trip or a busy renderer cannot skew the elapsed time. eff = (advanceMs/dtMs)/nominalSpeed.
  const rate = (ms) => ev(`(async () => { const api = window.__GAME_UI__.api; const s0 = api.getState(); const t0 = performance.now(); await new Promise((r) => setTimeout(r, ${ms})); const t1 = performance.now(); const s1 = api.getState(); return { dtMs: Math.round((t1 - t0) * 10) / 10, advanceMs: s1.timeMs - s0.timeMs, df: s1.frame - s0.frame, f0: s0.frame, f1: s1.frame, t0: s0.timeMs, t1: s1.timeMs, speed0: s0.speed, speed1: s1.speed, playing0: s0.playing, playing1: s1.playing }; })()`, true);
  const eff = (r) => r && r.dtMs > 0 ? Math.round((r.advanceMs / r.dtMs / r.speed1) * 1000) / 1000 : null;
  // ---- canvas region digests (page-side, deterministic FNV over RGBA) ----
  const _digestJs = (sel, x, y, w, h) => `(() => { const cv = document.querySelector(${JSON.stringify(sel)}); if (!cv) return { digest: null, nonEmptyPx: 0, error: 'no canvas ' + ${JSON.stringify(sel)} }; const ctx = cv.getContext('2d'); const X = Math.max(0, Math.min(cv.width - 1, ${x})), Y = Math.max(0, Math.min(cv.height - 1, ${y})); const W = Math.min(cv.width - X, ${w}), H = Math.min(cv.height - Y, ${h}); let d; try { d = ctx.getImageData(X, Y, W, H).data; } catch (e) { return { digest: null, nonEmptyPx: 0, error: String(e) }; } let h1 = 0x811c9dc5, h2 = 0x01000193, ne = 0; for (let i = 0; i < d.length; i += 4) { const a = d[i + 3]; if (a !== 0) ne++; const v = (d[i] + d[i + 1] * 3 + d[i + 2] * 7 + a * 11) | 0; h1 = Math.imul(h1 ^ v, 16777619) >>> 0; h2 = Math.imul(h2 ^ (v + i), 16777619) >>> 0; } return { digest: ('00000000' + h1.toString(16)).slice(-8) + ('00000000' + h2.toString(16)).slice(-8), nonEmptyPx: ne, w: W, h: H, canvas: cv.id, cw: cv.width, ch: cv.height, ox: X, oy: Y }; })()`;
  const RT_DIGEST_JS = _digestJs('#hudtext', 258, 873, 684, 206);
  const RIGHT_DIGEST_JS = _digestJs('#hudtext', 1560, 680, 370, 230);
  const SEL_DIGEST_JS = _digestJs('#hudtext', 265, 905, 680, 172);
  const STATS_DIGEST_JS = _digestJs('#statscanvas', 0, 0, 1920, 1080);



  // ============ ORDER CONTROL: End/Home first, with end prompt open, then Escape close ============
  // Proves the earlier run's "END→Home/Space/click fail" was a test-order artefact (end prompt modal captures keys/clicks), not a candidate regression.
  await goto(origin + '/', 'order-boot');
  let s = await state();
  const oc = {};
  oc.boot = { frame: s.frame, frameCount: s.frameCount, playing: s.playing, speed: s.speed, preset: s.preset, errors: s.errors || null };
  check('ORDER boot: frame=0, frameCount=9487 (frames 0..9486), playing=false, preset native', s.frame === 0 && s.frameCount === 9487 && s.playing === false && s.preset === 'native', JSON.stringify(oc.boot));
  const endAtStart = await ev('(() => window.__GAME_UI__.api.getEndState())()');
  check('ORDER boot: end prompt closed at frame 0', endAtStart.open === false, JSON.stringify({ open: endAtStart.open, hidden: endAtStart.hidden }));
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');

  // --- 1) FIRST action: real key End → last frame 9486, end prompt opens
  await keyPress('End'); await sleep(700);
  s = await state();
  oc.afterEnd = { frame: s.frame, playing: s.playing, speed: s.speed };
  const es = await ev('(() => { const e = window.__GAME_UI__.api.getEndState(); const screen = document.querySelector("#end-screen"); const st = document.querySelector("#stage"); const pb = document.querySelector("#btn-play"); const r = pb.getBoundingClientRect(); return { open: e.open, hidden: screen.hidden, drawn: e.drawn, title: e.title, buttons: (e.buttons || []).map((b) => b.label || b.text || b), stageEndOpen: st.classList.contains("end-open"), btnPlayVis: getComputedStyle(pb).visibility, hitAtPlayCentre: (() => { const h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return h ? { id: h.id || null, tag: h.tagName, cls: String(h.className || "") } : null; })() }; })()');
  oc.endState = es;
  check('ORDER End FIRST (no prior playback test): frame=9486 = last frame (frameCount 9487 → last frame index 9486), end prompt opens (open=true, hidden=false, drawn=true, stage.end-open)', s.frame === 9486 && s.playing === false && es.open === true && es.hidden === false && es.drawn === true && es.stageEndOpen === true, JSON.stringify({ frame: s.frame, ...es }));
  await shot('order-end-prompt-at-9486.png');

  // --- 2) with the prompt OPEN: Space / Home / click #btn-play are blocked (the exact failure mode of the earlier run)
  await keyPress(' '); await sleep(350);
  const sSpaceOpen = await state();
  await keyPress('Home'); await sleep(350);
  const sHomeOpen = await state();
  { const r = await ev(`(() => { const r = document.querySelector('#btn-play').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`); await mouseClick(r.x, r.y); await sleep(350); }
  const sClickOpen = await state();
  oc.blocked = { afterSpace: { playing: sSpaceOpen.playing, frame: sSpaceOpen.frame }, afterHome: { playing: sHomeOpen.playing, frame: sHomeOpen.frame }, afterClickPlay: { playing: sClickOpen.playing, frame: sClickOpen.frame } };
  check('ORDER WHILE end prompt OPEN: Space does not start playback, Home does not move (frame stays 9486), click on #btn-play centre is intercepted by overlay (playing stays false) — end prompt is modal', sSpaceOpen.playing === false && sHomeOpen.frame === 9486 && sClickOpen.playing === false && es.hitAtPlayCentre && es.hitAtPlayCentre.id !== 'btn-play', JSON.stringify(oc.blocked));

  // --- 3) REAL KEY Escape closes the prompt; everything works again in the SAME page without reload
  await keyPress('Escape'); await sleep(500);
  const esAfter = await ev('(() => { const e = window.__GAME_UI__.api.getEndState(); return { open: e.open, hidden: document.querySelector("#end-screen").hidden, stageEndOpen: document.querySelector("#stage").classList.contains("end-open") }; })()');
  oc.afterEsc = esAfter;
  check('ORDER REAL KEY Escape closes end prompt: open=false, hidden=true, stage.end-open removed', esAfter.open === false && esAfter.hidden === true && esAfter.stageEndOpen === false, JSON.stringify(esAfter));

  await keyPress('Home'); await sleep(600);
  s = await state(); oc.homeAfterEsc = { frame: s.frame, playing: s.playing };
  check('ORDER after Escape: REAL KEY Home → frame 0 (5ms clamp) playing=false', s.frame === 0 && s.playing === false, JSON.stringify(oc.homeAfterEsc));

  const fBeforeSpace = (await state()).frame;
  await keyPress(' '); await sleep(300);
  const sPlay = await state();
  const r1 = await rate(1300);
  await keyPress(' '); await sleep(300);
  const sPause = await state();
  oc.spaceAfterEsc = { frameBeforeSpace: fBeforeSpace, started: { playing: sPlay.playing, speed: sPlay.speed, frame: sPlay.frame }, rate1: { df: r1.df, dtMs: r1.dtMs, advanceMs: r1.advanceMs, eff: eff(r1) }, paused: { playing: sPause.playing, frame: sPause.frame } };
  check('ORDER after Escape: REAL KEY Space starts 1× playback from frame 0, page-side eff within 0.60–1.40 and frames advance, Space again pauses', fBeforeSpace === 0 && sPlay.playing === true && sPlay.speed === 1 && sPlay.frame > 0 && r1.df > 0 && eff(r1) >= 0.6 && eff(r1) <= 1.4 && sPause.playing === false, JSON.stringify(oc.spaceAfterEsc));

  { const d = await dom(); const b = d.play; const x = b.rect.x + b.rect.w / 2, y = b.rect.y + b.rect.h / 2; await mouseClick(x, y); await sleep(300); const p = await state(); const r = await rate(1100); await mouseClick(x, y); await sleep(300); const q = await state(); oc.clickPlayAfterEsc = { started: { playing: p.playing, frame: p.frame }, rate: { df: r.df, eff: eff(r), dtMs: r.dtMs, advanceMs: r.advanceMs }, paused: q.playing }; check('ORDER after Escape: REAL MOUSE click #btn-play starts 1× playback, eff 0.60–1.40, click again pauses', p.playing === true && r.df > 0 && eff(r) >= 0.6 && eff(r) <= 1.4 && q.playing === false, JSON.stringify(oc.clickPlayAfterEsc)); }

  await keyPress('End'); await sleep(600);
  s = await state();
  const es2 = await ev('(() => { const e = window.__GAME_UI__.api.getEndState(); return { open: e.open }; })()');
  oc.endAgainAfterEsc = { frame: s.frame, endOpen: es2.open };
  check('ORDER after Escape: REAL KEY End again → frame 9486, prompt re-opens (open=true); 9486 confirmed the last frame index (frameCount 9487)', s.frame === 9486 && es2.open === true, JSON.stringify(oc.endAgainAfterEsc));

  report.measurements.orderControl = oc;

} catch (e) {
  report.fatal = String(e?.stack || e); console.error('SMOKE ERROR:', e?.stack || e);
  check('smoke completed without fatal error', false, String(e?.message || e).slice(0, 500));
} finally {
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 5000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(800); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
  try { const out = execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!profileDir || !l.includes(profileDir) || l.includes('ps -axo')) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
  try { server?.kill('SIGKILL'); } catch (_) {}
  try { transport?.close(); } catch (_) {}
  try { transportBase?.close(); } catch (_) {}
  report.generatedAtEnd = new Date().toISOString(); report.ok = report.checks.length > 0 && report.checks.every((c) => c.ok) && !report.fatal;
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true }); fs.mkdirSync(path.join(WORK, 'logs'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', TAG ? 'r44-order-control-' + TAG + '.json' : 'r44-order-control.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'logs', TAG ? 'r28-order-control-server-' + TAG + '.log' : 'r28-order-control-server.log'), serverLog);
  try { lock && lock.release(); } catch (_) {}
  console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
  process.exit(report.ok ? 0 : 1);
}
