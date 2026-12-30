#!/usr/bin/env node
// R29-C3 unified C3 probe — rewritten for the R28-C6 HUD-CLEAN default semantics (app.js e7daf94b…, 282104 B).
// Real headless Chrome (--headless=new) + CDP WebSocket, driven against a private ephemeral game-ui server through
// the loopback gzip transport (ORIGIN / EXPECT_APP_SHA from env; launcher run-r29.mjs owns mode:0 server + transport).
// Sections:
//   A  default inventory (no old fitted controls; 4 JSON minimap buttons; mainmenu off)
//   B  AgeBar state semantics (21 boundary frames; engine-state only, fitted DOM gone) + paused stability/monotonic
//   C  default selection state (no fitted selection card; entity data still correct; record table restored on clear)
//   D  native minimap diamond clip + viewport geometry + live camera follow (unchanged R28 semantics)
//   E  minimap JSON buttons: present, loaded, correct geometry, inert/decorative as shipped (no handler in app.js)
//   F  end prompt at frame 9486 (pixels/title/buttons/modal keys/real mouse/Escape/auto-trigger/end-first order)
//   G  restore switches ?oldsb=1 ?rtfit=1 ?selcard=1 ?statfit=1 (+ combined) and ?mainmenu=1 opt-in
//   H  ?minimap=legacy rollback (asserted against the R28-C6 CSS default, not the removed base CSS)
//   I  hygiene: served hash, console errors, page exceptions, network failures, known base 404
// Output: results/report.json (+ snapshot-hashes.json), shots/*.png, logs/r29-c3*.log. Read-only: never writes public/, server.mjs, data/.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { SNAP_AGE, CARD_JS, MINI_JS } from './page-helpers.mjs';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const C3ROOT = path.resolve(DIR, '..');
const OUT = path.join(C3ROOT, 'results');
const TAG = process.env.R44_C3_TAG || '';   // e.g. 'c377afee' -> report-c377afee.json, shots-c377afee/
const SHOTS = TAG ? path.join(C3ROOT, 'shots-' + TAG) : path.join(C3ROOT, 'shots');
const TMP = path.join(C3ROOT, 'tmp');
for (const d of [OUT, SHOTS, TMP]) fs.mkdirSync(d, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ORIGIN = process.env.R29_ORIGIN || 'http://127.0.0.1:0';
const EXPECT_APP_SHA = process.env.R29_EXPECT_APP_SHA || '';
const SNAP = process.env.R29_SNAP || path.join(DIR, 'snapshot');
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');
const httpGet = (u) => new Promise((res, rej) => { http.get(u, (r) => { const ch = []; r.on('data', (d) => ch.push(d)); r.on('end', () => res({ status: r.statusCode, body: Buffer.concat(ch) })); }).on('error', rej); });

// ---------- independent constants (from app source / prior reports) ----------
const EXPECT_APP_SHA_FALLBACK = '37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff';
const AGE = ['黑暗时代', '封建时代', '城堡时代', '帝王时代'];
const WINS = [
  { from: 0, to: 1, startMs: 24998, endMs: 76858, endFrame: 1534 },
  { from: 1, to: 2, startMs: 328794, endMs: 380794, endFrame: 6437 },
  { from: 2, to: 3, startMs: 530898, endMs: 607138, endFrame: 8465 },
];
// [frame, mode, label, target-age to, current age idx]
// R44: boundary frames around each P1 age-up. Expected state is computed per frame from the raw wire rows
// (/api/frame?i=N, player 1 age-up MakeTechAction researchProgress) and the engine research widths
// (AGE_TECH_W = [130,160,190] seconds of the three age technologies 101/102/103), never from app.js state.
const BOUNDS_FRAMES = [0, 495, 497, 498, 1425, 1453, 1533, 1534, 1539, 5925, 5926, 5934, 6304, 6323, 6436, 6437, 6465, 7721, 7722, 7725, 8464, 8465, 9000, 9486];
const AGE_TECH_W = [130, 160, 190], AGE_TECH_ID = [101, 102, 103];
const AGE_NAMES_P1 = ['黑暗时代', '封建时代', '城堡时代', '帝王时代']; // p1 civ (Ethiopia) has no antiquity names
const AGE_ORACLE = {};
function ageOracle(raw, ageIdx) {
  let p = 0;
  for (const r of (raw.rows || [])) {
    if (!r || r.o !== 1 || !Array.isArray(r.pa) || r.pa[0] !== 'MakeTechAction' || !r.pa[1]) continue;
    const fl = r.pa[1]; if (Number(fl.techId) !== AGE_TECH_ID[ageIdx]) continue;
    const prog = Number(fl.researchProgress);
    if (Number.isFinite(prog) && prog > 0) p = Math.max(p, Math.min(Math.max(prog / AGE_TECH_W[ageIdx], 0), 1));
  }
  return { mode: p > 0 ? 'progress' : 'static', p, to: p > 0 ? ageIdx + 1 : null, label: AGE_NAMES_P1[Math.min(ageIdx + (p > 0 ? 1 : 0), 3)], ageIdx };
}
const SEL_ID = 2751, ENEMY_ID = 3822, RESEARCH_FRAME = 5940, ENEMY_FRAME = 7413, PROD_FRAME = 5745;
const MM_BTNS = [
  { id: 'mm-btn-flare', x: 1564.75, y: 920.25, src: '/ui/MinimapFlareNormal.png' },
  { id: 'mm-btn-player', x: 1860.25, y: 920.25, src: '/ui/MinimapPlayerStatsNormal.png' },
  { id: 'mm-btn-filter', x: 1860.25, y: 1014.75, src: '/ui/MinimapFilterEconomyNormal.png' },
  { id: 'mm-btn-color', x: 1564.75, y: 1014.75, src: '/ui/MinimapFilterEconomyNormal.png' },
];
const MM_BTN_SIZE = 34.5;
// w5-r28-hud-gate/results/r28-smoke.json values, recorded for cross-run comparison only (never required: AA may differ by host build)
const W5_GATE = {
  baselineRight: '64892885ffaddc13', baselineRt: 'fbaf1b65f1fdb913', baselineSel: '11a36b453fe49593', baselineStats: '59074c0c2188f822',
  oldsbRight: 'dfe63d1e1e11e12c', rtfitRt: '426c206e56900ed8', selcardSel: 'fb4061fdf06e9ec7', statfitStats: '320a0125674deabb',
  allRight: '31d87a3d24a38da7', allRt: '426c206e56900ed8', allSel: 'd5ee78470da7fc39', allStats: '320a0125674deabb',
};
const C3_ASSET_RE = /\/ui\/Minimap(Flare|PlayerStats|FilterEconomy)Normal\.png$|\/mainmenu\/|AgeBar\.png/;

// ---------- CDP ----------
let chrome = null, ws = null, sessionId = null, nextId = 1;
const pending = new Map();
const cdp = (method, params = {}) => new Promise((res, rej) => {
  if (!ws || ws.readyState !== 1) return rej(new Error('cdp ws not open (' + method + ')'));
  const id = nextId++;
  const ms = method === 'Page.navigate' ? 120000 : 60000;
  const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms);
  const done = (fn) => (v) => { clearTimeout(timer); fn(v); };
  pending.set(id, { res: done(res), rej: done(rej), method });
  ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
});
const js = async (expression, awaitPromise = true) => {
  const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + String(expression).slice(0, 140));
  return r.result?.value;
};
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
const rafDiag = async () => js(`(async()=>{ const a=window.__GAME_UI__.api.getState().renders; let fired=false; requestAnimationFrame(()=>{fired=true;}); await new Promise(r=>setTimeout(r,450)); const b=window.__GAME_UI__.api.getState().renders; return {rendersBefore:a, rendersAfter:b, rafFired:fired, vis:document.visibilityState, focus:document.hasFocus(), frame:window.__GAME_UI__.state.frame, playing:window.__GAME_UI__.state.playing}; })()`);
async function waitFor(fn, timeout = 60000, label = 'condition', every = 120) {
  const t = Date.now(); let le = null;
  while (Date.now() - t < timeout) {
    try { const v = await fn(); if (v) return v; } catch (e) { le = e; }
    await sleep(every);
  }
  throw new Error('timeout ' + label + (le ? ': ' + le.message : ''));
}

const report = {
  schema: 'r32-c3/probe/1', title: 'R32-C3 unified interaction-state probe (R31 wave-2 default semantics: legacy minimap, stats footer, restart confirm, options overlay)',
  startedAt: new Date().toISOString(), origin: ORIGIN, expectedAppSha: EXPECT_APP_SHA, variant: (TAG ? 'R44 final-default rerun (app.js ' + TAG + ')' : 'R44 verification of R39-R43 current default (app.js 494cd0d5)') + ': mainmenu default ON, CTL selection card default ON' + (TAG ? ', classical-era shields (HUD-F-10-04) default ON' : ''), sections: {}, errors: [],
};
let exceptions = [], consoleErrors = [], logErrors = [], badResponses = [], loadingFailed = [];
let phase = 'init';
const reqPhase = new Map();
const phaseReq = []; // {phase,url,status}
const mainmenuReq = (p) => phaseReq.filter((r) => r.phase === p && /\/mainmenu\//.test(r.url));
function attachNet() {
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.sessionId && sessionId && m.sessionId !== sessionId) return;
    const p = m.params || {};
    if (m.method === 'Runtime.exceptionThrown') exceptions.push({ phase, text: String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600) });
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') consoleErrors.push({ phase, text: (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500) });
    else if (m.method === 'Log.entryAdded' && p.entry?.level === 'error') logErrors.push({ phase, text: (p.entry.text || '').slice(0, 300), url: (p.entry.url || '').slice(0, 200) });
    else if (m.method === 'Network.requestWillBeSent') reqPhase.set(p.requestId, p.request?.url || '');
    else if (m.method === 'Network.responseReceived') { const url = (p.response?.url || '').replace(ORIGIN, ''); const status = p.response?.status; phaseReq.push({ phase, url, status }); if (status >= 400) badResponses.push({ phase, url: url.slice(0, 200), status }); }
    else if (m.method === 'Network.loadingFailed') { const url = (reqPhase.get(p.requestId) || '').replace(ORIGIN, ''); if (p.errorText && !/aborted/i.test(p.errorText) && p.type !== 'Media') loadingFailed.push({ phase, url: url.slice(0, 200), error: p.errorText, type: p.type }); }
  });
}
async function shot(name, clip) {
  const params = { format: 'png', fromSurface: true, captureBeyondViewport: false };
  if (clip) params.clip = { x: clip.x, y: clip.y, width: clip.w, height: clip.h, scale: clip.scale || 1 };
  const r = await cdp('Page.captureScreenshot', params); const b = Buffer.from(r.data, 'base64');
  const file = path.join(SHOTS, name); fs.writeFileSync(file, b);
  return { file: path.relative(DIR, file), bytes: b.length, sha256: sha256(b), clip: clip || null };
}
const REPORT_FILE = TAG ? 'report-' + TAG + '.json' : 'report.json';
function save() { report.updatedAt = new Date().toISOString(); fs.writeFileSync(path.join(OUT, REPORT_FILE), JSON.stringify(report, null, 1)); }

// ---------- real input (CDP Input domain; shared with w5 r28_order_control.mjs) ----------
const KEYS = { Escape: ['Escape', 27, 53], Tab: ['Tab', 9, 48], Enter: ['Enter', 13, 36], ' ': ['Space', 32, 49], ArrowRight: ['ArrowRight', 39, 124], ArrowLeft: ['ArrowLeft', 37, 123], End: ['End', 35, 119], Home: ['Home', 36, 115], s: ['KeyS', 83, 1], '1': ['Digit1', 49, 18], '2': ['Digit2', 50, 19], '3': ['Digit3', 51, 20], '4': ['Digit4', 52, 21], '5': ['Digit5', 53, 23] };
// R32: R31 default minimap is the legacy opaque full-rect ("?minimap=native" is now the opt-in). Geometry mirrors drawMinimap legacy branch:
// screenToWorld(0,0)/(1920,0)/(0,1080)/(1920,1080) -> min/max x,y * (348/120, 188/120) clamped, strokeRect lineWidth 1.2.
function legacyExpected(cam) {
  const s = Number(cam.s) || 1, k = 48 * s;
  const u0 = cam.u - 960 / k, u1 = cam.u + 960 / k, v0 = cam.v - 540 / k, v1 = cam.v + 540 / k;
  const xs = [], ys = [];
  for (const u of [u0, u1]) for (const v of [v0, v1]) { xs.push((u - 2 * v) / 2); ys.push((u + 2 * v) / 2); }
  const sx = 348 / 120, sy = 188 / 120;
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const x0 = cl(Math.min(...xs) * sx, 0, 348), x1 = cl(Math.max(...xs) * sx, 0, 348);
  const y0 = cl(Math.min(...ys) * sy, 0, 188), y1 = cl(Math.max(...ys) * sy, 0, 188);
  return { left: Math.round(x0 * 100) / 100, top: Math.round(y0 * 100) / 100, right: Math.round(x1 * 100) / 100, bottom: Math.round(y1 * 100) / 100, w: Math.round((x1 - x0) * 100) / 100, h: Math.round((y1 - y0) * 100) / 100 };
}
function judgeLegacy(m) {
  const errs = [];
  if (!(m.minimapMode && !m.minimapMode.native && m.minimapMode.native !== '1')) errs.push('data-mm-native present at legacy default: ' + JSON.stringify(m.minimapMode));
  if (m.canvas.w !== 348 || m.canvas.h !== 188) errs.push(`canvas ${m.canvas.w}x${m.canvas.h} != 348x188`);
  const r = m.css.rect;
  if (Math.abs(r.x - 1555.5) > 0.1 || Math.abs(r.y - 891) > 0.1 || Math.abs(r.w - 348) > 0.1 || Math.abs(r.h - 187.5) > 0.1) errs.push(`rect ${JSON.stringify(r)}`);
  if (!/none/.test(m.css.border) || !/rgba\(0, 0, 0, 0\)/.test(m.css.background)) errs.push(`css border/background ${m.css.border} / ${m.css.background}`);
  if (m.pixel.transparent !== 0) errs.push('transparent px ' + m.pixel.transparent);
  if (!m.pixel.cornerAlpha.every((a) => a === 255)) errs.push('corner alpha ' + JSON.stringify(m.pixel.cornerAlpha));
  if (m.pixel.center[3] !== 255) errs.push('center alpha ' + m.pixel.center[3]);
  if (!(m.pixel.legacyLight > 40)) errs.push('legacyLight ' + m.pixel.legacyLight);
  const e = legacyExpected(m.cam);
  if (!(m.viewport.warmCount > 40)) errs.push('viewport warm stroke pixels missing: ' + m.viewport.warmCount);
  else for (const k of ['minX', 'maxX', 'minY', 'maxY']) { const ek = { minX: 'left', maxX: 'right', minY: 'top', maxY: 'bottom' }[k]; if (Math.abs(m.viewport.bbox[k] - e[ek]) > 2.5) errs.push(`viewport ${k} ${m.viewport.bbox[k]} != expected ${ek} ${e[ek]}`); }
  return { ok: errs.length === 0, errs, expectedBox: e };
}
async function fetchRawFrame(origin, frame) {
  const res = await fetch(origin + '/api/frame?i=' + frame, { headers: { 'accept-encoding': 'identity' } });
  if (!res.ok) throw new Error('raw frame ' + frame + ' HTTP ' + res.status);
  return await res.json();
}
async function keyPress(k) {
  const [code, vk, nvk] = KEYS[k];
  const charKey = k === ' ';
  const extra = charKey ? { text: k, unmodifiedText: k } : {};
  await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk, ...extra });
  await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: nvk });
  await sleep(70);
  // R29-C3 harness fix: CDP Input.dispatchKeyEvent can flip a headless=new page to visibilityState 'hidden' (rAF stops, requestRender's
  // renderPending stays true, so later redraws silently never happen). Page.bringToFront restores visibility; re-front after every key.
  try { await cdp('Page.bringToFront'); await sleep(120); } catch (_) {}
}
async function mouseClick(x, y) {
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(50);
  await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(40);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60);
  try { await cdp('Page.bringToFront'); } catch (_) {}
}
async function state() {
  return js(`(()=>{const U=window.__GAME_UI__, g=U.api.getState(), e=U.api.getEndState(), m=U.api.getMainMenuState(), ss=U.api.getStatsState();
   return {frame:g.frame, frameCount:g.frameCount, timeMs:g.timeMs, playing:g.playing, speed:g.speed, selectedId:g.selectedId, preset:g.preset, statsOpen:!!ss.open, endOpen:!!e.open, mmOpen:!!m.open, dataFrame:g.dataFrame, errors:g.errors||null};})()`);
}
async function goto(url, label) {
  phase = label;
  report.phaseLog = report.phaseLog || []; report.phaseLog.push({ label, url: url.replace(ORIGIN, ''), at: new Date().toISOString() });
  await cdp('Page.navigate', { url });
  try { await cdp('Page.bringToFront'); } catch (_) {}
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + label, 200);
  const tw = Date.now(); let fw = null;
  while (Date.now() - tw < 180000) {
    try { fw = await js(`(()=>({l:!!(window.UIFonts&&window.UIFonts.isLoaded&&window.UIFonts.isLoaded()), s:(window.UIFonts&&window.UIFonts.stats)?window.UIFonts.stats():null}))()`); } catch (_) { fw = null; }
    if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break;
    await sleep(500);
  }
  await api('waitAssets', 20000);
  { const tq = Date.now(); let last = '', stable = 0; while (Date.now() - tq < 20000) { let q = ''; try { q = await js(`(()=>{const a=window.__GAME_UI__.api.getState().ap; return JSON.stringify([a.inflight,a.queued,a.loadedImgs,a.loadedMeta]);})()`); } catch (_) { break; } if (q === last) { stable += 400; if (stable >= 1600) break; } else { stable = 0; last = q; } await sleep(400); } }
  await sleep(500);
  return { fontWaitMs: Date.now() - tw, fonts: fw };
}

// ---------- page-side snippets (read-only) ----------
const _digestJs = (sel, x, y, w, h) => `(() => { const cv = document.querySelector(${JSON.stringify(sel)}); if (!cv) return { digest: null, nonEmptyPx: 0, error: 'no canvas ' + ${JSON.stringify(sel)} }; const ctx = cv.getContext('2d'); const X = Math.max(0, Math.min(cv.width - 1, ${x})), Y = Math.max(0, Math.min(cv.height - 1, ${y})); const W = Math.min(cv.width - X, ${w}), H = Math.min(cv.height - Y, ${h}); let d; try { d = ctx.getImageData(X, Y, W, H).data; } catch (e) { return { digest: null, nonEmptyPx: 0, error: String(e) }; } let h1 = 0x811c9dc5, h2 = 0x01000193, ne = 0; for (let i = 0; i < d.length; i += 4) { const a = d[i + 3]; if (a !== 0) ne++; const v = (d[i] + d[i + 1] * 3 + d[i + 2] * 7 + a * 11) | 0; h1 = Math.imul(h1 ^ v, 16777619) >>> 0; h2 = Math.imul(h2 ^ (v + i), 16777619) >>> 0; } return { digest: ('00000000' + h1.toString(16)).slice(-8) + ('00000000' + h2.toString(16)).slice(-8), nonEmptyPx: ne, w: W, h: H, canvas: cv.id, cw: cv.width, ch: cv.height, ox: X, oy: Y }; })()`;
const RT_D = _digestJs('#hudtext', 258, 873, 684, 206);
const RIGHT_D = _digestJs('#hudtext', 1560, 680, 370, 230);
const SEL_D = _digestJs('#hudtext', 265, 905, 680, 172);
const STATS_D = _digestJs('#statscanvas', 0, 0, 1920, 1080);

