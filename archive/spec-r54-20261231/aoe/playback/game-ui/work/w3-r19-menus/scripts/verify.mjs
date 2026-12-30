#!/usr/bin/env node
// W3-R19-MENUS verification: rebased c6 opt-in main menu (?mainmenu=1) — headless Chrome CDP only (no puppeteer).
// Usage: node verify.mjs <outDir> [baseOrigin] [trialOrigin]
//   baseOrigin  = isolated unmodified c6 copy server (default 54631)
//   trialOrigin = isolated rebased copy server     (default 54632)
// No production server is contacted by this script; no production file is written.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';

const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url))); // work/w3-r19-menus
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const outDir = path.resolve(process.argv[2] || path.join(DIR, 'evidence', 'shots')); fs.mkdirSync(outDir, { recursive: true });
const BASE = (process.argv[3] || 'http://127.0.0.1:54631').replace(/\/$/, '');
const TRIAL = (process.argv[4] || 'http://127.0.0.1:54632').replace(/\/$/, '');
const sha = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
let chrome = null, ws = null, sessionId = null, nextId = 1;
const pending = new Map(); const consoleMsgs = []; const pageErrors = [];
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 120000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(250); } throw new Error('timeout waiting ' + label + (le ? ' last=' + le.message : '')); }
const shots = {};
async function shot(sub, name) { const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }); const buf = Buffer.from(r.data, 'base64'); const dir = path.join(outDir, sub); fs.mkdirSync(dir, { recursive: true }); const file = path.join(dir, name); fs.writeFileSync(file, buf); const h = sha(buf); shots[sub + '/' + name] = { bytes: buf.length, sha256: h }; return { path: file, bytes: buf.length, sha256: h }; }
async function mouse(type, x, y, extra = {}) { await cdp('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' ? 'none' : 'left', clickCount: type === 'mouseMoved' ? 0 : 1, ...extra }); }
async function click(x, y) { await mouse('mouseMoved', x, y); await sleep(80); await mouse('mousePressed', x, y); await sleep(50); await mouse('mouseReleased', x, y); await sleep(140); }
async function key(k, code, vk, modifiers = 0) { await cdp('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers }); await sleep(150); }
async function neutral() { await mouse('mouseMoved', 6, 6); await sleep(220); }
const rect = async (sel) => js(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,cx:r.x+r.width/2,cy:r.y+r.height/2, hidden: !!e.hidden, display: getComputedStyle(e).display, vis: getComputedStyle(e).visibility, pe: getComputedStyle(e).pointerEvents, cursor: getComputedStyle(e).cursor, title: e.title||''};})()`);
const mm = () => api('getMainMenuState');
const stats = () => api('getStatsState');
const toastInfo = () => js(`(()=>{const t=document.querySelector('#toast'); if(!t) return null; return {hidden: !!t.hidden, text: t.textContent, display: getComputedStyle(t).display};})()`);
const report = { origin: { base: BASE, trial: TRIAL }, startedAt: new Date().toISOString(), cases: {}, comparisons: [], shots, consoleMsgs, pageErrors, userAgent: null };

function cleanEnv() { const e = { ...process.env }; for (const k of ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NO_PROXY', 'no_proxy', 'NODE_USE_ENV_PROXY']) delete e[k]; e.TEMP = TMP; e.TMP = TMP; e.TMPDIR = TMP; return e; }
async function launch() {
  const profile = path.join(TMP, 'chrome-profile-r19-' + RUN); fs.mkdirSync(profile, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--use-mock-keychain', '--no-proxy-server', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: cleanEnv() });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.method === 'Runtime.consoleAPICalled') consoleMsgs.push({ type: m.params.type, text: m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300) });
    if (m.method === 'Runtime.exceptionThrown') pageErrors.push(String(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 500));
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  report.chrome = CHROME; report.profile = profile;
}
async function goto(url) {
  await cdp('Page.navigate', { url });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 180000, 'viewer ready');
  await api('waitAssets', 30000); await sleep(500);
}
async function openStatsWait(tab = 1) { await js(`window.__GAME_UI__.api.openStats(${Number(tab)})`); await waitFor(async () => { const s = await stats(); return s && s.open && s.loaded && !s.loading; }, 30000, 'stats loaded'); await sleep(600); }

// ---------------- Phase B1: unmodified c6 baseline flow (the current default) ----------------
async function defaultFlow(sub, origin, withAttempts) {
  const rec = {};
  await goto(origin + '/'); report.userAgent = report.userAgent || await js('navigator.userAgent');
  rec.initial = { state: (({ frame, playing, frameCount }) => ({ frame, playing, frameCount }))(await api('getState')), menuDom: await rect('#mainmenu') };
  await api('seekFrame', 0); await sleep(500); await neutral();
  rec.f0 = { shot: await shot(sub, '01-f0-hud.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  await api('seekFrame', 2367); await sleep(500); await neutral();
  rec.f2367 = { shot: await shot(sub, '02-f2367-hud.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  await api('seekFrame', 6000); await sleep(500); await neutral();
  rec.f6000 = { shot: await shot(sub, '03-f6000-hud.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  await api('seekFrame', 9486); await sleep(900); await neutral();
  rec.endPrompt = { shot: await shot(sub, '04-end-prompt.png'), end: await api('getEndState') };
  await api('closeEndPrompt'); await sleep(500); await neutral();
  rec.endHud = { shot: await shot(sub, '05-end-hud-after-return.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  await openStatsWait(1);
  rec.stats = [];
  for (let tab = 1; tab <= 6; tab++) {
    if (tab > 1) { await api('setStatsTab', tab); await sleep(600); }
    await neutral();
    const st = await stats();
    rec.stats.push({ tab, shot: await shot(sub, `06-stats-tab${tab}.png`), statsOpen: st.open, statsTab: st.tab, tabs: st.tabs });
  }
  await api('closeStats'); await sleep(500); await neutral();
  rec.backToHud = { shot: await shot(sub, '07-back-to-hud.png'), statsOpen: (await stats()).open };
  if (withAttempts) {
    // default (no ?mainmenu=1) tries: real click on the icon, real Esc, debug API calls — all must be no-ops
    const icon = await rect('#menu-open');
    rec.iconRect = icon;
    rec.beforeAttempts = { state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')), statsOpen: (await stats()).open, mm: await mm() };
    await click(icon.cx, icon.cy); await sleep(700); await neutral();
    rec.afterIconClick = { mm: await mm(), statsOpen: (await stats()).open, frame: (await api('getState')).frame, playing: (await api('getState')).playing, shot: await shot(sub, '08-default-after-icon-click.png'), menuDom: await rect('#mainmenu') };
    await key('Escape', 'Escape', 27); await sleep(600); await neutral();
    rec.afterEsc = { mm: await mm(), statsOpen: (await stats()).open, frame: (await api('getState')).frame, shot: await shot(sub, '09-default-after-esc.png') };
    rec.apiOpen = await api('openMainMenu'); await sleep(400);
    rec.apiAct = await api('mainMenuAct', 'stats'); await sleep(800);
    rec.apiFocus = await api('mainMenuFocus', 3); await sleep(300);
    await neutral();
    rec.afterApi = { mm: await mm(), statsOpen: (await stats()).open, frame: (await api('getState')).frame, playing: (await api('getState')).playing, shot: await shot(sub, '10-default-after-api-attempts.png') };
    rec.domHidden = await js(`(()=>{const e=document.querySelector('#mainmenu'); return {hidden: !!e.hidden, display: getComputedStyle(e).display, visibility: getComputedStyle(e).visibility, offsetParent: !!e.offsetParent, items: document.querySelectorAll('#mm-items .mm-hit').length};})()`);
  }
  return rec;
}

try {
  await launch();
  console.log('== B1 baseline (c6 copy)'); const baseline = await defaultFlow('baseline', BASE, false); report.cases.B1_baseline = baseline; console.log('baseline done');
  console.log('== B2 trial default (no flag)'); const trialDefault = await defaultFlow('trial-default', TRIAL, true); report.cases.B2_trial_default = trialDefault; console.log('trial default done');

  // pixel comparisons baseline vs trial-default
  const pairs = Object.keys(shots).filter((k) => k.startsWith('baseline/')).map((k) => ({ base: k, trial: k.replace('baseline/', 'trial-default/') }));
  for (const p of pairs) { const a = shots[p.base], b = shots[p.trial]; if (!b) { report.comparisons.push({ name: p.trial, missing: true }); continue; } report.comparisons.push({ name: p.base.replace('baseline/', ''), baseline_sha256: a.sha256, trial_sha256: b.sha256, bytes: a.bytes, identical: a.sha256 === b.sha256 }); }
  for (const [trialName, baseName] of [['08-default-after-icon-click.png', '05-end-hud-after-return.png'], ['09-default-after-esc.png', '05-end-hud-after-return.png'], ['10-default-after-api-attempts.png', '05-end-hud-after-return.png']]) {
    const a = shots['baseline/' + baseName], b = shots['trial-default/' + trialName]; report.comparisons.push({ name: trialName + ' vs baseline ' + baseName, baseline_sha256: a.sha256, trial_sha256: b.sha256, bytes: b.bytes, identical: a.sha256 === b.sha256 });
  }

  // ---------------- Phase A: opt-in ?mainmenu=1 ----------------
  console.log('== A opt-in'); const A = report.cases.A_optin = {};
  await goto(TRIAL + '/?mainmenu=1');
  await waitFor(async () => { const m = await mm(); return m.loaded && m.fontReady; }, 60000, 'mainmenu prefetch/fonts');
  A.initial = { mm: await mm(), menuDom: await rect('#mainmenu'), icon: await rect('#menu-open'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  A.initialShot = await shot('optin', 'A0-initial-hud-flag-hidden-menu.png');
  await api('seekFrame', 9486); await sleep(900); await neutral();
  A.endPrompt = { end: await api('getEndState'), shot: await shot('optin', 'A0b-end-prompt-with-flag.png') };
  await api('closeEndPrompt'); await sleep(500); await neutral();
  A.hudBefore = { shot: await shot('optin', 'A0c-hud-before-open.png'), state: (({ frame, playing }) => ({ frame, playing }))(await api('getState')) };
  const icon = await rect('#menu-open'); A.iconAtEnd = icon;
  // real mouse click on the HUD menu icon
  await click(icon.cx, icon.cy);
  await waitFor(async () => { const m = await mm(); return m.open && m.visible && m.loaded && m.fontReady; }, 15000, 'menu open'); await sleep(800); await neutral();
  A.openViaIcon = { mm: await mm(), statsOpen: (await stats()).open, shot: await shot('optin', 'A2-menu-open-via-icon.png') };
  console.log('A open:', JSON.stringify({ open: A.openViaIcon.mm.open, fonts: A.openViaIcon.mm.fontReady, drawMs: A.openViaIcon.mm.drawMs, items: A.openViaIcon.mm.items.map((i) => i.act) }));
  // hover sweep: help bar for every row
  const m0 = await mm(); A.hovers = [];
  for (let i = 0; i < 7; i++) { const r = m0.rects[i]; await mouse('mouseMoved', r.x + r.w / 2, r.y + r.h / 2); await sleep(520); const st = await mm(); const it = st.items[i]; A.hovers.push({ i, act: it.act, label: it.label, help: it.help, hover: st.hover, focus: st.focus, note: st.note, active: st.active, shot: await shot('optin', `A3-hover-${i}-${it.act}.png`) }); }
  await mouse('mouseMoved', 6, 6); await sleep(450); A.hoverLeave = { hover: (await mm()).hover, focus: (await mm()).focus };
  // real click on '退出当前游戏' (no backend) -> honest note
  const re = m0.rects[0]; await click(re.x + re.w / 2, re.y + re.h / 2); await sleep(450); await neutral();
  A.clickExit = { mm: await mm(), frame: (await api('getState')).frame, statsOpen: (await stats()).open, shot: await shot('optin', 'A4-note-exit.png') };
  console.log('A exit note:', A.clickExit.mm.note, '| open=', A.clickExit.mm.open);
  // Esc closes (real key)
  await key('Escape', 'Escape', 27); await sleep(600); await neutral();
  A.escClose = { mm: await mm(), frame: (await api('getState')).frame, playing: (await api('getState')).playing, menuDom: await rect('#mainmenu'), shot: await shot('optin', 'A5-after-esc-closed.png') };
  // resume semantics: open while playing pauses, closing resumes
  await api('seekFrame', 3000); await sleep(500); await api('play'); await sleep(800);
  const beforeP = await api('getState'); await key('Escape', 'Escape', 27); await sleep(700);
  const whileOpen = await mm(); const stateOpenPlaying = (await api('getState')).playing;
  await key('Escape', 'Escape', 27); await sleep(1400);
  const afterClose = await mm(); const stateAfter = await api('getState'); await api('pause');
  A.resumeSemantics = { frameBeforeEsc: beforeP.frame, playingBeforeEsc: beforeP.playing, openAfterEsc: whileOpen.open, prevPlaying: whileOpen.prevPlaying, playingWhileMenuOpen: stateOpenPlaying, openAfter2ndEsc: afterClose.open, playingAfterClose: stateAfter.playing, frameMovedWhileMenuOpen: stateAfter.frame > beforeP.frame };
  // back to final frame for keyboard flow
  await api('seekFrame', 9486); await sleep(900); await neutral();
  if ((await api('getEndState')).open) { await api('closeEndPrompt'); await sleep(450); }
  await neutral();
  await key('Escape', 'Escape', 27); await waitFor(async () => (await mm()).open, 8000, 'menu reopen via Esc'); await sleep(650); await neutral();
  A.reopenEsc = { mm: await mm(), shot: await shot('optin', 'A6-menu-open-via-esc.png') };
  const focusSeq = [];
  focusSeq.push({ step: 'initial', focus: (await mm()).focus, hover: (await mm()).hover });
  await key('ArrowUp', 'ArrowUp', 38); await sleep(200); focusSeq.push({ step: 'ArrowUp', focus: (await mm()).focus });
  await key('ArrowDown', 'ArrowDown', 40); await sleep(200); focusSeq.push({ step: 'ArrowDown->0', focus: (await mm()).focus });
  await key('ArrowDown', 'ArrowDown', 40); await sleep(200); focusSeq.push({ step: 'ArrowDown->1(stats)', focus: (await mm()).focus, hover: (await mm()).hover });
  await key('Tab', 'Tab', 9); await sleep(200); focusSeq.push({ step: 'Tab->2', focus: (await mm()).focus });
  await key('Tab', 'Tab', 9, 8); await sleep(200); focusSeq.push({ step: 'Shift+Tab->1', focus: (await mm()).focus });
  await key('ArrowUp', 'ArrowUp', 38); await sleep(200); focusSeq.push({ step: 'ArrowUp->0', focus: (await mm()).focus });
  await key('ArrowDown', 'ArrowDown', 40); await sleep(250); focusSeq.push({ step: 'ArrowDown->1 again', focus: (await mm()).focus });
  A.focusSeq = focusSeq;
  A.beforeEnterShot = await shot('optin', 'A6b-focus-on-stats.png');
  await key('Enter', 'Enter', 13); await sleep(300);
  await waitFor(async () => { const s = await stats(); return s && s.open && s.loaded; }, 15000, 'stats via keyboard'); await sleep(1500); await neutral();
  A.enterStats = { stats: (({ open, tab, headers, tabs }) => ({ open, tab, headers, tabs }))(await stats()), mm: await mm(), shot: await shot('optin', 'A7-stats-opened-via-menu-keyboard.png') };
  console.log('A keyboard stats: open=', A.enterStats.stats.open, 'tab=', A.enterStats.stats.tab);
  // close stats via its own Escape, menu must stay closed
  await key('Escape', 'Escape', 27); await sleep(600); await neutral();
  A.statsEscClose = { statsOpen: (await stats()).open, mm: await mm(), frame: (await api('getState')).frame, shot: await shot('optin', 'A8-after-stats-esc.png') };
  // reopen via icon, close via X (real clicks)
  await click(icon.cx, icon.cy); await waitFor(async () => (await mm()).open, 8000, 'menu open via icon 2'); await sleep(500);
  const msA = await mm(); const cr = msA.closeRect; await click(cr[0] + cr[2] / 2, cr[1] + cr[3] / 2); await sleep(600); await neutral();
  A.closeViaX = { beforeOpen: msA.open, closeRect: cr, after: await mm(), shot: await shot('optin', 'A9-after-close-x.png') };
  // reopen via icon, click icon again -> toggle closed
  await click(icon.cx, icon.cy); await sleep(700); const openT = (await mm()).open; await click(icon.cx, icon.cy); await sleep(600); A.iconToggleClose = { openAfter1st: openT, openAfter2nd: (await mm()).open };
  // reopen via icon, click cancel row -> closes
  await click(icon.cx, icon.cy); await sleep(700); let rs = (await mm()).rects[6]; await click(rs.x + rs.w / 2, rs.y + rs.h / 2); await sleep(600); await neutral();
  A.cancelClick = { afterOpen: openT, after: await mm(), shot: await shot('optin', 'A10-after-cancel.png') };
  // reopen via icon, click '重新开始' row -> approximation: frame 0 paused + toast
  await click(icon.cx, icon.cy); await sleep(700); rs = (await mm()).rects[5]; await mouse('mouseMoved', rs.x + rs.w / 2, rs.y + rs.h / 2); await sleep(500);
  A.restartHoverShot = await shot('optin', 'A11-hover-restart-tooltip.png');
  await mouse('mousePressed', rs.x + rs.w / 2, rs.y + rs.h / 2); await sleep(50); await mouse('mouseReleased', rs.x + rs.w / 2, rs.y + rs.h / 2); await sleep(650); await neutral();
  const stAfter = await api('getState');
  A.restart = { mm: await mm(), frame: stAfter.frame, playing: stAfter.playing, timeMs: stAfter.timeMs, toast: await toastInfo(), shot: await shot('optin', 'A12-restart-approx-frame0.png') };
  console.log('A restart:', JSON.stringify({ frame: A.restart.frame, playing: A.restart.playing, open: A.restart.mm.open, toast: A.restart.toast && A.restart.toast.text }));
  // reopen at frame 0 and click the remaining no-backend rows: options/load/ca/exit -> honest notes, menu stays open, no state change
  await click(icon.cx, icon.cy); await sleep(800);
  A.noBackend = [];
  for (const idx of [4, 2, 3, 0]) { const st0 = await mm(); const r = st0.rects[idx]; const it = st0.items[idx]; await mouse('mouseMoved', r.x + r.w / 2, r.y + r.h / 2); await sleep(260); await mouse('mousePressed', r.x + r.w / 2, r.y + r.h / 2); await sleep(50); await mouse('mouseReleased', r.x + r.w / 2, r.y + r.h / 2); await sleep(380); const st2 = await mm(); const gs = await api('getState'); A.noBackend.push({ idx, act: it.act, label: it.label, expectedNote: '离线回放原型：“' + it.label + '”需要游戏后端，未实现该动作。', note: st2.note, open: st2.open, activeAfter400ms: st2.active, frame: gs.frame, playing: gs.playing, statsOpen: (await stats()).open, shot: await shot('optin', `A13-note-${it.act}.png`) }); }
  // keyboard/playback shortcut swallow + wheel guard while menu is open
  const gBefore = await api('getState'); const camBefore = await api('getCameraState');
  for (const [k, code, vk] of [['ArrowLeft', 'ArrowLeft', 37], ['ArrowRight', 'ArrowRight', 39], [' ', 'Space', 32], ['r', 'KeyR', 82], ['Home', 'Home', 36], ['End', 'End', 35]]) await key(k, code, vk);
  await mouse('mouseWheel', 960, 540, { deltaX: 0, deltaY: 240 }); await sleep(300);
  const gAfter = await api('getState'); const camAfter = await api('getCameraState');
  A.shortcutSwallow = { frameBefore: gBefore.frame, frameAfter: gAfter.frame, playingBefore: gBefore.playing, playingAfter: gAfter.playing, camBefore: camBefore.cam, camAfter: camAfter.cam, mm: { open: (await mm()).open, focus: (await mm()).focus } };
  await key('Escape', 'Escape', 27); await sleep(500);
  A.finalEsc = { mm: await mm(), frame: (await api('getState')).frame, shot: await shot('optin', 'A14-final-esc-closed.png') };
  report.finishedAt = new Date().toISOString();
  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(outDir, 'shots.sha256.json'), JSON.stringify(shots, null, 1));
  const cmpOk = report.comparisons.every((c) => c.identical);
  console.log('COMPARISONS', report.comparisons.length, 'all identical:', cmpOk); for (const c of report.comparisons) console.log(' ', c.identical ? 'EQ ' : 'DIFF', c.name, c.trial_sha256?.slice(0, 16));
  console.log('pageErrors=', pageErrors.length, 'consoleMsgs=', consoleMsgs.length, 'warn/err:', JSON.stringify(consoleMsgs.filter((m) => m.type === 'error' || m.type === 'warning').slice(0, 10)));
  console.log('DONE', outDir);
  try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} await sleep(300); try { chrome.kill(); } catch (_) {}
  process.exit(cmpOk ? 0 : 2);
} catch (e) { console.error('ERROR', e.stack || e); try { fs.writeFileSync(path.join(outDir, 'report-partial.json'), JSON.stringify(report, null, 1)); } catch (_) {} try { chrome?.kill(); } catch (_) {} process.exit(1); }
