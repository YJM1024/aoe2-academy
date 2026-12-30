// W3-R19-MENUS finalize probe: supplements verify.mjs (whose run hung on a malformed mouseWheel dispatch after A13 notes).
// Headless Chrome (--headless=new) via raw CDP only; no puppeteer; no production server contacted; no production file written.
// Usage: env -u proxies node scripts/finalize.mjs
//   outDir evidence/shots ; baseOrigin http://127.0.0.1:54631 ; trialOrigin http://127.0.0.1:54632
// Writes evidence/shots/finalize-report.json and shots:
//   optin/A14-final-esc-closed.png, optin/A15-note-exit-immediate.png,
//   baseline-after-click/C1-end-hud-after-same-point-click.png, baseline-after-click/C2-after-esc.png
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url))); // work/w3-r19-menus
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const outDir = path.resolve(process.argv[2] || path.join(DIR, 'evidence', 'shots')); fs.mkdirSync(outDir, { recursive: true });
const BASE = (process.argv[3] || 'http://127.0.0.1:54631').replace(/\/$/, '');
const TRIAL = (process.argv[4] || 'http://127.0.0.1:54632').replace(/\/$/, '');
const sha = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
let chrome = null, ws = null, sessionId = null, nextId = 1;
const pending = new Map(); const consoleMsgs = []; const pageErrors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => {
  const id = nextId++;
  const limit = method === 'Page.captureScreenshot' ? 300000 : 180000;
  const timer = setTimeout(() => { pending.delete(id); rej(new Error('CDP timeout ' + limit + 'ms: ' + method)); }, limit);
  pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method });
  ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
});
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('evaluate: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 120000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(250); } throw new Error('timeout waiting ' + label + (le ? ' / ' + le.message : '')); }
const shots = {};
async function shot(sub, name) { const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64'); const dir = path.join(outDir, sub); fs.mkdirSync(dir, { recursive: true }); const file = path.join(dir, name); fs.writeFileSync(file, buf); const h = sha(buf); shots[sub + '/' + name] = { bytes: buf.length, sha256: h }; return { path: file, bytes: buf.length, sha256: h }; }
async function mouse(type, x, y, extra = {}) {
  let base;
  if (type === 'mouseMoved') base = { type, x, y, button: 'none', buttons: 0 };
  else if (type === 'mousePressed') base = { type, x, y, button: 'left', buttons: 1, clickCount: 1 };
  else if (type === 'mouseReleased') base = { type, x, y, button: 'left', buttons: 0, clickCount: 1 };
  else if (type === 'mouseWheel') base = { type, x, y, button: 'none', buttons: 0, deltaX: 0, deltaY: 0 };
  else base = { type, x, y, button: 'none', buttons: 0 };
  await cdp('Input.dispatchMouseEvent', { ...base, ...extra });
}
async function click(x, y) { await mouse('mouseMoved', x, y); await sleep(80); await mouse('mousePressed', x, y); await sleep(50); await mouse('mouseReleased', x, y); await sleep(140); }
async function key(k, code, vk, modifiers = 0) { await cdp('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await sleep(150); }
async function neutral() { await mouse('mouseMoved', 6, 6); await sleep(220); }
const rect = async (sel) => js(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,cx:r.x+r.width/2,cy:r.y+r.height/2, hidden: !!e.hidden, display: getComputedStyle(e).display, vis: getComputedStyle(e).visibility, pe: getComputedStyle(e).pointerEvents, cursor: getComputedStyle(e).cursor, title: e.title||''};})()`);
const mm = () => api('getMainMenuState');
const stats = () => api('getStatsState');
const briefMm = (m) => { const { items, rects, ...rest } = m; return rest; };
const briefState = (s) => ({ frame: s.frame, playing: s.playing, timeMs: s.timeMs });
const briefStats = (s) => ({ open: s.open, tab: s.tab, loading: s.loading, headers: s.headers, tabs: s.tabs });
const allStats = () => stats().then(briefStats);

function cleanEnv() { const e = { ...process.env }; for (const k of ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NO_PROXY', 'no_proxy', 'NODE_USE_ENV_PROXY']) delete e[k]; e.TEMP = TMP; e.TMP = TMP; e.TMPDIR = TMP; return e; }
const F = { script: 'finalize.mjs', origin: { base: BASE, trial: TRIAL }, startedAt: new Date().toISOString(), shots, consoleMsgs, pageErrors };
async function launch() {
  const profile = path.join(TMP, 'chrome-profile-r19-final-' + RUN); fs.mkdirSync(profile, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--use-mock-keychain', '--no-proxy-server', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: cleanEnv() });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.method === 'Runtime.consoleAPICalled') consoleMsgs.push({ type: m.params.type, text: m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300) });
    if (m.method === 'Runtime.exceptionThrown') pageErrors.push(String(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 500));
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  F.chrome = CHROME; F.profile = profile;
}
async function goto(url) {
  await cdp('Page.navigate', { url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 180000, 'viewer ready');
  await api('waitAssets', 30000); await sleep(500);
}
const finish = async (code) => { F.finishedAt = new Date().toISOString(); fs.writeFileSync(path.join(outDir, 'finalize-report.json'), JSON.stringify(F, null, 1)); try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} await sleep(300); try { chrome.kill(); } catch (_) {} process.exit(code); };

try {
  await launch();
  F.userAgent = await js('navigator.userAgent');

  // ============ Part 1: opt-in ?mainmenu=1 — note (+observer), shortcut swallow, wheel guard, final Esc ============
  console.log('== F1 opt-in'); await goto(TRIAL + '/?mainmenu=1');
  const bootMm = await mm(); F.bootMm = { loaded: bootMm.loaded, fontReady: bootMm.fontReady, open: bootMm.open, enabled: bootMm.enabled };
  console.log(' boot mm (before open):', JSON.stringify(F.bootMm));
  await waitFor(async () => { const m = await mm(); return m.loaded; }, 30000, 'mainmenu prefetch textures');
  await api('seekFrame', 9486); await sleep(900); await neutral();
  if ((await api('getEndState')).open) { await api('closeEndPrompt'); await sleep(500); await neutral(); }
  const A = F.optin = {};
  A.beforeOpen = { mm: briefMm(await mm()), state: briefState(await api('getState')), stats: await allStats() };
  const icon = await rect('#menu-open'); A.icon = icon; F.iconCenter = { cx: icon.cx, cy: icon.cy };
  await click(icon.cx, icon.cy);
  await waitFor(async () => { const m = await mm(); return m.open && m.visible && m.loaded; }, 20000, 'menu open via icon');
  const fontT0 = Date.now();
  await waitFor(async () => (await mm()).fontReady, 90000, 'menu fonts after open (retry path)');
  F.fontReadyAfterOpenMs = Date.now() - fontT0;
  A.openViaIcon = { mm: briefMm(await mm()), state: briefState(await api('getState')) };
  console.log(' open:', JSON.stringify({ open: A.openViaIcon.mm.open, fonts: A.openViaIcon.mm.fontReady }));

  // DOM instrumentation only (MutationObserver): remember every visibility flip of #mm-note with timestamps.
  // This is read-only observation; it does not change the app's note timer (3200ms).
  await js(`(()=>{const n=document.querySelector('#mm-note'); window.__r19noteLog=[]; window.__r19obs=window.__r19obs||new MutationObserver(()=>{window.__r19noteLog.push({t:Math.round(performance.now()),hidden:n.hidden,text:n.textContent});}); window.__r19obs.observe(n,{attributes:true,attributeFilter:['hidden'],childList:true,characterData:true,subtree:true}); return true;})()`);
  const m0 = await mm(); const r0 = m0.rects[0];
  await mouse('mouseMoved', r0.x + r0.w / 2, r0.y + r0.h / 2); await sleep(300);
  A.beforeExitClick = { hover: (await mm()).hover, focus: (await mm()).focus, state: briefState(await api('getState')), stats: await allStats() };
  await mouse('mousePressed', r0.x + r0.w / 2, r0.y + r0.h / 2); await sleep(45);
  await mouse('mouseReleased', r0.x + r0.w / 2, r0.y + r0.h / 2);
  const tRel = Date.now();
  const readNow = () => js(`(()=>{const n=document.querySelector('#mm-note'); const s=window.__GAME_UI__.api.getMainMenuState(); return {perf:Math.round(performance.now()), hidden:n.hidden, text:n.textContent, display:getComputedStyle(n).display, note:s.note, hover:s.hover, focus:s.focus, active:s.active, open:s.open};})()`);
  A.exitClick = { tRelMs: tRel };
  A.exitClick.immediateRead = await readNow(); A.exitClick.immediateReadAfterMs = Date.now() - tRel;
  A.exitClick.shot = await shot('optin', 'A15-note-exit-immediate.png');
  A.exitClick.readAfterShot = await readNow();
  A.exitClick.logNow = await js('window.__r19noteLog');
  await neutral(); await sleep(600);
  A.exitClick.afterNeutral = { mm: briefMm(await mm()), state: briefState(await api('getState')), stats: await allStats(), noteDom: await js(`(()=>{const n=document.querySelector('#mm-note'); return {hidden:n.hidden, text:n.textContent};})()`) };
  await sleep(3600);
  A.exitClick.afterTimeout = { ...(await readNow()), log: await js('window.__r19noteLog') };
  console.log(' exit note immediate:', JSON.stringify(A.exitClick.immediateRead), 'afterShot:', JSON.stringify(A.exitClick.readAfterShot));
  console.log(' note observer log:', JSON.stringify(A.exitClick.afterTimeout.log));
  await neutral();

  // keyboard/playback shortcut swallow + wheel guard while menu is open
  const gBefore = await api('getState'); const camBefore = await api('getCameraState'); const stBefore = await stats();
  A.keyDispatch = [];
  for (const [k, code, vk] of [['ArrowLeft', 'ArrowLeft', 37], ['ArrowRight', 'ArrowRight', 39], [' ', 'Space', 32], ['r', 'KeyR', 82], ['Home', 'Home', 36], ['End', 'End', 35]]) { await key(k, code, vk); A.keyDispatch.push({ key: k, code, vk }); }
  const gMid = await api('getState'); const camMid = await api('getCameraState'); const mMid = await mm();
  let wheelDispatched = null, wheelError = null;
  try { await mouse('mouseWheel', 960, 540, { deltaX: 0, deltaY: 240 }); wheelDispatched = true; } catch (e) { wheelError = String(e.message || e); }
  await sleep(300);
  const gAfter = await api('getState'); const camAfter = await api('getCameraState'); const stAfter = await stats(); const mAfter = await mm();
  A.shortcutSwallow = { keys: A.keyDispatch.map((k) => k.key), frameBefore: gBefore.frame, frameAfterKeys: gMid.frame, frameAfterWheel: gAfter.frame, playingBefore: gBefore.playing, playingAfter: gAfter.playing, timeMsBefore: gBefore.timeMs, timeMsAfter: gAfter.timeMs, camBefore, camAfterKeys: camMid, camAfterWheel: camAfter, statsOpenBefore: stBefore.open, statsOpenAfter: stAfter.open, sceneBefore: gBefore.sceneId, sceneAfter: gAfter.sceneId, menuAfterKeys: { open: mMid.open, hover: mMid.hover, focus: mMid.focus, note: mMid.note }, wheelDispatched, wheelError, menuAfterWheel: { open: mAfter.open, hover: mAfter.hover, focus: mAfter.focus, note: mAfter.note } };
  console.log(' shortcutSwallow:', JSON.stringify({ frameBefore: gBefore.frame, frameAfterKeys: gMid.frame, frameAfterWheel: gAfter.frame, playing: gAfter.playing, statsOpen: stAfter.open, camBefore: camBefore.cam || camBefore, camAfter: camAfter.cam || camAfter }));

  await key('Escape', 'Escape', 27); await sleep(600); await neutral();
  A.finalEsc = { mm: briefMm(await mm()), state: briefState(await api('getState')), statsOpen: (await stats()).open, shot: await shot('optin', 'A14-final-esc-closed.png') };
  console.log(' finalEsc open:', A.finalEsc.mm.open, 'frame:', A.finalEsc.state.frame);

  // ============ Part 2: trial with NO flag — default must be inert (light DOM/state checks, no screenshots) ============
  console.log('== F2 trial default (no flag)'); await goto(TRIAL + '/');
  const T = F.trialDefault = {};
  T.initial = { mm: briefMm(await mm()), state: briefState(await api('getState')), dom: await rect('#mainmenu'), itemCount: await js("document.querySelectorAll('#mm-items .mm-hit').length"), icon: await rect('#menu-open'), search: await js('location.search') };
  await api('seekFrame', 9486); await sleep(900); await neutral();
  if ((await api('getEndState')).open) { await api('closeEndPrompt'); await sleep(500); await neutral(); }
  T.before = { state: briefState(await api('getState')), stats: await allStats(), mm: briefMm(await mm()) };
  const tIcon = await rect('#menu-open'); T.iconRect = tIcon;
  await click(tIcon.cx, tIcon.cy); await sleep(600); await neutral();
  T.afterIconClick = { mm: briefMm(await mm()), state: briefState(await api('getState')), statsOpen: (await stats()).open };
  await key('Escape', 'Escape', 27); await sleep(500); await neutral();
  T.afterEsc = { mm: briefMm(await mm()), state: briefState(await api('getState')), statsOpen: (await stats()).open };
  T.apiOpenRet = await api('openMainMenu'); T.apiActRet = await api('mainMenuAct', 'stats'); T.apiFocusRet = await api('mainMenuFocus', 3); await sleep(300);
  T.afterApi = { mm: briefMm(await mm()), state: briefState(await api('getState')), statsOpen: (await stats()).open, dom: await js(`(()=>{const e=document.querySelector('#mainmenu'); return {hidden: !!e.hidden, display: getComputedStyle(e).display, visibility: getComputedStyle(e).visibility, offsetParent: !!e.offsetParent};})()`), activeElement: await js('document.activeElement && (document.activeElement.id || document.activeElement.tagName)') };
  console.log(' trial default:', JSON.stringify({ initialOpen: T.initial.mm.open, enabled: T.initial.mm.enabled, afterClickOpen: T.afterIconClick.mm.open, afterEscOpen: T.afterEsc.mm.open, afterApiOpen: T.afterApi.mm.open, frame: T.afterApi.state.frame, statsOpen: T.afterApi.statsOpen }));

  // ============ Part 3: baseline c6 after the SAME click point — proves the 08/09/10 diff is pre-existing click-through, not the candidate ============
  console.log('== F3 baseline after-click'); await goto(BASE + '/');
  const B = F.baseline = {};
  B.initial = { state: briefState(await api('getState')), hasMainmenuDom: await js("!!document.querySelector('#mainmenu')"), hasMenuOpenId: await js("!!document.querySelector('#menu-open')"), hasOpenMainMenuApi: await js("typeof (window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.openMainMenu : undefined)") };
  await api('seekFrame', 9486); await sleep(900); await neutral();
  if ((await api('getEndState')).open) { await api('closeEndPrompt'); await sleep(500); await neutral(); }
  B.beforeClick = { state: briefState(await api('getState')), stats: await allStats() };
  const pt = F.iconCenter || { cx: 1878.5, cy: 28 };
  const hit = await js(`(()=>{const e=document.elementFromPoint(${pt.cx},${pt.cy}); return e ? {tag:e.tagName, id:e.id, cls:String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0,80)} : null;})()`);
  B.clickPoint = { x: pt.cx, y: pt.cy, elementFromPointInBaseline: hit };
  await click(pt.cx, pt.cy); await sleep(700); await neutral();
  B.afterSameClick = { shot: await shot('baseline-after-click', 'C1-end-hud-after-same-point-click.png'), state: briefState(await api('getState')), stats: await allStats() };
  await key('Escape', 'Escape', 27); await sleep(600); await neutral();
  B.afterEsc = { shot: await shot('baseline-after-click', 'C2-after-esc.png'), state: briefState(await api('getState')), stats: await allStats() };
  console.log(' baseline click element:', JSON.stringify(hit), 'shot C1:', B.afterSameClick.shot.sha256.slice(0, 16), 'C2:', B.afterEsc.shot.sha256.slice(0, 16));

  F.pageErrors = pageErrors; F.consoleErrorOrWarn = consoleMsgs.filter((m) => m.type === 'error' || m.type === 'warning');
  console.log('pageErrors=', pageErrors.length, 'console error/warn:', JSON.stringify(F.consoleErrorOrWarn.slice(0, 8)));
  console.log('DONE finalize');
  await finish(0);
} catch (e) { F.error = String(e.stack || e); try { fs.writeFileSync(path.join(outDir, 'finalize-report-partial.json'), JSON.stringify(F, null, 1)); } catch (_) {} try { chrome?.kill(); } catch (_) {} console.error('ERROR', e.stack || e); process.exit(1); }
