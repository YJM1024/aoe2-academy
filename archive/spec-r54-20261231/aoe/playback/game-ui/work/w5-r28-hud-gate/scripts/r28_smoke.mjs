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
import { startTransport } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..');
const SNAP = path.join(WORK, 'snapshot-new');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const report = { schema: 'w5-r28-hud-gate/smoke/1', generatedAt: new Date().toISOString(), variant: 'r28-c6-hud-clean-candidate', checks: [], measurements: {}, phases: [], network: {}, exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], shotFiles: [] };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 900) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 260)}]`); return ok; };
let phase = 'init';
const phaseMark = (label) => { phase = label; report.phases.push({ label, at: new Date().toISOString() }); };

let server = null, serverLog = '', upPort = 0, transport = null, transportBase = null, origin = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(), profileDir = '', chromeArgs = [];
const reqUrl = new Map();
let ev, api, state, dom, shot, mouseClick, keyPress, goto, waitFor;

function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 120000 : 45000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }

try {
  // ---------- hashes ----------
  const hashFiles = ['public/app.js', 'public/index.html', 'public/app.css', 'public/ui-fonts.js', 'server.mjs', 'data/ui-fonts.json'];
  report.hashes = {}; for (const f of hashFiles) { const p = path.join(GUI, f); report.hashes[f] = { sha256: sha(p), bytes: fs.statSync(p).size }; }
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) report.hashes['snapshot-new/' + f] = { sha256: sha(path.join(SNAP, f)), bytes: fs.statSync(path.join(SNAP, f)).size };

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
  check('transport serves candidate app.js identical to snapshot-new/app.js (sha e7daf94b…, R28-C6 HUD-CLEAN candidate)', report.hashes['served:/app.js'].sha256 === report.hashes['snapshot-new/app.js'].sha256 && report.hashes['snapshot-new/app.js'].sha256.startsWith('e7daf94b'), report.hashes['served:/app.js']);
  const servedRoot = Buffer.from(await (await fetch(origin + '/')).arrayBuffer());
  report.hashes['served:/index.html'] = { sha256: shaBuf(servedRoot), bytes: servedRoot.length };
  check('transport serves index.html identical to snapshot-new/index.html', report.hashes['served:/index.html'].sha256 === report.hashes['snapshot-new/index.html'].sha256, report.hashes['served:/index.html']);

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
  shot = async (name) => { const s = await cdp('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); const f = path.join(WORK, 'shots', 'cand', name); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, b); report.shotFiles.push({ file: path.relative(WORK, f), bytes: b.length, sha256: shaBuf(b), phase }); return f; };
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


  // ============ A. default-load (candidate R28-C6 HUD-CLEAN) ============
  const bootInfo = await goto(origin + '/', 'default-load');
  const s0 = await state(); const d0 = await dom();
  report.measurements.boot = { ...bootInfo, bootMs: undefined };
  report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, preset: s0.preset, debug: s0.debug, errors: s0.errors, renders: s0.renders, seekbarVisible: s0.hudVisibility && s0.hudVisibility.seekbar };
  check('default load: preset=native, debug=false, ready, frame=0, frameCount=9487, rows>0, errors empty', s0.ready === true && s0.preset === 'native' && s0.debug === false && s0.frame === 0 && s0.frameCount === 9487 && s0.rows > 0 && !s0.errors, JSON.stringify(report.measurements.initial));
  check('default load: fonts loaded (UIFonts 6/6 pages, 6 decodes)', bootInfo.fonts && bootInfo.fonts.l && bootInfo.fonts.s.pages === 6 && bootInfo.fonts.s.totalPages === 6 && bootInfo.fonts.s.decodes === 6, JSON.stringify(bootInfo.fonts && bootInfo.fonts.s));
  const core = ['/app.js', '/app.css', '/ui-fonts.js', '/data/timeline.json', '/data/map.json', '/data/hud-players.json', '/data/names.json', '/data/sprites.json', '/data/chat.json', '/data/reference.json', '/data/meta.json', '/data/world-sprites.json', '/data/masters-mini.json', '/data/sample-by-pict.json', '/data/logs.json', '/data/assetpack/summary.json', '/data/terrain/terrain-map.json', '/data/hud-extra.json', '/data/camera.json', '/data/reference-cameras.json', '/data/ui-fonts.json'];
  const ok200 = new Set((report.network.responses || []).filter((r) => r.status === 200).map((r) => r.url.split('?')[0]));
  const missingCore = core.filter((u) => !ok200.has(u));
  check('default load: all core resources served 200', missingCore.length === 0, missingCore.length ? 'missing=' + missingCore.join(',') : core.length + ' URLs OK among ' + (report.network.responses || []).length + ' responses');
  const badLoad = report.httpErrors.filter((r) => r.phase === 'default-load');
  check('default load: no HTTP 4xx/5xx besides pre-existing /ui-afri/civ/incas.png 404 (if seen)', badLoad.every((r) => /\/ui-afri\/civ\/incas\.png$/.test(r.url)), badLoad.map((r) => r.status + ' ' + r.url).join('; ') || 'none');
  check('default load: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ exceptions: report.exceptions, consoleErrors: report.consoleErrors }));
  {
    const fLoad = (report.network.failures || []).filter((f) => f.phase === 'default-load');
    const nc = fLoad.filter((f) => !f.canceled);
    report.measurements.networkDefaultLoad = { total: fLoad.length, canceled: fLoad.length - nc.length, nonCanceled: nc.length, nonCanceledSamples: nc.slice(0, 10), byError: fLoad.reduce((a, f) => { a[f.errorText] = (a[f.errorText] || 0) + 1; return a; }, {}) };
    check('default load: network failures classified — 0 non-canceled failures (anything else reported honestly)', nc.length === 0, JSON.stringify(report.measurements.networkDefaultLoad));
  }
  // layout / visibility
  const layout = { speeds: d0.speeds.map((b) => ({ speed: b.speed, visible: b.visible, display: b.display, rect: b.rect, on: b.on, img: (b.img || {}).src, naturalWidth: (b.img || {}).naturalWidth, title: b.title })), playGo: d0.playGo && { visible: d0.playGo.visible, rect: d0.playGo.rect, title: d0.playGo.title, aria: d0.playGo.aria }, play: { visible: d0.play.visible, rect: d0.play.rect, title: d0.play.title }, playIcon: (d0.playIcon || {}).src, seekbarDisplay: d0.seekbarDisplay, speedGroupButtons: d0.speedGroupButtons, r19: d0.r19 };
  report.measurements.layout = layout;
  check('R28 default layout: R19 flags all false (rt/idle/btntop/btnbot) and #btn-play-go absent; 4 visible speed buttons 0.5/1/2/8 at x=98.5/136.5/174.5/212.5, y=1019, 35×35', d0.r19 && d0.r19.rt === false && d0.r19.idle === false && d0.r19.btntop === false && d0.r19.btnbot === false && d0.r19.btn === false && d0.playGo === null && JSON.stringify(d0.speeds.map((b) => b.speed)) === JSON.stringify(['0.5', '1', '2', '8']) && d0.speeds.every((b, i) => b.visible && b.rect.w >= 35 && b.rect.w <= 36 && b.rect.h === b.rect.w && Math.abs(b.rect.y - 1019) <= 0.5 && Math.abs(b.rect.x - [98.5, 136.5, 174.5, 212.5][i]) <= 0.6) && d0.play && d0.play.visible && Math.abs(d0.play.rect.x - 60.5) <= 0.6, { r19: d0.r19, playGo: d0.playGo, speeds: layout.speeds.map((b) => `${b.speed}@${b.rect.x} ${b.rect.w}×${b.rect.h} vis=${b.visible}`) });
  check('R28 default: paused icon is DefaultSpeedNormal (R19 off), speed faces 0.5=DefaultSpeedNormal,1=DefaultSpeedNormal,2=SpeedupForwardNormal,8=SpeedupExtraspeedupForwardNormal all loaded', /RecordedGameDefaultSpeedNormal\.png$/.test((d0.playIcon || {}).src || '') && /RecordedGameDefaultSpeedNormal\.png$/.test(d0.speeds[0].img.src) && /RecordedGameDefaultSpeedNormal\.png$/.test(d0.speeds[1].img.src) && /RecordedGameSpeedupForwardNormal\.png$/.test(d0.speeds[2].img.src) && /RecordedGameSpeedupExtraspeedupForwardNormal\.png$/.test(d0.speeds[3].img.src) && d0.speeds.every((b) => b.img.naturalWidth === 40), { playIcon: layout.playIcon, imgs: layout.speeds.map((b) => ({ speed: b.speed, img: b.img, nw: b.naturalWidth })) });
  check('R28 default: #seekbar is display:none and no #speed-group button visible (native preset)', d0.seekbarDisplay === 'none' && d0.speedGroupButtons.every((b) => !b.visible), JSON.stringify({ seekbarDisplay: d0.seekbarDisplay, speedGroupButtons: d0.speedGroupButtons }));
  check('R28 default: control titles announce direct speeds — 0.5 慢速, 1 正常 1×, 2 快速 2×, 8 极速 8× (no R19 toggle wording)', d0.speeds[0].title.startsWith('慢速 0.5×') && d0.speeds[1].title.startsWith('正常 1×') && d0.speeds[2].title.startsWith('快速 2×') && d0.speeds[3].title.startsWith('极速 8×'), d0.speeds.map((b) => b.title));
  const ageDom = await ev(`(() => ({ ageBar: !!document.querySelector('#age-bar'), ageShield: !!document.querySelector('.age-shield'), scorePanelHidden: !!(document.querySelector('#score-panel') && document.querySelector('#score-panel').hidden), scoreRows: (document.querySelector('#score-rows') || {}).childElementCount }))()`);
  report.measurements.defaultRemovedDom = ageDom;
  check('R28 default DOM: #age-bar / .age-shield absent; #score-panel hidden with 0 DOM rows (removal is structural, not merely hidden)', ageDom.ageBar === false && ageDom.ageShield === false && ageDom.scorePanelHidden === true && ageDom.scoreRows === 0, JSON.stringify(ageDom));

  // ============ B. real mouse: direct speed buttons 0.5× / 1× / 2× / 8× (no toggle, no R19) ============
  phaseMark('mouse-speed-buttons');
  const m = {};
  m.click05_at1 = await clickSpeed(0.5);
  check('REAL MOUSE click 0.5× (visible) → speed=0.5, clock 0.5×, on=[0.5], 0.5 face Normal, paused', m.click05_at1.state.speed === 0.5 && m.click05_at1.state.playing === false && m.click05_at1.clock === '0.5×' && JSON.stringify(m.click05_at1.on) === JSON.stringify(['0.5']) && /RecordedGameDefaultSpeedNormal\.png$/.test(m.click05_at1.img[0].src) && m.click05_at1.img[0].naturalWidth === 40, { hit: m.click05_at1.hit, state: m.click05_at1.state, clock: m.click05_at1.clock, on: m.click05_at1.on, img: m.click05_at1.img.map((i) => i.src.split('/').pop()) });
  await shot('smoke-05x-via-mouse.png');
  m.click1_at05 = await clickSpeed(1);
  check('REAL MOUSE click 1× while at 0.5× → speed=1, clock 1×, on=[1]', m.click1_at05.state.speed === 1 && m.click1_at05.clock === '1×' && JSON.stringify(m.click1_at05.on) === JSON.stringify(['1']), m.click1_at05.state);
  m.click1_at1 = await clickSpeed(1);
  check('REAL MOUSE click 1× while already at 1× → stays speed=1 (candidate default has NO toggle-to-0.5; that is R19 btnbot only)', m.click1_at1.state.speed === 1 && m.click1_at1.clock === '1×' && JSON.stringify(m.click1_at1.on) === JSON.stringify(['1']), { after: m.click1_at1.state, clock: m.click1_at1.clock });
  m.click2 = await clickSpeed(2);
  check('REAL MOUSE click 2× → speed=2, clock 2×, on=[2], 2× face SpeedupForwardNormal loaded, paused', m.click2.state.speed === 2 && m.click2.clock === '2×' && JSON.stringify(m.click2.on) === JSON.stringify(['2']) && /RecordedGameSpeedupForwardNormal\.png$/.test(m.click2.img[2].src) && m.click2.img[2].naturalWidth === 40, m.click2);
  m.click8 = await clickSpeed(8);
  check('REAL MOUSE click 8× → speed=8, clock 8×, on=[8], 8× face ExtraspeedupForwardNormal loaded, paused', m.click8.state.speed === 8 && m.click8.clock === '8×' && JSON.stringify(m.click8.on) === JSON.stringify(['8']) && /RecordedGameSpeedupExtraspeedupForwardNormal\.png$/.test(m.click8.img[3].src) && m.click8.img[3].naturalWidth === 40, m.click8);
  m.click1_at8 = await clickSpeed(1);
  check('REAL MOUSE click 1× while at 8× → speed=1 directly', m.click1_at8.state.speed === 1 && m.click1_at8.clock === '1×' && JSON.stringify(m.click1_at8.on) === JSON.stringify(['1']), m.click1_at8.state);
  m.click2b = await clickSpeed(2); m.click1_at2 = await clickSpeed(1);
  check('REAL MOUSE click 1× while at 2× → speed=1 directly', m.click2b.state.speed === 2 && m.click1_at2.state.speed === 1 && m.click1_at2.clock === '1×', { after2: m.click2b.state, after1: m.click1_at2.state });
  report.measurements.mouseSpeed = m;

  // ============ C. real keyboard (candidate default: Space / arrows / Home / End; [ ] are R19-only no-ops) ============
  phaseMark('keyboard');
  const k = {}; await ev('document.activeElement && document.activeElement.blur ? (document.activeElement.blur(), 1) : 1');
  await clickSpeed(1); await sleep(120);
  await keyPress('['); await sleep(150); k.bracketLeft = await state();
  await keyPress(']'); await sleep(150); k.bracketRight = await state();
  check('REAL KEY [ and ] in candidate default: no-ops (speed stays 1) — 0.5×/4× keyboard shortcuts exist only with ?r19=btnbot', k.bracketLeft.speed === 1 && k.bracketRight.speed === 1, { afterBracketLeft: k.bracketLeft.speed, afterBracketRight: k.bracketRight.speed });
  await ev('document.activeElement && document.activeElement.blur ? (document.activeElement.blur(), 1) : 1');
  await keyPress('s'); await sleep(150); k.keyS = await state();
  check('REAL KEY s: no speed-cycle binding exists in base or candidate defaults (speed stays 1) — "speed cycle" in R22 notes was the old R19 bottom-row click sequence, not a key', k.keyS.speed === 1, { speedAfterS: k.keyS.speed });
  await api('seekFrame', 10); await sleep(250);
  await keyPress('ArrowRight'); try { await waitFor(async () => (await state()).frame === 11, 4000, 'ArrowRight'); } catch (_) {}
  const kR = await state(); await keyPress('ArrowLeft'); try { await waitFor(async () => (await state()).frame === 10, 4000, 'ArrowLeft'); } catch (_) {}
  const kL = await state();
  check('REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (dataFrame follows)', kR.frame === 11 && kR.dataFrame === 11 && kL.frame === 10 && kL.dataFrame === 10, { right: kR.frame + '/' + kR.dataFrame, left: kL.frame + '/' + kL.dataFrame });
  await keyPress('End'); try { await waitFor(async () => (await state()).frame === 9486, 12000, 'End'); } catch (_) {}
  await sleep(600);
  const kEnd = await state();
  const endSt = await ev('(() => { const e = window.__GAME_UI__.api.getEndState(); return { open: e.open, drawn: e.drawn, drawMs: e.drawMs, frame: e.frame, buttons: e.buttons, title: e.title }; })()');
  const endDom = await ev(`(() => { const el = document.querySelector('#end-screen'); return { hidden: el ? el.hidden : null, stageEndOpen: document.querySelector('#stage').classList.contains('end-open'), blockVisible: getComputedStyle(document.querySelector('#btn-play')).visibility }; })()`);
  await shot('smoke-end-prompt-at-9486.png');
  check('REAL KEY End → frame 9486; end-of-game prompt opens at last frame when gameEnded (frame 9486: endOpen=true, drawn=true, 2 buttons); HUD hidden by stage.end-open', kEnd.frame === 9486 && endSt.open === true && endSt.drawn === true && endSt.frame === 9486 && endSt.buttons.length === 2 && endDom.hidden === false && endDom.stageEndOpen === true && endDom.blockVisible === 'hidden', { kEnd: { frame: kEnd.frame, playing: kEnd.playing }, endSt, endDom });
  report.measurements.endPromptAtEnd = { endSt, endDom };
  await keyPress('Escape'); await sleep(400);
  const endAfterEsc = await ev('(() => { const e = window.__GAME_UI__.api.getEndState(); const el = document.querySelector(\'#end-screen\'); return { open: e.open, hidden: el ? el.hidden : null, stageEndOpen: document.querySelector(\'#stage\').classList.contains(\'end-open\') }; })()');
  check('REAL KEY Esc at end prompt → closes it (endOpen=false, #end-screen hidden, stage.end-open removed)', endAfterEsc.open === false && endAfterEsc.hidden === true && endAfterEsc.stageEndOpen === false, JSON.stringify(endAfterEsc));
  report.measurements.endPromptAfterEsc = endAfterEsc;
  await keyPress('Home'); try { await waitFor(async () => (await state()).frame === 0, 12000, 'Home'); } catch (_) {}
  await sleep(300);
  const kHome = await state();
  check('REAL KEY Home → frame 0 (frozen, playing=false) after closing the end prompt', kHome.frame === 0 && kHome.playing === false, { home: kHome.frame, playing: kHome.playing });
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1'); await sleep(80);
  await clickSpeed(1); await sleep(120);
  await keyPress(' '); await sleep(300); const kSpace1 = await state();
  await keyPress(' '); await sleep(300); const kSpace2 = await state();
  check('REAL KEY Space toggles play→pause (playing true then false)', kSpace1.playing === true && kSpace2.playing === false, { afterSpace1: kSpace1.playing, afterSpace2: kSpace2.playing });
  await settle();
  report.measurements.keyboard = { bracketLeftSpeed: k.bracketLeft.speed, bracketRightSpeed: k.bracketRight.speed, keySspeed: k.keyS.speed, arrowRightFrame: kR.frame, arrowLeftFrame: kL.frame, endFrame: kEnd.frame, homeFrame: kHome.frame, spaceToggled: [kSpace1.playing, kSpace2.playing] };

  // ============ D. playback at real clicks: 1×, 0.5× while playing, 2×, 8× ============
  phaseMark('playback');
  const play = {};
  play.speedSetup = await ensureSpeed(1); await api('seekFrame', 1000); await sleep(350);
  await clickPlay('#btn-play'); await sleep(280); const pb0 = await state(); const pd0 = await dom();
  play.at1x_playing = { state: { playing: pb0.playing, speed: pb0.speed, frame: pb0.frame, timeMs: pb0.timeMs }, playIcon: pd0.playIcon && pd0.playIcon.src, icon40: pd0.playIcon && pd0.playIcon.naturalWidth, clock: pd0.clockSpeed, on: pd0.speeds.filter((b) => b.on).map((b) => b.speed), speeds: pd0.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src, nw: (b.img || {}).naturalWidth })) };
  check('REAL CLICK #btn-play starts 1× playback: playing=true, speed=1, playIcon=PauseNormal (R19 off → speed faces stay Normal), clock 1×, on=[1]', pb0.playing === true && pb0.speed === 1 && /RecordedGamePauseNormal\.png$/.test(play.at1x_playing.playIcon || '') && play.at1x_playing.icon40 === 40 && pd0.speeds.filter((b) => b.on).map((b) => b.speed).join(',') === '1' && /RecordedGameDefaultSpeedNormal\.png$/.test(pd0.speeds[0].img.src) && pd0.clockSpeed === '1×', play.at1x_playing);
  { const r = await rate(1600); play.x1 = { ...r, eff: eff(r) }; }
  check('playback 1× (real click, page-side clock): timeline advance / elapsed within 0.70–1.30, frames advance, still playing', play.x1.playing1 === true && play.x1.df > 0 && play.x1.eff >= 0.70 && play.x1.eff <= 1.30, play.x1);
  // 0.5× while playing via the visible 0.5× button (same running playback)
  { const f0 = (await state()).frame; const c = await clickSpeed(0.5); const d = await dom(); const r = await rate(1400);
    play.x05_whilePlaying = { beforeFrame: f0, speedAfterClick: c.state.speed, playingAfterClick: c.state.playing, clock: d.clockSpeed, on: d.speeds.filter((x) => x.on).map((x) => x.speed), playIcon: (d.playIcon || {}).src, ...r, eff: eff(r) };
    check('REAL MOUSE click visible 0.5× DURING 1× playback → speed=0.5, still playing, clock 0.5×, on=[0.5], playIcon PauseNormal', c.state.speed === 0.5 && c.state.playing === true && d.clockSpeed === '0.5×' && JSON.stringify(play.x05_whilePlaying.on) === JSON.stringify(['0.5']) && /RecordedGamePauseNormal\.png$/.test(d.playIcon.src) && play.x05_whilePlaying.playing1 === true, play.x05_whilePlaying);
    check('playback 0.5× (after real click during the same run, page-side clock): advance / (elapsed×0.5) within 0.60–1.40, frames advance', play.x05_whilePlaying.eff >= 0.60 && play.x05_whilePlaying.eff <= 1.40 && play.x05_whilePlaying.df > 0, { eff: play.x05_whilePlaying.eff, df: play.x05_whilePlaying.df, dtMs: play.x05_whilePlaying.dtMs, advanceMs: play.x05_whilePlaying.advanceMs });
  }
  // click 1× while playing at 0.5× → back to 1×, still playing
  { const c = await clickSpeed(1); const d = await dom(); const r = await rate(1300);
    play.backTo1_whilePlaying = { speedAfterClick: c.state.speed, playingAfterClick: c.state.playing, clock: d.clockSpeed, on: d.speeds.filter((x) => x.on).map((x) => x.speed), playIcon: (d.playIcon || {}).src, ...r, eff: eff(r) };
    check('REAL MOUSE click 1× while playing at 0.5× → speed=1, still playing, on=[1], playIcon PauseNormal; rate back to ≈1×', c.state.speed === 1 && c.state.playing === true && d.clockSpeed === '1×' && d.speeds[1].on === true && /RecordedGamePauseNormal\.png$/.test(d.playIcon.src) && play.backTo1_whilePlaying.playing1 === true && play.backTo1_whilePlaying.df > 0 && play.backTo1_whilePlaying.eff >= 0.70 && play.backTo1_whilePlaying.eff <= 1.30, play.backTo1_whilePlaying);
  }
  // pause via real click, verify freeze + paused icons
  { await clickPlay('#btn-play'); await sleep(250); const p1 = await state(); const pd = await dom(); await sleep(700); const p2 = await state();
    play.paused = { playing: p1.playing, frameAtPause: p1.frame, frameLater: p2.frame, speed: p2.speed, clock: pd.clockSpeed, playIcon: pd.playIcon.src, playIconNW: pd.playIcon.naturalWidth, speeds: pd.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src })) };
    check('REAL CLICK #btn-play pauses: playing=false, frame frozen over 700ms, playIcon=DefaultSpeedNormal (R19 off paused face), 1× on', p1.playing === false && p2.frame === p1.frame && /RecordedGameDefaultSpeedNormal\.png$/.test(pd.playIcon.src) && pd.playIcon.naturalWidth === 40 && pd.speeds[1].on === true, play.paused);
  }
  // 2× via #btn-play
  { await ensureSpeed(2); await api('seekFrame', 1200); await sleep(300); const cg = await clickPlay('#btn-play'); await sleep(260); const sA = await state(); const dA = await dom(); const r = await rate(1300);
    play.x2 = { click: cg, playingAfterClick: sA.playing, speed: sA.speed, clock: dA.clockSpeed, playIcon: (dA.playIcon || {}).src, speeds: dA.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src, nw: (b.img || {}).naturalWidth })), ...r, eff: eff(r) };
    check('REAL CLICK #btn-play at 2×: playing=true, speed=2, clock 2×, playIcon PauseNormal, 2× on', sA.playing === true && sA.speed === 2 && /RecordedGamePauseNormal\.png$/.test((dA.playIcon || {}).src || '') && dA.speeds[2].on === true && dA.clockSpeed === '2×', { click: cg, playIcon: play.x2.playIcon, speeds: play.x2.speeds });
    check('playback 2× (page-side clock): timeline advance / (elapsed×2) within 0.60–1.40, frames advance, playing=true', play.x2.playing1 === true && play.x2.df > 0 && play.x2.eff >= 0.60 && play.x2.eff <= 1.40, play.x2);
    await clickPlay('#btn-play'); await sleep(250); const pz = await state(); play.x2_pausedAfter = { playing: pz.playing, speed: pz.speed }; check('after 2× run #btn-play pauses (playing=false)', pz.playing === false, play.x2_pausedAfter);
  }
  // 8×
  { await ensureSpeed(8); await api('seekFrame', 1500); await sleep(300); await clickPlay('#btn-play'); await sleep(240); const sA = await state(); const dA = await dom(); const r = await rate(850);
    play.x8 = { playing: sA.playing, speed: sA.speed, clock: dA.clockSpeed, playIcon: (dA.playIcon || {}).src, speed8img: dA.speeds[3].img.src, ...r, eff: eff(r) };
    check('playback 8× (real click): playing, 8× on, page-side advance/(elapsed×8) within 0.60–1.40, frames advance', sA.playing === true && sA.speed === 8 && /RecordedGameSpeedupExtraspeedupForwardNormal\.png$/.test(dA.speeds[3].img.src) && dA.speeds[3].on === true && play.x8.playing1 === true && play.x8.df > 0 && play.x8.eff >= 0.60 && play.x8.eff <= 1.40, play.x8);
    await clickPlay('#btn-play'); await sleep(250);
  }
  { await ensureSpeed(1); await sleep(150); }
  report.measurements.playback = play;

  // ============ E. ?r19=btnbot restoration (explicit switch still works: btn-play-go, [ ], 1× toggle, Active art) ============
  phaseMark('r19-btnbot');
  const r19b = {};
  await goto(origin + '/?r19=btnbot', 'r19-btnbot');
  const dE = await dom(); const sE = await state();
  r19b.layout = { r19: dE.r19, playGo: dE.playGo && { rect: dE.playGo.rect, title: dE.playGo.title, aria: dE.playGo.aria, visible: true }, speeds: dE.speeds.map((b) => ({ speed: b.speed, rect: b.rect, on: b.on, src: (b.img || {}).src })), playIcon: (dE.playIcon || {}).src, clock: dE.clockSpeed };
  check('?r19=btnbot: only btnbot/btn true (rt/idle/btntop false), #btn-play-go exists at x=98.5 (PlayChapter art), visible speed buttons become [1,2,8] at 136.5/174.5/212.5, paused playIcon=PauseActive', dE.r19 && dE.r19.btnbot === true && dE.r19.btn === true && dE.r19.rt === false && dE.r19.idle === false && dE.r19.btntop === false && !!dE.playGo && dE.playGo.visible && Math.abs(dE.playGo.rect.x - 98.5) <= 0.6 && JSON.stringify(dE.speeds.map((b) => b.speed)) === JSON.stringify(['1', '2', '8']) && dE.speeds.every((b, i) => Math.abs(b.rect.x - [136.5, 174.5, 212.5][i]) <= 0.6) && /RecordedGamePauseActive\.png$/.test((dE.playIcon || {}).src || '') && !sE.errors, r19b.layout);
  await clickPlay('#btn-play'); await sleep(280); const e1 = await state(); const eD1 = await dom();
  r19b.playing = { playing: e1.playing, speed: e1.speed, playIcon: (eD1.playIcon || {}).src, speed1: eD1.speeds[0].img.src };
  check('?r19=btnbot: REAL CLICK #btn-play → playing, playIcon PauseNormal, 1× face DefaultSpeedActive (Active art restored)', e1.playing === true && /RecordedGamePauseNormal\.png$/.test((eD1.playIcon || {}).src || '') && /RecordedGameDefaultSpeedActive\.png$/.test(eD1.speeds[0].img.src) && eD1.speeds[0].img.naturalWidth === 40, r19b.playing);
  const eC1 = await clickSpeed(1); const eD2 = await dom();
  r19b.toggleDown = { state: eC1.state, clock: eC1.clock, on: eC1.on, img1: eD2.speeds[0].img.src };
  check('?r19=btnbot: REAL CLICK 1× while playing at 1× → speed=0.5, still playing, 1× on, 1× face DefaultSpeedActive', eC1.state.speed === 0.5 && eC1.state.playing === true && eC1.clock === '0.5×' && JSON.stringify(eC1.on) === JSON.stringify(['1']) && /RecordedGameDefaultSpeedActive\.png$/.test(eD2.speeds[0].img.src), r19b.toggleDown);
  const eC2 = await clickSpeed(1); r19b.toggleUp = eC2.state;
  check('?r19=btnbot: click 1× again (at 0.5×) → speed=1, still playing', eC2.state.speed === 1 && eC2.state.playing === true, eC2.state);
  await clickPlay('#btn-play'); await sleep(250); const eP = await state(); const eDP = await dom();
  r19b.paused = { playing: eP.playing, playIcon: (eDP.playIcon || {}).src };
  check('?r19=btnbot: pause via #btn-play → playing=false, playIcon back to PauseActive', eP.playing === false && /RecordedGamePauseActive\.png$/.test((eDP.playIcon || {}).src || ''), r19b.paused);
  await ev('document.activeElement && document.activeElement.blur ? (document.activeElement.blur(), 1) : 1');
  await keyPress(']'); await sleep(150); const eK4 = await state(); await keyPress('['); await sleep(150); const eK05 = await state();
  r19b.keys = { afterBracketRight: eK4.speed, afterBracketLeft: eK05.speed };
  check('?r19=btnbot: REAL KEY ] → speed=4, REAL KEY [ → speed=0.5 (legacy shortcuts restored only under this switch)', eK4.speed === 4 && eK05.speed === 0.5, r19b.keys);
  await ensureSpeed(2); await api('seekFrame', 1200); await sleep(300); await clickPlay('#btn-play-go'); await sleep(260); const eG = await state(); const eDG = await dom(); const eR = await rate(850);
  r19b.playGo = { playing: eG.playing, speed: eG.speed, clock: eDG.clockSpeed, playIcon: (eDG.playIcon || {}).src, ...eR, eff: eff(eR) };
  check('?r19=btnbot: REAL CLICK #btn-play-go at 2× starts playback at 2× (playing=true, 2× SpeedupForwardActive), page-side 2× rate within 0.60–1.40', eG.playing === true && eG.speed === 2 && /RecordedGamePauseNormal\.png$/.test((eDG.playIcon || {}).src || '') && /RecordedGameSpeedupForwardActive\.png$/.test(eDG.speeds[1].img.src) && r19b.playGo.playing1 === true && r19b.playGo.df > 0 && r19b.playGo.eff >= 0.60 && r19b.playGo.eff <= 1.40, r19b.playGo);
  await clickPlay('#btn-play'); await sleep(200);
  report.measurements.r19Btnbot = r19b;

  // ============ E2. ?debug=1 dev chrome: #seekbar visible, #speed-group 0.5/1/2/4/8 clickable, seek drag works ============
  phaseMark('debug-seekbar');
  const dbg = {};
  await goto(origin + '/?debug=1', 'debug-seekbar');
  const sDbg = await state(); const dDbg = await dom();
  dbg.layout = { debug: sDbg.debug, preset: sDbg.preset, seekbarDisplay: dDbg.seekbarDisplay, speedGroupButtons: dDbg.speedGroupButtons };
  check('?debug=1: state.debug=true, preset=dev, #seekbar visible (display != none), #speed-group 5 buttons visible', sDbg.debug === true && sDbg.preset === 'dev' && dDbg.seekbarDisplay !== 'none' && dDbg.speedGroupButtons.length === 5 && dDbg.speedGroupButtons.every((b) => b.visible), dbg.layout);
  {
    const r = await ev(`(() => { const b = document.querySelector('#speed-group button[data-speed="4"]'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; })()`);
    await mouseClick(r.x, r.y); await sleep(200); const s4 = await state(); const d4 = await dom();
    dbg.click4 = { speed: s4.speed, clock: d4.clockSpeed, rect: r };
    check('?debug=1: REAL MOUSE click prototype #speed-group button 4× → speed=4, clock 4× (4× reachable in dev chrome)', s4.speed === 4 && d4.clockSpeed === '4×', dbg.click4);
    // prototype click 0.5 too
    const r05 = await ev(`(() => { const b = document.querySelector('#speed-group button[data-speed="0.5"]'); const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
    await mouseClick(r05.x, r05.y); await sleep(200); dbg.click05 = { speed: (await state()).speed, clock: (await dom()).clockSpeed };
    check('?debug=1: REAL MOUSE click prototype 0.5× → speed=0.5', dbg.click05.speed === 0.5 && dbg.click05.clock === '0.5×', dbg.click05);
  }
  {
    // REAL drag on the range input (#seek) — the only seek-surface; hidden in native default
    await ev(`(() => { const e = document.querySelector('#seek'); e.focus(); const r = e.getBoundingClientRect(); return 1; })()`);
    const sr = await ev(`(() => { const e = document.querySelector('#seek'); const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, value: +e.value, min: +e.min, max: +e.max }; })()`);
    const before = await state();
    const px = sr.x + sr.w * 0.10, py = sr.y + sr.h / 2;
    const sx = sr.x + Math.min(sr.w - 6, Math.max(6, sr.w * (before.frame - sr.min) / (sr.max - sr.min) + 0));
    await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: sx, y: py, button: 'none', buttons: 0 }); await sleep(60);
    await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: sx, y: py, button: 'left', buttons: 1, clickCount: 1 }); await sleep(60);
    for (const t of [0.25, 0.5, 0.75, 1]) { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: sx + (px - sx) * t, y: py, button: 'left', buttons: 1 }); await sleep(45); }
    await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: px, y: py, button: 'left', buttons: 0, clickCount: 1 }); await sleep(500);
    try { await waitFor(async () => { const s = await state(); return s.frame !== before.frame && s.playing === false; }, 8000, 'seek change'); } catch (_) {}
    const after = await state(); const valAfter = await ev(`(() => { const e = document.querySelector('#seek'); return { value: +e.value, tFrame: document.querySelector('#t-frame') ? document.querySelector('#t-frame').textContent : null, clockSpeed: document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null, active: document.activeElement && document.activeElement.id }; })()`);
    dbg.seekDrag = { beforeFrame: before.frame, afterFrame: after.frame, playingBefore: before.playing, playingAfter: after.playing, rect: sr, valueAfter: valAfter, expectedFrame: Math.round(sr.min + (px - sr.x) / sr.w * (sr.max - sr.min)) };
    check('?debug=1: REAL MOUSE drag on #seek (range thumb → ~10% of track): frame moves to ≈10% (850–1050), playing=false, #t-frame text follows', after.frame >= 800 && after.frame <= 1100 && after.frame === Math.round(valAfter.value) && after.playing === false && valAfter.tFrame && valAfter.tFrame.includes(String(after.frame)), dbg.seekDrag);
    await ev(`(() => { document.activeElement && document.activeElement.blur && document.activeElement.blur(); window.focus(); return 1; })()`);
    await sleep(100); await keyPress(' '); await sleep(350); const sp1 = await state(); await keyPress(' '); await sleep(300); const sp2 = await state();
    dbg.spaceInDebug = { played: sp1.playing, paused: sp2.playing };
    check('?debug=1: Space still toggles play→pause after blurring the range input', sp1.playing === true && sp2.playing === false, dbg.spaceInDebug);
  }
  report.measurements.debugChrome = dbg;

  // ============ F. same-environment BASE control (snapshot-base = R28-C5 production before C6) ============
  phaseMark('base-control');
  const bc = {}; transportBase = null;
  try {
    bc.hashes = {}; for (const f of ['app.js', 'app.css', 'index.html']) bc.hashes['snapshot-base/' + f] = { sha256: sha(path.join(WORK, 'snapshot-base', f)), bytes: fs.statSync(path.join(WORK, 'snapshot-base', f)).size };
    transportBase = await startTransport({ GUI, upPort, app: path.join(WORK, 'snapshot-base', 'app.js'), snap: path.join(WORK, 'snapshot-base') });
    report.baseOrigin = transportBase.origin;
    const servedBase = Buffer.from(await (await fetch(transportBase.origin + '/app.js')).arrayBuffer());
    bc.served = { sha256: shaBuf(servedBase), bytes: servedBase.length };
    check('BASE: transport serves snapshot-base/app.js (sha '+bc.hashes['snapshot-base/app.js'].sha256.slice(0,8)+'…) — the R28-C5 public snapshot before C6', bc.served.sha256 === bc.hashes['snapshot-base/app.js'].sha256 && bc.hashes['snapshot-base/app.js'].sha256 !== report.hashes['snapshot-new/app.js'].sha256, { base: bc.served.sha256, cand: report.hashes['snapshot-new/app.js'].sha256 });
    await goto(transportBase.origin + '/', 'base-control');
    const dB = await dom(); const sB0 = await state();
    bc.identity = { r19: dB.r19, speeds: dB.speeds.map((b) => ({ speed: b.speed, visible: b.visible, x: b.rect.x, w: b.rect.w, on: b.on, src: (b.img || {}).src })), playGo: dB.playGo, preset: sB0.preset, frameCount: sB0.frameCount, seekbar: dB.seekbarDisplay, errors: sB0.errors, playIcon: (dB.playIcon || {}).src };
    const bDom = await ev(`(() => ({ ageBar: !!document.querySelector('#age-bar'), ageShield: !!document.querySelector('.age-shield'), scorePanel: !!document.querySelector('#score-panel'), scorePanelHidden: !!(document.querySelector('#score-panel') && document.querySelector('#score-panel').hidden), oldsbClass: document.documentElement.classList.contains('oldsb') }))()`);
    bc.dom = bDom;
    check('BASE default: R19 flags all false, speeds [0.5,1,2,8] visible at 98.5/136.5/174.5/212.5, #btn-play-go null, preset native, frameCount 9487; #age-bar present and #score-panel visible (the pieces C6 removes)', dB.r19 && dB.r19.btnbot === false && dB.r19.rt === false && JSON.stringify(dB.speeds.map((b) => b.speed)) === JSON.stringify(['0.5', '1', '2', '8']) && dB.speeds.every((b, i) => b.visible && Math.abs(b.rect.x - [98.5, 136.5, 174.5, 212.5][i]) <= 0.6) && dB.playGo === null && sB0.preset === 'native' && sB0.frameCount === 9487 && bDom.ageBar === true && bDom.scorePanelHidden === false, { identity: bc.identity, dom: bDom });
    const basePlay = async (prep, ms) => { await prep(); await sleep(300); await clickPlay('#btn-play'); await sleep(250); const s0 = await state(); const r = await rate(ms); const s1 = await state(); await clickPlay('#btn-play'); await sleep(250); const s2 = await state(); return { startedPlaying: s0.playing, speed: s0.speed, playingAtEnd: s1.playing, ...r, eff: eff(r), pausedAfter: s2.playing === false }; };
    bc.x1 = await basePlay(async () => { await ensureSpeed(1); await api('seekFrame', 1000); }, 1500);
    bc.x2 = await basePlay(async () => { await seekB(3000); await ensureSpeed(2); }, 1300);
    bc.x8 = await basePlay(async () => { await seekB(6000); await ensureSpeed(8); }, 850);
    async function seekB(f) { await api('seekFrame', f); }
    check('BASE control: 1×/2×/8× all start via real mouse click on #btn-play, advance the timeline/frames, still playing, pause via real click', bc.x1.startedPlaying && bc.x2.startedPlaying && bc.x8.startedPlaying && bc.x1.playingAtEnd && bc.x2.playingAtEnd && bc.x8.playingAtEnd && bc.x1.df > 0 && bc.x2.df > 0 && bc.x8.df > 0 && bc.x1.pausedAfter && bc.x2.pausedAfter && bc.x8.pausedAfter, { x1: { eff: bc.x1.eff, dt: bc.x1.dtMs, adv: bc.x1.advanceMs }, x2: { eff: bc.x2.eff, dt: bc.x2.dtMs, adv: bc.x2.advanceMs }, x8: { eff: bc.x8.eff, dt: bc.x8.dtMs, adv: bc.x8.advanceMs } });
    {
      await api('seekFrame', 1500); await sleep(800);
      bc.digestRt = await ev(RT_DIGEST_JS); bc.digestRight = await ev(RIGHT_DIGEST_JS);
      await api('seekFrame', 5940); await sleep(300); await api('selectEntity', 2751); await sleep(800);
      bc.digestSel = await ev(SEL_DIGEST_JS);
      await api('clearSelection');
    }
    const cmp = (candName, baseName, label) => { const c = play[candName], b = bc[baseName]; const okk = typeof c?.eff === 'number' && typeof b?.eff === 'number' && Math.abs(c.eff - b.eff) <= 0.25 && c.eff >= 0.6 && b.eff >= 0.6; check(`rate parity ${label}: candidate effective rate ${c?.eff} vs base control ${b?.eff} in the same harness (|Δ| ≤ 0.25, both ≥ 0.6 of nominal)`, okk, { cand: c?.eff, base: b?.eff, candDf: c?.df, baseDf: b?.df, candAdvanceMs: c?.advanceMs, candDtMs: c?.dtMs, baseAdvanceMs: b?.advanceMs, baseDtMs: b?.dtMs }); };
    cmp('x1', 'x1', '1×'); cmp('x2', 'x2', '2×'); cmp('x8', 'x8', '8×');
  } catch (e) { bc.error = String(e?.stack || e).slice(0, 800); check('BASE control run completed', false, bc.error); }
  report.measurements.baseControl = bc;

  // ============ G. mainmenu: R28-C1 rule → fitted main menu is OPT-IN (?mainmenu=1), default OFF ============
  // R26-era assertions "mainmenu enabled by default / icon armed" are N/A: R28 C1 downgraded the fitted main menu to opt-in.
  phaseMark('r28-mainmenu-default');
  const mm = {};
  await goto(origin + '/', 'r28-mainmenu-default');
  mm.boot = await ev(`(() => { const el = document.querySelector('#mainmenu'); const ic = document.querySelector('#menu-open'); const r = ic.getBoundingClientRect(); const cs = getComputedStyle(ic); return { mm: window.__GAME_UI__.api.getMainMenuState(), hiddenAttr: el ? el.hidden : null, elDisplay: el ? getComputedStyle(el).display : null, icon: { rect: { x: r.x, y: r.y, w: r.width, h: r.height }, pointerEvents: cs.pointerEvents, cursor: cs.cursor, title: ic.title, peAttr: ic.style.pointerEvents }, statsOpen: window.__GAME_UI__.api.getStatsState().open, endOpen: window.__GAME_UI__.api.getEndState().open }; })()`);
  check('N/A(R28-C1 rule): default boot mainmenu is opt-in (?mainmenu=1) → enabled=false, CLOSED and hidden (#mainmenu hidden=true; state.open=false, visible=false); stats/end closed [NOT a candidate regression]', mm.boot.mm.enabled === false && mm.boot.mm.open === false && mm.boot.mm.visible === false && mm.boot.hiddenAttr === true && mm.boot.statsOpen === false && mm.boot.endOpen === false, JSON.stringify({ enabled: mm.boot.mm.enabled, open: mm.boot.mm.open, visible: mm.boot.mm.visible, hidden: mm.boot.hiddenAttr, elDisplay: mm.boot.elDisplay }));
  check('N/A(R28-C1 rule): default boot #menu-open icon stays passive/decorative at same 32×32 box (pointer-events none, cursor auto, title 菜单（装饰）)', mm.boot.icon.peAttr === '' && mm.boot.icon.pointerEvents === 'none' && mm.boot.icon.cursor === 'auto' && mm.boot.icon.title === '菜单（装饰）' && mm.boot.icon.rect.w === 32 && mm.boot.icon.rect.h === 32, JSON.stringify(mm.boot.icon));
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape'); await sleep(600);
  const mmDefaultEsc = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.querySelector('#mainmenu'); return { open: s.open, visible: s.visible, enabled: s.enabled, hiddenAttr: el.hidden }; })()`);
  check('N/A(R28-C1 rule): default boot REAL KEY Esc is a no-op (mainmenu stays open=false/visible=false) — opt-in only', mmDefaultEsc.open === false && mmDefaultEsc.visible === false && mmDefaultEsc.enabled === false && mmDefaultEsc.hiddenAttr === true, JSON.stringify(mmDefaultEsc));
  mm.defaultEsc = mmDefaultEsc;
  // now the opt-in flow: ?mainmenu=1 must give the full fitted menu behaviour
  await goto(origin + '/?mainmenu=1', 'r28-mainmenu-optin');
  mm.opt = await ev(`(() => { const el = document.querySelector('#mainmenu'); const ic = document.querySelector('#menu-open'); const r = ic.getBoundingClientRect(); const cs = getComputedStyle(ic); return { mm: window.__GAME_UI__.api.getMainMenuState(), hiddenAttr: el ? el.hidden : null, elDisplay: el ? getComputedStyle(el).display : null, icon: { rect: { x: r.x, y: r.y, w: r.width, h: r.height }, pointerEvents: cs.pointerEvents, cursor: cs.cursor, title: ic.title, peAttr: ic.style.pointerEvents }, statsOpen: window.__GAME_UI__.api.getStatsState().open, endOpen: window.__GAME_UI__.api.getEndState().open }; })()`);
  check('?mainmenu=1 boot: mainmenu enabled but CLOSED and hidden (#mainmenu hidden=true; state.open=false, visible=false); stats/end closed', mm.opt.mm.enabled === true && mm.opt.mm.open === false && mm.opt.mm.visible === false && mm.opt.hiddenAttr === true && mm.opt.statsOpen === false && mm.opt.endOpen === false, JSON.stringify({ enabled: mm.opt.mm.enabled, open: mm.opt.mm.open, visible: mm.opt.mm.visible, hidden: mm.opt.hiddenAttr, elDisplay: mm.opt.elDisplay }));
  check('?mainmenu=1 boot: #menu-open icon is armed (pointer-events auto, cursor pointer, title 主菜单（Esc）) at the same 32×32 box', mm.opt.icon.peAttr === 'auto' && mm.opt.icon.pointerEvents === 'auto' && mm.opt.icon.cursor === 'pointer' && mm.opt.icon.title.includes('主菜单') && mm.opt.icon.rect.w === 32 && mm.opt.icon.rect.h === 32, JSON.stringify(mm.opt.icon));
  const mmBootReqs = (report.network.responses || []).filter((r) => r.phase === 'r28-mainmenu-optin' && /^\/mainmenu\//.test(r.url));
  const mmBootReqsAll = (report.network.responses || []).filter((r) => /^\/mainmenu\//.test(r.url));
  check('?mainmenu=1 boot: zero /mainmenu/* requests before the first open (lazy load)', mmBootReqs.length === 0, 'boot=' + mmBootReqs.length + ' all-run=' + mmBootReqsAll.length);
  mm.bootIcon = mm.opt.icon;
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape'); await sleep(500); await waitFor(async () => (await ev('window.__GAME_UI__.api.getMainMenuState().open')), 5000, 'menu open via Esc');
  const mmEscOpen = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.querySelector('#mainmenu'); const cv = document.querySelector('#mmcanvas'); return { open: s.open, visible: s.visible, enabled: s.enabled, loaded: s.loaded, fontReady: s.fontReady, fonts: s.fonts, hiddenAttr: el.hidden, drawMs: s.drawMs, items: s.items.length, note: s.note }; })()`);
  await shot('smoke-mainmenu-open-esc.png');
  check('REAL KEY Esc with menu closed → opens: state.open=true, visible=true, hiddenAttr=false, 7 items, loaded, no note error', mmEscOpen.open === true && mmEscOpen.visible === true && mmEscOpen.hiddenAttr === false && mmEscOpen.items === 7 && mmEscOpen.loaded === true && !/失败/.test(mmEscOpen.note || ''), JSON.stringify(mmEscOpen));
  await keyPress('Escape'); await sleep(400);
  const mmEscClose = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.querySelector('#mainmenu'); return { open: s.open, visible: s.visible, hiddenAttr: el.hidden }; })()`);
  check('REAL KEY Esc again → closes: state.open=false, visible=false, hiddenAttr=true', mmEscClose.open === false && mmEscClose.visible === false && mmEscClose.hiddenAttr === true, JSON.stringify(mmEscClose));
  const iconC = mm.opt.icon.rect;
  const ix = iconC.x + iconC.w / 2, iy = iconC.y + iconC.h / 2;
  const hitIcon = await ev(`(() => { const e = document.elementFromPoint(${ix}, ${iy}); return e ? { id: e.id || null, tag: e.tagName } : null; })()`);
  await mouseClick(ix, iy); await sleep(500); await waitFor(async () => (await ev('window.__GAME_UI__.api.getMainMenuState().open')), 5000, 'menu open via icon');
  const mmIconOpen = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible, loaded: s.loaded }; })()');
  await shot('smoke-mainmenu-open-icon.png');
  check('REAL MOUSE click on #menu-open icon → opens menu (open=true, visible=true, loaded=true); elementFromPoint hit is the icon', mmIconOpen.open === true && mmIconOpen.visible === true && mmIconOpen.loaded === true && hitIcon && hitIcon.id === 'menu-open', { hitIcon, mmIconOpen });
  const mmReqs = (report.network.responses || []).filter((r) => /^\/mainmenu\//.test(r.url));
  const mmReqUrls = [...new Set(mmReqs.map((r) => r.url))];
  check('after first open: /mainmenu/ assets requested (9 PNG) and all 200', mmReqUrls.length >= 9 && mmReqs.every((r) => r.status === 200) && mmReqUrls.includes('/mainmenu/popup_bg.png'), 'urls=' + JSON.stringify(mmReqUrls));
  const mmHitWhileOpen = await ev(`(() => { const e = document.elementFromPoint(${ix}, ${iy}); return e ? { id: e.id || null, cls: String(e.className || ''), tag: e.tagName } : null; })()`);
  const mmCancelRect = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const i = s.items.findIndex((it) => it.act === 'cancel'); const r = s.rects[i]; return { i, r }; })()`);
  { const r = mmCancelRect.r; await mouseClick(r.x + r.w / 2, r.y + r.h / 2); await sleep(400); }
  const mmIconClose = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()');
  check('menu open: overlay covers icon (elementFromPoint at icon centre is inside #mainmenu); REAL MOUSE click 取消 item → closes (open=false, visible=false)', !!mmHitWhileOpen && mmHitWhileOpen.id !== 'menu-open' && mmCancelRect.i === 6 && mmIconClose.open === false && mmIconClose.visible === false, JSON.stringify({ mmHitWhileOpen, mmCancelRect, mmIconClose }));
  await mouseClick(ix, iy); await sleep(500);
  const mmCloseInfo = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const c = s.closeRect || {}; return { open: s.open, closeRect: c }; })()`);
  let mmCloseRes = null;
  { const cr = mmCloseInfo.closeRect; const [rx, ry, rw, rh] = Array.isArray(cr) ? cr : [cr.x, cr.y, cr.w, cr.h]; if (typeof rx === 'number') { const cx = rx + rw / 2, cy = ry + rh / 2; await mouseClick(cx, cy); await sleep(400); mmCloseRes = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()'); } }
  check('menu reopen then REAL MOUSE click #mm-close center → closes', mmCloseInfo.open === true && mmCloseRes && mmCloseRes.open === false && mmCloseRes.visible === false, JSON.stringify({ open: mmCloseInfo.open, closeRect: mmCloseInfo.closeRect, after: mmCloseRes }));
  report.measurements.mainmenu = { ...mm, escOpen: mmEscOpen, escClose: mmEscClose, iconOpen: mmIconOpen, iconClose: mmIconClose, closeByButton: mmCloseRes, reqUrls: mmReqUrls };

  // ============ H. stats 5 tabs via real clicks (unchanged by C6; visual fit is off by default) ============
  phaseMark('r25-stats-tabs');
  const st = {};
  const readStats = () => ev(`(() => { const s = window.__GAME_UI__.api.getStatsState(); return { open: s.open, tab: s.tab, loaded: s.loaded, error: s.error, rows: s.rows, detail: s.detail, time: s.time, headers: s.headers, tabs: s.tabs }; })()`);
  const clickTab = async (tab) => { const r = await ev(`(() => { const b = document.querySelector('#stats-hotspots .st-tab[data-tab="${tab}"]'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; })()`); if (!r) throw new Error('no st-tab ' + tab); await mouseClick(r.x, r.y); await sleep(400); return readStats(); };
  await ev('window.__GAME_UI__.api.openStats(1)'); await sleep(900);
  st.tab1 = await readStats();
  for (const t of [2, 3, 4, 5]) st['tab' + t] = await clickTab(t);
  st.tab4After = await readStats();
  st.tabsSeen = [1, 2, 3, 4, 5].map((t) => st['tab' + t].tab);
  check('stats: opens on tab1, real clicks on hotspot tabs 2,3,4,5 switch correctly (tab values 1,2,3,4,5; loaded=true, 8 rows each)', st.tab1.open && st.tab1.loaded === true && st.tabsSeen.join(',') === '1,2,3,4,5' && [1, 2, 3, 4, 5].every((t) => st['tab' + t].rows.length === 8 && !st['tab' + t].error), { tabsSeen: st.tabsSeen, open: st.tab1.open, loaded: st.tab1.loaded, error: st.tab1.error });
  const tab4 = st.tab4.detail['4'];
  const pctCol = tab4.rows.map((r) => ({ k: r.k, text: r.cells[5], star: r.stars[5] }));
  check('stats tab4: research% (column 6) has NO star on any row; values unchanged — from real tab click', pctCol.every((x) => x.star === false) && pctCol.some((x) => x.text !== '—'), JSON.stringify(pctCol));
  report.measurements.stats = { tabsSeen: st.tabsSeen, pctCol, tab4Headers: tab4.headers, tab4Row0: tab4.rows[0] };
  await shot('smoke-stats-tab4.png');
  await ev('window.__GAME_UI__.api.closeStats()'); await sleep(200);

  // ============ I. minimap team1 exploration mask (mmFog default on; unchanged by C6) ============
  phaseMark('r25-minimap-fog');
  await goto(origin + '/', 'r25-minimap-fog'); await sleep(800);
  const fog = {};
  fog.state = await ev('window.__GAME_UI__.api.getMinimapState()');
  fog.diag = await ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { visibilityState: document.visibilityState, hidden: document.hidden, hasFocus: document.hasFocus(), renders: s.renders, frame: s.frame, ready: s.ready, lastFetchMs: s.lastFetchMs }; })()`);
  console.log('DIAG fog', JSON.stringify(fog.diag));
  fog.vis = (report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog' && /^\/api\/visibility/.test(r.url));
  fog.visUrls = [...new Set(fog.vis.map((r) => r.url))];
  check('minimap default: getMinimapState mmFog=true, policy=team1, no fetch errors, cacheSize>=5 (prefetch frame0..4), ≤96', fog.state.mmFog === true && fog.state.policy === 'team1' && fog.state.fetchErrors === 0 && !fog.state.lastError && fog.state.cacheSize >= 5 && fog.state.cacheSize <= 96 && fog.state.currentFrame === 0 && fog.state.currentCached === true, JSON.stringify(fog.state));
  { const team1 = fog.vis.filter((r) => /policy=team1$/.test(r.url)); const legacyUnion = fog.vis.filter((r) => /policy=union$/.test(r.url));
    fog.team1Boot = [...new Set(team1.map((r) => r.url))]; fog.legacyUnionBoot = legacyUnion.length;
    check('minimap default: mmFog prefetched /api/visibility?frame=0..4&policy=team1 (5 URLs) all HTTP 200', ['0', '1', '2', '3', '4'].every((f) => fog.team1Boot.includes('/api/visibility?frame=' + f + '&policy=team1')) && team1.every((r) => r.status === 200) && legacyUnion.every((r) => r.status === 200), { team1: fog.team1Boot, legacyUnionCount: legacyUnion.length }); }
  await api('seekFrame', 1500); await sleep(1200);
  fog.afterSeek = await ev('window.__GAME_UI__.api.getMinimapState()');
  fog.visAfter = [...new Set((report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog' && /^\/api\/visibility/.test(r.url) && /policy=team1$/.test(r.url)).map((r) => r.url))];
  check('minimap seek 1500: frame 1500..1504 visibility prefetched (policy=team1), currentCached=true, no fetch errors', fog.afterSeek.currentFrame === 1500 && fog.afterSeek.currentCached === true && ['1500', '1501', '1502', '1503', '1504'].every((f) => fog.visAfter.includes('/api/visibility?frame=' + f + '&policy=team1')) && fog.afterSeek.fetchErrors === 0, { afterSeek: fog.afterSeek });
  report.measurements.minimapFog = fog;
  phaseMark('r25-minimap-fog-off');
  await goto(origin + '/?mmfog=off', 'r25-minimap-fog-off'); await sleep(500);
  const fogOff = await ev('window.__GAME_UI__.api.getMinimapState()');
  const fogOffVisAll = (report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog-off' && /^\/api\/visibility/.test(r.url));
  const fogOffVis = fogOffVisAll.filter((r) => /policy=team1$/.test(r.url));
  const fogOffUnion = fogOffVisAll.filter((r) => /policy=union$/.test(r.url));
  check('?mmfog=off: getMinimapState mmFog=false, fetchErrors=0, zero policy=team1 /api/visibility requests in that phase', fogOff.mmFog === false && fogOff.fetchErrors === 0 && fogOffVis.length === 0 && fogOffUnion.every((r) => r.status === 200), { fogOff, team1: fogOffVis.length, legacyUnion: fogOffUnion.length });
  report.measurements.minimapFogOff = { state: fogOff, team1Requests: fogOffVis.length, legacyUnionRequests: fogOffUnion.length };

  // ============ J. R28 restore switches verified ONE BY ONE on the candidate ============
  phaseMark('r28-switch-baseline');
  const sw = {};
  await goto(origin + '/', 'r28-switch-baseline'); await sleep(500);
  await api('seekFrame', 1500); await sleep(800);
  sw.baseline = { right: await ev(RIGHT_DIGEST_JS), rt: await ev(RT_DIGEST_JS), oldsb: await ev('window.__OLDSB__'), statfit: await ev('window.__STATFIT__'), cls: await ev('document.documentElement.className') };
  await api('seekFrame', 5940); await sleep(300); await api('selectEntity', 2751); await sleep(800);
  sw.baseline.sel = await ev(SEL_DIGEST_JS);
  await api('clearSelection'); await sleep(100);
  await ev('window.__GAME_UI__.api.openStats(1)'); await sleep(900);
  sw.baseline.stats = await ev(STATS_DIGEST_JS);
  sw.baseline.statsState = await ev('(() => { const s = window.__GAME_UI__.api.getStatsState(); return { open: s.open, tab: s.tab, loaded: s.loaded, error: s.error }; })()');
  await ev('window.__GAME_UI__.api.closeStats()'); await sleep(150);
  check('baseline (no switches): __OLDSB__=false, __STATFIT__=false, no oldsb class; core removed pieces blank/absent; stats digest recorded', sw.baseline.oldsb === false && sw.baseline.statfit === false && !/\boldsb\b/.test(sw.baseline.cls) && sw.baseline.statsState.open === true && sw.baseline.statsState.loaded === true, JSON.stringify({ oldsb: sw.baseline.oldsb, statfit: sw.baseline.statfit, cls: sw.baseline.cls, right: sw.baseline.right, rt: sw.baseline.rt, sel: sw.baseline.sel, stats: sw.baseline.stats, statsState: sw.baseline.statsState }));

  // J1 — ?oldsb=1
  {
    phaseMark('switch-oldsb'); await goto(origin + '/?oldsb=1', 'switch-oldsb'); await sleep(500);
    await api('seekFrame', 1500); await sleep(800);
    const dom1 = await ev(`(() => { const sp = document.querySelector('#score-panel'); const sr = document.querySelector('#score-rows'); return { oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.className, scorePanelHidden: sp ? sp.hidden : null, scorePanelDisplay: sp ? getComputedStyle(sp).display : null, scorePanelRect: sp ? (() => { const r = sp.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })() : null, scoreRowsChildren: sr ? sr.childElementCount : null, ageBar: !!document.querySelector('#age-bar') }; })()`);
    const right = await ev(RIGHT_DIGEST_JS); const rt1 = await ev(RT_DIGEST_JS);
    sw.oldsbOn = { dom: dom1, right, rt: rt1 };
    check('?oldsb=1 ALONE: __OLDSB__=true, html.oldsb, #score-panel visible at 1564,685 356×214 with DOM rows, right-score canvas digest changes vs default (oldsb='+right.digest+' vs '+sw.baseline.right.digest+')', dom1.oldsb === true && dom1.statfit === false && /\boldsb\b/.test(dom1.cls) && dom1.scorePanelHidden === false && dom1.scorePanelDisplay !== 'none' && dom1.scoreRowsChildren > 0 && dom1.scorePanelRect && Math.abs(dom1.scorePanelRect.x - 1564) <= 1 && Math.abs(dom1.scorePanelRect.y - 685) <= 1 && right.digest !== sw.baseline.right.digest, JSON.stringify(sw.oldsbOn));
  }
  // J2 — ?rtfit=1
  {
    phaseMark('switch-rtfit'); await goto(origin + '/?rtfit=1', 'switch-rtfit'); await sleep(500);
    await api('seekFrame', 1500); await sleep(800);
    const dom2 = await ev(`(() => ({ oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.className }))()`);
    const rt2 = await ev(RT_DIGEST_JS); const right2 = await ev(RIGHT_DIGEST_JS);
    sw.rtfitOn = { dom: dom2, rt: rt2, right: right2, equalsBase: bc.digestRt ? rt2.digest === bc.digestRt.digest : null, base: bc.digestRt };
    check('?rtfit=1 ALONE: record-table canvas digest changes vs candidate default (rtfit='+rt2.digest+' vs '+sw.baseline.rt.digest+'); equals base R28-C5 fitted draw: '+(bc.digestRt && rt2.digest === bc.digestRt.digest), dom2.oldsb === false && dom2.statfit === false && rt2.digest !== sw.baseline.rt.digest && rt2.nonEmptyPx > 0, JSON.stringify(sw.rtfitOn));
  }
  // J3 — ?selcard=1
  {
    phaseMark('switch-selcard'); await goto(origin + '/?selcard=1', 'switch-selcard'); await sleep(500);
    await api('seekFrame', 5940); await sleep(300); const sel3 = await api('selectEntity', 2751); await sleep(800);
    const selD = await ev(SEL_DIGEST_JS);
    const dom3 = await ev(`(() => ({ oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.className, selectedId: window.__GAME_UI__.api.getState().selectedId, record: { selectionVisible: window.__GAME_UI__.api.getRecordTable().selectionVisible, visible: window.__GAME_UI__.api.getRecordTable().visible } }))()`);
    sw.selcardOn = { dom: dom3, sel: selD, equalsBase: bc.digestSel ? selD.digest === bc.digestSel.digest : null, base: bc.digestSel };
    check('?selcard=1 ALONE: selecting entity 2751 at frame 5940 draws the fitted selection card (digest '+selD.digest+' nonEmpty='+selD.nonEmptyPx+' vs default '+sw.baseline.sel.digest+' nonEmpty='+sw.baseline.sel.nonEmptyPx+'); equals base R28-C5 card: '+(bc.digestSel && selD.digest === bc.digestSel.digest), dom3.oldsb === false && dom3.statfit === false && dom3.selectedId === 2751 && selD.nonEmptyPx > 0 && selD.digest !== sw.baseline.sel.digest, JSON.stringify(sw.selcardOn));
    await ev('window.__GAME_UI__.api.clearSelection()'); await sleep(100);
  }
  // J4 — ?statfit=1
  {
    phaseMark('switch-statfit'); await goto(origin + '/?statfit=1', 'switch-statfit'); await sleep(500);
    const dom4 = await ev('(() => ({ oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.className }))()');
    await ev('window.__GAME_UI__.api.openStats(1)'); await sleep(900);
    const stats4 = await ev(STATS_DIGEST_JS);
    const st4 = await ev('(() => { const s = window.__GAME_UI__.api.getStatsState(); return { open: s.open, tab: s.tab, loaded: s.loaded, error: s.error, drawMs: s.drawMs }; })()');
    await ev('window.__GAME_UI__.api.closeStats()'); await sleep(150);
    sw.statfitOn = { dom: dom4, stats: stats4, statsState: st4 };
    check('?statfit=1 ALONE: __STATFIT__=true, stats canvas digest changes vs default (statfit='+stats4+' vs '+sw.baseline.stats+'), stats tab1 loaded', dom4.statfit === true && dom4.oldsb === false && st4.open === true && st4.loaded === true && stats4 !== sw.baseline.stats, JSON.stringify(sw.statfitOn));
  }
  // J5 — all four together (composition sanity)
  {
    phaseMark('switch-all'); await goto(origin + '/?oldsb=1&rtfit=1&selcard=1&statfit=1', 'switch-all'); await sleep(500);
    await api('seekFrame', 1500); await sleep(800);
    const all = { dom: await ev('(() => ({ oldsb: window.__OLDSB__, statfit: window.__STATFIT__, cls: document.documentElement.className, scorePanelHidden: !!(document.querySelector(\'#score-panel\') && document.querySelector(\'#score-panel\').hidden), scoreRows: (document.querySelector(\'#score-rows\') || {}).childElementCount }))()'), right: await ev(RIGHT_DIGEST_JS), rt: await ev(RT_DIGEST_JS) };
    await api('seekFrame', 5940); await sleep(300); await api('selectEntity', 2751); await sleep(800); all.sel = await ev(SEL_DIGEST_JS); await ev('window.__GAME_UI__.api.clearSelection()');
    await ev('window.__GAME_UI__.api.openStats(1)'); await sleep(900); all.stats = await ev(STATS_DIGEST_JS); await ev('window.__GAME_UI__.api.closeStats()');
    sw.allOn = all;
    const allRtBase = bc.digestRt, allSelBase = bc.digestSel, allRightBase = bc.digestRight;
    check('?oldsb=1&rtfit=1&selcard=1&statfit=1 combined: flags + outputs equal the R28-C5 BASE digests (all four switches = pre-C6 default rendering): right=' + all.right.digest + ' rt=' + all.rt.digest + ' sel=' + all.sel.digest + ' stats=' + all.stats.digest, all.dom.oldsb === true && all.dom.statfit === true && all.dom.scorePanelHidden === false && all.dom.scoreRows > 0 && allRightBase && all.right.digest === allRightBase.digest && allRtBase && all.rt.digest === allRtBase.digest && allSelBase && all.sel.digest === allSelBase.digest && all.stats.digest === sw.statfitOn.stats.digest, JSON.stringify({ dom: all.dom, rightEqBase: allRightBase && all.right.digest === allRightBase.digest, rtEqBase: allRtBase && all.rt.digest === allRtBase.digest, selEqBase: allSelBase && all.sel.digest === allSelBase.digest, statsEqStatfit: all.stats.digest === sw.statfitOn.stats.digest, note: 'oldsb/selcard ALONE differ from combined because STATFIT controls stText glyph gain/gamma globally (scoreboard & sel-card text) — pre-existing base behaviour, not a C6 regression' }));
    sw.allOnComparison = { rightEqBase: allRightBase && all.right.digest === allRightBase.digest, rtEqBase: allRtBase && all.rt.digest === allRtBase.digest, selEqBase: allSelBase && all.sel.digest === allSelBase.digest, statsEqStatfit: all.stats.digest === sw.statfitOn.stats.digest, rightVsOldsbAlone: all.right.digest === sw.oldsbOn.right.digest, selVsSelcardAlone: all.sel.digest === sw.selcardOn.sel.digest };
  }
  report.measurements.switches = sw;


  // ============ final tallies ============
  const known404 = (e) => /\/ui-afri\/civ\/incas\.png$/.test(e.url || '');
  const logReal = report.logErrors.filter((e) => !known404(e));
  check('whole run: no runtime exceptions / console.error; the only Log error entries are the pre-existing incas.png 404 (known base asset gap, same on base)', report.exceptions.length === 0 && report.consoleErrors.length === 0 && logReal.length === 0, { exceptions: report.exceptions.length, consoleErrors: report.consoleErrors.slice(0, 3), otherLogErrors: logReal.slice(0, 3), incas404LogEntries: report.logErrors.length - logReal.length });
  const fAll = report.network.failures || []; const ncAll = fAll.filter((f) => !f.canceled);
  report.measurements.networkAll = { total: fAll.length, canceled: fAll.length - ncAll.length, nonCanceled: ncAll.length, byPhase: fAll.reduce((a, f) => { const k = f.phase + '|' + f.errorText + '|' + (f.canceled ? 'canceled' : 'ACTIVE'); a[k] = (a[k] || 0) + 1; return a; }, {}), nonCanceledSamples: ncAll.slice(0, 20), byUrl: fAll.reduce((a, f) => { const u = f.url.split('?')[0]; const k = u + '|' + f.errorText + '|' + (f.canceled ? 'canceled' : 'ACTIVE'); a[k] = (a[k] || 0) + 1; return a; }, {}) };
  check('whole run: every network failure classified; non-canceled failures = 0 (any active failure is reported, not hidden)', ncAll.length === 0, report.measurements.networkAll);
  report.measurements.httpErrors = report.httpErrors;
  report.measurements.responsesTotal = (report.network.responses || []).length;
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
  fs.writeFileSync(path.join(WORK, 'results', 'r28-smoke.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'logs', 'r28-smoke-server.log'), serverLog);
  console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
  process.exit(report.ok ? 0 : 1);
}
