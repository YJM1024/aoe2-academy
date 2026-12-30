#!/usr/bin/env node
// W5-R20 adapted copy for w5-r19-fps (default public path; GPU left enabled; output under w5-r19-fps/results). Original: W5 final-viewer default-path smoke (macOS port, own ephemeral server on port 0, one fresh headless Chrome).
// Covers: default load, console/runtime errors, core resources, fonts, frame locating, keyboard step,
// native speed buttons, real playback at 1x/2x, pause, and real pointer drag of the prototype seek slider
// (?debug=1, because #seekbar is display:none in the native default preset).
// Writes results/basic-smoke.json + results/hashes.json (+ results/basic-smoke-server.log).
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import crypto from 'node:crypto';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';
// W5-R21 FIX: the harness exports http_proxy/NODE_USE_ENV_PROXY; Node's built-in WebSocket would route loopback CDP via the policy proxy and die/hang. Strip before any client touches the network.
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const OUTDIR = path.resolve(SCRIPT_DIR, '..');
const VARIANT = process.env.W5_VARIANT || 'r19c';
const VSNAP = path.join(OUTDIR, VARIANT === 'base' ? 'snapshot-base' : 'snapshot');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const TMP = path.join(OUTDIR, 'tmp', 'smoke'); fs.mkdirSync(TMP, { recursive: true });
const hashOf = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');

const report = { schema: 'aoe-w5-final-basic-smoke/1', variant: VARIANT, variantSnapshot: VSNAP, generatedAt: new Date().toISOString(), node: process.version, platform: process.platform, browser: CHROME, loadavgAtStart: os.loadavg(),
  checks: [], consoleErrors: [], exceptions: [], logEntries: [], networkFailures: [], httpErrors: [], resources: [], measurements: {}, phaseErrors: [] };
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(detail).slice(0, 600) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail.slice(0, 300)}]`); return c; };

let server = null, transport = null, port = 0, origin = '', serverLog = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map(); let profileDir = '';
function cdp(method, params = {}) { return new Promise((res, rej) => { if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')')); const id = nextId++; const ms = method === 'Page.navigate' ? 120000 : 45000; const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms); const done = (fn) => (v) => { clearTimeout(timer); fn(v); }; pending.set(id, { res: done(res), rej: done(rej), method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression, awaitPromise = true) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
const state = () => api('getState');
async function waitFor(fn, timeout = 90000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
const reqUrl = new Map(); let recording = false; let phase = 'load';
async function goto(url, label) {
  phase = label; report.phaseErrors.push({ phase: label, start: report.exceptions.length + report.consoleErrors.length });
  reqUrl.clear();
  await cdp('Page.navigate', { url });
  await waitFor(async () => {
    const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null');
    if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null;
  }, 120000, 'ready ' + label);
  await sleep(700);
  // W5-R21 WAIT-BUDGET ADAPTATION (assertions unchanged): on this host, fonts/assets finish well after ready
  // (R14: ready 1.5s, fonts 3.8s; R21: ready ~26s, font page decode ~20s/page). Wait bounded for the same
  // conditions the checks assert before sampling initial state.
  const tw = Date.now(); let fw = null;
  while (Date.now() - tw < 180000) {
    try { fw = await js(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null }))()`); } catch (_) { fw = null; }
    if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break;
    await sleep(2000);
  }
  await api('waitAssets', 20000);
  // wait until the initial asset queue is quiet (or bounded 30s) so aborted pre-seek loads are not counted as load failures
  { const tq = Date.now(); let last = ''; let stable = 0; while (Date.now() - tq < 30000) { const q = await js(`(() => { const a = window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight, a.queued, a.loadedImgs, a.loadedMeta]); })()`); if (q === last) { stable += 500; if (stable >= 2000) break; } else { stable = 0; last = q; } await sleep(500); } }
  await sleep(600);
  (report.measurements.gotoWaits = report.measurements.gotoWaits || []).push({ label, waitedForFontsMs: Date.now() - tw, fontPages: fw?.s?.pages ?? null, fontDecodes: fw?.s?.decodes ?? null });
}