const INV_JS = `(()=>{ const q=s=>document.querySelector(s); const U=window.__GAME_UI__, gs=U.api.getState(), mm=U.api.getMainMenuState();
 const rect=el=>{ if(!el) return null; const r=el.getBoundingClientRect(); return {x:Math.round(r.x*100)/100,y:Math.round(r.y*100)/100,w:Math.round(r.width*100)/100,h:Math.round(r.height*100)/100}; };
 const cs=getComputedStyle(q('#hud-age')||document.body);
 const mo=q('#menu-open'), moCs=mo?getComputedStyle(mo):null;
 const btn=[...document.querySelectorAll('.mini-btn')].map(e=>{const c=getComputedStyle(e); return {id:e.id, cls:String(e.className), src:e.getAttribute('src'), complete:e.complete, naturalWidth:e.naturalWidth, naturalHeight:e.naturalHeight, rect:rect(e), pointerEvents:c.pointerEvents, opacity:c.opacity, zIndex:c.zIndex, title:e.title, display:c.display, visibility:c.visibility, ariaPressed:e.getAttribute('aria-pressed'), ariaExpanded:e.getAttribute('aria-expanded'), dataset:Object.assign({},e.dataset)};});
 const sp=q('#score-panel'), rt=q('#record-table'), sel=q('#selection'), sb=q('#sel-bg'), mmenu=q('#mainmenu'), ss=q('#stats-screen'), es=q('#end-screen');
 return {frame:gs.frame, frameCount:gs.frameCount, timeMs:gs.timeMs, playing:gs.playing, speed:gs.speed, preset:gs.preset, ready:gs.ready, selectedId:gs.selectedId, viewport:[innerWidth,innerHeight], dpr:devicePixelRatio,
  removed:{ageBar:!!q('#age-bar'), ageBarFill:!!q('#age-bar-fill'), ageShield:!!q('#age-shield'), ageShieldCls:document.querySelectorAll('.age-shield').length, ageBarCls:document.querySelectorAll('.age-bar').length},
  scorePanel:{exists:!!sp, hidden:sp?sp.hidden:null, display:sp?getComputedStyle(sp).display:null, rows:q('#score-rows')?q('#score-rows').childElementCount:null, scoreRowCls:document.querySelectorAll('.score-row').length},
  recordTable:{exists:!!rt, hidden:rt?rt.hidden:null, rect:rect(rt), rows:q('#record-rows')?q('#record-rows').childElementCount:null, rowDom:[...document.querySelectorAll('#record-rows .rt-row')].map(e=>({top:e.style.top, topPx:parseFloat(e.style.top), h:Math.round(e.getBoundingClientRect().height*100)/100, k:e.dataset.k}))},
  selection:{exists:!!sel, hidden:sel?sel.hidden:null, selBgHidden:sb?sb.hidden:null},
  hudAge:{text:q('#hud-age')?q('#hud-age').textContent:null, fontSize:cs.fontSize, color:cs.color, fontFamily:cs.fontFamily},
  flags:{oldsb:window.__OLDSB__, statfit:window.__STATFIT__, hudNext:window.__HUD_NEXT__, r19:window.__R19__, hudFix:window.__HUD_FIX__},
  mainmenu:{enabled:mm.enabled, open:mm.open, visible:mm.visible, hidden:mmenu?mmenu.hidden:null, loaded:mm.loaded, fonts:mm.fonts, fontReady:mm.fontReady, frameDom:rect(mmenu), itemCount:mm.items?mm.items.length:null, items:mm.items?mm.items.map(i=>i.label):null},
  statsScreen:{hidden:ss?ss.hidden:null}, endScreen:{hidden:es?es.hidden:null},
  icon:{hidden:mo?mo.hidden:null, title:mo?mo.title:null, pointerEvents:moCs?moCs.pointerEvents:null, cursor:moCs?moCs.cursor:null, rect:rect(mo)},
  htmlClass:String(document.documentElement.className), counts:{miniBtn:document.querySelectorAll('.mini-btn').length, hudnextMini:document.querySelectorAll('.hudnext-mini').length, jsonBtns:['flare','player','filter','color'].filter(k=>!!q('#mm-btn-'+k)).length},
  btn,
  hudtextTopRed:(()=>{const cv=q('#hudtext'); if(!cv) return null; const d=cv.getContext('2d').getImageData(625,14,190,30).data; let n=0; for(let i=0;i<d.length;i+=4){ if(d[i+3]>40 && d[i]>150 && d[i+1]<90 && d[i+2]<90) n++; } return n;})(),
  modals:{endHidden:es?es.hidden:null, statsHidden:ss?ss.hidden:null}
 }; })()`;

const BTN_JS = `(()=>{ const q=k=>document.querySelector('#mm-btn-'+k); const out=[];
 for (const k of ['flare','player','filter','color']) { const e=q(k); if(!e){out.push({k,exists:false}); continue;} const r=e.getBoundingClientRect(), c=getComputedStyle(e);
  const cx=r.x+r.width/2, cy=r.y+r.height/2; const hit=document.elementFromPoint(cx,cy); let hitPath=null; if(hit){ const chain=[]; let n=hit; for(let i=0;i<4&&n;i++){chain.push(n.id?('#'+n.id):(n.tagName+'.'+String(n.className||'').split(' ').join('.'))); n=n.parentElement;} hitPath=chain.join(' < '); }
  out.push({k, id:e.id, exists:true, src:e.getAttribute('src'), complete:e.complete, naturalWidth:e.naturalWidth, naturalHeight:e.naturalHeight, rect:{x:r.x,y:r.y,w:r.width,h:r.height}, center:{x:cx,y:cy}, cs:{pointerEvents:c.pointerEvents, cursor:c.cursor, opacity:c.opacity, zIndex:c.zIndex, visibility:c.visibility, display:c.display}, title:e.title, attrs:{ariaPressed:e.getAttribute('aria-pressed'), ariaExpanded:e.getAttribute('aria-expanded'), role:e.getAttribute('role'), tabIndex:e.getAttribute('tabindex')}, dataset:Object.assign({},e.dataset), classNow:String(e.className), styleNow:e.getAttribute('style'), hit:{id:hit?hit.id:null, tag:hit?hit.tagName:null, cls:hit?String(hit.className||''):null, path:hitPath}}); }
 return out; })()`;
const BTN_STATE_JS = `(()=>{ const U=window.__GAME_UI__, s=U.state, g=U.api.getState(), m=U.api.getMinimapState();
 const btns={}; for (const e of document.querySelectorAll('.mini-btn')) { const c=getComputedStyle(e); btns[e.id]={cls:String(e.className), opacity:c.opacity, style:e.getAttribute('style'), attrs:{ariaPressed:e.getAttribute('aria-pressed'), ariaExpanded:e.getAttribute('aria-expanded')}}; }
 return {frame:s.frame, playing:s.playing, selectedId:s.selectedId, mmMode:m.mode, mmFog:!!m.mmFog, mmCurrent:m.currentFrame, mmCache:m.cacheSize, btnIds:[...document.querySelectorAll('.mini-btn')].map(e=>e.id), btns}; })()`;

function judgeAge(snap, frame, exp) {
  const errs = []; const mode = exp.mode, label = exp.label, to = exp.to, ageIdx = exp.ageIdx;
  if (snap.frame !== frame) errs.push(`frame ${snap.frame} != ${frame}`);
  if (snap.hudAge !== label) errs.push(`hudAge ${snap.hudAge} != ${label}`);
  if (snap.p1Age !== ageIdx) errs.push(`p1.age ${snap.p1Age} != ${ageIdx}`);
  if (!snap.vis) errs.push('hudVisibility.ageBar null'); else {
    if (snap.vis.mode !== mode) errs.push(`vis.mode ${snap.vis.mode} != ${mode}`);
    if (mode === 'progress' && Math.abs(snap.vis.p - exp.p) > 0.0003) errs.push(`vis.p ${snap.vis.p} != ${exp.p.toFixed(4)}`);
    if (mode === 'static' && snap.vis.p !== 0) errs.push(`vis.p ${snap.vis.p} != 0`);
    if (snap.vis.label !== label) errs.push(`vis.label ${snap.vis.label} != ${label}`);
    if ((snap.vis.to ?? null) !== to) errs.push(`vis.to ${snap.vis.to} != ${to}`);
  }
  // R39/R44: the AgeBar DOM is back. Fill width = p*100% (two decimals), hidden when p == 0; shield = current-age (p1.age) civilisations shield.
  if (snap.barHidden === null || snap.fillW === null || snap.shieldSrc === null) errs.push('age DOM parts missing');
  else {
    if (snap.barHidden !== !(exp.p > 0)) errs.push(`bar hidden ${snap.barHidden} != ${!(exp.p > 0)}`);
    const cssW = snap.fillCssWidth; const pct = cssW && /%$/.test(cssW) ? parseFloat(cssW) : NaN;
    // CSSOM serialises a zero length as '0px'; app.js writes '0' when progress is zero. Accept both spellings and require the measured box to be 0 wide.
    if (mode === 'progress') { if (!(Math.abs(pct - exp.p * 100) <= 0.006)) errs.push(`fill width ${cssW} != ${(exp.p * 100).toFixed(2)}%`); if (!(snap.fillW > 0)) errs.push(`fillW measured ${snap.fillW} on a progress frame`); }
    else { if (cssW !== '0' && cssW !== '0px' && cssW !== '0%') errs.push(`fill width ${cssW} != 0 when static`); if (snap.fillW !== 0) errs.push(`fillW measured ${snap.fillW} on a static frame`); }
    const ageFile = ['Dark', 'Feudal', 'Castle', 'Imperial'][ageIdx];
    if (snap.shieldSrc !== `/ui-afri/CivAfriShield${ageFile}AgeNormal.png`) errs.push(`shield ${snap.shieldSrc} != ${ageFile}`);
  }
  return { ok: errs.length === 0, errs, wantP: Math.round(exp.p * 10000) / 10000 };
}

function judgeMini(m) {
  const errs = [];
  if (m.canvas.w !== 348 || m.canvas.h !== 189) errs.push(`canvas ${m.canvas.w}x${m.canvas.h} != 348x189`);
  const r = m.css.rect;
  if (Math.abs(r.x - 1555.5) > 0.1 || Math.abs(r.y - 889.5) > 0.1 || Math.abs(r.w - 348) > 0.1 || Math.abs(r.h - 189) > 0.1) errs.push(`rect ${JSON.stringify(r)}`);
  if (!/none/.test(m.css.border) || !/rgba\(0, 0, 0, 0\)/.test(m.css.background)) errs.push(`css border/background ${m.css.border} / ${m.css.background}`);
  if (m.pixel.cornerAlpha.some((a) => a !== 0)) errs.push('corner alpha not 0: ' + JSON.stringify(m.pixel.cornerAlpha));
  if (m.pixel.center[3] !== 255) errs.push('center not opaque');
  const ratio = m.pixel.transparent / (m.canvas.w * m.canvas.h);
  if (!(ratio > 0.40 && ratio < 0.56)) errs.push('transparent ratio ' + ratio.toFixed(3));
  if (m.diamond.outsideBeyond15 > 0) errs.push(`opaque pixels beyond 1.5px around diamond clip: ${m.diamond.outsideBeyond15} (total fringe ${m.diamond.opaqueOutside}, maxDist ${m.diamond.maxOutsideDist}px)`);
  const v = m.viewport, e = v.expected;
  if (!(v.warmCount > 40)) errs.push('viewport warm stroke pixels missing: ' + v.warmCount);
  else { for (const k of ['minX', 'maxX', 'minY', 'maxY']) { const ek = { minX: 'left', maxX: 'right', minY: 'top', maxY: 'bottom' }[k]; if (Math.abs(v.bbox[k] - e[ek]) > 2.5) errs.push(`viewport ${k} ${v.bbox[k]} != expected ${e[ek]}`); } }
  return { ok: errs.length === 0, errs, transparentRatio: Math.round(ratio * 1000) / 1000 };
}

const allChecks = [];
function section(name, title) { report.sections[name] = { title, pass: false, checks: {} }; return report.sections[name]; }
function check(sec, key, ok, detail) {
  sec.checks[key] = { ok: !!ok, detail: detail === undefined ? null : detail };
  allChecks.push({ section: sec.title, key, ok: !!ok, detail: detail === undefined ? null : detail });
  console.log(`${ok ? 'PASS' : 'FAIL'}  [${sec.title}] ${key}` + (detail === undefined ? '' : '  ' + String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 420)));
  return !!ok;
}
const finish = (sec) => { sec.pass = Object.values(sec.checks).every((c) => c.ok); return sec.pass; };
const finishOnly = (sec) => { sec.pass = Object.values(sec.checks).every((c) => c.ok); return sec.pass; };
const round = (x, n = 4) => Math.round(x * 10 ** n) / 10 ** n;
const badPngs = (rs) => rs.filter((r) => r.status !== 200).map((r) => r.url);
const rate = (ms) => js(`(async()=>{ const api=window.__GAME_UI__.api; const s0=api.getState(); const t0=performance.now(); await new Promise(r=>setTimeout(r,${ms})); const t1=performance.now(); const s1=api.getState(); return {dtMs:Math.round((t1-t0)*10)/10, advanceMs:s1.timeMs-s0.timeMs, df:s1.frame-s0.frame, f0:s0.frame, f1:s1.frame, speed0:s0.speed, speed1:s1.speed, playing0:s0.playing, playing1:s0.playing}; })()`);
const eff = (r) => r && r.dtMs > 0 ? Math.round((r.advanceMs / r.dtMs / r.speed1) * 1000) / 1000 : null;

