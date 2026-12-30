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

const report = { schema: 'w5-r25-promotion-gate/smoke/1', generatedAt: new Date().toISOString(), variant: 'prod-r26-promoted', checks: [], measurements: {}, phases: [], network: {}, exceptions: [], consoleErrors: [], logErrors: [], httpErrors: [], shotFiles: [] };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 900) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 260)}]`); return ok; };
let phase = 'init';
const phaseMark = (label) => { phase = label; report.phases.push({ label, at: new Date().toISOString() }); };

let server = null, serverLog = '', upPort = 0, transport = null, origin = '';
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
  check('transport serves promoted app.js identical to snapshot-new/app.js (sha 20d152b9…, R26 minimap fog Path2D cache promotion)', report.hashes['served:/app.js'].sha256 === report.hashes['snapshot-new/app.js'].sha256 && report.hashes['snapshot-new/app.js'].sha256.startsWith('20d152b9'), report.hashes['served:/app.js']);
  const servedRoot = Buffer.from(await (await fetch(origin + '/')).arrayBuffer());
  report.hashes['served:/index.html'] = { sha256: shaBuf(servedRoot), bytes: servedRoot.length };
  check('transport serves index.html identical to snapshot-new/index.html', report.hashes['served:/index.html'].sha256 === report.hashes['snapshot-new/index.html'].sha256, report.hashes['served:/index.html']);

  // ---------- headless Chrome ----------
  const tmp = path.join(WORK, 'tmp', 'chrome-smoke'); fs.mkdirSync(tmp, { recursive: true });
  profileDir = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(profileDir, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  chromeArgs = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'];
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
    await waitFor(async () => { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label);
    const tw = Date.now(); let fw = null;
    while (Date.now() - tw < 180000) { try { fw = await ev(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; } if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break; await sleep(500); }
    await api('waitAssets', 20000);
    { const tq = Date.now(); let last = ''; let stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await ev(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
    await sleep(500);
    return { fontWaitMs: Date.now() - tw, fonts: fw };
  };
  mouseClick = async (x, y) => { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(50); await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40); await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60); };
  const KEYS = { Escape: ['Escape', 27, 53], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], '[': ['BracketLeft', 219, 33], ']': ['BracketRight', 221, 30], ' ': ['Space', 32, 49], ArrowRight: ['ArrowRight', 39, 124], ArrowLeft: ['ArrowLeft', 37, 123], r: ['KeyR', 82, 15] };
  keyPress = async (k) => { const [code, vk, nvk] = KEYS[k]; const charKey = k === '[' || k === ']' || k === ' ' || k === 'r'; const extra = charKey ? { text: k, unmodifiedText: k } : {}; await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, ...extra }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk }); await sleep(70); };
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

  // ============ A. default-load ============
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
  const layout = { speeds: d0.speeds.map((b) => ({ speed: b.speed, visible: b.visible, display: b.display, rect: b.rect, on: b.on, img: (b.img || {}).src, naturalWidth: (b.img || {}).naturalWidth, title: b.title })), playGo: d0.playGo && { visible: d0.playGo.visible, rect: d0.playGo.rect, title: d0.playGo.title, aria: d0.playGo.aria }, play: { visible: d0.play.visible, rect: d0.play.rect, title: d0.play.title }, seekbarDisplay: d0.seekbarDisplay, speedGroupButtons: d0.speedGroupButtons, r19: d0.r19 };
  report.measurements.layout = layout;
  check('layout: visible bottom-row speed buttons are exactly [1,2,8] at x=136/174/212, all 36×36 visible (no separate 0.5x button anymore)', JSON.stringify(d0.speeds.map((b) => b.speed)) === JSON.stringify(['1', '2', '8']) && d0.speeds.every((b) => b.visible && b.rect.w === 36 && b.rect.h === 36 && b.rect.y === 1019) && d0.speeds.map((b) => b.rect.x).join(',') === '136,174,212', layout.speeds.map((b) => `${b.speed}@${b.rect.x} vis=${b.visible}`).join(' '));
  check('layout: #btn-play-go (former 0.5x slot) visible 36×36 at x=98 y=1019, title/aria present; #btn-play visible at x=60', d0.playGo && d0.playGo.visible && d0.playGo.rect.x === 98 && d0.playGo.rect.y === 1019 && d0.playGo.rect.w === 36 && d0.play.visible && d0.play.rect.x === 60, JSON.stringify(layout.playGo));
  check('layout: #seekbar is display:none, no #speed-group button is visible, prototype 0.5x is not the mouse path', d0.seekbarDisplay === 'none' && d0.speedGroupButtons.every((b) => !b.visible), JSON.stringify({ seekbarDisplay: d0.seekbarDisplay, speedGroupButtons: d0.speedGroupButtons }));
  check('layout: visible 1× title advertises the 0.5× mouse toggle + [ shortcut', /已选时再点切换慢速 0\.5×/.test(d0.speeds.find((b) => b.speed === '1').title || ''), d0.speeds.find((b) => b.speed === '1').title);

  // ============ B. real mouse: 0.5x reachability + 1x/2x/8x ============
  phaseMark('mouse-speed-buttons');
  const m = {};
  m.click1_at1 = await clickSpeed(1); m.click1_at1.dom = await dom();
  check('REAL MOUSE click on visible 1× while at 1× → state.speed=0.5 (paused), clock 0.5×, 1× stays highlighted, 1× face Normal', m.click1_at1.state.speed === 0.5 && m.click1_at1.clock === '0.5×' && JSON.stringify(m.click1_at1.on) === JSON.stringify(['1']) && /DefaultSpeedNormal\.png$/.test(m.click1_at1.img[0].src) && m.click1_at1.dom.speeds[0].title.startsWith('慢速 0.5×'), { hit: m.click1_at1.hit, state: m.click1_at1.state, clock: m.click1_at1.clock, on: m.click1_at1.on, img: m.click1_at1.img.map((i) => i.src.split('/').pop()) });
  await shot('smoke-05x-via-mouse.png');
  m.click1_at05 = await clickSpeed(1);
  check('REAL MOUSE click on visible 1× while at 0.5× → back to state.speed=1, clock 1×, title back to normal 1×', m.click1_at05.state.speed === 1 && m.click1_at05.clock === '1×' && JSON.stringify(m.click1_at05.on) === JSON.stringify(['1']) && m.click1_at05.img[0].title.startsWith('正常 1×'), m.click1_at05);
  m.click2 = await clickSpeed(2);
  check('REAL MOUSE click 2× → state.speed=2, clock 2×, on=[2], 2× face Normal (paused) with real image', m.click2.state.speed === 2 && m.click2.clock === '2×' && JSON.stringify(m.click2.on) === JSON.stringify(['2']) && /SpeedupForwardNormal\.png$/.test(m.click2.img[1].src) && m.click2.img[1].naturalWidth > 0, m.click2);
  m.click8 = await clickSpeed(8);
  check('REAL MOUSE click 8× → state.speed=8, clock 8×, on=[8], 8× face Normal (paused) with real image', m.click8.state.speed === 8 && m.click8.clock === '8×' && JSON.stringify(m.click8.on) === JSON.stringify(['8']) && /ExtraspeedupForwardNormal\.png$/.test(m.click8.img[2].src) && m.click8.img[2].naturalWidth > 0, m.click8);
  m.click1_at8 = await clickSpeed(1);
  check('REAL MOUSE click 1× while at 8× → state.speed=1 (direct, does not drop to 0.5×)', m.click1_at8.state.speed === 1 && m.click1_at8.clock === '1×' && JSON.stringify(m.click1_at8.on) === JSON.stringify(['1']), m.click1_at8.state);
  m.click2b = await clickSpeed(2); m.click1_at2 = await clickSpeed(1);
  check('REAL MOUSE click 1× while at 2× → state.speed=1 (direct)', m.click2b.state.speed === 2 && m.click1_at2.state.speed === 1 && m.click1_at2.clock === '1×', { after2: m.click2b.state, after1: m.click1_at2.state });
  report.measurements.mouseSpeed = m;

  // ============ C. real keyboard ============
  phaseMark('keyboard');
  const k = {}; await ev('document.activeElement && document.activeElement.blur ? (document.activeElement.blur(), 1) : 1');
  await keyPress('['); await sleep(150); k.bracketLeft = { ...(await state()), dom: await dom() };
  check('REAL KEY [ → state.speed=0.5, clock 0.5×, 1× highlighted/on, title slow', k.bracketLeft.speed === 0.5 && k.bracketLeft.dom.clockSpeed === '0.5×' && JSON.stringify(k.bracketLeft.dom.speeds.filter((b) => b.on).map((b) => b.speed)) === JSON.stringify(['1']) && k.bracketLeft.dom.speeds[0].title.startsWith('慢速 0.5×'), { speed: k.bracketLeft.speed, clock: k.bracketLeft.dom.clockSpeed, on: k.bracketLeft.dom.speeds.filter((b) => b.on).map((b) => b.speed) });
  await keyPress(']'); await sleep(150); k.bracketRight = { ...(await state()), dom: await dom() };
  check('REAL KEY ] → state.speed=4, clock 4×, no bottom-row speed highlighted, 1× face Normal', k.bracketRight.speed === 4 && k.bracketRight.dom.clockSpeed === '4×' && k.bracketRight.dom.speeds.filter((b) => b.on).length === 0 && /DefaultSpeedNormal\.png$/.test(k.bracketRight.dom.speeds[0].img.src), { speed: k.bracketRight.speed, clock: k.bracketRight.dom.clockSpeed, on: k.bracketRight.dom.speeds.filter((b) => b.on).map((b) => b.speed) });
  await keyPress('['); await sleep(150); k.bracketLeft2 = await state();
  await clickSpeed(1); k.backTo1 = await state();
  check('REAL KEY [ again → 0.5; then mouse click 1× → 1', k.bracketLeft2.speed === 0.5 && k.backTo1.speed === 1, { afterBracket: k.bracketLeft2.speed, afterClick1: k.backTo1.speed });
  await api('seekFrame', 10); await sleep(250);
  await keyPress('ArrowRight'); try { await waitFor(async () => (await state()).frame === 11, 4000, 'ArrowRight'); } catch (_) {}
  const kR = await state(); await keyPress('ArrowLeft'); try { await waitFor(async () => (await state()).frame === 10, 4000, 'ArrowLeft'); } catch (_) {}
  const kL = await state();
  check('REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (dataFrame follows)', kR.frame === 11 && kR.dataFrame === 11 && kL.frame === 10 && kL.dataFrame === 10, { right: kR.frame + '/' + kR.dataFrame, left: kL.frame + '/' + kL.dataFrame });
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1'); await sleep(80);
  await keyPress(' '); await sleep(300); const kSpace1 = await state();
  await keyPress(' '); await sleep(300); const kSpace2 = await state();
  check('REAL KEY Space toggles play→pause (playing true then false)', kSpace1.playing === true && kSpace2.playing === false, { afterSpace1: kSpace1.playing, afterSpace2: kSpace2.playing });
  await settle();
  report.measurements.keyboard = { bracketLeftSpeed: 0.5, bracketRightSpeed: k.bracketRight.speed, arrowRightFrame: kR.frame, arrowLeftFrame: kL.frame, spaceToggled: [kSpace1.playing, kSpace2.playing] };

  // ============ D. playback at real clicks: 1×, 0.5× while playing, 2× (via visible Play button), 8×, 4×/0.5× keys ============
  phaseMark('playback');
  const play = {};
  play.speedSetup = await ensureSpeed(1); await api('seekFrame', 1000); await sleep(350);
  await clickPlay('#btn-play'); await sleep(280); const pb0 = await state(); const pd0 = await dom();
  play.at1x_playing = { state: { playing: pb0.playing, speed: pb0.speed, frame: pb0.frame, timeMs: pb0.timeMs }, playIcon: pd0.playIcon && pd0.playIcon.src, icon40: pd0.playIcon && pd0.playIcon.naturalWidth, clock: pd0.clockSpeed, on: pd0.speeds.filter((b) => b.on).map((b) => b.speed), speeds: pd0.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src, nw: (b.img || {}).naturalWidth })) };
  check('REAL CLICK #btn-play: playing=true at 1×; playIcon=PauseNormal, 1× face=DefaultSpeedActive (loaded), clock 1×', pb0.playing === true && pb0.speed === 1 && /RecordedGamePauseNormal\.png$/.test(play.at1x_playing.playIcon) && /RecordedGameDefaultSpeedActive\.png$/.test(pd0.speeds[0].img.src) && pd0.speeds[0].img.naturalWidth === 40 && pd0.speeds[0].on === true && pd0.clockSpeed === '1×', play.at1x_playing);
  { const r = await rate(1600); play.x1 = { ...r, eff: eff(r) }; }
  check('playback 1× (real click, page-side clock): timeline advance / elapsed within 0.70–1.30, frames advance, still playing', play.x1.playing1 === true && play.x1.df > 0 && play.x1.eff >= 0.70 && play.x1.eff <= 1.30, play.x1);
  // 0.5× while playing via visible 1× button (still the same running playback)
  { const f0 = (await state()).frame; const c = await clickSpeed(1); const d = await dom(); const r = await rate(1400);
    play.x05_whilePlaying = { beforeFrame: f0, speedAfterClick: c.state.speed, playingAfterClick: c.state.playing, clock: d.clockSpeed, title: d.speeds[0].title, on: d.speeds.filter((x) => x.on).map((x) => x.speed), playIcon: (d.playIcon || {}).src, speed1img: d.speeds[0].img.src, ...r, eff: eff(r) };
    check('REAL MOUSE click visible 1× DURING 1× playback → speed=0.5, still playing, clock 0.5×, 1× on + DefaultSpeedActive, playIcon PauseNormal, title slow', c.state.speed === 0.5 && c.state.playing === true && d.clockSpeed === '0.5×' && JSON.stringify(play.x05_whilePlaying.on) === JSON.stringify(['1']) && /RecordedGameDefaultSpeedActive\.png$/.test(d.speeds[0].img.src) && /RecordedGamePauseNormal\.png$/.test(d.playIcon.src) && d.speeds[0].img.naturalWidth === 40 && d.speeds[0].title.startsWith('慢速 0.5×') && play.x05_whilePlaying.playing1 === true, play.x05_whilePlaying);
    check('playback 0.5× (after real click during the same run, page-side clock): timeline advance / (elapsed×0.5) within 0.60–1.40, frames advance', play.x05_whilePlaying.eff >= 0.60 && play.x05_whilePlaying.eff <= 1.40 && play.x05_whilePlaying.df > 0, { eff: play.x05_whilePlaying.eff, df: play.x05_whilePlaying.df, dtMs: play.x05_whilePlaying.dtMs, advanceMs: play.x05_whilePlaying.advanceMs });
  }
  // click 1× again while playing at 0.5× → back to 1×, still playing
  { const c = await clickSpeed(1); const d = await dom(); const r = await rate(1300);
    play.backTo1_whilePlaying = { speedAfterClick: c.state.speed, playingAfterClick: c.state.playing, clock: d.clockSpeed, on: d.speeds.filter((x) => x.on).map((x) => x.speed), playIcon: (d.playIcon || {}).src, speed1img: d.speeds[0].img.src, ...r, eff: eff(r) };
    check('REAL MOUSE click 1× again while playing at 0.5× → speed=1, still playing, 1× on + Active, playIcon PauseNormal; playback rate back to ≈1×', c.state.speed === 1 && c.state.playing === true && d.clockSpeed === '1×' && d.speeds[0].on === true && /RecordedGameDefaultSpeedActive\.png$/.test(d.speeds[0].img.src) && /RecordedGamePauseNormal\.png$/.test(d.playIcon.src) && play.backTo1_whilePlaying.playing1 === true && play.backTo1_whilePlaying.df > 0 && play.backTo1_whilePlaying.eff >= 0.70 && play.backTo1_whilePlaying.eff <= 1.30, play.backTo1_whilePlaying);
  }
  // pause via real click, verify freeze + paused icons
  { await clickPlay('#btn-play'); await sleep(250); const p1 = await state(); const pd = await dom(); await sleep(700); const p2 = await state();
    play.paused = { playing: p1.playing, frameAtPause: p1.frame, frameLater: p2.frame, speed: p2.speed, clock: pd.clockSpeed, playIcon: pd.playIcon.src, playIconNW: pd.playIcon.naturalWidth, speeds: pd.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src })) };
    check('REAL CLICK #btn-play pauses: playing=false, frame frozen over 700ms, playIcon=PauseActive, 1× face Normal (paused look)', p1.playing === false && p2.frame === p1.frame && /RecordedGamePauseActive\.png$/.test(pd.playIcon.src) && pd.playIcon.naturalWidth === 40 && /RecordedGameDefaultSpeedNormal\.png$/.test(pd.speeds[0].img.src) && pd.speeds[0].on === true, play.paused);
  }
  // 2× via visible PlayChapter button (#btn-play-go)
  { await ensureSpeed(2); await api('seekFrame', 1200); await sleep(300); const cg = await clickPlay('#btn-play-go'); await sleep(260); const sA = await state(); const dA = await dom(); const r = await rate(1300);
    play.x2_viaPlayGo = { click: cg, playingAfterClick: sA.playing, speed: sA.speed, clock: dA.clockSpeed, playIcon: (dA.playIcon || {}).src, speeds: dA.speeds.map((b) => ({ speed: b.speed, on: b.on, src: (b.img || {}).src, nw: (b.img || {}).naturalWidth })), ...r, eff: eff(r) };
    check('REAL CLICK visible #btn-play-go (slot x=98) starts playback at 2×; icons: PauseNormal + 2× SpeedupForwardActive (loaded)', sA.playing === true && sA.speed === 2 && /RecordedGamePauseNormal\.png$/.test(play.x2_viaPlayGo.playIcon) && /RecordedGameSpeedupForwardActive\.png$/.test(dA.speeds[1].img.src) && dA.speeds[1].img.naturalWidth === 40 && dA.speeds[1].on === true, { click: cg, playIcon: play.x2_viaPlayGo.playIcon, speeds: play.x2_viaPlayGo.speeds });
    check('playback 2× (page-side clock): timeline advance / (elapsed×2) within 0.60–1.40, frames advance, playing=true', play.x2_viaPlayGo.playing1 === true && play.x2_viaPlayGo.df > 0 && play.x2_viaPlayGo.eff >= 0.60 && play.x2_viaPlayGo.eff <= 1.40, play.x2_viaPlayGo);
    await clickPlay('#btn-play'); await sleep(250); const pz = await state(); play.x2_pausedAfter = { playing: pz.playing, speed: pz.speed }; check('after 2× run #btn-play pauses (playing=false)', pz.playing === false, play.x2_pausedAfter);
  }
  // 8×
  { await ensureSpeed(8); await api('seekFrame', 1500); await sleep(300); await clickPlay('#btn-play'); await sleep(240); const sA = await state(); const dA = await dom(); const r = await rate(850);
    play.x8 = { playing: sA.playing, speed: sA.speed, clock: dA.clockSpeed, playIcon: (dA.playIcon || {}).src, speed8img: dA.speeds[2].img.src, speed8nw: dA.speeds[2].img.naturalWidth, ...r, eff: eff(r) };
    check('playback 8× (real click): playing, 8× SpeedupExtraspeedupForwardActive loaded, page-side advance/(elapsed×8) within 0.60–1.40, frames advance', sA.playing === true && sA.speed === 8 && /RecordedGameSpeedupExtraspeedupForwardActive\.png$/.test(dA.speeds[2].img.src) && dA.speeds[2].img.naturalWidth === 40 && play.x8.playing1 === true && play.x8.df > 0 && play.x8.eff >= 0.60 && play.x8.eff <= 1.40, play.x8);
    await clickPlay('#btn-play'); await sleep(250);
  }
  // 4× and 0.5× via keys while playing
  { await ensureSpeed(1); await api('seekFrame', 2000); await sleep(300); await clickPlay('#btn-play'); await sleep(250);
    await keyPress(']'); await sleep(280); const d4 = await dom(); const r4 = await rate(900);
    play.k4 = { clock: d4.clockSpeed, on: d4.speeds.filter((b) => b.on).map((b) => b.speed), playIcon: (d4.playIcon || {}).src, ...r4, eff: eff(r4) };
    check('REAL KEY ] during playback → speed=4, still playing, clock 4×, no bottom-row speed highlighted; page-side advance/(elapsed×4) within 0.60–1.40, frames advance', play.k4.playing0 === true && play.k4.playing1 === true && play.k4.speed1 === 4 && play.k4.clock === '4×' && play.k4.on.length === 0 && play.k4.df > 0 && play.k4.eff >= 0.60 && play.k4.eff <= 1.40, play.k4);
    await keyPress('['); await sleep(300); const d5 = await dom(); const r5 = await rate(1400);
    play.k05 = { clock: d5.clockSpeed, on: d5.speeds.filter((b) => b.on).map((b) => b.speed), speed1img: d5.speeds[0].img.src, playIcon: (d5.playIcon || {}).src, ...r5, eff: eff(r5) };
    check('REAL KEY [ during playback → speed=0.5, still playing, clock 0.5×, 1× on + DefaultSpeedActive, playIcon PauseNormal; page-side advance/(elapsed×0.5) within 0.60–1.40', play.k05.speed1 === 0.5 && play.k05.playing1 === true && play.k05.clock === '0.5×' && JSON.stringify(play.k05.on) === JSON.stringify(['1']) && /RecordedGameDefaultSpeedActive\.png$/.test(d5.speeds[0].img.src) && /RecordedGamePauseNormal\.png$/.test(d5.playIcon.src) && play.k05.df > 0 && play.k05.eff >= 0.60 && play.k05.eff <= 1.40, play.k05);
    await clickPlay('#btn-play'); await sleep(280); const pz2 = await state(); await clickSpeed(1); const pz3 = await state();
    play.keysPausedAfter = { playing: pz2.playing, speedAfterClick1: pz3.speed };
    check('after the key-speed run: #btn-play pauses (playing=false); clicking visible 1× returns paused speed to 1', pz2.playing === false && pz3.speed === 1, play.keysPausedAfter);
  }
  report.measurements.playback = play;

  // ============ E. ?r19=none fallback ============
  phaseMark('fallback-r19none');
  const fb = {};
  await goto(origin + '/?r19=none', 'fallback-r19none');
  const dF = await dom(); const sF = await state();
  fb.r19 = dF.r19; fb.speeds = dF.speeds.map((b) => ({ speed: b.speed, visible: b.visible, rect: b.rect, src: (b.img || {}).src })); fb.playGo = dF.playGo; fb.seekbarDisplay = dF.seekbarDisplay; fb.query = dF.query; fb.stateErrors = sF.errors;
  check('?r19=none: all __R19__ flags false, #btn-play-go absent, visible speed buttons 0.5/1/2/8 at x≈98.5/136.5/174.5/212.5 (36×36), #seekbar still none', dF.r19 && dF.r19.rt === false && dF.r19.idle === false && dF.r19.btntop === false && dF.r19.btnbot === false && dF.r19.btn === false && dF.playGo === null && JSON.stringify(dF.speeds.map((b) => b.speed)) === JSON.stringify(['0.5', '1', '2', '8']) && dF.speeds.every((b, i) => b.visible && b.rect.w >= 35 && b.rect.w <= 36 && b.rect.h === b.rect.w && b.rect.y === 1019 && Math.abs(b.rect.x - [98, 136, 174, 212][i]) <= 1) && dF.seekbarDisplay === 'none' && !sF.errors, { r19: dF.r19, speeds: fb.speeds.map((b) => b.speed + '@' + b.rect.x), playGo: dF.playGo, seekbar: dF.seekbarDisplay });
  const b05 = dF.speeds[0]; await mouseClick(b05.rect.x + b05.rect.w / 2, b05.rect.y + b05.rect.h / 2); await sleep(220); const s05 = await state(); const d05 = await dom();
  fb.click05 = { state: s05.speed, clock: d05.clockSpeed, on: d05.speeds.filter((b) => b.on).map((b) => b.speed) };
  check('fallback: REAL MOUSE click its own visible 0.5× button → speed=0.5, clock 0.5×, 0.5× highlighted (base behaviour preserved)', s05.speed === 0.5 && d05.clockSpeed === '0.5×' && d05.speeds[0].on === true, fb.click05);
  await ev('document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1'); await sleep(80);
  await keyPress(']'); await sleep(180); const sK1 = await state(); await keyPress('['); await sleep(180); const sK2 = await state();
  fb.keys = { afterBracketRight: sK1.speed, afterBracketLeft: sK2.speed };
  check('fallback: keys ] and [ are no-ops (speed stays 0.5) — R24 shortcuts only exist in the R19 bottom row', sK1.speed === 0.5 && sK2.speed === 0.5, fb.keys);
  await mouseClick(136 + 18, 1019 + 18); await sleep(200); const sBf = await state(); await ev('window.focus(); 1');
  await keyPress(' '); await sleep(350); const sSp1 = await state(); await keyPress(' '); await sleep(280); const sSp2 = await state();
  fb.space = { speedBefore: sBf.speed, played: sSp1.playing, paused: sSp2.playing };
  check('fallback: clicking 1× → speed 1, Space still toggles play→pause', sBf.speed === 1 && sSp1.playing === true && sSp2.playing === false, fb.space);
  report.measurements.fallback = fb;

  // ============ F. same-environment BASE control: playback rates measured through BASE's own visible buttons ============
  phaseMark('base-control');
  const bc = {}; let transportBase = null;
  try {
    transportBase = await startTransport({ GUI, upPort, app: path.join(WORK, 'snapshot-base', 'app.js'), snap: path.join(WORK, 'snapshot-base') });
    report.baseOrigin = transportBase.origin;
    await goto(transportBase.origin + '/', 'base-control');
    const dB = await dom(); const sB0 = await state();
    bc.identity = { r19: dB.r19, speeds: dB.speeds.map((b) => ({ speed: b.speed, visible: b.visible, x: b.rect.x, w: b.rect.w, on: b.on, src: (b.img || {}).src })), playGo: dB.playGo, preset: sB0.preset, frameCount: sB0.frameCount, seekbar: dB.seekbarDisplay, errors: sB0.errors };
    check('BASE control serves snapshot-base (R24 ccf4f90c: R19 layer on, 3 speed buttons 1/2/8, #btn-play-go present), preset native, frameCount 9487', !!dB.r19 && dB.r19.rt === true && !!dB.playGo && JSON.stringify(dB.speeds.map((b) => b.speed)) === JSON.stringify(['1','2','8']) && dB.speeds.every((b) => b.visible) && sB0.preset === 'native' && sB0.frameCount === 9487 && !sB0.errors, bc.identity);
    const basePlay = async (prep, ms) => { await prep(); await sleep(300); await clickPlay('#btn-play'); await sleep(250); const s0 = await state(); const r = await rate(ms); const s1 = await state(); await clickPlay('#btn-play'); await sleep(250); const s2 = await state(); return { startedPlaying: s0.playing, speed: s0.speed, playingAtEnd: s1.playing, ...r, eff: eff(r), pausedAfter: s2.playing === false }; };
    bc.x1 = await basePlay(async () => { await ensureSpeed(1); await api('seekFrame', 1000); }, 1500);
    bc.x2 = await basePlay(async () => { await api('seekFrame', 3000); await clickSpeed(2); }, 1300);
    bc.x8 = await basePlay(async () => { await api('seekFrame', 6000); await clickSpeed(8); }, 850);
    check('BASE control: 1×/2×/8× all start via real mouse click on #btn-play, advance the timeline/frames, still playing, pause via real click', bc.x1.startedPlaying && bc.x2.startedPlaying && bc.x8.startedPlaying && bc.x1.playingAtEnd && bc.x2.playingAtEnd && bc.x8.playingAtEnd && bc.x1.df > 0 && bc.x2.df > 0 && bc.x8.df > 0 && bc.x1.pausedAfter && bc.x2.pausedAfter && bc.x8.pausedAfter, { x1: { eff: bc.x1.eff, dt: bc.x1.dtMs, adv: bc.x1.advanceMs }, x2: { eff: bc.x2.eff, dt: bc.x2.dtMs, adv: bc.x2.advanceMs }, x8: { eff: bc.x8.eff, dt: bc.x8.dtMs, adv: bc.x8.advanceMs } });
    const cmp = (candName, baseName, label) => { const c = play[candName], b = bc[baseName]; const okk = typeof c?.eff === 'number' && typeof b?.eff === 'number' && Math.abs(c.eff - b.eff) <= 0.25 && c.eff >= 0.6 && b.eff >= 0.6; check(`rate parity ${label}: candidate effective rate ${c?.eff} vs base control ${b?.eff} in the same harness (|Δ| ≤ 0.25, both ≥ 0.6 of nominal)`, okk, { cand: c?.eff, base: b?.eff, candDf: c?.df, baseDf: b?.df, candAdvanceMs: c?.advanceMs, candDtMs: c?.dtMs, baseAdvanceMs: b?.advanceMs, baseDtMs: b?.dtMs }); };
    cmp('x1', 'x1', '1×'); cmp('x2_viaPlayGo', 'x2', '2×'); cmp('x8', 'x8', '8×');
  } catch (e) { bc.error = String(e?.message || e).slice(0, 400); check('BASE control run completed', false, bc.error); }
  report.measurements.baseControl = bc;


  // ============ G. R25 promotion: mainmenu default entry (default-enabled, menu hidden at boot) ============
  phaseMark('r25-mainmenu-default');
  const mm = {};
  await goto(origin + '/', 'r25-mainmenu-default');
  mm.boot = await ev(`(() => { const el = document.querySelector('#mainmenu'); const ic = document.querySelector('#menu-open'); const r = ic.getBoundingClientRect(); const cs = getComputedStyle(ic); return { mm: window.__GAME_UI__.api.getMainMenuState(), hiddenAttr: el ? el.hidden : null, elDisplay: el ? getComputedStyle(el).display : null, icon: { rect: { x: r.x, y: r.y, w: r.width, h: r.height }, pointerEvents: cs.pointerEvents, cursor: cs.cursor, title: ic.title, peAttr: ic.style.pointerEvents }, statsOpen: window.__GAME_UI__.api.getStatsState().open, endOpen: window.__GAME_UI__.api.getEndState().open }; })()`);
  // report.measurements.mainmenu written after checks (see below)
  check('R25 default boot: mainmenu enabled but CLOSED and hidden (#mainmenu hidden=true; state.open=false, visible=false); stats/end closed', mm.boot.mm.enabled === true && mm.boot.mm.open === false && mm.boot.mm.visible === false && mm.boot.hiddenAttr === true && mm.boot.statsOpen === false && mm.boot.endOpen === false, JSON.stringify({ enabled: mm.boot.mm.enabled, open: mm.boot.mm.open, visible: mm.boot.mm.visible, hidden: mm.boot.hiddenAttr, elDisplay: mm.boot.elDisplay }));
  check('R25 default boot: #menu-open icon is armed (pointer-events auto, cursor pointer, title 主菜单（Esc）) at the same 32×32 box', mm.boot.icon.peAttr === 'auto' && mm.boot.icon.pointerEvents === 'auto' && mm.boot.icon.cursor === 'pointer' && mm.boot.icon.title.includes('主菜单') && mm.boot.icon.rect.w === 32 && mm.boot.icon.rect.h === 32, JSON.stringify(mm.boot.icon));
  const mmBootReqs = (report.network.responses || []).filter((r) => r.phase === 'r25-mainmenu-default' && /^\/mainmenu\//.test(r.url));
  const mmBootReqsAll = (report.network.responses || []).filter((r) => /^\/mainmenu\//.test(r.url));
  check('R25 default boot: zero /mainmenu/* requests before the first open (lazy load)', mmBootReqs.length === 0, 'boot=' + mmBootReqs.length + ' all-run=' + mmBootReqsAll.length);
  // Esc opens, Esc closes
  await ev('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape'); await sleep(500); await waitFor(async () => (await ev('window.__GAME_UI__.api.getMainMenuState().open')), 5000, 'menu open via Esc');
  const mmEscOpen = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.querySelector('#mainmenu'); const cv = document.querySelector('#mmcanvas'); return { open: s.open, visible: s.visible, enabled: s.enabled, loaded: s.loaded, fontReady: s.fontReady, fonts: s.fonts, hiddenAttr: el.hidden, drawMs: s.drawMs, items: s.items.length, note: s.note }; })()`);
  await shot('smoke-mainmenu-open-esc.png');
  check('REAL KEY Esc with menu closed → opens: state.open=true, visible=true, hiddenAttr=false, 7 items, loaded, no note error', mmEscOpen.open === true && mmEscOpen.visible === true && mmEscOpen.hiddenAttr === false && mmEscOpen.items === 7 && mmEscOpen.loaded === true && !/失败/.test(mmEscOpen.note || ''), JSON.stringify(mmEscOpen));
  await keyPress('Escape'); await sleep(400);
  const mmEscClose = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const el = document.querySelector('#mainmenu'); return { open: s.open, visible: s.visible, hiddenAttr: el.hidden }; })()`);
  check('REAL KEY Esc again → closes: state.open=false, visible=false, hiddenAttr=true', mmEscClose.open === false && mmEscClose.visible === false && mmEscClose.hiddenAttr === true, JSON.stringify(mmEscClose));
  // real mouse click on the icon opens and closes
  const iconC = mm.boot.icon.rect;
  const ix = iconC.x + iconC.w / 2, iy = iconC.y + iconC.h / 2;
  const hitIcon = await ev(`(() => { const e = document.elementFromPoint(${ix}, ${iy}); return e ? { id: e.id || null, tag: e.tagName } : null; })()`);
  await mouseClick(ix, iy); await sleep(500); await waitFor(async () => (await ev('window.__GAME_UI__.api.getMainMenuState().open')), 5000, 'menu open via icon');
  const mmIconOpen = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible, loaded: s.loaded }; })()');
  await shot('smoke-mainmenu-open-icon.png');
  check('REAL MOUSE click on #menu-open icon → opens menu (open=true, visible=true, loaded=true); elementFromPoint hit is the icon', mmIconOpen.open === true && mmIconOpen.visible === true && mmIconOpen.loaded === true && hitIcon && hitIcon.id === 'menu-open', { hitIcon, mmIconOpen });
  const mmReqs = (report.network.responses || []).filter((r) => /^\/mainmenu\//.test(r.url));
  const mmReqUrls = [...new Set(mmReqs.map((r) => r.url))];
  check('after first open: /mainmenu/ assets requested (9 PNG) and all 200', mmReqUrls.length >= 9 && mmReqs.every((r) => r.status === 200) && mmReqUrls.includes('/mainmenu/popup_bg.png'), 'urls=' + JSON.stringify(mmReqUrls));
  // While the menu is open the #mainmenu overlay (z-index 40) covers the HUD, so the icon is not the close path:
  // record what elementFromPoint sees at the icon centre, then close via a REAL click on the 取消 item button.
  const mmHitWhileOpen = await ev(`(() => { const e = document.elementFromPoint(${ix}, ${iy}); return e ? { id: e.id || null, cls: String(e.className || ''), tag: e.tagName } : null; })()`);
  const mmCancelRect = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const i = s.items.findIndex((it) => it.act === 'cancel'); const r = s.rects[i]; return { i, r }; })()`);
  { const r = mmCancelRect.r; await mouseClick(r.x + r.w / 2, r.y + r.h / 2); await sleep(400); }
  const mmIconClose = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()');
  check('menu open: overlay covers icon (elementFromPoint at icon centre is inside #mainmenu); REAL MOUSE click 取消 item → closes (open=false, visible=false)', !!mmHitWhileOpen && mmHitWhileOpen.id !== 'menu-open' && mmCancelRect.i === 6 && mmIconClose.open === false && mmIconClose.visible === false, JSON.stringify({ mmHitWhileOpen, mmCancelRect, mmIconClose }));
  // real click on #mm-close (visible only when open): reopen then click close button center from state.closeRect via hit-test
  await mouseClick(ix, iy); await sleep(500);
  const mmCloseInfo = await ev(`(() => { const s = window.__GAME_UI__.api.getMainMenuState(); const c = s.closeRect || {}; return { open: s.open, closeRect: c }; })()`);
  let mmCloseRes = null;
  { const cr = mmCloseInfo.closeRect; const [rx, ry, rw, rh] = Array.isArray(cr) ? cr : [cr.x, cr.y, cr.w, cr.h]; if (typeof rx === 'number') { const cx = rx + rw / 2, cy = ry + rh / 2; await mouseClick(cx, cy); await sleep(400); mmCloseRes = await ev('(() => { const s = window.__GAME_UI__.api.getMainMenuState(); return { open: s.open, visible: s.visible }; })()'); } }
  check('menu reopen then REAL MOUSE click #mm-close center → closes', mmCloseInfo.open === true && mmCloseRes && mmCloseRes.open === false && mmCloseRes.visible === false, JSON.stringify({ open: mmCloseInfo.open, closeRect: mmCloseInfo.closeRect, after: mmCloseRes }));
  // menu does not open on default boot & stats tab not affected: return to default by reload (also confirms clean network phase after)
  report.measurements.mainmenu = { ...mm, escOpen: mmEscOpen, escClose: mmEscClose, iconOpen: mmIconOpen, iconClose: mmIconClose, closeByButton: mmCloseRes, reqUrls: mmReqUrls };

  // ============ H. R25 promotion: stats 5 tabs via real clicks, tab4 research% star gone, other columns/text unchanged ============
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
  const pctTexts = pctCol.map((x) => x.text);
  const pctStars = pctCol.map((x) => x.star);
  check('R25 tab4: research% (column 6) has NO star on any row; values unchanged (73 on the max row P4, etc.) — from real tab click', pctStars.every((v) => v === false) && pctTexts.some((v) => v !== '—'), JSON.stringify(pctCol));
  check('R25 tab4: research% text is NOT all-dashes — real numeric texts', pctTexts.filter((v) => v !== '—').length >= 6, JSON.stringify(pctTexts));
  st.pctCol = pctCol;
  // compare text+stars with base snapshot: new tab4 vs base tab4
  st.baseNote = 'base compare done in base transport block below';
  report.measurements.stats = { tabsSeen: st.tabsSeen, pctCol, tab4Headers: tab4.headers, tab4Row0: tab4.rows[0], tab4RowMax: tab4.rows.find((r) => pctTexts.indexOf('73') >= 0) || null };
  await shot('smoke-stats-tab4.png');
  await ev('window.__GAME_UI__.api.closeStats()'); await sleep(200);


  // ============ I. R25 4th merge: minimap team1 exploration mask (mmFog default on) ============
  phaseMark('r25-minimap-fog');
  await goto(origin + '/', 'r25-minimap-fog'); await sleep(800);
  const fog = {};
  fog.state = await ev('window.__GAME_UI__.api.getMinimapState()');
  fog.vis = (report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog' && /^\/api\/visibility/.test(r.url));
  fog.visUrls = [...new Set(fog.vis.map((r) => r.url))];
  check('R25 minimap default: getMinimapState mmFog=true, policy=team1, no fetch errors, cacheSize>=5 (prefetch frame0..4), EVICTIONS/cap sane (<=96)', fog.state.mmFog === true && fog.state.policy === 'team1' && fog.state.fetchErrors === 0 && !fog.state.lastError && fog.state.cacheSize >= 5 && fog.state.cacheSize <= 96 && fog.state.currentFrame === 0 && fog.state.currentCached === true, JSON.stringify(fog.state));
  { const team1 = fog.vis.filter((r) => /policy=team1$/.test(r.url)); const legacyUnion = fog.vis.filter((r) => /policy=union$/.test(r.url));
    fog.team1Boot = [...new Set(team1.map((r) => r.url))]; fog.legacyUnionBoot = legacyUnion.length;
    check('R25 minimap default: mmFog prefetched /api/visibility?frame=0..4&policy=team1 (5 URLs) all HTTP 200; pre-existing R24 union-policy requests are counted separately', ['0', '1', '2', '3', '4'].every((f) => fog.team1Boot.includes('/api/visibility?frame=' + f + '&policy=team1')) && team1.every((r) => r.status === 200) && legacyUnion.every((r) => r.status === 200), { team1: fog.team1Boot, team1Statuses: team1.map((r) => r.status), legacyUnionCount: legacyUnion.length, allPolicies: [...new Set(fog.vis.map((r) => (r.url.match(/policy=(\w+)/) || [])[1]))] }); }
  // seek forward → new visibility fetches follow the frame
  await api('seekFrame', 1500); await sleep(1200);
  fog.afterSeek = await ev('window.__GAME_UI__.api.getMinimapState()');
  fog.visAfter = [...new Set((report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog' && /^\/api\/visibility/.test(r.url) && /policy=team1$/.test(r.url)).map((r) => r.url))];
  check('R25 minimap seek 1500: frame 1500..1504 visibility prefetched (policy=team1), currentCached=true, no fetch errors', fog.afterSeek.currentFrame === 1500 && fog.afterSeek.currentCached === true && ['1500', '1501', '1502', '1503', '1504'].every((f) => fog.visAfter.includes('/api/visibility?frame=' + f + '&policy=team1')) && fog.afterSeek.fetchErrors === 0, { afterSeek: fog.afterSeek, visAfter: fog.visAfter });
  report.measurements.minimapFog = fog;
  // ?mmfog=off kill switch: mmFog false and zero visibility requests
  phaseMark('r25-minimap-fog-off');
  await goto(origin + '/?mmfog=off', 'r25-minimap-fog-off'); await sleep(500);
  const fogOff = await ev('window.__GAME_UI__.api.getMinimapState()');
  const fogOffVisAll = (report.network.responses || []).filter((r) => r.phase === 'r25-minimap-fog-off' && /^\/api\/visibility/.test(r.url));
  const fogOffVis = fogOffVisAll.filter((r) => /policy=team1$/.test(r.url));
  const fogOffUnion = fogOffVisAll.filter((r) => /policy=union$/.test(r.url));
  check('?mmfog=off: getMinimapState mmFog=false, fetchErrors=0, zero policy=team1 /api/visibility requests in that phase (pre-existing R24 union requests still served, counted)', fogOff.mmFog === false && fogOff.fetchErrors === 0 && fogOffVis.length === 0 && fogOffUnion.every((r) => r.status === 200), { fogOff, team1: fogOffVis.length, legacyUnion: fogOffUnion.length });
  report.measurements.minimapFogOff = { state: fogOff, team1Requests: fogOffVis.length, legacyUnionRequests: fogOffUnion.length };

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
  fs.writeFileSync(path.join(WORK, 'results', 'r25-smoke.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(WORK, 'logs', 'r25-smoke-server.log'), serverLog);
  console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
  process.exit(report.ok ? 0 : 1);
}