try {
  // ---------- static hashes ----------
  const hashFiles = ['public/app.js', 'public/index.html', 'public/app.css', 'public/ui-fonts.js', 'data/ui-fonts.json', 'server.mjs', 'data/hud-extra.json', 'scripts/extract-hud-extra.mjs'];
  const hashes = {}; for (const f of hashFiles) { const p = path.join(GUI, f); const st = fs.statSync(p); hashes[f] = { sha256: hashOf(p), bytes: st.size, mtime: st.mtime.toISOString() }; }
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) hashes['variant/' + f] = { sha256: hashOf(path.join(VSNAP, f)), bytes: fs.statSync(path.join(VSNAP, f)).size, variant: VARIANT };
  report.hashes = hashes; fs.writeFileSync(path.join(OUTDIR, 'results', 'hashes-' + VARIANT + '.json'), JSON.stringify(hashes, null, 2));

  // ---------- server ----------
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !port) { port = Number(m[1]); origin = `http://127.0.0.1:${port}`; } });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => port > 0, 15000, 'server port');
  report.upstream = { pid: server.pid, port };
  // W5-R21 TRANSPORT ADAPTATION: raw loopback to server.mjs is throttled on this host; serve the same bytes via a loopback gzip static proxy (see transport.mjs). Behavior checks unchanged.
  transport = await startTransport({ GUI, upPort: port, app: path.join(VSNAP, 'app.js'), snap: VSNAP });
  origin = transport.origin; report.origin = origin; report.transport = transport.transport;
  report.transportDeviation = 'origin is an in-process loopback gzip/static proxy serving byte-identical disk files (app.js from public/, index.html/app.css/ui-fonts.js from frozen snapshot copies) and forwarding data/API requests to a private ephemeral server.mjs; no file content altered, only content-encoding. Raw direct loopback measured ~100 KB/s on this host.';
  report.server = { pid: server.pid, port };
  // served app.js bytes must equal disk
  const served = await (await fetch(origin + '/app.js')).arrayBuffer(); const servedBuf = Buffer.from(served);
  report.hashes['served:/app.js'] = { sha256: crypto.createHash('sha256').update(servedBuf).digest('hex'), bytes: servedBuf.length };
  check('r22 gzip-static transport serves app.js identical to variant snapshot (' + VARIANT + ')', report.hashes['served:/app.js'].sha256 === hashes['variant/app.js'].sha256, report.hashes['served:/app.js'].sha256);
  const servedIdx = Buffer.from(await (await fetch(origin + '/')).arrayBuffer());
  report.hashes['served:/index.html'] = { sha256: crypto.createHash('sha256').update(servedIdx).digest('hex'), bytes: servedIdx.length };

  // ---------- chrome ----------
  const profile = path.join(TMP, 'profile-' + RUN), cache = path.join(TMP, 'cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true }); profileDir = profile;
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = '127.0.0.1,localhost'; env.no_proxy = env.NO_PROXY; env.NODE_USE_ENV_PROXY = '0';
  const chromeArgs = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, 'about:blank'];
  if (!chromeArgs.includes('--headless=new')) throw new Error('REFUSING: smoke chrome args lack --headless=new');
  chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  report.headless = true; report.chromePid = chrome.pid; report.chromeArgs = chromeArgs;
  if (!report.chromeArgs.includes('--headless=new')) throw new Error('REFUSING to run smoke without --headless=new');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout 15000ms')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws open error: ' + (e?.message || e?.type || 'error'))); }, { once: true }); });
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('websocket closed while awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') report.exceptions.push({ phase, text: String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 500) });
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push({ phase, text: (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500) });
    else if (m.method === 'Log.entryAdded') report.logEntries.push({ phase, level: m.params.entry.level, text: (m.params.entry.text || '').slice(0, 250), url: m.params.entry.url || '' });
    else if (m.method === 'Network.requestWillBeSent') reqUrl.set(m.params.requestId, m.params.request.url);
    else if (m.method === 'Network.responseReceived') report.resources.push({ phase, url: m.params.response.url.replace(origin, ''), status: m.params.response.status, mime: m.params.response.mimeType, type: m.params.type });
    else if (m.method === 'Network.loadingFailed') report.networkFailures.push({ phase, url: (reqUrl.get(m.params.requestId) || '').replace(origin, ''), errorText: m.params.errorText, type: m.params.type, canceled: !!m.params.canceled });
    else if (m.method === 'Network.responseReceived' && false) {}
  });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

  // ============ A. default path (no query) ============
  await goto(origin + '/', 'default-load');
  const s0 = await state(); report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, ready: s0.ready, preset: s0.preset, debug: s0.debug, errors: s0.errors, rows: s0.rows, dataFrame: s0.dataFrame, renders: s0.renders, loadMs: s0.loadMs, spritesLoaded: s0.spritesLoaded, spritesFailed: s0.spritesFailed, missingUi: s0.missingUi, font: s0.font, ap: { loadedMeta: s0.ap.loadedMeta, failedMeta: s0.ap.failedMeta, loadedImgs: s0.ap.loadedImgs, failedImgs: s0.ap.failedImgs, liteUsable: s0.ap.liteUsable, budgetMB: s0.ap.budgetMB, maxImgs: s0.ap.maxImgs, pageSlots: s0.ap.pageSlots, decayLite: s0.ap.decayLite }, hudVisibility: s0.hudVisibility };
  check('default load: URL has no query; preset=native, debug=false', s0.preset === 'native' && s0.debug === false, JSON.stringify({ preset: s0.preset, debug: s0.debug }));
  check('default load: ready=true, frameCount=9487, frame=0, rows>0', s0.ready === true && s0.frameCount === 9487 && s0.frame === 0 && s0.rows > 0, JSON.stringify({ frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows }));
  check('default load: page-reported errors empty', !s0.errors, JSON.stringify(s0.errors));
  check('default load: no runtime exceptions / console errors / network failures', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.networkFailures.length === 0, JSON.stringify({ exceptions: report.exceptions.length, consoleErrors: report.consoleErrors.length, netFail: report.networkFailures.length }));
  const core = ['/app.js', '/app.css', '/ui-fonts.js', '/data/timeline.json', '/data/map.json', '/data/hud-players.json', '/data/names.json', '/data/sprites.json', '/data/chat.json', '/data/reference.json', '/data/meta.json', '/data/world-sprites.json', '/data/masters-mini.json', '/data/sample-by-pict.json', '/data/logs.json', '/data/assetpack/summary.json', '/data/terrain/terrain-map.json', '/data/hud-extra.json', '/data/camera.json', '/data/reference-cameras.json', '/data/ui-fonts.json', '/data/end/dialog_defeat2_ornaments.png'];
  const resOk = new Set(report.resources.filter((r) => r.status === 200).map((r) => r.url.split('?')[0]));
  const missingCore = core.filter((u) => !resOk.has(u));
  check('default load: all core resources served 200', missingCore.length === 0, missingCore.length ? 'missing=' + missingCore.join(',') : `${core.length} URLs OK; total responses=${report.resources.length}`);
  const httpBad = report.resources.filter((r) => r.status >= 400);
  report.httpErrors = httpBad;
  check('default load: no HTTP 4xx/5xx responses except pre-existing /ui-afri/civ/incas.png 404', httpBad.every((r) => /\/ui-afri\/civ\/incas\.png$/.test(r.url)), httpBad.map((r) => r.status + ' ' + r.url).join('; '));
  const fonts = await js(`(() => ({ loaded: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), stats: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null, ready: !!window.__uiFontsReady, minion: !!window.__GAME_UI__.state.fontInfo, stErr: window.__stuifErr || null }))()`);
  report.measurements.fonts = fonts;
  check('default load: UIFonts loaded (6 pages) and stats glyph draws active', fonts.loaded === true && fonts.stats && fonts.stats.loaded === true && fonts.stats.pages === 6 && fonts.stats.totalPages === 6 && fonts.stats.decodes === 6, JSON.stringify({ loaded: fonts.loaded, stats: fonts.stats }));
  check('default load: no missing UI/sprites, assetpack metadata complete', s0.spritesFailed === 0 && (s0.missingUi || []).length === 0 && s0.ap.failedMeta === 0 && s0.ap.failedImgs === 0, JSON.stringify({ spritesFailed: s0.spritesFailed, missingUi: s0.missingUi, failedMeta: s0.ap.failedMeta, failedImgs: s0.ap.failedImgs, loadedMeta: s0.ap.loadedMeta, loadedImgs: s0.ap.loadedImgs }));
  check('default load: decay-lite default off, liteUsable=297', s0.ap.decayLite && s0.ap.decayLite.enabled === false && s0.ap.liteUsable === 297, JSON.stringify({ cfg: s0.ap.decayLite, liteUsable: s0.ap.liteUsable }));

  // timeline index + frame locating
  const reach = await api('testIndexReachability'); report.measurements.indexReachability = reach;
  check('timeline index reachability: 9487/9487 frames, monotonic', reach.checked === 9487 && reach.ok === 9487 && reach.bad === 0 && reach.mono === true, JSON.stringify(reach));
  const times = await api('getTimeline'); report.measurements.timeline = { n: times.length, first: times[0], last: times[times.length - 1], bytes: JSON.stringify(times).length };
  const seeks = [];
  for (const f of [0, 1234, 4743, 9486, 0]) { const st = await api('seekFrame', f); await sleep(150); const s = await state(); seeks.push({ want: f, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, timeMs: s.timeMs, timeExpected: times[f], renders: s.renders, errors: s.errors }); }
  report.measurements.seeks = seeks;
  check('api.seekFrame locates 0/1234/4743/9486 exactly (frame,dataFrame,timeMs,rows>0)', seeks.every((x) => x.frame === x.want && x.dataFrame === x.want && x.timeMs === x.timeExpected && x.rows > 0 && !x.errors), seeks.map((x) => `${x.want}:${x.frame}/${x.dataFrame} rows=${x.rows} t=${x.timeMs}`).join(' | '));
  // frame 9486 auto-opens the end prompt (it also blocks map shortcuts until closed) — record then close it
  const endSt = await api('getEndState'); report.measurements.endPromptAt9486 = endSt;
  check('default path: seeking to final frame 9486 auto-opens end prompt (title + buttons)', endSt.open === true && typeof endSt.title === 'string' && endSt.title.length > 0 && endSt.buttons.length >= 2, JSON.stringify({ open: endSt.open, title: endSt.title, buttons: endSt.buttons, frame: endSt.frame }));
  await api('closeEndPrompt'); await sleep(250); const endAfter = await api('getEndState');
  check('default path: closeEndPrompt closes the prompt (open=false)', endAfter.open === false, JSON.stringify({ open: endAfter.open }));
  // real keyboard ArrowRight / ArrowLeft through one frame step
  const key = async (k, code, vk, nvk) => { await cdp('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk }); };
  await cdp('Page.bringToFront'); await js('window.focus(); 1');
  await api('seekFrame', 10); await sleep(300);
  let kbMethod = 'real-cdp-key';
  try {
    await key('ArrowRight', 'ArrowRight', 39, 124); await waitFor(async () => (await state()).frame === 11, 4000, 'arrow right');
  } catch (e) { kbMethod = 'synthetic-window-keydown(fallback)'; await js(`window.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', code: 'ArrowRight', bubbles: true })); 1`); await waitFor(async () => (await state()).frame === 11, 4000, 'arrow right fallback'); }
  await sleep(300);
  const sR = await state();
  try {
    await key('ArrowLeft', 'ArrowLeft', 37, 123); await waitFor(async () => (await state()).frame === 10, 4000, 'arrow left');
  } catch (e) { await js(`window.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', code: 'ArrowLeft', bubbles: true })); 1`); await waitFor(async () => (await state()).frame === 10, 4000, 'arrow left fallback'); }
  await sleep(300);
  const sL = await state();
  report.measurements.keyboard = { method: kbMethod, afterRight: { frame: sR.frame, dataFrame: sR.dataFrame }, afterLeft: { frame: sL.frame, dataFrame: sL.dataFrame } };
  check('default path keyboard: ArrowRight 10→11 then ArrowLeft 11→10 (dataFrame follows) [' + kbMethod + ']', sR.frame === 11 && sL.frame === 10 && sL.dataFrame === 10, JSON.stringify(report.measurements.keyboard));
  // native bottom-bar button next / prev (real DOM click)
  await js(`document.querySelector('#btn-next').click()`); await sleep(400); const sNext = await state();
  await js(`document.querySelector('#btn-prev').click()`); await sleep(400); const sPrev = await state();
  check('default path UI: #btn-next then #btn-prev step frame 10→11→10', sNext.frame === 11 && sPrev.frame === 10, JSON.stringify({ next: sNext.frame, prev: sPrev.frame }));

  // speed buttons (native visible bar has 0.5/1/2/8)
  const speedBtns = await js(`JSON.stringify([...document.querySelectorAll('.speed-btn')].map(b=>({s:b.dataset.speed,visible:!!b.offsetParent,on:b.classList.contains('on'),rect:(()=>{const r=b.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}})()})))`);
  report.measurements.speedBtns = JSON.parse(speedBtns);
  const sp = [];
  // W5-R22 D1 (recorded in DEVIATIONS.md before re-run): r19c reassigns the bottom-bar 0.5x slot (.speed-btn[data-speed="0.5"])
  // to an explicit Play button (#btn-play-go); 0.5x remains available in the prototype #speed-group. Variant-aware speed set.
  const SPEEDS = VARIANT === 'base' ? [2, 8, 0.5, 1] : [2, 8, 1];
  for (const v of SPEEDS) { await js(`document.querySelector('.speed-btn[data-speed="${v}"]').click()`); await sleep(200); const s = await state(); const clock = await js(`document.querySelector('#clock-speed')?.textContent`); sp.push({ want: v, speed: s.speed, clock, on: await js(`[...document.querySelectorAll('.speed-btn.on')].map(b=>b.dataset.speed).join(',')`) }); }
  report.measurements.speedClicks = sp;
  check('default path: native speed buttons ' + SPEEDS.join('/') + ' click → state.speed and #clock-speed update', sp.every((x) => x.speed === x.want && x.clock === `${x.want}×` && x.on === String(x.want)), JSON.stringify(sp));
  if (VARIANT !== 'base') {
    const beforeGo = await state();
    if (beforeGo.playing) { await js(`document.querySelector('#btn-play').click()`); await sleep(250); }
    const pg0 = await state();
    await js(`document.querySelector('#btn-play-go').click()`); await sleep(400);
    const pg1 = await state();
    const pg = { playingBefore: pg0.playing, playingAfter: pg1.playing, speed: pg1.speed, icon: await js(`document.querySelector('#btn-play-go img')?.getAttribute('src')`), pauseIcon: await js(`document.querySelector('#play-icon')?.getAttribute('src')`), title: await js(`document.querySelector('#btn-play-go')?.title`) };
    report.measurements.playGo = pg;
    check('r19c contract: #btn-play-go (reassigned former bottom-bar 0.5x slot) click → state.playing=true; icon PlayChapterNormal; pause icon PauseNormal', pg.playingBefore === false && pg.playingAfter === true && /RecordedGamePlayChapterNormal\.png$/.test(pg.icon || '') && /RecordedGamePauseNormal\.png$/.test(pg.pauseIcon || ''), JSON.stringify(pg));
    await js(`document.querySelector('#btn-play').click()`); await sleep(250);
  }

  // playback timing at 1x and 2x: measure frame advance and time drift against timeline
  async function runPlay(speed, ms) {
    await js(`document.querySelector('.speed-btn[data-speed="${speed}"]').click()`); await sleep(150);
    await api('pause'); await api('seekFrame', 1000); await sleep(300);
    await js(`window.__w5 = { t0: performance.now(), f0: window.__GAME_UI__.api.getState().frame, tm0: window.__GAME_UI__.api.getState().timeMs }; 1`);
    const b = await state(); const node0 = Date.now();
    await js(`window.__GAME_UI__.api.play(); 1`); await sleep(ms);
    const t1 = await js(`performance.now()`); const s = await state(); const node1 = Date.now();
    await js(`window.__GAME_UI__.api.pause(); 1`); await sleep(200);
    const after = await state();
    const w = await js(`window.__w5`);
    const elapsed = t1 - w.t0; const tm = s.timeMs - w.tm0; const expected = elapsed * speed;
    return { speed, pageElapsedMs: Math.round(elapsed), nodeElapsedMs: node1 - node0, frame0: w.f0, frameEnd: s.frame, playing: s.playing, time0: w.tm0, timeEnd: s.timeMs, timeAdvanceMs: Math.round(tm), expectedAdvanceMsAtSpeed: Math.round(expected), ratio: Math.round((tm / expected) * 1000) / 1000, driftMs: Math.round(tm - expected), afterPausePlaying: after.playing, renders: s.renders };
  }
  const p1 = await runPlay(1, 1400); const p2 = await runPlay(2, 1400); report.measurements.playback = { x1: p1, x2: p2 };
  check('default path playback 1x: timeline advance / page-elapsed within 0.75–1.25 of 1x (frames advance, playing=true)', p1.playing === true && p1.frameEnd > p1.frame0 && p1.ratio >= 0.75 && p1.ratio <= 1.25, JSON.stringify(p1));
  check('default path playback 2x: timeline advance / page-elapsed within 0.75–1.25 of 2x (playing=true)', p2.playing === true && p2.frameEnd > p2.frame0 && p2.ratio >= 0.75 && p2.ratio <= 1.25 && p2.timeAdvanceMs > p1.timeAdvanceMs * 1.5, JSON.stringify(p2));
  // pause via real #btn-play click and confirm frame freezes
  await js(`document.querySelector('.speed-btn[data-speed="1"]').click()`); await sleep(150);
  await api('seekFrame', 1500); await sleep(250);
  await js(`document.querySelector('#btn-play').click()`); await sleep(400); const pl = await state();
  await js(`document.querySelector('#btn-play').click()`); await sleep(250); const pa = await state(); await sleep(700); const pa2 = await state();
  report.measurements.pause = { playingBefore: pl.playing, playingAfter: pa.playing, frameAtPause: pa.frame, frameLater: pa2.frame, speed: pa2.speed };
  check('default path: #btn-play toggles play→pause; paused frame stays frozen 700ms', pl.playing === true && pa.playing === false && pa2.frame === pa.frame && pa2.playing === false, JSON.stringify(report.measurements.pause));
  // native preset hides the prototype seekbar
  const sb = await js(`(() => { const e=document.querySelector('#seekbar'); return { display: getComputedStyle(e).display, offsetParent: !!e.offsetParent, stagePreset: document.querySelector('#stage').dataset.preset }; })()`);
  const sNative = await state();
  check('default (native) hides prototype #seekbar (display:none) while bottom speed bar visible', sb.display === 'none' && !sb.offsetParent && sNative.hudVisibility.seekbar === false, JSON.stringify(sb));

  // ============ B. prototype extras (?debug=1): real pointer drag of #seek ============
  const before = report.exceptions.length + report.consoleErrors.length;
  await goto(origin + '/?debug=1', 'debug1-drag');
  const sD = await state(); const sbD = await js(`(() => { const e=document.querySelector('#seekbar'); const r=document.querySelector('#seek').getBoundingClientRect(); return { display: getComputedStyle(e).display, offsetParent: !!e.offsetParent, seekbar: window.__GAME_UI__.api.getState().hudVisibility.seekbar, rect: {x:r.x,y:r.y,w:r.width,h:r.height}, value: document.querySelector('#seek').value }; })()`);
  report.measurements.debugPreset = { preset: sD.preset, debug: sD.debug, ...sbD };
  check('?debug=1 exposes prototype seekbar (preset=dev, #seek visible)', sD.debug === true && sD.preset === 'dev' && sbD.display !== 'none' && sbD.rect.w > 300, JSON.stringify({ preset: sD.preset, debug: sD.debug, display: sbD.display, rect: sbD.rect }));
  async function dragSeek(fromFrac, toFrac) {
    const r = sbD.rect; const y = r.y + r.h / 2; const xs = Math.round(r.x + r.w * fromFrac), xe = Math.round(r.x + r.w * toFrac);
    await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: xs, y, button: 'none', buttons: 0 });
    await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: xs, y, button: 'left', buttons: 1, clickCount: 1 });
    for (let i = 1; i <= 12; i++) { const x = Math.round(xs + (xe - xs) * i / 12); await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'left', buttons: 1 }); await sleep(40); }
    await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: xe, y, button: 'left', buttons: 0, clickCount: 1 });
    await sleep(900);
    // W5-R21 wait-budget adaptation: dataFrame follows the seek asynchronously (upstream loopback here ~100KB/s); wait bounded for it instead of sampling after a fixed 900ms.
    try { await waitFor(async () => { const x = await state(); return x.dataFrame === x.frame; }, 45000, 'drag dataFrame==frame'); } catch (_) {}
    await sleep(250);
    const s = await state(); const v = await js(`document.querySelector('#seek').value`); const lbl = await js(`document.querySelector('#t-frame')?.textContent`);
    return { target: Math.round(toFrac * 9486), sliderValue: Number(v), frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, playing: s.playing, label: lbl };
  }
  const drag1 = await dragSeek(0.02, 0.6); const drag2 = await dragSeek(0.6, 0.25);
  report.measurements.drag = { first: drag1, second: drag2 };
  check('?debug=1 real pointer drag #seek 2%→60%: frame/dataFrame follow slider (~5692 ±60)', drag1.dataFrame === drag1.frame && drag1.rows > 0 && Math.abs(drag1.frame - 5692) <= 60 && drag1.playing === false, JSON.stringify(drag1));
  check('?debug=1 real pointer drag #seek 60%→25%: frame/dataFrame follow slider (~2372 ±60)', drag2.dataFrame === drag2.frame && drag2.rows > 0 && Math.abs(drag2.frame - 2372) <= 60, JSON.stringify(drag2));
  check('no runtime exceptions / console errors in ?debug=1 drag phase', report.exceptions.length === before && report.consoleErrors.length === 0, JSON.stringify({ exceptions: report.exceptions.slice(before), consoleErrors: report.consoleErrors }));
  if (VARIANT !== 'base') {
    // r19c contract: 0.5x still operable through the prototype seekbar's #speed-group (debug=1 shows the seekbar)
    await js(`document.querySelector('#speed-group button[data-speed="0.5"]').click()`); await sleep(300);
    const s05 = await state(); const c05 = await js(`document.querySelector('#clock-speed')?.textContent`);
    report.measurements.seekGroup05 = { speed: s05.speed, clock: c05 };
    check('r19c contract: 0.5x still operable via prototype #speed-group button (debug=1 seekbar) → state.speed=0.5', s05.speed === 0.5 && c05 === '0.5×', JSON.stringify(report.measurements.seekGroup05));
  }

  // any HTTP errors / failures across both phases?
  const badRes = report.resources.filter((r) => r.status >= 400);
  report.httpErrors = badRes;
  report.measurements.network = { responses: report.resources.length, bad: badRes, failures: report.networkFailures, logEntries: report.logEntries };
  console.log('LOG ENTRIES:', JSON.stringify(report.logEntries));
  console.log('HTTP BAD:', JSON.stringify(badRes));
  console.log('NET FAIL:', JSON.stringify(report.networkFailures));
  check('whole run: no runtime exceptions and no console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ exceptions: report.exceptions, consoleErrors: report.consoleErrors }));
  const badUnknown = badRes.filter((r) => !/\/ui-afri\/civ\/incas\.png/.test(r.url));
  check('whole run: no HTTP error responses besides pre-existing /ui-afri/civ/incas.png 404 (if observed)', badUnknown.length === 0, JSON.stringify(badRes.map((r) => r.status + ' ' + r.url)));
  report.loadavgAtEnd = os.loadavg();
  report.ok = report.checks.every((c) => c.ok);
  console.log('SUMMARY', report.checks.filter((c) => c.ok).length + '/' + report.checks.length, 'ok=' + report.ok);
} catch (e) {
  report.fatal = String(e?.stack || e); report.ok = false; console.error('SMOKE ERROR:', e?.stack || e);
  try { const s = await Promise.race([state(), sleep(3000).then(() => { throw new Error('state timeout in catch'); })]); report.stateAtFailure = { frame: s.frame, dataFrame: s.dataFrame, errors: s.errors, preset: s.preset }; } catch (e2) { report.stateAtFailureError = String(e2); }
} finally {
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 5000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(1000); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} } } }
  // kill any helper process still carrying our unique profile dir (never touches user Chrome)
  try { const { execFileSync } = await import('node:child_process'); const out = execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!profileDir || !l.includes(profileDir) || l.includes("ps -axo")) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
  try { server?.kill('SIGKILL'); } catch (_) {}
  try { transport?.close(); } catch (_) {}
  await sleep(400);
  fs.writeFileSync(path.join(OUTDIR, 'results', 'basic-smoke-' + VARIANT + '.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(OUTDIR, 'logs', 'basic-smoke-server-' + VARIANT + '.log'), serverLog);
  console.log('wrote results/basic-smoke-' + VARIANT + '.json');
  process.exit(report.ok ? 0 : 1);
}