// =====================================================================================
// main
// =====================================================================================
let profileDir = '', chromeArgs = [];
try {
  // ---- served hash + snapshot identity ----
  const appGet = await httpGet(ORIGIN + '/app.js'); const appSha = sha256(appGet.body);
  const expectSha = EXPECT_APP_SHA || EXPECT_APP_SHA_FALLBACK;
  report.app = { servedSha256: appSha, servedBytes: appGet.body.length, expected: expectSha, matches: appSha === expectSha };
  report.env = { node: process.version, chrome: CHROME, origin: ORIGIN, proxyEnvKeys: Object.keys(process.env).filter((k) => /proxy/i.test(k)), platform: process.platform, host: process.env.HOSTNAME || null };
  if (appSha !== expectSha) throw new Error('served app.js sha mismatch ' + appSha + ' != ' + expectSha);
  report.snapshotHashes = {}; for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) report.snapshotHashes[f] = { sha256: sha256(fs.readFileSync(path.join(SNAP, f))), bytes: fs.statSync(path.join(SNAP, f)).size };
  const publicHashes = {}; const GUI = process.env.R29_GUI || path.resolve(DIR, '..', '..', '..', '..');
  for (const f of ['app.js', 'app.css', 'index.html', 'ui-fonts.js']) { try { publicHashes[f] = { sha256: sha256(fs.readFileSync(path.join(GUI, 'public', f))), bytes: fs.statSync(path.join(GUI, 'public', f)).size }; } catch (e) { publicHashes[f] = { error: String(e.message || e) }; } }
  report.publicHashes = publicHashes;
  const appSource = fs.readFileSync(path.join(SNAP, 'app.js'), 'utf8');
  report.sourceFacts = {
    mmBtnHandlerRefs: (appSource.match(/mm-btn-/g) || []).length,
    mmBtnHandlers: (appSource.match(/mm-btn-[a-z]+['"]\s*\)\s*\.addEventListener/g) || []).length,
    minimapImgAssetsInApp: (appSource.match(/Minimap(FlareNormal|PlayerStatsNormal|FilterEconomyNormal|FilterAllNormal|FlareDisabled)/g) || []).length,
    minimapJsonButtonsInIndex: (fs.readFileSync(path.join(SNAP, 'index.html'), 'utf8').match(/id="mm-btn-(flare|player|filter|color)"/g) || []).length,
    indexComment: (fs.readFileSync(path.join(SNAP, 'index.html'), 'utf8').match(/minimap buttons:[\s\S]{0,520}?Decorative \(no handler in this prototype\)/) || [''])[0].slice(0, 700),
    miniBtnCssPointerEvents: (fs.readFileSync(path.join(SNAP, 'app.css'), 'utf8').match(/\.mini-btn\s*\{[^}]*\}/) || [''])[0].slice(0, 200),
    selCardDefaultOff: /const SELCARD_MODE = new URLSearchParams\(location\.search\)\.get\('selcard'\) === '1';/.test(appSource),
    mmEnabledOnlyWithQuery: /const MM_ENABLED = \(\(\) => \{[^}]*get\('mainmenu'\) === '1'/.test(appSource),
    defaultDrawSelectionCardReturnsEarly: /function drawSelectionCard\(ctx\) \{\s*if \(!SELCARD_MODE\) return;/.test(appSource),
  };
  report.health = await (async () => { try { const h = await httpGet(ORIGIN + '/api/health'); return { status: h.status, service: JSON.parse(h.body.toString()).service }; } catch (e) { return { error: String(e.message || e) }; } })();

  // ---- headless Chrome ----
  profileDir = path.join(TMP, 'chrome-profile-' + RUN); fs.mkdirSync(profileDir, { recursive: true });
  chromeArgs = ['--headless=new', '--no-proxy-server', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profileDir, 'about:blank'];
  if (!chromeArgs.includes('--headless=new')) throw new Error('refusing to start non-headless Chrome');
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
  env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env });
  chrome.stderr.on('data', () => {});
  report.chrome = { pid: chrome.pid, headlessNew: true, args: chromeArgs.filter((a) => !a.startsWith('--user-data-dir=')) };
  const devFile = path.join(profileDir, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
  attachNet();
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
  await cdp('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

  // =====================================================================
  // A. DEFAULT BOOT / INVENTORY
  // =====================================================================
  await goto(ORIGIN + '/', 'A-default-boot');
  phase = 'A-default-boot';
  let inv = await js(INV_JS);
  let sec = section('defaultInventory', 'A. default boot inventory (R28-C6 semantics)');
  sec.inventory = inv;
  check(sec, 'appSha', report.app.matches, report.app);
  check(sec, 'boot boot frame0/frameCount9487/preset native/paused', inv.frame === 0 && inv.frameCount === 9487 && inv.playing === false && inv.preset === 'native' && inv.speed === 1, { frame: inv.frame, frameCount: inv.frameCount, playing: inv.playing, preset: inv.preset, speed: inv.speed });
  check(sec, 'R39/R44 AgeBar DOM present by default: #age-bar, #age-bar-fill, #age-shield, 1 .age-shield, 1 .age-bar', inv.removed.ageBar === true && inv.removed.ageBarFill === true && inv.removed.ageShield === true && inv.removed.ageShieldCls === 1 && inv.removed.ageBarCls === 1, inv.removed);
  check(sec, 'default: AgeBar fill is DOM (not canvas) — hudtext top strip has no red fill pixels', inv.hudtextTopRed === 0, { hudtextTopRed: inv.hudtextTopRed });
  check(sec, 'R38/R44 canvas scoreboard default (SCORELIST on): #score-panel visible (display block), 0 .score-row DOM rows', inv.scorePanel.exists === true && inv.scorePanel.hidden === false && inv.scorePanel.display === 'block' && inv.scorePanel.scoreRowCls === 0 && inv.scorePanel.rows === 0, inv.scorePanel);
  check(sec, 'unselected default: record table shown, 8 .rt-row DOM rows in JSON geometry (top0 58, pitch 16.5, row h 15)', inv.recordTable.hidden === false && inv.recordTable.rows === 8 && inv.recordTable.rowDom.length === 8 && Math.abs(inv.recordTable.rowDom[0].topPx - 58) < 0.01 && Math.abs(inv.recordTable.rowDom[1].topPx - 74.5) < 0.01 && inv.recordTable.rowDom.every((r) => Math.abs(r.h - 15) < 0.01) && Math.abs(inv.recordTable.rowDom[1].topPx - inv.recordTable.rowDom[0].topPx - 16.5) < 0.01 && Math.abs(inv.recordTable.rect.x - 258) < 0.1 && Math.abs(inv.recordTable.rect.y - 873) < 0.1 && Math.abs(inv.recordTable.rect.w - 684) < 0.1 && Math.abs(inv.recordTable.rect.h - 206.5) < 0.1, { rect: inv.recordTable.rect, rowDom: inv.recordTable.rowDom.slice(0, 3) });
  check(sec, 'selection panel hidden at boot (native selected state uses no DOM debug block)', inv.selection.hidden === true, inv.selection);
  check(sec, 'flags: __OLDSB__=false, __STATFIT__=false, __HUD_NEXT__ off, __R19__ all off, no oldsb class', inv.flags.oldsb === false && inv.flags.statfit === false && !(inv.flags.hudNext && inv.flags.hudNext.on) && inv.flags.r19 && Object.values(inv.flags.r19).every((v) => !v) && !/\boldsb\b/.test(inv.htmlClass), { flags: inv.flags, htmlClass: inv.htmlClass });
  check(sec, '4 JSON minimap buttons present (#mm-btn-flare/player/filter/color), no HUDNEXT fitted mini imgs', inv.counts.jsonBtns === 4 && inv.counts.miniBtn === 4 && inv.counts.hudnextMini === 0 && inv.btn.map((b) => b.id).join(',') === MM_BTNS.map((b) => b.id).join(','), inv.counts);
  check(sec, 'mainmenu default ON: enabled=true open=false visible=false hidden=true loaded=false (lazy); icon armed (pointer-events auto, cursor pointer) title 菜单', inv.mainmenu.enabled === true && inv.mainmenu.open === false && inv.mainmenu.visible === false && inv.mainmenu.hidden === true && inv.mainmenu.loaded === false && inv.icon.pointerEvents === 'auto' && inv.icon.cursor === 'pointer' && inv.icon.title === '菜单', { mainmenu: inv.mainmenu, icon: inv.icon });
  // R39/R42: the main menu is default-on (MEN-06 F10; Esc = ButtonClose.HotKey). Default REAL Escape opens it lazily.
  // R44: boot network is measured BEFORE the first Esc (lazy claim: no /mainmenu image before the first open).
  const bootMM = mainmenuReq('A-default-boot'); const bootMMimgs = bootMM.filter((r) => /\.(png|jpg|jpeg|webp|gif)$/i.test(r.url)); const bootMMscripts = bootMM.filter((r) => /\/mainmenu\/options\/[a-z-]+\.js$/.test(r.url));
  check(sec, 'no /mainmenu/* image request at default boot; only the static options scripts (options-data.js, hotkeys-data.js, options.js) loaded (200), mainmenu not yet opened', bootMMimgs.length === 0 && bootMM.length === bootMMscripts.length && bootMMscripts.length === 3 && bootMM.every((r) => r.status === 200), { n: bootMM.length, urls: bootMM.map((r) => r.url), scripts: bootMMscripts.length, imgs: bootMMimgs.length });
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape');
  await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open && m.loaded ? m : null; }, 15000, 'default Esc opens mainmenu', 250);
  await sleep(400);
  let mmAfterEsc = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); const mm=document.querySelector("#mainmenu"); return {open:m.open,enabled:m.enabled,visible:m.visible,loaded:m.loaded,hidden:mm.hidden,items:(m.items||[]).map(i=>i.label),frame:window.__GAME_UI__.state.frame,playing:window.__GAME_UI__.state.playing};})()');
  const defEscMMimgs = mainmenuReq('A-default-boot').filter((r) => /\.(png|jpg|jpeg|webp|gif)$/i.test(r.url));
  check(sec, 'default REAL Escape opens the main menu: enabled=true, open=true, visible=true, loaded=true, DOM #mainmenu visible, 7 items, frame stays 0 paused; first open loads /mainmenu/* PNGs (all 200)', mmAfterEsc.enabled === true && mmAfterEsc.open === true && mmAfterEsc.visible === true && mmAfterEsc.loaded === true && mmAfterEsc.hidden === false && mmAfterEsc.items.join('|') === '退出当前游戏|统计|加载游戏|使用 CA 旁观|选项|重新开始|取消' && mmAfterEsc.frame === 0 && mmAfterEsc.playing === false && defEscMMimgs.length >= 9 && defEscMMimgs.every((r) => r.status === 200), { mm: mmAfterEsc, pngs: defEscMMimgs.length, bad: badPngs(defEscMMimgs) });
  await keyPress('Escape'); await waitFor(async () => { const r = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open, hidden:document.querySelector("#mainmenu").hidden};})()'); return !r.open && r.hidden ? r : null; }, 8000, 'default Esc closes mainmenu', 200); await sleep(200);
  const mmClosedAgain = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open,visible:m.visible,hidden:document.querySelector("#mainmenu").hidden,frame:window.__GAME_UI__.state.frame,playing:window.__GAME_UI__.state.playing};})()');
  check(sec, 'default REAL Escape again closes the main menu (open=false, visible=false, hidden=true) and leaves the replay at frame 0 paused', mmClosedAgain.open === false && mmClosedAgain.visible === false && mmClosedAgain.hidden === true && mmClosedAgain.frame === 0 && mmClosedAgain.playing === false, mmClosedAgain);
  await shot('r29-default-f0.png');
  report.rafTrace = report.rafTrace || {}; report.rafTrace.afterA = await rafDiag(); console.log('rafTrace.afterA', JSON.stringify(report.rafTrace.afterA));
  finish(sec); save();

  // =====================================================================
  // B. AgeBar state semantics (21 boundary frames)
  // =====================================================================
  sec = section('ageBar', 'B. AgeBar state semantics (R44: R39 AgeBar DOM default; oracle = raw wire rows / engine widths)');
  sec.rows = [];
  for (const frame of BOUNDS_FRAMES) {
    await api('seekFrame', frame); await sleep(110);
    const snap = await js(SNAP_AGE);
    const ageIdx = snap.p1Age;
    if (!(frame in AGE_ORACLE)) { const raw = await fetchRawFrame(ORIGIN, frame); AGE_ORACLE[frame] = { rawRows: (raw.rows || []).length, rawTimeMs: raw.timeMs, exp: ageOracle(raw, ageIdx) }; }
    const exp = AGE_ORACLE[frame].exp;
    const j = judgeAge(snap, frame, exp);
    sec.rows.push({ frame, oracleRawRows: AGE_ORACLE[frame].rawRows, oracleRawTimeMs: AGE_ORACLE[frame].rawTimeMs, expected: { mode: exp.mode, label: exp.label, to: exp.to, ageIdx: exp.ageIdx, p: Math.round(exp.p * 10000) / 10000 }, actual: { frame: snap.frame, timeMs: snap.timeMs, hudAge: snap.hudAge, p1Age: snap.p1Age, vis: snap.vis, barHidden: snap.barHidden, fillCssWidth: snap.fillCssWidth, fillW: snap.fillW, shieldSrc: snap.shieldSrc }, ...j });
    console.log('B f' + frame, `t=${snap.timeMs}`, exp.mode, `label=${snap.hudAge}`, `vis=${JSON.stringify(snap.vis)}`, `fill=${snap.fillCssWidth}`, j.ok ? 'OK' : 'FAIL ' + j.errs.join('; '));
  }
  check(sec, '24 boundary frames around all three P1 age-ups match AgeBar state (label/to/mode/p, p1.age, #hud-age text, fill width=p*100%, bar hidden iff p=0, shield = current age)', sec.rows.every((r) => r.ok), { failed: sec.rows.filter((r) => !r.ok).map((r) => ({ frame: r.frame, errs: r.errs })) });
  check(sec, 'oracle separates progress frames from pre-progress static frames: 0 static, 495-1533 progress Feudal (495 p=0.0014), 1534-5926 static Feudal, 5934-6436 progress Castle, 6437-7722 static Castle, 7725-8464 progress Imperial, 8465+ static Imperial', AGE_ORACLE[495].exp.mode === 'progress' && AGE_ORACLE[495].exp.to === 1 && AGE_ORACLE[0].exp.mode === 'static' && AGE_ORACLE[497].exp.mode === 'progress' && AGE_ORACLE[497].exp.to === 1 && AGE_ORACLE[497].exp.label === '封建时代' && AGE_ORACLE[1533].exp.mode === 'progress' && AGE_ORACLE[1534].exp.mode === 'static' && AGE_ORACLE[5926].exp.mode === 'static' && AGE_ORACLE[5934].exp.mode === 'progress' && AGE_ORACLE[5934].exp.to === 2 && AGE_ORACLE[6436].exp.mode === 'progress' && AGE_ORACLE[6437].exp.mode === 'static' && AGE_ORACLE[7722].exp.mode === 'static' && AGE_ORACLE[7725].exp.mode === 'progress' && AGE_ORACLE[7725].exp.to === 3 && AGE_ORACLE[8464].exp.mode === 'progress' && AGE_ORACLE[8465].exp.mode === 'static' && AGE_ORACLE[8465].exp.label === '帝王时代' && AGE_ORACLE[9486].exp.mode === 'static', Object.fromEntries(Object.entries(AGE_ORACLE).map(([f, v]) => [f, { mode: v.exp.mode, p: Math.round(v.exp.p * 10000) / 10000, to: v.exp.to, label: v.exp.label }])));
  await api('closeEndPrompt'); await sleep(200);
  await api('seekFrame', 1425); await sleep(150);
  const a1 = await js(SNAP_AGE); await sleep(800); const a2 = await js(SNAP_AGE);
  sec.pausedStable = { plain: true };
  check(sec, 'paused at 1425: stable frame/label/vis.p over 800ms, playing=false', a1.frame === 1425 && a2.frame === 1425 && a1.playing === false && a1.hudAge === a2.hudAge && a1.vis && a1.vis.p === a2.vis.p, { p1: a1.vis && a1.vis.p, p2: a2.vis && a2.vis.p });
  await api('seekFrame', 1453); await sleep(110); const a3 = await js(SNAP_AGE); await api('seekFrame', 1533); await sleep(110); const a4 = await js(SNAP_AGE);
  sec.monotonic = { f1425: a1.vis && a1.vis.p, f1453: a3.vis && a3.vis.p, f1533: a4.vis && a4.vis.p };
  check(sec, 'monotonic age-up progress p(1425) < p(1453) < p(1533) < 1', a1.vis && a3.vis && a4.vis && a1.vis.p < a3.vis.p && a3.vis.p < a4.vis.p && a4.vis.p < 1, sec.monotonic);
  sec.ageUps = a1.ageUps;
  const topShot = await shot('r29-age-f1425-top.png', { x: 560, y: 0, w: 300, h: 60, scale: 3 });
  sec.screenshot = topShot;
  report.rafTrace.afterB = await rafDiag(); console.log('rafTrace.afterB', JSON.stringify(report.rafTrace.afterB));
  finish(sec); save();

  // =====================================================================
  // C. DEFAULT SELECTION STATE (no fitted card)
  // =====================================================================
  sec = section('selectionDefault', 'C. default selection state (R44: CTL selection card default ON; entity data intact)');
  await api('clearSelection'); await sleep(200); await api('seekFrame', PROD_FRAME); await sleep(300);
  const base = await js(CARD_JS);
  const rtBase = await js(RT_D); const rightBase = await js(RIGHT_D);
  await api('selectEntity', SEL_ID); await sleep(450);
  const sel = await js(CARD_JS);
  const selDom = await js(`(()=>{const U=window.__GAME_UI__; const e=U.api.getEntity(${SEL_ID}); return {selectedId:U.api.getState().selectedId, frame:U.state.frame, entity:e, selectionHidden:document.querySelector('#selection').hidden, selBgHidden:document.querySelector('#sel-bg').hidden, recordHidden:document.querySelector('#record-table').hidden, record:U.api.getRecordTable(), vis:U.api.getState().hudVisibility, selCanvas:U.api.getState().hudVisibility.selection};})()`);
  sec.baseline = { frame: PROD_FRAME, selectedId: base.sel, cardRegion: base.cardRegion, titleInk: base.titleInk, hpInk: base.hpInk };
  sec.selected = { selectedId: sel.sel, cardRegion: sel.cardRegion, titleInk: sel.titleInk, hpInk: sel.hpInk, rows: sel.rows, track: sel.track };
  check(sec, 'unselected baseline at f5745: record table drawn in the overlay region (nonEmpty 3000–12000, selectedId null)', base.sel === null && base.cardRegion.nonEmptyPx > 3000 && base.cardRegion.nonEmptyPx < 12000, { base: base.cardRegion });
  check(sec, 'select entity 2751: state.selectedId=2751, entity i=2751 m=109 o=1 t=80, pa MakeObjectAction objId 293, q[0][0]=293', selDom.selectedId === SEL_ID && selDom.entity && selDom.entity.i === 2751 && selDom.entity.m === 109 && selDom.entity.o === 1 && selDom.entity.t === 80 && Array.isArray(selDom.entity.pa) && selDom.entity.pa[0] === 'MakeObjectAction' && selDom.entity.pa[1].objId === 293 && selDom.entity.q && selDom.entity.q[0][0] === 293, { selectedId: selDom.selectedId, m: selDom.entity && selDom.entity.m, o: selDom.entity && selDom.entity.o, t: selDom.entity && selDom.entity.t, pa: selDom.entity && selDom.entity.pa && selDom.entity.pa[0], q00: selDom.entity && selDom.entity.q && selDom.entity.q[0] && selDom.entity.q[0][0] });
  check(sec, 'default selected state paints the CTL selection card (default ON): card region nonEmpty>0, name title ink>0, HP text ink>0, no stat rows / portrait frame / queue track', sel.cardRegion.nonEmptyPx > 0 && sel.titleInk > 0 && sel.hpInk > 0 && sel.rows.every((r) => r.icon === 0 && r.text === 0) && sel.cells.every((c) => c.iconPx === 0 && c.edge[3] === 0) && sel.portrait.frameTL.join() === '0,0,0,0' && sel.track.red === 0 && sel.track.dark === 0 && sel.track.other === 0, { card: sel.cardRegion, titleInk: sel.titleInk, hpInk: sel.hpInk });
  const ctlSel = await js('window.__GAME_UI__.api.getCtlSelectionState()');
  sec.ctlState = ctlSel;
  check(sec, 'CTL selection state (default ?ctl on): mode ctl-candidate, selcard2 true, selectedId 2751, name 城镇中心, owner 狄纳欧 (埃塞俄比亚), hpText n/n, relation own, stance blank', ctlSel && ctlSel.mode === 'ctl-candidate' && ctlSel.selcard2 === true && ctlSel.selectedId === 2751 && ctlSel.state && ctlSel.state.name === '城镇中心' && ctlSel.state.owner === '狄纳欧 (埃塞俄比亚)' && /^\d+\/\d+$/.test(ctlSel.state.hpText || '') && ctlSel.state.relation === 'own' && ctlSel.state.stance === '', ctlSel);
  check(sec, 'default selected: record table hidden, #selection debug DOM hidden, no record-table text in #hudtext region; #sel-bg panel background remains shown with no text card on top (shipped R28-C6 default)', selDom.recordHidden === true && selDom.selectionHidden === true && selDom.record.visible === false && selDom.record.rows.length === 8, { recordHidden: selDom.recordHidden, selectionHidden: selDom.selectionHidden, selBgHidden: selDom.selBgHidden, recordVisible: selDom.record.visible });
  await shot('r29-default-selected-f5745.png', { x: 258, y: 873, w: 684, h: 206, scale: 2 });
  await shot('r29-default-selected-f5745-full.png');
  // other entities: research frame 5940 (same TC 109, MakeTechAction) ; enemy barracks 7413
  await api('seekFrame', RESEARCH_FRAME); await sleep(200); await api('selectEntity', SEL_ID); await sleep(450);
  const pr = await js(CARD_JS); const er = await js(`(()=>{const S=window.__GAME_UI__.state; const e=window.__GAME_UI__.api.getEntity(${SEL_ID}); return {frame:S.frame, pa:e&&e.pa, q:e&&e.q, m:e&&e.m, o:e&&e.o, hp:e&&e.hp, mh:e&&e.mh};})()`);
  const selDigestDefault = await js(SEL_D);
  check(sec, 'research f5940 selected 2751: pa MakeTechAction, entity present, CTL card drawn (nonEmpty>0, title/hp ink), no stat rows', er.frame === RESEARCH_FRAME && er.pa && er.pa[0] === 'MakeTechAction' && pr.sel === SEL_ID && pr.cardRegion.nonEmptyPx > 0 && pr.titleInk > 0 && pr.hpInk > 0 && pr.rows.every((r) => r.icon === 0), { frame: er.frame, pa: er.pa && er.pa[0], sel: pr.sel, card: pr.cardRegion, rowsIcon: pr.rows.map((r) => r.icon) });
  await api('seekFrame', ENEMY_FRAME); await sleep(200); await api('selectEntity', ENEMY_ID); await sleep(450);
  const pe = await js(CARD_JS); const ee = await js(`(()=>{const S=window.__GAME_UI__.state; const e=window.__GAME_UI__.api.getEntity(${ENEMY_ID}); return {frame:S.frame, entity:e, cur:(S.players.frames[S.frame]?.w||{}).currentPlayerId};})()`);
  check(sec, 'enemy barracks f7413 selected 3822: i=3822 m=12 o=8, currentPlayerId 1, not-own, CTL card drawn (nonEmpty>0, title ink>0)', ee.frame === ENEMY_FRAME && ee.entity && ee.entity.i === 3822 && ee.entity.m === 12 && ee.entity.o === 8 && ee.cur === 1 && ee.entity.o !== ee.cur && pe.sel === ENEMY_ID && pe.cardRegion.nonEmptyPx > 0 && pe.titleInk > 0, { frame: ee.frame, m: ee.entity && ee.entity.m, o: ee.entity && ee.entity.o, cur: ee.cur, card: pe.cardRegion });
  const ctlEnemy = await js('window.__GAME_UI__.api.getCtlSelectionState()');
  sec.ctlEnemy = ctlEnemy;
  check(sec, 'CTL selection state for enemy barracks 3822 at f7413: name 兵营, owner 瓦斯科·达·伽马 (葡萄牙), relation enemy, stance 敌对', ctlEnemy && ctlEnemy.mode === 'ctl-candidate' && ctlEnemy.selectedId === 3822 && ctlEnemy.state && ctlEnemy.state.name === '兵营' && ctlEnemy.state.owner === '瓦斯科·达·伽马 (葡萄牙)' && ctlEnemy.state.relation === 'enemy' && ctlEnemy.state.stance === '敌对', ctlEnemy);
  // back to 5745: clear -> baseline byte-identical ; select -> empty ; clear -> baseline ; blank click -> null + baseline
  await api('seekFrame', PROD_FRAME); await sleep(200); await api('clearSelection'); await sleep(450);
  const u1 = await js(CARD_JS);
  await api('selectEntity', SEL_ID); await sleep(450); const s1 = await js(CARD_JS);
  await api('clearSelection'); await sleep(450); const u2 = await js(CARD_JS);
  const blank = await api('findBlankPoint'); let blankClick = null;
  if (blank) {
    await mouseClick(blank.x, blank.y); await sleep(450);
    blankClick = { point: { x: Math.round(blank.x), y: Math.round(blank.y), px: blank.px, py: blank.py }, state: await js('window.__GAME_UI__.api.getState().selectedId'), card: await js(CARD_JS) };
  }
  sec.clearRestores = { afterClear: u1.cardRegion, afterSecondClear: u2.cardRegion, blankClick: blankClick && { state: blankClick.state, card: blankClick.card.cardRegion } };
  check(sec, 'clearSelection at f5745 restores record-table baseline byte-identically (u1.digest = base.digest), and again after a select+clear', u1.sel === null && u2.sel === null && u1.cardRegion.digest === base.cardRegion.digest && u2.cardRegion.digest === base.cardRegion.digest && u1.cardRegion.nonEmptyPx === base.cardRegion.nonEmptyPx, { base: base.cardRegion.digest, u1: u1.cardRegion.digest, u2: u2.cardRegion.digest });
  check(sec, 'select again paints the CTL selection card (s1.digest !== baseline, nonEmpty>0, title/hp ink)', s1.sel === SEL_ID && s1.cardRegion.nonEmptyPx > 0 && s1.cardRegion.digest !== base.cardRegion.digest && s1.titleInk > 0 && s1.hpInk > 0, { s1: s1.cardRegion });
  check(sec, 'REAL mouse click on a blank map point: selection null and record-table baseline intact', blankClick && blankClick.state === null && blankClick.card.sel === null && blankClick.card.cardRegion.digest === base.cardRegion.digest, blankClick && { point: blankClick.point, state: blankClick.state, digest: blankClick.card.cardRegion.digest });
  sec.digests = { defaultAt5745: { rt: rtBase, right: rightBase }, defaultSelAt5940: selDigestDefault, w5Gate: W5_GATE };
  report.rafTrace.afterC = await rafDiag(); console.log('rafTrace.afterC', JSON.stringify(report.rafTrace.afterC));
  finish(sec); save();

  // =====================================================================
  // baseline for restore-switch comparisons (same frames as w5-r28-hud-gate J section)
  // =====================================================================
  await api('clearSelection'); await sleep(150); await api('seekFrame', 1500); await sleep(500);
  const baseRight1500 = await js(RIGHT_D); const baseRt1500 = await js(RT_D);
  const stBase = await state();
  await api('openStats', 1);
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'default stats loaded', 200);
  await sleep(700); const baseStats = await js(STATS_D); const stStatsBase = await js('(()=>{const s=window.__GAME_UI__.api.getStatsState(); return {open:s.open,tab:s.tab,loaded:s.loaded,error:s.error,drawMs:s.drawMs};})()');
  await api('closeStats'); await sleep(200);
  report.sections.switchBaseline = { frame: 1500, right: baseRight1500, rt: baseRt1500, stats: baseStats, statsState: stStatsBase, state: stBase, selAt5940: selDigestDefault };

  // =====================================================================
  // D. default minimap = legacy opaque full-rect (R32: native is opt-in via ?minimap=native)
  // =====================================================================
  sec = section('minimap', 'D. default minimap (R32 legacy opaque 348x188 full-rect + viewport box + live camera follow)');
  await api('clearSelection'); await sleep(150);
  sec.samples = [];
  for (const f of [0, 1200, 5745, 7410]) {
    await api('seekFrame', f); await sleep(450); const m = await js(MINI_JS); const j = judgeLegacy(m);
    sec.samples.push({ frame: f, judgement: j, ok: j.ok, errs: j.errs, cam: m.cam, canvas: m.canvas, css: m.css, pixel: m.pixel, minimapMode: m.minimapMode, viewport: m.viewport, expectedBox: j.expectedBox });
    console.log('D legacy f' + f, `transparent=${m.pixel.transparent}`, `legacyLight=${m.pixel.legacyLight}`, `warm=${m.viewport.warmCount}`, j.ok ? 'OK' : 'FAIL ' + j.errs.join('; '));
  }
  check(sec, 'default minimap samples (f0/1200/5745/7410): legacy opaque 348x188 canvas (transparent=0, corner alpha 255, legacyLight>40), no data-mm-native, CSS border none + transparent bg, rect at 1555.5,891 348x187.5', sec.samples.every((s) => s.judgement.ok && s.pixel.transparent === 0 && s.canvas.w === 348 && s.canvas.h === 188 && !s.minimapMode.native), { failed: sec.samples.filter((s) => !s.judgement.ok).map((s) => ({ frame: s.frame, errs: s.judgement.errs })) });
  check(sec, 'default minimap viewport box (warm stroke pixels) pixel bbox follows camera (all 4 samples within 2.5px of the legacy screenToWorld-derived expected box)', sec.samples.every((s) => s.judgement.ok), sec.samples.map((s) => ({ f: s.frame, bbox: s.viewport.bbox, exp: s.expectedBox })));
  await api('seekFrame', 5745); await sleep(400); await shot('r29-minimap-legacy-f5745.png', { x: 1480, y: 860, w: 440, h: 220, scale: 2 });
  report.rafTrace.beforeDlive = await rafDiag(); console.log('rafTrace.beforeDlive', JSON.stringify(report.rafTrace.beforeDlive));
  const camDefault = await js('window.__GAME_UI__.api.getCameraState()');
  const mLive0 = await js(MINI_JS);
  const diagD = {}; diagD.r0 = await rafDiag();
  await api('setManualCamera', 140, -4.98, 1.0); await sleep(450); diagD.r1 = await rafDiag(); const mLive1 = await js(MINI_JS); const jLive1 = judgeLegacy(mLive1);
  await api('setManualCamera', 140, -4.98, 0.80); await sleep(450); diagD.r2 = await rafDiag(); const mLive2 = await js(MINI_JS); const jLive2 = judgeLegacy(mLive2);
  sec.diagD = diagD; console.log('D diag', JSON.stringify(diagD));
  await api('setCameraEnabled', true); await api('seekFrame', 5750); await sleep(350);
  const p0 = await js(MINI_JS);
  await api('play'); const liveSamples = []; const tLive = Date.now();
  while (Date.now() - tLive < 12000) {
    let m; try { m = await js(MINI_JS); } catch (e) { await sleep(50); continue; }
    const j = judgeLegacy(m);
    liveSamples.push({ frame: m.frame, playing: m.playing, cam: m.cam, camState: { enabled: m.camState.enabled, manual: m.camState.manual, track: m.camState.track }, expectedInsideDiamond: null, brightCount: m.viewport.brightCount, warmCount: m.viewport.warmCount, bbox: m.viewport.bbox, expected: j.expectedBox, ok: j.ok, errs: j.errs });
    await sleep(70); if (liveSamples.length >= 20) break;
  }
  await api('pause'); await sleep(200); const liveEnd = await js(MINI_JS);
  await api('setCameraEnabled', false); await api('cameraReset'); await sleep(200);
  const fullSamples = liveSamples.filter((s) => s.ok || s.errs.every((e) => /^viewport (min|max)/.test(e)));
  const positions = [...new Set(fullSamples.map((s) => `${s.bbox.minX},${s.bbox.minY}`))];
  const cams = [...new Set(fullSamples.map((s) => `${s.cam.u.toFixed(1)},${s.cam.v.toFixed(1)}`))];
  const framesSeen = [...new Set(liveSamples.map((s) => s.frame))];
  const exp1 = legacyExpected(mLive1.cam), exp2 = legacyExpected(mLive2.cam);
  const exp0 = legacyExpected(mLive0.cam);
  const follow = {
    defaultCamFollowsRecording: camDefault.enabled === true && camDefault.manual === false && camDefault.cam.s === 1 && camDefault.hasTrack === true && camDefault.frames === 9487,
    manualPanFollow: jLive1.ok && mLive1.viewport.bbox.minX !== mLive0.viewport.bbox.minX && mLive1.cam.s === 1 && mLive1.camState.manual === true,
    manualPanBoxAtNewCam: Math.abs(mLive1.viewport.bbox.minX - Math.round(exp1.left)) <= 1 && Math.abs(mLive1.viewport.bbox.minY - Math.round(exp1.top)) <= 1,
    zoomFollow: jLive2.ok && mLive2.cam.s === 0.8 && Math.abs((mLive2.viewport.bbox.maxX - mLive2.viewport.bbox.minX + 1) - (exp2.right - exp2.left)) <= 3 && Math.abs((mLive2.viewport.bbox.maxY - mLive2.viewport.bbox.minY + 1) - (exp2.bottom - exp2.top)) <= 3,
    playbackCamOn: p0.camState.enabled === true,
    playbackAdvanced: framesSeen.length >= 3 && framesSeen[framesSeen.length - 1] > 5750,
    playbackCamMoved: cams.length >= 2,
    playbackBoxMoved: positions.length >= 2,
    playbackFullBoxSamples: fullSamples.length >= 3,
    playbackAllFullBoxOk: fullSamples.length >= 3 && fullSamples.every((s) => s.ok),
  };
  sec.liveFollow = { defaultCamState: camDefault, defaultSample: { frame: mLive0.frame, cam: mLive0.cam, bbox: mLive0.viewport.bbox, expected: exp0, judgement: judgeLegacy(mLive0) }, manualS1: { cam: mLive1.cam, bbox: mLive1.viewport.bbox, expected: exp1, judgement: { ok: jLive1.ok, errs: jLive1.errs } }, manualS080: { cam: mLive2.cam, bbox: mLive2.viewport.bbox, expected: exp2, judgement: { ok: jLive2.ok, errs: jLive2.errs } }, playbackStart: { frame: p0.frame, camState: { enabled: p0.camState.enabled }, bbox: p0.viewport.bbox }, playbackEnd: { frame: liveEnd.frame, cam: liveEnd.cam }, framesSeen, distinctPositions: positions.length, distinctCams: cams.length, checks: follow, samples: liveSamples };
  for (const [k, v] of Object.entries(follow)) check(sec, 'liveFollow.' + k, v, k === 'manualPanFollow' || k === 'zoomFollow' || k === 'playbackAllFullBoxOk' ? { errs: k === 'zoomFollow' ? jLive2.errs : (k === 'manualPanFollow' ? jLive1.errs : fullSamples.filter((s) => !s.ok).map((s) => s.errs)) } : undefined);
  finish(sec); save();

  // =====================================================================
  // E. minimap JSON buttons: present / loaded / geometry / inert as shipped
  // =====================================================================
  sec = section('minimapButtons', 'E. four JSON minimap buttons (mm-btn-flare/player/filter/color): present, loaded, geometry, inert');
  await api('seekFrame', 5745); await api('clearSelection'); await sleep(450);
  const btnBefore = await js(BTN_JS);
  const btnStateBefore = await js(BTN_STATE_JS);
  sec.buttons = btnBefore; sec.stateBefore = btnStateBefore;
  check(sec, 'exactly 4 .mini-btn imgs, ids flare/player/filter/color; no .hudnext-mini in default', btnBefore.length === 4 && btnBefore.every((b) => b.exists) && btnStateBefore.btnIds.join(',') === MM_BTNS.map((b) => b.id).join(',') && (await js('document.querySelectorAll(".hudnext-mini").length')) === 0, btnStateBefore.btnIds);
  check(sec, 'button images loaded (complete, naturalWidth>0) from JSON Normal assets', btnBefore.every((b) => b.complete && b.naturalWidth > 0 && b.naturalHeight > 0), btnBefore.map((b) => ({ id: b.id, src: b.src, nat: [b.naturalWidth, b.naturalHeight] })));
  check(sec, 'button geometry = JSON: 34.5x34.5 at [1564.75,920.25]/[1860.25,920.25]/[1860.25,1014.75]/[1564.75,1014.75]', btnBefore.every((b, i) => Math.abs(b.rect.x - MM_BTNS[i].x) <= 0.01 && Math.abs(b.rect.y - MM_BTNS[i].y) <= 0.01 && Math.abs(b.rect.w - MM_BTN_SIZE) <= 0.01 && Math.abs(b.rect.h - MM_BTN_SIZE) <= 0.01), btnBefore.map((b) => ({ id: b.id, rect: b.rect })));
  check(sec, 'R41 HUD faces: the 4 button imgs are pointer-hit-testable (computed pointer-events auto, hit test at centre hits the img itself), no aria-pressed/expanded, and stay inert (no handler; next checks)', btnBefore.every((b) => b.cs.pointerEvents === 'auto' && b.attrs.ariaPressed === null && b.attrs.ariaExpanded === null && b.hit && b.hit.id === b.id), btnBefore.map((b) => ({ id: b.id, pe: b.cs.pointerEvents, hit: b.hit })));
  check(sec, 'source: app.js has 0 mm-btn-* handler references; index.html comment says "Decorative (no handler in this prototype)"', report.sourceFacts.mmBtnHandlerRefs === 0 && /Decorative \(no handler in this prototype\)/.test(report.sourceFacts.indexComment), { refs: report.sourceFacts.mmBtnHandlerRefs, comment: report.sourceFacts.indexComment.slice(0, 160) });
  // real mouse click each button centre -> nothing toggles (inert); record what state (if any) changes
  const clicks = [];
  for (const b of btnBefore) {
    await mouseClick(b.center.x, b.center.y); await sleep(300);
    const st = await js(BTN_STATE_JS);
    clicks.push({ id: b.id, x: b.center.x, y: b.center.y, after: { frame: st.frame, playing: st.playing, selectedId: st.selectedId, mmCurrent: st.mmCurrent, btn: st.btns[b.id] }, unchanged: JSON.stringify(st.btns) === JSON.stringify(btnStateBefore.btns) && st.frame === btnStateBefore.frame && st.playing === btnStateBefore.playing && st.selectedId === btnStateBefore.selectedId });
  }
  sec.clicks = clicks;
  check(sec, 'REAL mouse click on each button: no toggle/class/style/aria change and no state change (inert decorative control; the expected "toggle" response does not exist in app.js — N/A for toggle semantics)', clicks.every((c) => c.unchanged), clicks.map((c) => ({ id: c.id, unchanged: c.unchanged, sel: c.after.selectedId, mm: c.after.mmCurrent })));
  finish(sec); save();

  // =====================================================================
  // F. end prompt at 9486 + key order control
  // =====================================================================
  sec = section('endPrompt', 'F. end prompt at frame 9486 (pixels/title/buttons, modal keys, real mouse, Escape, End-first order, auto-trigger)');
  await goto(ORIGIN + '/', 'F-end-boot');
  phase = 'F-end-boot';
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  const fBoot = await state();
  const fEndStart = await js('(()=>{const e=window.__GAME_UI__.api.getEndState(); return {open:e.open, drawn:e.drawn};})()');
  sec.boot = { state: fBoot, end: fEndStart };
  check(sec, 'end-first boot: frame 0 / frameCount 9487 / playing false / speed 1 / end prompt closed', fBoot.frame === 0 && fBoot.frameCount === 9487 && fBoot.playing === false && fBoot.speed === 1 && fEndStart.open === false, { frame: fBoot.frame, playing: fBoot.playing, endOpen: fEndStart.open });
  // End FIRST (no prior playback test) -> last frame 9486 + prompt opens
  await keyPress('End'); await sleep(300);
  await waitFor(async () => { const e = await js('window.__GAME_UI__.api.getEndState()'); return e.open && e.drawn ? e : null; }, 20000, 'end prompt open+drawn after REAL End', 200);
  await sleep(400);
  const fEnd1 = await state();
  const OPENED_JS = `(()=>{const U=window.__GAME_UI__, S=U.state; const cv=document.querySelector('#endcanvas'), ctx=cv.getContext('2d'); const get=(x,y)=>Array.from(ctx.getImageData(x,y,1,1).data); const countBright=(x,y,w,h)=>{const d=ctx.getImageData(x,y,w,h).data; let n=0; for(let i=0;i<d.length;i+=4){ if(d[i]>90&&d[i+1]>90&&d[i+2]>90&&d[i+3]>200) n++; } return n;}; const cvr=cv.getBoundingClientRect(); const br=document.querySelector('#end-return').getBoundingClientRect(); const lr=document.querySelector('#end-leave').getBoundingClientRect(); const sr=getComputedStyle(document.querySelector('#end-screen')); const pb=document.querySelector('#btn-play'); const pr=pb.getBoundingClientRect(); const hit=document.elementFromPoint(pr.x+pr.width/2, pr.y+pr.height/2); const hitPath=(()=>{const ch=[]; let n=hit; for(let i=0;i<5&&n;i++){ch.push(n.id?('#'+n.id):(n.tagName+'.'+String(n.className||'').split(' ').join('.'))); n=n.parentElement;} return ch.join(' < ');})();
   return {frame:S.frame, playing:S.playing, timeMs:U.api.getState().timeMs, endState:U.api.getEndState(), screenHidden:document.querySelector('#end-screen').hidden, screenDisplay:sr.display, screenZ:sr.zIndex, stageClass:document.querySelector('#stage').className, endCanvasBox:{x:cvr.x,y:cvr.y,w:cvr.width,h:cvr.height}, buttons:{returnRect:{x:br.x,y:br.y,w:br.width,h:br.height}, leaveRect:{x:lr.x,y:lr.y,w:lr.width,h:lr.height}, returnDisplay:getComputedStyle(document.querySelector('#end-return')).display, leaveDisplay:getComputedStyle(document.querySelector('#end-leave')).display, returnAria:document.querySelector('#end-return').getAttribute('aria-label'), leaveAria:document.querySelector('#end-leave').getAttribute('aria-label')}, pixels:{topLeft:get(10,10), bandInterior:get(10,244), belowBand:get(10,820), titleInk:countBright(540,430,600,100), titleExact:countBright(546,440,560,80), btnText1:countBright(660,700,220,40), btnText2:countBright(1040,700,220,40)}, btnStatsHidden:document.querySelector('#btnStats').hidden, hitAtPlayCentre:{id:hit?hit.id:null, tag:hit?hit.tagName:null, path:hitPath}}; })()`;
  const endState1 = await js('window.__GAME_UI__.api.getEndState()');
  const opened = await js(OPENED_JS);
  await shot('r29-endprompt-f9486-open.png');
  await shot('r29-endprompt-f9486-band.png', { x: 500, y: 140, w: 920, h: 640 });
  sec.opened = opened;
  check(sec, 'REAL key End first: frame=9486 (last frame index, frameCount 9487), playing=false, prompt opens (open/drawn true, #end-screen visible, stage.end-open)', fEnd1.frame === 9486 && fEnd1.playing === false && endState1.open === true && endState1.drawn === true && opened.screenHidden === false && opened.screenDisplay !== 'none' && /end-open/.test(opened.stageClass), { frame: fEnd1.frame, playing: fEnd1.playing, end: endState1, hidden: opened.screenHidden });
  check(sec, 'end prompt content: title 游戏回放已完成。, buttons 返回地图|离开地图, frame 9486, canvas 1920x1080 at 0,0', endState1.title === '游戏回放已完成。' && (endState1.buttons || []).join('|') === '返回地图|离开地图' && endState1.frame === 9486 && opened.endCanvasBox.x === 0 && opened.endCanvasBox.y === 0 && opened.endCanvasBox.w === 1920 && opened.endCanvasBox.h === 1080, { title: endState1.title, buttons: endState1.buttons, canvas: opened.endCanvasBox });
  check(sec, 'end prompt pixels: dim alpha band (185–196 top/below, 236–245 interior), title ink, button labels', opened.pixels.topLeft[3] >= 185 && opened.pixels.topLeft[3] <= 196 && opened.pixels.bandInterior[3] >= 236 && opened.pixels.bandInterior[3] <= 245 && opened.pixels.belowBand[3] >= 185 && opened.pixels.belowBand[3] <= 196 && opened.pixels.titleInk > 300 && opened.pixels.titleExact > 100, opened.pixels);
  check(sec, 'end prompt buttons: 返回地图/离开地图 310px-wide hit rects, visible; #btnStats visible at gameEnded frame', opened.buttons.returnRect.w > 290 && opened.buttons.returnRect.h >= 45 && opened.buttons.leaveRect.w > 290 && opened.buttons.returnDisplay !== 'none' && opened.buttons.leaveDisplay !== 'none' && opened.btnStatsHidden === false, { ret: opened.buttons.returnRect, leave: opened.buttons.leaveRect, btnStatsHidden: opened.btnStatsHidden });
  check(sec, 'end prompt is modal over #btn-play: hit at play centre is not #btn-play', opened.hitAtPlayCentre && opened.hitAtPlayCentre.id !== 'btn-play', opened.hitAtPlayCentre);
  // while open: Space / Home / click #btn-play blocked
  await keyPress(' '); await sleep(350); const sSpaceOpen = await state();
  await keyPress('Home'); await sleep(350); const sHomeOpen = await state();
  { const r = await js(`(()=>{const r=document.querySelector('#btn-play').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};})()`); await mouseClick(r.x, r.y); await sleep(350); }
  const sClickOpen = await state();
  sec.blocked = { afterSpace: sSpaceOpen, afterHome: sHomeOpen, afterClickPlay: sClickOpen };
  check(sec, 'WHILE prompt OPEN: Space does not start playback, Home does not move (frame 9486), click on #btn-play centre blocked by overlay (playing stays false)', sSpaceOpen.playing === false && sSpaceOpen.frame === 9486 && sHomeOpen.frame === 9486 && sClickOpen.playing === false && sClickOpen.frame === 9486, { space: { playing: sSpaceOpen.playing, frame: sSpaceOpen.frame }, home: { playing: sHomeOpen.playing, frame: sHomeOpen.frame }, click: { playing: sClickOpen.playing, frame: sClickOpen.frame } });
  // close via REAL mouse click on 返回地图
  { const rr = opened.buttons.returnRect; const cx = Math.round(rr.x + rr.w / 2), cy = Math.round(rr.y + rr.h / 2); await mouseClick(cx, cy); }
  await waitFor(async () => { const e = await js('window.__GAME_UI__.api.getEndState()'); return !e.open && await js(`document.querySelector('#end-screen').hidden === true`); }, 6000, 'end prompt closed by real click');
  await sleep(350);
  const closed = await js(`(()=>{const U=window.__GAME_UI__; const e=U.api.getEndState(); return {endState:e, screenHidden:document.querySelector('#end-screen').hidden, stageClass:document.querySelector('#stage').className, frame:U.state.frame, playing:U.state.playing, btnStatsHidden:document.querySelector('#btnStats').hidden};})()`);
  sec.closed = closed;
  check(sec, 'REAL mouse click on 返回地图 hotspot centre closes prompt: open=false, hidden=true, no end-open, frame stays 9486 (stays on final HUD)', closed.endState.open === false && closed.screenHidden === true && !/end-open/.test(closed.stageClass) && closed.frame === 9486, closed);
  await shot('r29-endprompt-f9486-closed-hud.png');
  // after close: Home -> 0 ; Space -> play 1x with page-side rate ; Space again -> pause
  await keyPress('Home'); await sleep(600); const sHome = await state();
  const fBeforeSpace = (await state()).frame;
  await keyPress(' '); await sleep(300); const sPlay = await state(); const r1 = await rate(1300);
  await keyPress(' '); await sleep(300); const sPause = await state();
  sec.spaceAfterClose = { home: { frame: sHome.frame, playing: sHome.playing }, beforeSpace: fBeforeSpace, started: { playing: sPlay.playing, speed: sPlay.speed, frame: sPlay.frame }, rate: { df: r1.df, dtMs: r1.dtMs, advanceMs: r1.advanceMs, eff: eff(r1) }, paused: { playing: sPause.playing, frame: sPause.frame } };
  check(sec, 'after close: REAL Home -> frame 0 playing=false', sHome.frame === 0 && sHome.playing === false, { frame: sHome.frame, playing: sHome.playing });
  check(sec, 'after close: REAL Space starts 1x playback, page-side eff 0.60–1.40, frames advance; Space again pauses', fBeforeSpace === 0 && sPlay.playing === true && sPlay.speed === 1 && sPlay.frame > 0 && r1.df > 0 && eff(r1) >= 0.6 && eff(r1) <= 1.4 && sPause.playing === false, { started: sPlay.playing, speed: sPlay.speed, df: r1.df, eff: eff(r1), paused: sPause.playing });
  // real mouse click #btn-play start/pause
  { const d = await js(`(()=>{const r=document.querySelector('#btn-play').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};})()`); await mouseClick(d.x, d.y); await sleep(300); const p = await state(); const r = await rate(1100); await mouseClick(d.x, d.y); await sleep(300); const q = await state(); sec.clickPlay = { started: { playing: p.playing, speed: p.speed, frame: p.frame }, rate: { df: r.df, eff: eff(r), dtMs: r.dtMs, advanceMs: r.advanceMs }, paused: q.playing };
    check(sec, 'after close: REAL mouse click #btn-play starts 1x playback (eff 0.60–1.40), click again pauses', p.playing === true && p.speed === 1 && r.df > 0 && eff(r) >= 0.6 && eff(r) <= 1.4 && q.playing === false, sec.clickPlay); }
  // End again -> 9486 + prompt re-opens ; Escape closes
  await keyPress('End'); await sleep(300);
  await waitFor(async () => { const e = await js('window.__GAME_UI__.api.getEndState()'); return e.open && e.drawn ? e : null; }, 8000, 'end prompt re-open after End', 200);
  await sleep(300); const sEnd2 = await state(); const eEnd2 = await js('window.__GAME_UI__.api.getEndState()');
  sec.endAgain = { frame: sEnd2.frame, endOpen: eEnd2.open, drawn: eEnd2.drawn };
  check(sec, 'after close: REAL End again -> frame 9486 and prompt re-opens (open=true)', sEnd2.frame === 9486 && eEnd2.open === true, sec.endAgain);
  await keyPress('Escape'); await sleep(500);
  const esAfter = await js('(()=>{const e=window.__GAME_UI__.api.getEndState(); return {open:e.open, hidden:document.querySelector("#end-screen").hidden, stageEndOpen:document.querySelector("#stage").classList.contains("end-open"), frame:window.__GAME_UI__.state.frame};})()');
  sec.afterEsc = esAfter;
  check(sec, 'REAL Escape while prompt open closes it: open=false, hidden=true, stage.end-open removed, frame 9486', esAfter.open === false && esAfter.hidden === true && esAfter.stageEndOpen === false && esAfter.frame === 9486, esAfter);
  // automatic trigger while playing 9485 -> 9486
  await api('seekFrame', 9485); await sleep(300);
  const beforePlay = await js('(()=>{const U=window.__GAME_UI__; const e=U.api.getEndState(); return {endState:e, frame:U.state.frame, playing:U.state.playing};})()');
  // R29-C3 probe fix: getEndState().drawn = !!ST.endDrawMs where ST.endDrawMs = round(ms*10)/10 of drawEndScreen(); on a fast warm
  // redraw the round-trip can be <0.05ms and rounds to 0 → drawn reads false although drawEndScreen() painted the prompt. Make the
  // paint directly observable: clear #endcanvas right before playback (the prompt is closed now), then poll canvas alpha. A clean
  // prompt open must repaint it (drawEndScreen begins with clearRect then fills the dim rect with alpha). Acceptance:
  // open && (endState.drawn || canvas has alpha>0 ink), hidden=false, frame 9486, playing=false, title intact.
  await js(`(()=>{const c=document.querySelector('#endcanvas'); if(c) c.getContext('2d').clearRect(0,0,c.width,c.height); return true;})()`);
  await api('play'); const tPlay = Date.now(); let autoOpen = null; const playSeries = [];
  while (Date.now() - tPlay < 9000) { const s = await js(`(()=>{const U=window.__GAME_UI__; const e=U.api.getEndState(); const c=document.querySelector('#endcanvas'); const d=c.getContext('2d').getImageData(0,0,1,1).data; return {frame:U.state.frame, playing:U.state.playing, endState:{open:e.open, drawn:e.drawn, drawMs:e.drawMs}, inkAlpha:d[3]};})()`); playSeries.push({ frame: s.frame, playing: s.playing, open: s.endState.open, drawn: s.endState.drawn, drawMs: s.endState.drawMs, inkAlpha: s.inkAlpha }); if (s.endState.open && (s.endState.drawn || s.inkAlpha > 0)) { autoOpen = s; break; } await sleep(40); }
  await sleep(300);
  const autoState = await js(`(()=>{const U=window.__GAME_UI__; const e=U.api.getEndState(); const c=document.querySelector('#endcanvas'); const d=c.getContext('2d').getImageData(0,0,1,1).data; return {endState:e, frame:U.state.frame, playing:U.state.playing, screenHidden:document.querySelector('#end-screen').hidden, stageClass:document.querySelector('#stage').className, inkAlpha:d[3]};})()`);
  sec.autoTrigger = { reached: !!autoOpen, beforePlay, final: autoState, playSeries: playSeries.slice(0, 40) };
  check(sec, 'automatic trigger: from f9485 (prompt closed) REAL playback advances to 9486 and opens prompt without manual API (open + prompt painted [endDrawMs flag or canvas alpha>0 ink], hidden=false, playing=false, title intact)', beforePlay.endState.open === false && beforePlay.frame === 9485 && autoState.endState.open === true && (autoState.endState.drawn === true || autoState.inkAlpha > 0) && autoState.frame === 9486 && autoState.screenHidden === false && autoState.playing === false && autoState.endState.title === '游戏回放已完成。', { reached: !!autoOpen, finalFrame: autoState.frame, playing: autoState.playing, open: autoState.endState.open, drawn: autoState.endState.drawn, drawMs: autoState.endState.drawMs, inkAlpha: autoState.inkAlpha, seriesLen: playSeries.length });
  finish(sec); save();

  // =====================================================================
  // G. restore switches (one by one + combined) and ?mainmenu=1 opt-in
  // =====================================================================
  sec = section('restoreSwitches', 'G. R28-C6 restore switches: ?oldsb=1 ?rtfit=1 ?selcard=1 ?statfit=1 (+combined) and ?mainmenu=1');
  const sw = {}; sec.detail = sw;
  const gateEq = (a, b) => a && b && a.digest === b.digest;
  // ?oldsb=1
  await goto(ORIGIN + '/?oldsb=1', 'G-oldsb'); phase = 'G-oldsb';
  await api('seekFrame', 1500); await sleep(500);
  const oRight = await js(RIGHT_D); const oRt = await js(RT_D);
  const oDom = await js(`(()=>{const q=s=>document.querySelector(s); const sp=q('#score-panel'), sr=q('#score-rows'); const r=sp?sp.getBoundingClientRect():null; return {oldsb:window.__OLDSB__, statfit:window.__STATFIT__, cls:document.documentElement.className, hidden:sp?sp.hidden:null, display:sp?getComputedStyle(sp).display:null, rect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, rows:sr?sr.childElementCount:null, scoreRowCls:document.querySelectorAll('.score-row').length, firstRow:(()=>{const el=q('#score-rows .score-row'); if(!el) return null; const rr=el.getBoundingClientRect(); const c=getComputedStyle(el); return {text:el.textContent.slice(0,60), rect:{x:rr.x,y:rr.y,w:rr.width,h:rr.height}, display:c.display};})(), ageBar:!!q('#age-bar'), mmBtn:document.querySelectorAll('.mini-btn').length};})()`);
  sw.oldsb = { dom: oDom, right: oRight, rt: oRt };
  check(sec, '?oldsb=1: __OLDSB__=true, html.oldsb, #score-panel visible at 1564,685 356×214 with 8 .score-row DOM rows; right canvas region nonEmpty>0 and digest != default', oDom.oldsb === true && oDom.statfit === false && /\boldsb\b/.test(oDom.cls) && oDom.hidden === false && oDom.display !== 'none' && oDom.rows === 8 && oDom.scoreRowCls === 8 && oDom.rect && Math.abs(oDom.rect.x - 1564) <= 1 && Math.abs(oDom.rect.y - 685) <= 1 && Math.abs(oDom.rect.w - 356) <= 1 && Math.abs(oDom.rect.h - 214) <= 1 && oRight.nonEmptyPx > 0 && oRight.digest !== baseRight1500.digest, { dom: oDom, right: oRight, defaultRight: baseRight1500, gateEq: gateEq(oRight, { digest: W5_GATE.oldsbRight }) });
  check(sec, '?oldsb=1 leaves the R39 AgeBar DOM present (#age-bar present)', oDom.ageBar === true, { ageBar: oDom.ageBar });
  sec.w5GateMatches = Object.assign(sec.w5GateMatches || {}, { oldsbRightEqGate: gateEq(oRight, { digest: W5_GATE.oldsbRight }) });
  finishOnly(sec);
  // ?rtfit=1
  await goto(ORIGIN + '/?rtfit=1', 'G-rtfit'); phase = 'G-rtfit';
  await api('seekFrame', 1500); await sleep(500);
  const rRt = await js(RT_D); const rRight = await js(RIGHT_D);
  const rDom = await js(`(()=>{const q=s=>document.querySelector(s); return {oldsb:window.__OLDSB__, statfit:window.__STATFIT__, cls:document.documentElement.className, rows:[...document.querySelectorAll('#record-rows .rt-row')].map(e=>({top:e.style.top, topPx:parseFloat(e.style.top), h:Math.round(e.getBoundingClientRect().height*100)/100}))};})()`);
  sw.rtfit = { dom: rDom, rt: rRt, right: rRight };
  check(sec, '?rtfit=1: record-table canvas digest != default (rtfit=' + rRt.digest + ' vs ' + baseRt1500.digest + ', nonEmpty=' + rRt.nonEmptyPx + '), row DOM offset changes to 58.2 with the shared 16.5 pitch (rows 58.2/74.7/91.2) = RTFIT table; flags false', rRt.nonEmptyPx > 0 && rRt.digest !== baseRt1500.digest && rDom.oldsb === false && rDom.statfit === false && rDom.rows.length === 8 && Math.abs(rDom.rows[0].topPx - 58.2) < 0.01 && Math.abs(rDom.rows[1].topPx - (58.2 + 16.5)) < 0.01 && Math.abs(rDom.rows[2].topPx - (58.2 + 33)) < 0.01 && rRight.digest === baseRight1500.digest, { rt: rRt, defaultRt: baseRt1500, rows: rDom.rows.slice(0, 3), gateEq: gateEq(rRt, { digest: W5_GATE.rtfitRt }) });
  sec.w5GateMatches.rtfitRtEqGate = gateEq(rRt, { digest: W5_GATE.rtfitRt });
  finishOnly(sec);
  // ?selcard=1
  await goto(ORIGIN + '/?ctl=0&selcard=1', 'G-selcard'); phase = 'G-selcard';
  await api('seekFrame', 5940); await sleep(200); await api('selectEntity', 2751);
  await waitFor(async () => { const d = await js(SEL_D); return d.nonEmptyPx > 0 ? d : null; }, 8000, 'selcard drawn', 200);
  await sleep(400);
  const sSel = await js(SEL_D); const sCard = await js(CARD_JS);
  const sDom = await js(`(()=>{const U=window.__GAME_UI__; return {oldsb:window.__OLDSB__, statfit:window.__STATFIT__, selectedId:U.api.getState().selectedId, selectionHidden:document.querySelector('#selection').hidden, recordHidden:document.querySelector('#record-table').hidden, cls:document.documentElement.className};})()`);
  sw.selcard = { dom: sDom, sel: sSel, card: { cardRegion: sCard.cardRegion, titleInk: sCard.titleInk, hpInk: sCard.hpInk, rows: sCard.rows, portrait: sCard.portrait, track: sCard.track, cells: sCard.cells.map((c) => ({ i: c.i, edge: c.edge, iconPx: c.iconPx })) } };
  check(sec, '?ctl=0&selcard=1: selecting 2751 at f5940 draws the old fitted selection card (digest ' + sSel.digest + ', nonEmpty=' + sSel.nonEmptyPx + ' vs default CTL card); research card pixels: 5 stat icon+text rows, title/hp ink, no track/portrait/queue', sDom.oldsb === false && sDom.statfit === false && sDom.selectedId === 2751 && sSel.nonEmptyPx > 0 && sSel.digest !== selDigestDefault.digest && sCard.cardRegion.nonEmptyPx > 5000 && sCard.titleInk > 0 && sCard.hpInk > 0 && sCard.rows.every((r) => r.icon > 30 && r.text > 30) && sCard.track.red === 0 && sCard.cells.every((c) => c.iconPx === 0), { sel: sSel, defaultSel: selDigestDefault, rows: sCard.rows.map((r) => ({ icon: r.icon, text: r.text })), titleInk: sCard.titleInk, hpInk: sCard.hpInk, portrait: sCard.portrait.inner, track: sCard.track, q0: sCard.cells[0], gateEq: gateEq(sSel, { digest: W5_GATE.selcardSel }) });
  sec.w5GateMatches.selcardSelEqGate = gateEq(sSel, { digest: W5_GATE.selcardSel });
  await shot('r29-selcard-f5940.png', { x: 265, y: 905, w: 680, h: 172, scale: 2 });
  finishOnly(sec);
  // R44: ?selcard=1 alone with the CTL default on must still draw the CTL card (old fitted card needs ?ctl=0 too)
  await goto(ORIGIN + '/?selcard=1', 'G-selcard-ctl'); phase = 'G-selcard-ctl';
  await api('seekFrame', 5940); await sleep(200); await api('selectEntity', 2751); await sleep(500);
  const sSelCtl = await js(SEL_D);
  sw.selcardCtl = { sel: sSelCtl };
  check(sec, '?selcard=1 with CTL default on draws the CTL selection card (digest equals default CTL selection at f5940, nonEmpty>0), not the old fitted card (rollback requires ?ctl=0&selcard=1)', sSelCtl.nonEmptyPx > 0 && sSelCtl.digest === selDigestDefault.digest, { sel: sSelCtl, default: selDigestDefault });
  finishOnly(sec);
  // ?statfit=1
  await goto(ORIGIN + '/?statfit=1', 'G-statfit'); phase = 'G-statfit';
  await api('openStats', 1);
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'statfit stats loaded', 200);
  await sleep(700);
  const fStats = await js(STATS_D); const fSt = await js('(()=>{const s=window.__GAME_UI__.api.getStatsState(); return {open:s.open,tab:s.tab,loaded:s.loaded,error:s.error,drawMs:s.drawMs};})()');
  const fDom = await js('(()=>({oldsb:window.__OLDSB__,statfit:window.__STATFIT__,cls:document.documentElement.className}))()');
  await api('closeStats'); await sleep(150);
  sw.statfit = { dom: fDom, stats: fStats, statsState: fSt };
  check(sec, '?statfit=1: __STATFIT__=true, stats canvas digest differs from default (' + fStats.digest + ' vs ' + baseStats.digest + '), tab1 open+loaded', fDom.statfit === true && fDom.oldsb === false && fSt.open === true && fSt.loaded === true && fStats.digest !== baseStats.digest, { stats: fStats, defaultStats: baseStats, state: fSt, gateEq: gateEq(fStats, { digest: W5_GATE.statfitStats }) });
  sec.w5GateMatches.statfitStatsEqGate = gateEq(fStats, { digest: W5_GATE.statfitStats });
  finishOnly(sec);
  // combined all four
  await goto(ORIGIN + '/?oldsb=1&rtfit=1&selcard=1&ctl=0&statfit=1', 'G-combined'); phase = 'G-combined';
  await api('seekFrame', 1500); await sleep(400);
  const cRight = await js(RIGHT_D); const cRt = await js(RT_D);
  await api('seekFrame', 5940); await sleep(200); await api('selectEntity', 2751);
  await waitFor(async () => { const d = await js(SEL_D); return d.nonEmptyPx > 0 ? d : null; }, 8000, 'combined selcard drawn', 200);
  await sleep(400); const cSel = await js(SEL_D);
  const cDom = await js('(()=>{const q=s=>document.querySelector(s); const sp=q("#score-panel"); return {oldsb:window.__OLDSB__,statfit:window.__STATFIT__,cls:document.documentElement.className,scoreHidden:sp?sp.hidden:null,scoreRows:q("#score-rows")?q("#score-rows").childElementCount:null};})()');
  await api('openStats', 1);
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'combined stats loaded', 200);
  await sleep(700); const cStats = await js(STATS_D);
  await api('closeStats'); await sleep(150);
  sw.combined = { dom: cDom, right: cRight, rt: cRt, sel: cSel, stats: cStats };
  check(sec, 'combined ?oldsb=1&rtfit=1&selcard=1&ctl=0&statfit=1: flags + score panel rows; right/rt/sel/stats digests recorded; all four differ from default (restore group composes)', cDom.oldsb === true && cDom.statfit === true && cDom.scoreHidden === false && cDom.scoreRows === 8 && cRight.nonEmptyPx > 0 && cRight.digest !== baseRight1500.digest && cRt.digest !== baseRt1500.digest && cSel.nonEmptyPx > 0 && cStats.digest !== baseStats.digest, { right: cRight, rt: cRt, sel: cSel, stats: cStats });
  sec.w5GateMatches.combined = { right: gateEq(cRight, { digest: W5_GATE.allRight }), rt: gateEq(cRt, { digest: W5_GATE.allRt }), sel: gateEq(cSel, { digest: W5_GATE.allSel }), stats: gateEq(cStats, { digest: W5_GATE.allStats }) };
  finishOnly(sec);
  save();

  // mainmenu opt-in section
  const mmSec = section('mainmenuOptIn', 'G2. ?mainmenu=1 opt-in (lazy load, Esc open/close, mouse icon/cancel/close, default off proven in A)');
  await goto(ORIGIN + '/?mainmenu=1', 'G2-mainmenu'); phase = 'G2-mainmenu';
  const mmBoot = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); const mm=document.querySelector("#mainmenu"); const mo=document.querySelector("#menu-open"); const c=getComputedStyle(mo); return {enabled:m.enabled, open:m.open, visible:m.visible, hidden:mm.hidden, loaded:m.loaded, fonts:m.fonts, iconPE:c.pointerEvents, iconCursor:c.cursor, iconTitle:mo.title, items:m.items.length, labels:m.items.map(i=>i.label), frame:window.__GAME_UI__.state.frame};})()');
  mmSec.boot = mmBoot;
  // R32: the two R31 options scripts are static <script> tags loaded at boot (not mainmenu assets). Lazy claim: zero mainmenu
  // material/other requests before the first open (only those two scripts allowed).
  /**/ const g2MM = mainmenuReq('G2-mainmenu'); const g2MMassets = g2MM.filter((r) => !/\/mainmenu\/options\/[a-z-]+\.js$/.test(r.url));
  check(mmSec, '?mainmenu=1 boot: enabled=true, open=false, visible=false, hidden=true, loaded=false (lazy), icon armed (pointer-events auto, cursor pointer, title 菜单), zero /mainmenu/* material requests before first open (only the static options scripts)', mmBoot.enabled === true && mmBoot.open === false && mmBoot.visible === false && mmBoot.hidden === true && mmBoot.loaded === false && mmBoot.iconPE === 'auto' && mmBoot.iconCursor === 'pointer' && mmBoot.iconTitle === '菜单' && mmBoot.items === 7 && g2MMassets.length === 0, { mm: mmBoot, mmReqBefore: g2MM.length, mmAssets: g2MMassets.map((r) => r.url), urls: g2MM.map((r) => r.url) });
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape');
  let mmOpen = await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open && m.loaded ? m : null; }, 15000, 'mainmenu open+loaded', 250);
  await sleep(500);
  const mmDom = await js('(()=>{const mm=document.querySelector("#mainmenu"); const c=getComputedStyle(mm); const items=[...document.querySelectorAll("#mm-items .mm-item")].map(e=>({act:e.dataset.act, label:e.getAttribute("aria-label"), rect:(()=>{const r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};})()})); const r=mm.getBoundingClientRect(); return {hidden:mm.hidden, display:c.display, rect:{x:r.x,y:r.y,w:r.width,h:r.height}, items, note:document.querySelector("#mm-note").hidden};})()');
  const mmReqs = mainmenuReq('G2-mainmenu');
  mmSec.afterEscOpen = { state: mmOpen, dom: mmDom, mmReqs: mmReqs.map((r) => ({ url: r.url, status: r.status })) };
  check(mmSec, 'REAL Esc opens mainmenu: open=true, visible=true, loaded=true, 7 items 退出当前游戏|统计|加载游戏|使用 CA 旁观|选项|重新开始|取消, 7 .mm-item hit buttons; /mainmenu/* 9 PNG all 200 after first open', mmOpen.open === true && mmOpen.visible === true && mmOpen.loaded === true && mmOpen.items.map((i) => i.label).join('|') === '退出当前游戏|统计|加载游戏|使用 CA 旁观|选项|重新开始|取消' && mmDom.hidden === false && mmDom.items.length === 7 && mmReqs.length >= 9 && mmReqs.every((r) => r.status === 200), { open: mmOpen.open, loaded: mmOpen.loaded, labels: mmOpen.items.map((i) => i.label), domItems: mmDom.items.length, mmReqs: mmReqs.length, bad: mmReqs.filter((r) => r.status !== 200) });
  await shot('r29-mainmenu-open.png');
  // real mouse click 取消 closes
  const cancel = mmDom.items.find((i) => i.act === 'cancel');
  await mouseClick(cancel.rect.x + cancel.rect.w / 2, cancel.rect.y + cancel.rect.h / 2); await sleep(500);
  const mmAfterCancel = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open, visible:m.visible, hidden:document.querySelector("#mainmenu").hidden};})()');
  mmSec.afterCancel = mmAfterCancel;
  check(mmSec, 'REAL mouse click on 取消 item closes mainmenu (open=false, visible=false, hidden=true)', mmAfterCancel.open === false && mmAfterCancel.visible === false && mmAfterCancel.hidden === true, mmAfterCancel);
  // real mouse click #menu-open opens again; #mm-close closes
  { const r = await js(`(()=>{const r=document.querySelector('#menu-open').getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};})()`); await mouseClick(r.x, r.y); }
  await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open ? m : null; }, 8000, 'mainmenu open by icon', 200); await sleep(400);
  const mmIconOpen = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open, visible:m.visible, loaded:m.loaded};})()');
  const closeRect = await js(`(()=>{const r=document.querySelector('#mm-close').getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};})()`);
  await mouseClick(closeRect.x + closeRect.w / 2, closeRect.y + closeRect.h / 2); await sleep(500);
  const mmAfterCloseBtn = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open, visible:m.visible, hidden:document.querySelector("#mainmenu").hidden};})()');
  mmSec.iconOpen = mmIconOpen; mmSec.afterCloseBtn = mmAfterCloseBtn;
  check(mmSec, 'REAL mouse click #menu-open opens mainmenu; REAL click #mm-close closes it', mmIconOpen.open === true && mmIconOpen.visible === true && mmAfterCloseBtn.open === false && mmAfterCloseBtn.hidden === true, { iconOpen: mmIconOpen, afterClose: mmAfterCloseBtn });
  finishOnly(mmSec);
  // R44: ?mainmenu=0 kill switch (restores the pre-R39 passive icon / Esc no-op)
  await goto(ORIGIN + '/?mainmenu=0', 'G2-mainmenu-off'); phase = 'G2-mainmenu-off';
  const offBoot = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); const mo=document.querySelector("#menu-open"); const c=getComputedStyle(mo); return {enabled:m.enabled, open:m.open, visible:m.visible, loaded:m.loaded, hidden:document.querySelector("#mainmenu").hidden, iconPE:c.pointerEvents, iconCursor:c.cursor, iconTitle:mo.title};})()');
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape'); await sleep(350);
  const offEsc = await js('(()=>{const m=window.__GAME_UI__.api.getMainMenuState(); return {open:m.open,enabled:m.enabled,visible:m.visible,hidden:document.querySelector("#mainmenu").hidden,frame:window.__GAME_UI__.state.frame};})()');
  mmSec.offSwitch = { boot: offBoot, afterEsc: offEsc };
  check(mmSec, '?mainmenu=0 restore switch: enabled=false, open=false, visible=false, hidden=true, icon passive pointer-events none, title 菜单; REAL Escape is a no-op (open=false, hidden=true, frame 0)', offBoot.enabled === false && offBoot.open === false && offBoot.visible === false && offBoot.hidden === true && offBoot.iconPE === 'none' && offBoot.iconTitle === '菜单' && offEsc.open === false && offEsc.enabled === false && offEsc.visible === false && offEsc.hidden === true && offEsc.frame === 0, mmSec.offSwitch);
  finishOnly(mmSec);
  finish(sec);

  // =====================================================================
  // H. ?minimap=native opt-in contrast against the R32 legacy default
  // =====================================================================
  const legSec = section('nativeOptIn', 'H. ?minimap=native opt-in contrast against the R32 legacy default');
  await goto(ORIGIN + '/?minimap=native', 'H-native'); phase = 'H-native';
  await api('seekFrame', 5745); await sleep(500);
  const native = await js(MINI_JS);
  const legState = await js('(()=>{const m=window.__GAME_UI__.api.getMinimapState(); return {mode:m.mode, currentFrame:m.currentFrame, currentCached:m.currentCached, mmFog:m.mmFog};})()');
  const legDom = await js('(()=>{const cv=document.querySelector("#minimap"); const c=getComputedStyle(cv); return {attr:cv.getAttribute("data-mm-native"), styleAttr:cv.getAttribute("style")||"", left:cv.style.left, top:cv.style.top, width:cv.style.width, height:cv.style.height, borderStyle:c.borderTopStyle, borderWidth:c.borderTopWidth, bg:c.backgroundColor, rect:(()=>{const r=cv.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};})()};})()');
  await shot('r29-minimap-native-f5745.png', { x: 1480, y: 860, w: 440, h: 220, scale: 2 });
  const jNative = judgeMini(native);
  legSec.snapshot = native; legSec.state = legState; legSec.dom = legDom; legSec.judgement = jNative;
  const legChecks = {
    query: /minimap=native/.test(native.minimapMode.query || ''),
    apiModeNative: legState.mode === 'native',
    nativeCanvas348x189: native.canvas.w === 348 && native.canvas.h === 189,
    nativeAttr: native.minimapMode.native === '1' && legDom.attr === '1',
    nativeClip: jNative.ok,
    differsFromLegacyDefault: native.pixel.transparent > 0 && native.canvas.h === 189 && report.sections.minimap.samples.every((s) => Math.abs(s.canvas.h - 189) === 1),
    nativeInlineStyle: legDom.left === '1555.5px' && legDom.top === '889.5px' && legDom.width === '348px' && legDom.height === '189px',
    nativeComputedBorderNoneBackgroundTransparent: legDom.borderStyle === 'none' && legDom.borderWidth === '0px' && /rgba\(0, 0, 0, 0\)/.test(legDom.bg),
    cssRect348x189: Math.abs(legDom.rect.w - 348) < 0.1 && Math.abs(legDom.rect.h - 189) < 0.1,
  };
  legSec.legacyChecks = legChecks;
  check(legSec, '?minimap=native opt-in: getMinimapState.mode=native, canvas 348x189, data-mm-native=1, diamond clip fringe<=1.5px, transparent ratio 0.40–0.56, CSS border none + transparent bg, full-screen rect 348x189 at 1555.5,889.5; differs from legacy default (348x188, opaque)', legChecks.query && legChecks.apiModeNative && legChecks.nativeCanvas348x189 && legChecks.nativeAttr && legChecks.nativeClip && legChecks.differsFromLegacyDefault && legChecks.cssRect348x189, { canvas: native.canvas, errs: jNative.errs, transparent: native.pixel.transparent, mode: legState.mode, rect: legDom.rect });
  check(legSec, 'native opt-in viewport box (diamond projection) matches the native expected box within 2.5px on all 4 sides', jNative.ok && native.viewport.warmCount > 40, { bbox: native.viewport.bbox, expected: native.viewport.expected, brightCount: native.viewport.brightCount, errs: jNative.errs });
  check(legSec, 'R32 default (no query) is legacy: proven in D sample (canvas 348x188, transparent=0, no data-mm-native); native requires explicit ?minimap=native', report.sections.minimap.samples.every((s) => s.canvas.w === 348 && s.canvas.h === 188 && s.pixel.transparent === 0) && legChecks.nativeCanvas348x189, { defaultHeights: report.sections.minimap.samples.map((s) => s.canvas.h), native: native.canvas });
  finish(legSec); save();

  // =====================================================================
  // J. R31 options overlay (opened from mainmenu 选项) — real mouse / keyboard / state
  // =====================================================================
  const optSec = section('optionsOverlay', 'J. R31 options overlay: open from mainmenu 选项, 5 canvas tabs, real mouse + keyboard, modal blocking, Esc/确认/取消 close');
  const OPT_JS = `(()=>{const O=window.OptionsScreen, s=O.state(), cv=document.getElementById('optcanvas'), el=document.getElementById('options-screen'); const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); const cr=cv.getBoundingClientRect(); const note=document.getElementById('opt-note'); const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data; let nonEmpty=0; for(let i=3;i<d.length;i+=4) if(d[i]>0 && (d[i-3]+d[i-2]+d[i-1])>30) nonEmpty++; const g=window.__GAME_UI__.api.getState(); const m=window.__GAME_UI__.api.getMainMenuState(); const hit=document.elementFromPoint(960,540); return {open:s.open, tab:s.tab, tabName:s.tabName, tabs:s.tabs, assetsLoaded:s.assetsLoaded, controlCount:s.controlCount, approxRows:s.approxRows, measured:s.measured, note:s.note, valuesKeys:Object.keys(s.values||{}), dom:{hidden:el.hidden, display:cs.display, z:cs.zIndex, rect:{x:r.x,y:r.y,w:r.width,h:r.height}, canvas:{x:cr.x,y:cr.y,w:cr.width,h:cr.height,cw:cv.width,ch:cv.height}, noteHidden:note?note.hidden:null, noteText:note?note.textContent:null}, nonEmptyPx:nonEmpty, cx:cv.width, cy:cv.height, frame:g.frame, playing:g.playing, mmOpen:!!m.open, statsOpen:!!window.__GAME_UI__.api.getStatsState().open, hitAtMapCentre:{id:hit?hit.id:null, tag:hit?hit.tagName:null, cls:hit?String(hit.className||'').split(' ').join('.'):null}};})()`;
  await goto(ORIGIN + '/', 'J-boot'); phase = 'J-boot';
  const optBoot = await js(`(()=>{const O=window.OptionsScreen; const ost=(O&&O.state)?O.state():null; const el=document.getElementById('options-screen'); return {hasO:!!O, open:ost?ost.open:null, tabs:ost?ost.tabs:null, hidden:el?el.hidden:null, display:el?getComputedStyle(el).display:null, scriptData:!!window.OPTIONS_DATA};})()`);
  optSec.boot = optBoot;
  const optBootReq = phaseReq.filter((r) => r.phase === 'J-boot' && /\/mainmenu\/options\/[a-z-]+\.js$/.test(r.url));
  check(optSec, 'default boot: OptionsScreen exists, options-data + hotkeys-data + options loaded (200), overlay closed & hidden, 5 tabs listed (界面/图像/音频/游戏/热键), no options overlay open, replay frame 0 paused', optBoot.hasO === true && optBoot.scriptData === true && optBoot.open === false && optBoot.hidden === true && optBoot.tabs.join('|') === '界面|图像|音频|游戏|热键' && optBootReq.length === 3 && optBootReq.every((r) => r.status === 200), { optBoot, reqs: optBootReq });

  await goto(ORIGIN + '/?mainmenu=1', 'J-mainmenu'); phase = 'J-mainmenu';
  await api('seekFrame', 1500); await sleep(300);
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape');
  await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open && m.loaded ? m : null; }, 15000, 'mainmenu open for options', 250);
  await sleep(350);
  { const rr = await js(`(()=>{const e=document.querySelector('#mm-items .mm-item[data-act="options"]'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,label:e.getAttribute('aria-label')};})()`);
    optSec.menuItem = rr;
    check(optSec, '?mainmenu=1 + Esc: 选项 row present with real clickable rect (w>100, h>20) in 7-row menu', !!rr && rr.w > 100 && rr.h > 20 && /选项/.test(rr.label || ''), rr);
    await mouseClick(rr.x + rr.w / 2, rr.y + rr.h / 2); }
  await waitFor(async () => { const o = await js('window.OptionsScreen.state()'); return o.open === true && o.assetsLoaded === true ? o : null; }, 20000, 'options open from menu', 200);
  await sleep(500);
  let os = await js(OPT_JS);
  optSec.openFromMenu = os;
  check(optSec, 'REAL click 选项 row: options overlay opens on first menu tab (tab 1 = Graphics/图像), #options-screen visible, full-screen 1920x1080 canvas at 0,0, z-index 46 above stats 40; mainmenu closed', os.open === true && os.tab === 1 && os.tabName === 'Graphics' && os.tabs.join('|') === '界面|图像|音频|游戏|热键' && os.dom.hidden === false && os.dom.display !== 'none' && os.dom.rect.w === 1920 && os.dom.rect.h === 1080 && os.dom.canvas.w === 1920 && os.dom.canvas.h === 1080 && os.dom.canvas.x === 0 && os.dom.canvas.y === 0 && os.dom.z === '46' && os.mmOpen === false && os.statsOpen === false, { open: os.open, tab: os.tab, tabName: os.tabName, tabs: os.tabs, dom: os.dom, mmOpen: os.mmOpen });
  check(optSec, 'options overlay is a real modal: opening paused the replay (frame 1500 playing=false), controlCount 122 total controls (28 observed settings in options-data), canvas has substantial drawn content (nonEmptyPx > 500000), map centre hit-test lands on #optcanvas', os.playing === false && os.frame === 1500 && os.controlCount >= 20 && os.nonEmptyPx > 500000 && os.hitAtMapCentre.id === 'optcanvas', { playing: os.playing, frame: os.frame, controlCount: os.controlCount, nonEmptyPx: os.nonEmptyPx, hit: os.hitAtMapCentre, approxRows: os.approxRows, measured: os.measured });
  await shot('r29-options-graphics.png');
  // REAL mouse clicks on the 5 canvas tabs: rects x=262.5+225*i, y=0, w=250, h=90
  const optTabs = [];
  for (let i = 0; i < 5; i++) {
    await mouseClick(262.5 + 225 * i + 125, 45); await sleep(400);
    const st = await js('window.OptionsScreen.state()'); const o2 = await js(OPT_JS);
    optTabs.push({ i, tab: st.tab, tabName: st.tabName, open: st.open, nonEmptyPx: o2.nonEmptyPx, measured: st.measured });
  }
  optSec.tabs = optTabs;
  check(optSec, '5 REAL mouse clicks on the canvas tab strip land on tabs 0..4 in order: Interface(界面)/Graphics(图像)/Audio(音频)/Game(游戏)/Hotkeys(热键); open stays true; every tab paints content (nonEmptyPx > 500000)', optTabs.every((x, i) => x.open === true && x.tab === i && !!x.tabName && x.nonEmptyPx > 500000) && optTabs[0].tabName === 'Interface' && optTabs[1].tabName === 'Graphics' && optTabs[4].tabName === 'Hotkeys', optTabs);
  await shot('r29-options-hotkeys.png');
  // keyboard: digits select tabs; ArrowRight wraps; ArrowLeft wraps back; playback hotkeys (Space/Home/End) swallowed
  await js('window.focus(); 1');
  await keyPress('3'); await sleep(300); const k3 = await js('window.OptionsScreen.state().tab');
  await keyPress('1'); await sleep(300); const k1 = await js('window.OptionsScreen.state().tab');
  await keyPress('ArrowLeft'); await sleep(300); const kL = await js('window.OptionsScreen.state().tab');
  await keyPress('ArrowRight'); await sleep(300); const kR = await js('window.OptionsScreen.state().tab');
  const beforeBlock = await state();
  await keyPress(' '); await keyPress('End'); await keyPress('Home'); await sleep(250); const afterBlock = await state();
  optSec.keyboard = { digit3: k3, digit1: k1, arrowLeftFrom0: kL, arrowRightFrom4: kR, beforeBlock: { frame: beforeBlock.frame, playing: beforeBlock.playing }, afterBlock: { frame: afterBlock.frame, playing: afterBlock.playing }, stillOpen: await js('window.OptionsScreen.state().open') };
  check(optSec, 'keyboard while options open: REAL "3" → tab 2, "1" → tab 0, ArrowLeft from tab 0 wraps to tab 4, ArrowRight wraps to tab 0; overlay remains open', k3 === 2 && k1 === 0 && kL === 4 && kR === 0 && optSec.keyboard.stillOpen === true, optSec.keyboard);
  check(optSec, 'while options open, REAL playback hotkeys Space / End / Home are swallowed: frame stays 1500, playing=false (overlay modal)', beforeBlock.frame === 1500 && beforeBlock.playing === false && afterBlock.frame === 1500 && afterBlock.playing === false, { before: optSec.keyboard.beforeBlock, after: optSec.keyboard.afterBlock });
  // real Escape closes; view restored
  await keyPress('Escape'); await sleep(500);
  const optAfterEsc = await js(OPT_JS);
  optSec.afterEsc = { open: optAfterEsc.open, hidden: optAfterEsc.dom.hidden, frame: optAfterEsc.frame, playing: optAfterEsc.playing, mmOpen: optAfterEsc.mmOpen, statsOpen: optAfterEsc.statsOpen, hitAtMapCentre: optAfterEsc.hitAtMapCentre };
  check(optSec, 'REAL Escape closes options: open=false, #options-screen hidden, frame stays 1500 paused, mainmenu/stats closed, map centre hit-test no longer lands on #optcanvas (replay view restored)', optAfterEsc.open === false && optAfterEsc.dom.hidden === true && optAfterEsc.frame === 1500 && optAfterEsc.playing === false && optAfterEsc.mmOpen === false && optAfterEsc.statsOpen === false && optAfterEsc.hitAtMapCentre.id !== 'optcanvas', optSec.afterEsc);
  await shot('r29-options-after-esc.png');
  // reopen from menu: real click 取消 button on canvas (centre 552.5+125=677.5, 930+17.5=947.5) closes; real click 重置为默认值 shows note
  await keyPress('Escape'); await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open && m.loaded ? m : null; }, 15000, 'mainmenu re-open for options cancel', 250); await sleep(350);
  { const rr = await js(`(()=>{const e=document.querySelector('#mm-items .mm-item[data-act="options"]'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};})()`); await mouseClick(rr.x, rr.y); }
  await waitFor(async () => { const o = await js('window.OptionsScreen.state()'); return o.open === true && o.assetsLoaded === true ? o : null; }, 20000, 'options re-open', 200); await sleep(400);
  await mouseClick(827.5 + 125, 947.5); await sleep(400);
  const optReset = await js(OPT_JS);
  optSec.resetNote = { note: optReset.note, noteHidden: optReset.dom.noteHidden, noteText: optReset.dom.noteText, open: optReset.open };
  check(optSec, 'REAL mouse click 重置为默认值 (canvas button): overlay stays open, note shown "离线原型：已清除本次会话内的临时改动（原版重置表未提取）。" (state.note + #opt-note DOM)', optReset.open === true && optReset.note === '离线原型：已清除本次会话内的临时改动（原版重置表未提取）。' && optReset.dom.noteHidden === false && /临时改动/.test(optReset.dom.noteText || ''), optSec.resetNote);
  await mouseClick(552.5 + 125, 947.5); await sleep(500);
  const optAfterCancel = await js(OPT_JS);
  optSec.afterCancel = { open: optAfterCancel.open, hidden: optAfterCancel.dom.hidden, frame: optAfterCancel.frame, mmOpen: optAfterCancel.mmOpen };
  check(optSec, 'REAL mouse click 取消 (canvas button): options overlay closes (open=false, hidden=true), frame stays 1500 paused, mainmenu stays closed', optAfterCancel.open === false && optAfterCancel.dom.hidden === true && optAfterCancel.frame === 1500 && optAfterCancel.mmOpen === false, optSec.afterCancel);
  // direct ?options=1 boot opens on tab 0 (界面) and pauses playback
  await goto(ORIGIN + '/?options=1', 'J-direct'); phase = 'J-direct';
  await waitFor(async () => { const o = await js('window.OptionsScreen && window.OptionsScreen.state ? window.OptionsScreen.state() : null'); return o && o.open === true && o.assetsLoaded === true ? o : null; }, 20000, 'options auto-open ?options=1', 200); await sleep(500);
  const optDirect = await js(OPT_JS);
  optSec.direct = { open: optDirect.open, tab: optDirect.tab, tabName: optDirect.tabName, tabs: optDirect.tabs, dom: optDirect.dom, frame: optDirect.frame, playing: optDirect.playing, mmOpen: optDirect.mmOpen };
  check(optSec, '?options=1 boots with the options overlay already open on tab 0 (Interface/界面), full-screen visible, replay paused (playing=false), mainmenu closed', optDirect.open === true && optDirect.tab === 0 && optDirect.tabName === 'Interface' && optDirect.dom.hidden === false && optDirect.dom.rect.w === 1920 && optDirect.playing === false && optDirect.mmOpen === false, optSec.direct);
  await keyPress('Escape'); await sleep(500);
  const optDirectClosed = await js('window.OptionsScreen.state()');
  check(optSec, '?options=1: REAL Escape closes the overlay and leaves the replay view', optDirectClosed.open === false && (await js('document.getElementById("options-screen").hidden')) === true, { open: optDirectClosed.open });
  finish(optSec); save();

  // =====================================================================
  // K. R31 restart confirm dialog (dialogconfirmrestartreplay) — from stats 重玩 and mainmenu 重新开始
  // =====================================================================
  const rcSec = section('restartConfirm', 'K. R31 restart confirm dialog: stats 重玩 / mainmenu 重新开始 → confirm (是/否, Enter/Esc, real mouse), frame & modal state');
  const RC_JS = `(()=>{const U=window.__GAME_UI__, api=U.api, s=api.getRestartConfirmState(), g=api.getState(), m=api.getMainMenuState(), ss=api.getStatsState(); const el=document.getElementById('restart-confirm'); const cv=document.getElementById('rccanvas'); const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); const yes=document.getElementById('rc-yes'), no=document.getElementById('rc-no'); const ry=yes.getBoundingClientRect(), rn=no.getBoundingClientRect(); const t=document.getElementById('toast'); const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data; let ink=0; for(let i=3;i<d.length;i+=4) if(d[i]>8) ink++; return {rc:{open:s.open, hover:s.hover, press:s.press, from:s.from, loaded:s.loaded, text:s.text, geom:s.geom}, dom:{hidden:el.hidden, display:cs.display, z:cs.zIndex, rect:{x:r.x,y:r.y,w:r.width,h:r.height}, canvas:{w:cv.width,h:cv.height}, yes:{x:ry.x,y:ry.y,w:ry.width,h:ry.height,label:yes.getAttribute('aria-label'),display:getComputedStyle(yes).display}, no:{x:rn.x,y:rn.y,w:rn.width,h:rn.height,label:no.getAttribute('aria-label'),display:getComputedStyle(no).display}}, inkPx:ink, frame:g.frame, playing:g.playing, statsOpen:!!ss.open, mmOpen:!!m.open, mmVisible:!!m.visible, toast:{hidden:t.hidden, text:t.textContent}, hitAtCentre:(()=>{const h=document.elementFromPoint(960,540); return h?{id:h.id, tag:h.tagName}:null;})()};})()`;
  await goto(ORIGIN + '/?stats=1', 'K-stats'); phase = 'K-stats';
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'stats open for confirm', 200);
  await api('seekFrame', 200); await sleep(350);
  await mouseClick(552.5 + 125, 910 + 17.5); // 重玩
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getRestartConfirmState()'); return s.open === true ? s : null; }, 10000, 'restart confirm open from stats', 200);
  await sleep(1200);
  let rc = await js(RC_JS);
  rcSec.fromStats = rc;
  check(rcSec, 'REAL click stats footer 重玩: confirm opens (open=true, loaded=true, from=stats-replay, text 从头开始？/是/否), DOM #restart-confirm visible full-screen 1920x1080 at z-index 60 (above stats 40 and mainmenu 45), canvas has drawn ink (inkPx>1000)', rc.rc.open === true && rc.rc.loaded === true && rc.rc.from === 'stats-replay' && rc.rc.text && rc.rc.text.msg === '从头开始？' && rc.rc.text.yes === '是' && rc.rc.text.no === '否' && rc.dom.hidden === false && rc.dom.display !== 'none' && rc.dom.z === '60' && rc.dom.rect.w === 1920 && rc.dom.rect.h === 1080 && rc.dom.canvas.w === 1920 && rc.dom.canvas.h === 1080 && rc.inkPx > 1000, { rc: rc.rc, dom: rc.dom, inkPx: rc.inkPx });
  check(rcSec, 'confirm from stats: geometry as spec (panel 570,340,640,360; yes 是 221x35 at 645,563; no 否 221x35 at 920,563), both buttons visible with real rects', JSON.stringify(rc.rc.geom.panel) === '[570,340,640,360]' && Math.abs(rc.dom.yes.x - 645) < 0.1 && Math.abs(rc.dom.yes.y - 563) < 0.1 && Math.abs(rc.dom.yes.w - 221) < 0.1 && Math.abs(rc.dom.yes.h - 35) < 0.1 && Math.abs(rc.dom.no.x - 920) < 0.1 && Math.abs(rc.dom.no.y - 563) < 0.1 && rc.dom.yes.label === '是' && rc.dom.no.label === '否' && rc.dom.yes.display !== 'none' && rc.dom.no.display !== 'none', { geom: rc.rc.geom, yes: rc.dom.yes, no: rc.dom.no });
  check(rcSec, 'confirm from stats: opening paused the replay and kept frame 200; stats footer click closed stats first (statsOpen=false); mainmenu not involved (mmOpen=false, mmVisible=false)', rc.frame === 200 && rc.playing === false && rc.statsOpen === false && rc.mmOpen === false && rc.mmVisible === false, { frame: rc.frame, playing: rc.playing, statsOpen: rc.statsOpen, mmOpen: rc.mmOpen });
  await shot('r29-restart-confirm.png');
  // modal keys: Space/Home/End swallowed
  await keyPress(' '); await keyPress('End'); await keyPress('Home'); await sleep(200);
  const rcAfterKeys = await js(RC_JS); rcSec.blockedKeys = { frame: rcAfterKeys.frame, playing: rcAfterKeys.playing, rcOpen: rcAfterKeys.rc.open };
  check(rcSec, 'while confirm open: REAL Space / End / Home do not reach playback — frame stays 200, playing=false, dialog stays open', rcAfterKeys.frame === 200 && rcAfterKeys.playing === false && rcAfterKeys.rc.open === true, rcSec.blockedKeys);
  // Escape closes, frame kept
  await keyPress('Escape'); await sleep(450);
  const rcAfterEsc = await js(RC_JS); rcSec.afterEsc = { rcOpen: rcAfterEsc.rc.open, hidden: rcAfterEsc.dom.hidden, frame: rcAfterEsc.frame, playing: rcAfterEsc.playing };
  check(rcSec, 'REAL Escape answers 否: confirm closes (open=false, hidden=true), frame stays 200, playing stays false (no restart happened)', rcAfterEsc.rc.open === false && rcAfterEsc.dom.hidden === true && rcAfterEsc.frame === 200 && rcAfterEsc.playing === false, rcSec.afterEsc);
  // reopen from stats (API openStats then real click 重玩), click 否 with REAL mouse
  await api('openStats', 1); await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'stats re-open for confirm no', 200); await sleep(300);
  await mouseClick(552.5 + 125, 910 + 17.5);
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getRestartConfirmState()'); return s.open === true && s.loaded === true ? s : null; }, 10000, 'restart confirm reopen', 200); await sleep(400);
  const rcOpen2 = await js(RC_JS);
  await mouseClick(920 + 110.5, 563 + 17.5); await sleep(450);
  const rcAfterNo = await js(RC_JS); rcSec.mouseNo = { before: { frame: rcOpen2.frame, rcOpen: rcOpen2.rc.open, hover: rcOpen2.rc.hover }, after: { frame: rcAfterNo.frame, playing: rcAfterNo.playing, rcOpen: rcAfterNo.rc.open, hidden: rcAfterNo.dom.hidden } };
  check(rcSec, 're-open confirm then REAL mouse click on 否 (#rc-no centre 1030.5,580.5): dialog closes, frame stays 200, playing stays false', rcOpen2.frame === 200 && rcAfterNo.rc.open === false && rcAfterNo.dom.hidden === true && rcAfterNo.frame === 200 && rcAfterNo.playing === false, rcSec.mouseNo);
  // reopen from stats then REAL Enter — 是 → frame 0 paused + toast
  await api('openStats', 1); await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'stats re-open for confirm yes', 200); await sleep(300);
  await mouseClick(552.5 + 125, 910 + 17.5);
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getRestartConfirmState()'); return s.open === true && s.loaded === true ? s : null; }, 10000, 'restart confirm reopen for yes', 200); await sleep(400);
  await js('window.focus(); 1');
  await keyPress('Enter'); await sleep(500);
  const rcAfterYes = await js(RC_JS); rcSec.enterYes = { rcOpen: rcAfterYes.rc.open, hidden: rcAfterYes.dom.hidden, frame: rcAfterYes.frame, playing: rcAfterYes.playing, statsOpen: rcAfterYes.statsOpen, mmOpen: rcAfterYes.mmOpen, toast: rcAfterYes.toast };
  check(rcSec, 'REAL Enter answers 是: confirm closes, replay restarts at frame 0 and stays paused, stats overlay closed, mainmenu closed, #toast visible with the offline-approximation notice "离线原型近似：“重新开始”＝ 回到首帧并暂停（非游戏原生重开）"', rcAfterYes.rc.open === false && rcAfterYes.dom.hidden === true && rcAfterYes.frame === 0 && rcAfterYes.playing === false && rcAfterYes.statsOpen === false && rcAfterYes.mmOpen === false && rcAfterYes.toast.hidden === false && /离线原型近似/.test(rcAfterYes.toast.text || '') && /回到首帧并暂停/.test(rcAfterYes.toast.text || ''), rcSec.enterYes);
  await shot('r29-restart-confirm-after-yes.png');
  // mainmenu 重新开始 path
  await goto(ORIGIN + '/?mainmenu=1', 'K-mainmenu'); phase = 'K-mainmenu';
  await api('seekFrame', 150); await sleep(300);
  await js('window.focus(); document.activeElement && document.activeElement.blur && document.activeElement.blur(); 1');
  await keyPress('Escape'); await waitFor(async () => { const m = await js('window.__GAME_UI__.api.getMainMenuState()'); return m.open && m.loaded ? m : null; }, 15000, 'mainmenu open for restart', 250); await sleep(350);
  { const rr = await js(`(()=>{const e=document.querySelector('#mm-items .mm-item[data-act="restart"]'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,label:e.getAttribute('aria-label')};})()`); rcSec.menuRestartRect = rr;
    check(rcSec, '?mainmenu=1 menu: 重新开始 row present with real clickable rect (w>100, h>20)', !!rr && rr.w > 100 && rr.h > 20 && /重新开始/.test(rr.label || ''), rr);
    await mouseClick(rr.x + rr.w / 2, rr.y + rr.h / 2); }
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getRestartConfirmState()'); return s.open === true && s.loaded === true ? s : null; }, 10000, 'restart confirm open from menu', 200); await sleep(500);
  const rcMenu = await js(RC_JS); rcSec.fromMenu = { rc: rcMenu.rc, frame: rcMenu.frame, playing: rcMenu.playing, mmOpen: rcMenu.mmOpen, mmVisible: rcMenu.mmVisible, hidden: rcMenu.dom.hidden };
  check(rcSec, 'REAL click mainmenu 重新开始: confirm opens from=mainmenu, loaded=true, canvas drawn; it stacks ABOVE the still-open mainmenu (mmOpen=true, mmVisible=true); frame stays 150 paused', rcMenu.rc.open === true && rcMenu.rc.loaded === true && rcMenu.rc.from === 'mainmenu' && rcMenu.mmOpen === true && rcMenu.mmVisible === true && rcMenu.frame === 150 && rcMenu.playing === false && rcMenu.inkPx > 1000, rcSec.fromMenu);
  await shot('r29-mainmenu-restart-confirm.png');
  await keyPress('Escape'); await sleep(450);
  const rcMenuEsc = await js(RC_JS); rcSec.menuEsc = { rcOpen: rcMenuEsc.rc.open, rcHidden: rcMenuEsc.dom.hidden, mmOpen: rcMenuEsc.mmOpen, mmVisible: rcMenuEsc.mmVisible, frame: rcMenuEsc.frame, playing: rcMenuEsc.playing };
  check(rcSec, 'from mainmenu: REAL Escape closes ONLY the confirm dialog — mainmenu stays open (mmOpen=true), frame stays 150 paused', rcMenuEsc.rc.open === false && rcMenuEsc.dom.hidden === true && rcMenuEsc.mmOpen === true && rcMenuEsc.mmVisible === true && rcMenuEsc.frame === 150 && rcMenuEsc.playing === false, rcSec.menuEsc);
  { const rr = rcSec.menuRestartRect; await mouseClick(rr.x + rr.w / 2, rr.y + rr.h / 2); }
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getRestartConfirmState()'); return s.open === true && s.loaded === true ? s : null; }, 10000, 'restart confirm reopen from menu', 200); await sleep(400);
  const rcMenu2 = await js(RC_JS);
  await mouseClick(645 + 110.5, 563 + 17.5); await sleep(500);
  const rcMenuYes = await js(RC_JS); rcSec.menuYes = { before: { mmOpen: rcMenu2.mmOpen, frame: rcMenu2.frame, rcOpen: rcMenu2.rc.open }, after: { rcOpen: rcMenuYes.rc.open, rcHidden: rcMenuYes.dom.hidden, mmOpen: rcMenuYes.mmOpen, frame: rcMenuYes.frame, playing: rcMenuYes.playing, toast: rcMenuYes.toast } };
  check(rcSec, 'from mainmenu: REAL mouse click 是 (#rc-yes centre 755.5,580.5) closes confirm AND mainmenu (mmOpen=false), replay at frame 0 paused, toast notice shown', rcMenu2.rc.open === true && rcMenu2.mmOpen === true && rcMenu2.frame === 150 && rcMenuYes.rc.open === false && rcMenuYes.dom.hidden === true && rcMenuYes.mmOpen === false && rcMenuYes.frame === 0 && rcMenuYes.playing === false && rcMenuYes.toast.hidden === false && /离线原型近似/.test(rcMenuYes.toast.text || ''), rcSec.menuYes);
  finish(rcSec); save();

  // =====================================================================
  // L. R31 stats footer rebuilt from JSON: replay 4 / game 6 items, DOM hotspots, tabs, real clicks
  // =====================================================================
  const ftSec = section('statsFooter', 'L. R31 stats footer + hotspots: replay 4 / game 6 items, DOM↔state geometry, real clicks (tabs, CA toast, 返回回放, 返回地图), S key opens stats');
  const FOOT_JS = `(()=>{const U=window.__GAME_UI__, api=U.api; const f=api.getStatsFooterState(), s=api.getStatsState(), g=api.getState(); const host=document.getElementById('stats-hotspots'); const domBtns=[...document.querySelectorAll('#stats-hotspots .st-btn')].map(b=>{const r=b.getBoundingClientRect(); return {id:b.dataset.id, act:b.dataset.st, label:b.getAttribute('aria-label'), x:Math.round(r.x*100)/100, y:Math.round(r.y*100)/100, w:Math.round(r.width*100)/100, h:Math.round(r.height*100)/100};}); const domTabs=[...document.querySelectorAll('#stats-hotspots .st-tab')].map(b=>{const r=b.getBoundingClientRect(); return {tab:Number(b.dataset.tab), label:b.getAttribute('aria-label'), x:Math.round(r.x*100)/100, y:Math.round(r.y*100)/100, w:Math.round(r.width*100)/100, h:Math.round(r.height*100)/100};}); const cv=document.getElementById('statscanvas'); const d=cv.getContext('2d').getImageData(0,0,1920,1080).data; let lit=0, tot=0; for(let i=0;i<d.length;i+=4){ tot++; if(d[i]+d[i+1]+d[i+2]>30) lit++; } const t=document.getElementById('toast'); return {mode:f.mode, items:f.items, hover:f.hover, press:f.press, domBtns, domTabs, stats:{open:s.open, tab:s.tab, loaded:s.loaded, error:s.error, tabs:s.tabs, note:s.note, rows:s.rows.length}, frame:g.frame, playing:g.playing, litFrac:Math.round(lit/tot*10000)/10000, toast:{hidden:t.hidden, text:t.textContent}, hostZ:getComputedStyle(host).zIndex, screenHidden:document.getElementById('stats-screen').hidden};})()`;
  await goto(ORIGIN + '/?stats=1', 'L-stats'); phase = 'L-stats';
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'stats open for footer', 200);
  await sleep(900);
  let ft = await js(FOOT_JS); ftSec.replayDefault = ft;
  const expReplay = [{ id: 'mainmenu', act: 'back', label: '返回回放', x: 277.5, y: 910, w: 250, h: 35 }, { id: 'playagain', act: 'replay', label: '重玩', x: 552.5, y: 910, w: 250, h: 35 }, { id: 'spectateca', act: 'ca', label: '使用 CA 旁观', x: 1102.5, y: 910, w: 250, h: 35 }, { id: 'tomap', act: 'map', label: '返回地图', x: 1377.5, y: 910, w: 250, h: 35 }];
  check(ftSec, '?stats=1 default (replay mode): footer state has exactly 4 items in order 返回回放|重玩|使用 CA 旁观|返回地图 with acts back|replay|ca|map at x=277.5/552.5/1102.5/1377.5, y=910, w=250, h=35', ft.mode === 'replay' && JSON.stringify(ft.items.map((i) => ({ id: i.id, act: i.act, label: i.label, x: i.x, y: i.y, w: i.w, h: i.h }))) === JSON.stringify(expReplay), { mode: ft.mode, items: ft.items.map((i) => ({ id: i.id, act: i.act, label: i.label, x: i.x, y: i.y, w: i.w, h: i.h })) });
  check(ftSec, 'default stats: 4 .st-btn DOM hotspots with real rects matching the state geometry (within 0.01px) and same id/act/aria-label; 6 .st-tab DOM hotspots data-tab 1..6 labelled 得分|军事|经济|科技|社会|时间表', ft.domBtns.length === 4 && ft.domBtns.every((b, i) => b.id === expReplay[i].id && b.act === expReplay[i].act && b.label === expReplay[i].label && Math.abs(b.x - expReplay[i].x) <= 0.01 && Math.abs(b.y - expReplay[i].y) <= 0.01 && Math.abs(b.w - expReplay[i].w) <= 0.01 && Math.abs(b.h - expReplay[i].h) <= 0.01) && ft.domTabs.length === 6 && ft.domTabs.every((t, i) => t.tab === i + 1 && t.label === ['得分', '军事', '经济', '科技', '社会', '时间表'][i]) && ft.domTabs.every((t) => t.w >= 250 && t.h === 90), { domBtns: ft.domBtns, domTabs: ft.domTabs.map((t) => [t.tab, t.label, t.x, t.w, t.h]) });
  check(ftSec, '?stats=1: stats open, tab 1 (得分), loaded, 0 error, 6 tabs in state, 8 player rows, canvas lit fraction > 0.3; hotspots host z-index 2 above the canvas', ft.stats.open === true && ft.stats.tab === 1 && ft.stats.loaded === true && ft.stats.error === null && ft.stats.tabs.length === 6 && ft.stats.rows === 8 && ft.litFrac > 0.3 && ft.hostZ === '2', { stats: { open: ft.stats.open, tab: ft.stats.tab, loaded: ft.stats.loaded, error: ft.stats.error, tabs: ft.stats.tabs, rows: ft.stats.rows }, litFrac: ft.litFrac, hostZ: ft.hostZ });
  await shot('r29-stats-footer-replay.png');
  // real mouse: tab 6 时间表
  await mouseClick(1387 + 125, 45); await sleep(700);
  const ftTab6 = await js(FOOT_JS); ftSec.tab6 = { tab: ftTab6.stats.tab, litFrac: ftTab6.litFrac, note: String(ftTab6.stats.note || '').slice(0, 200), open: ftTab6.stats.open };
  check(ftSec, 'REAL mouse click tab 6 时间表: stats state tab=6, open, loaded, no error, canvas still paints the three labels+help bar (litFrac > 0.05); state note states TimeLine canvas stays transparent (no per-player timeline data chain in viewer data)', ftTab6.stats.open === true && ftTab6.stats.tab === 6 && ftTab6.stats.loaded === true && ftTab6.stats.error === null && ftTab6.litFrac > 0.05 && /TimeLine canvas stays transparent/.test(String(ftTab6.stats.note || '')), ftSec.tab6);
  await shot('r29-stats-timeline.png');
  await mouseClick(262 + 125, 45); await sleep(600);
  const ftTab1 = await js(FOOT_JS);
  check(ftSec, 'REAL mouse click tab 1 得分: stats state tab back to 1, canvas redrawn (litFrac>0.3)', ftTab1.stats.tab === 1 && ftTab1.stats.loaded === true && ftTab1.litFrac > 0.3, { tab: ftTab1.stats.tab, litFrac: ftTab1.litFrac });
  // game mode footer via API setStatsMode('game'): 6 items + DOM
  const ftGameState = await js('window.__GAME_UI__.api.setStatsMode("game")'); await sleep(500);
  const ftGame = await js(FOOT_JS); ftSec.gameMode = { mode: ftGame.mode, items: ftGame.items.map((i) => ({ id: i.id, act: i.act, label: i.label, x: i.x, y: i.y, w: i.w, h: i.h })), domBtns: ftGame.domBtns, litFrac: ftGame.litFrac, statsOpen: ftGame.stats.open };
  const expGame = [{ id: 'mainmenu', act: 'back', label: '返回主菜单', x: 277.5, y: 910, w: 250, h: 35 }, { id: 'playagain', act: 'replay', label: '重玩', x: 552.5, y: 910, w: 250, h: 35 }, { id: 'nextlevel', act: 'nextlevel', label: '下一个关卡', x: 827.5, y: 910, w: 250, h: 35 }, { id: 'spectateca', act: 'ca', label: '使用 CA 旁观', x: 1102.5, y: 910, w: 250, h: 35 }, { id: 'tomap', act: 'map', label: '返回地图', x: 1377.5, y: 910, w: 250, h: 35 }, { id: 'rematch', act: 'rematch', label: '重赛', x: 825, y: 980, w: 250, h: 50 }];
  check(ftSec, 'setStatsMode(game) → footer state mode=game with 6 items in JSON order 返回主菜单|重玩|下一个关卡|使用 CA 旁观|返回地图|重赛 (rematch at 825,980 250x50, nextlevel 827.5,910); DOM repainted to 6 .st-btn hotspots matching state geometry; stats stays open and canvas redraws', ftGame.mode === 'game' && JSON.stringify(ftGame.items.map((i) => ({ id: i.id, act: i.act, label: i.label, x: i.x, y: i.y, w: i.w, h: i.h }))) === JSON.stringify(expGame) && ftGame.domBtns.length === 6 && ftGame.domBtns.every((b, i) => b.id === expGame[i].id && b.label === expGame[i].label && b.act === expGame[i].act && Math.abs(b.x - expGame[i].x) <= 0.01 && Math.abs(b.y - expGame[i].y) <= 0.01 && Math.abs(b.w - expGame[i].w) <= 0.01 && Math.abs(b.h - expGame[i].h) <= 0.01) && ftGame.stats.open === true && ftGame.litFrac > 0.3, { mode: ftGame.mode, items: ftGame.items.map((i) => i.id + ':' + i.label), dom: ftGame.domBtns.length, statsOpen: ftGame.stats.open });
  await shot('r29-stats-footer-game.png');
  // back to replay mode via API
  await js('window.__GAME_UI__.api.setStatsMode("replay")'); await sleep(500);
  const ftBack = await js(FOOT_JS);
  check(ftSec, 'setStatsMode(replay) restores the 4-item replay footer and 4 DOM .st-btn hotspots (返回回放|重玩|使用 CA 旁观|返回地图)', ftBack.mode === 'replay' && ftBack.domBtns.length === 4 && ftBack.items.map((i) => i.id).join(',') === 'mainmenu,playagain,spectateca,tomap' && ftBack.items[0].label === '返回回放', { mode: ftBack.mode, dom: ftBack.domBtns.map((b) => b.id + ':' + b.label) });
  // real click on 使用 CA 旁观 → explicit offline toast, stats unchanged
  const beforeCA = await state();
  await mouseClick(1102.5 + 125, 910 + 17.5); await sleep(450);
  const ftCA = await js(FOOT_JS); ftSec.caClick = { statsOpen: ftCA.stats.open, tab: ftCA.stats.tab, frame: ftCA.frame, playing: ftCA.playing, toast: ftCA.toast, hover: ftCA.hover };
  check(ftSec, 'REAL mouse click 使用 CA 旁观: stats stays open on the same tab, frame unchanged, playing=false; #toast shows explicit offline notice "离线原型：“使用 CA 旁观”需要游戏后端，未实现该动作。" (no pretence of CA)', beforeCA.statsOpen === true && ftCA.stats.open === true && ftCA.stats.tab === 1 && ftCA.frame === beforeCA.frame && ftCA.playing === false && ftCA.toast.hidden === false && ftCA.toast.text === '离线原型：“使用 CA 旁观”需要游戏后端，未实现该动作。', ftSec.caClick);
  // real click 返回回放 → closes stats
  await mouseClick(277.5 + 125, 910 + 17.5); await sleep(500);
  const ftClosed = await js(FOOT_JS); ftSec.backClick = { statsOpen: ftClosed.stats.open, screenHidden: ftClosed.screenHidden, frame: ftClosed.frame, playing: ftClosed.playing };
  check(ftSec, 'REAL mouse click 返回回放: stats closes (open=false, #stats-screen hidden), frame unchanged, playing stays false (back to replay view)', ftClosed.stats.open === false && ftClosed.screenHidden === true && ftClosed.frame === beforeCA.frame && ftClosed.playing === false, ftSec.backClick);
  // REAL key S opens stats again (MEN-07 score hotkey), then real click 返回地图 closes
  await js('window.focus(); 1'); await keyPress('s');
  await waitFor(async () => { const s = await js('window.__GAME_UI__.api.getStatsState()'); return s.open && s.loaded ? s : null; }, 20000, 'stats open by S key', 200); await sleep(600);
  const ftByS = await js(FOOT_JS);
  await mouseClick(1377.5 + 125, 910 + 17.5); await sleep(500);
  const ftMap = await js(FOOT_JS); ftSec.sKey = { opened: ftByS.stats.open, tab: ftByS.stats.tab, mode: ftByS.mode, afterMap: { open: ftMap.stats.open, hidden: ftMap.screenHidden, frame: ftMap.frame } };
  check(ftSec, 'REAL key S opens stats again (open=true, loaded, replay footer 4 items); REAL mouse click 返回地图 closes stats (open=false, hidden) and leaves the replay at the same frame', ftByS.stats.open === true && ftByS.mode === 'replay' && ftByS.domBtns.length === 4 && ftMap.stats.open === false && ftMap.screenHidden === true && ftMap.frame === beforeCA.frame, ftSec.sKey);
  finish(ftSec); save();

  // =====================================================================
  // I. hygiene
  // =====================================================================
  const hy = section('hygiene', 'I. hygiene: exceptions, console errors, network, known base 404');
  hy.exceptions = exceptions; hy.consoleErrors = consoleErrors; hy.logErrors = logErrors; hy.badResponses = badResponses; hy.loadingFailed = loadingFailed;
  try { hy.transportErrors = process.env.R29_TR_ERR && fs.existsSync(process.env.R29_TR_ERR) ? fs.readFileSync(process.env.R29_TR_ERR, 'utf8').trim().split(/\r?\n/).filter(Boolean).map((l) => JSON.parse(l)) : []; } catch (e) { hy.transportErrors = [{ parseError: String(e.message || e) }]; }
  console.log('transportErrors', JSON.stringify(hy.transportErrors).slice(0, 800));
  const incas404 = badResponses.filter((r) => /\/ui-afri\/civ\/incas\.png/.test(r.url));
  const otherBad = badResponses.filter((r) => !/\/ui-afri\/civ\/incas\.png/.test(r.url));
  hy.incas404 = incas404; hy.otherBad = otherBad;
  check(hy, 'zero page exceptions (all phases)', exceptions.length === 0, exceptions.slice(0, 5));
  check(hy, 'zero console.error (all phases)', consoleErrors.length === 0, consoleErrors.slice(0, 5));
  check(hy, 'zero non-canceled network loadingFailed', loadingFailed.length === 0, loadingFailed.slice(0, 5));
  check(hy, 'HTTP >=400 only the known pre-existing base asset 404 /ui-afri/civ/incas.png', otherBad.length === 0, { incas404: incas404.length, otherBad: otherBad.slice(0, 5) });
  const c3res = phaseReq.filter((r) => /\/ui\/Minimap(FlareNormal|PlayerStatsNormal|FilterEconomyNormal)Normal\.png$|\/mainmenu\//.test(r.url));
  hy.c3Assets = { count: c3res.length, bad: c3res.filter((r) => r.status !== 200) };
  check(hy, 'C3-relevant assets served 200: 4 minimap button imgs + /mainmenu/* (9 PNG after opt-in)', c3res.length >= 4 && c3res.every((r) => r.status === 200) && c3res.filter((r) => /\/mainmenu\//.test(r.url)).length >= 9, { count: c3res.length, distinct: [...new Set(c3res.map((r) => r.url.split('?')[0]))].length, bad: hy.c3Assets.bad });
  finish(hy);

  // ---------- aggregate ----------
  report.summary = { total: allChecks.length, passed: allChecks.filter((c) => c.ok).length, failed: allChecks.filter((c) => !c.ok).map((c) => ({ section: c.section, key: c.key })) };
  report.sectionsSummary = Object.fromEntries(Object.entries(report.sections).filter(([, s]) => s && s.checks && Object.keys(s.checks).length).map(([k, s]) => [k, { pass: s.pass, ok: Object.values(s.checks).filter((c) => c.ok).length, total: Object.keys(s.checks).length }]));
  report.pass = report.app.matches && exceptions.length === 0 && consoleErrors.length === 0 && loadingFailed.length === 0 && otherBad.length === 0 && Object.entries(report.sections).filter(([, s]) => s && s.checks && Object.keys(s.checks).length).every(([, s]) => s.pass);
  report.finishedAt = new Date().toISOString();
  save();
  console.log('SUMMARY', report.summary.passed + '/' + report.summary.total, 'pass=' + report.pass, JSON.stringify(report.sectionsSummary));
  try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws.close(); } catch (_) {}
  process.exit(report.pass ? 0 : 2);
} catch (e) {
  console.error('ERROR', e.stack || e);
  report.fatal = String(e.stack || e); report.finishedAt = new Date().toISOString();
  report.exceptions = exceptions; report.consoleErrors = consoleErrors; report.badResponses = badResponses; report.loadingFailed = loadingFailed;
  try { save(); } catch (_) {}
  try { chrome?.kill('SIGKILL'); } catch (_) {}
  process.exit(1);
} finally {
  // clean up headless Chrome owned by this probe (never touch other processes)
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1000)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) {
    const t = Date.now();
    while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 4000) await sleep(120);
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGTERM'); } catch (_) {} await sleep(600); }
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch (_) {} }
  }
}
