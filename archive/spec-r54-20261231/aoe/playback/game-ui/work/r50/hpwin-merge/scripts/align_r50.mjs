#!/usr/bin/env node
// R48 E1b alignment regression (read-only w.r.t. public; frozen snapshot served via in-process proxy).
// Method: natural playback (default URL, no query, real CDP click on #btn-play) runs uninterrupted until the
// wall-clock frame reaches an anchor; a real click pauses; the pointer is moved off the button (Hover face -> Normal);
// the PAUSED screenshot is captured and its real frame recorded. A fresh target on the same snapshot then does
// api.seekFrame(f) for that same real frame (paused) and captures a second screenshot. Byte/pixel compare offline.
// Anchors: 120 (opening, camera track static 0..933), 4740 (mid, static 4609..4842), 6490 (mid, static 6126..7619),
//          9400 (late, static 9348..9413)  + two camera-motion stress probes 7985 / 8110 (diagnostic only).
// The last frame (9486, natural auto-end vs seek) is captured as a supplemental end-state probe.
// Lock: work/r48/.chrome-lock (mkdir). Headless Chrome only. Fresh profile under tmp/ and removed in finally.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(GUI, 'work/r50/hpwin-merge/cand/snapshot'); // R50 candidate snapshot (public 0710984e + HPWIN patch + hp-window-drops.json)
const PUB = path.join(GUI, 'public');
const RESULTS = path.join(WORK, 'results', 'e1b');
const SHOTS = path.join(RESULTS, 'shots');
const LOGS = path.join(WORK, 'logs');
const TMP = path.join(WORK, 'tmp');
const LOCK = path.join(GUI, 'work/r50/.chrome-lock');
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const PUBLIC_APP_SHA = '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e';
const EXPECT_APP_SHA = '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d';
const EXPECT_APP_BYTES = 426255;
const ANCHORS = [120, 4740, 6490, 7985, 8110, 9400];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const stamp = () => new Date().toISOString();
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.flac': 'audio/flac', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ico': 'image/x-icon' };
const UPSTREAM_ONLY = ['/api/', '/data/', '/assetpack/', '/assetpack-lite/', '/renderpack/', '/stats-assets/', '/end-assets/', '/audio-web/', '/ui/', '/ui-afri/', '/uifonts/', '/sprites/', '/ref/', '/assets/'];

for (const d of [RESULTS, SHOTS, LOGS, TMP]) fs.mkdirSync(d, { recursive: true });
const LOGFILE = path.join(LOGS, 'align.log');
function log(msg) { const l = `${stamp()} ${msg}`; console.log(l); try { fs.appendFileSync(LOGFILE, l + '\n'); } catch (_) {} }

let upstream, proxy, chrome, ws, sessionId = null, nextId = 1, pending = new Map(), profile = '', cacheDir = '', upPort = 0, origin = '', lockOwned = false;
let evCounts = { exception: 0, consoleError: 0, logError: 0, networkFailure: 0, httpError: 0 };
let netFailed = [], netBad = [], evSamples = [];
let cdpEvents = [];

function tryLock() { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner.txt'), `r50-hpwin-merge ${stamp()} pid=${process.pid}\n`); return true; } catch (_) { return false; } }
function releaseLock() { if (lockOwned) { try { const o = fs.readFileSync(path.join(LOCK, 'owner.txt'), 'utf8'); if (o.includes('pid=' + process.pid)) fs.rmSync(LOCK, { recursive: true, force: true }); } catch (_) {} lockOwned = false; } }
function cdp(method, params = {}, timeoutMs = 0, browserLevel = false) {
  return new Promise((res, rej) => {
    if (!ws || ws.readyState !== 1) { rej(new Error('ws not open (' + method + ')')); return; }
    const id = nextId++; let t = null;
    const e = { method, res: (v) => { if (t) clearTimeout(t); res(v); }, rej: (er) => { if (t) clearTimeout(t); rej(er); } };
    pending.set(id, e); if (timeoutMs) t = setTimeout(() => { if (pending.get(id) === e) { pending.delete(id); rej(new Error(method + ' timeout after ' + timeoutMs + 'ms')); } }, timeoutMs);
    ws.send(JSON.stringify({ id, method, params, ...(!browserLevel && sessionId ? { sessionId } : {}) }));
  });
}
const js = async (expr, wait = true, timeoutMs = 60000) => { const r = await cdp('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: wait }, timeoutMs); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
async function waitFor(fn, timeout, label, interval = 100) { const t = Date.now(); let lastErr = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { lastErr = e; } await sleep(interval); } throw new Error('timeout waiting for ' + label + (lastErr ? ' / ' + lastErr.message : '')); }

async function shot(name, timeoutMs = 30000) { const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false }, timeoutMs); const b = Buffer.from(r.data, 'base64'); fs.writeFileSync(path.join(SHOTS, name), b); return { file: name, sha256: sha(b), bytes: b.length }; }
const LIGHT = `(() => { const ST = window.__GAME_UI__.state, api = window.__GAME_UI__.api; const gs = api.getCameraState(); const e = api.getEndState(); const b = document.querySelector('#btn-play'); const mm = performance.memory || {}; return JSON.stringify({ perf: Math.round(performance.now()), wall: Date.now(), frame: ST.frame, dataFrame: ST.dataFrame, playing: ST.playing, speed: ST.speed, interpT: Math.round((ST.interpT || 0) * 1e6) / 1e6, interpActive: api.getInterpState().active, renders: ST.renders, timeMs: ST.timeline ? ST.timeline.frameTimes[ST.frame] : null, rows: ST.rows.length, cam: gs.cam, track: gs.track, camManual: gs.manual, camEnabled: gs.enabled, zoom: gs.zoom, btn: b ? (b.dataset.r30state || 'Normal') : null, endOpen: !!e.open, endDrawn: !!e.drawn, seekCalls: (window.__r48 && window.__r48.seekCalls) || 0, heapMB: mm.usedJSHeapSize ? Math.round(mm.usedJSHeapSize / 1048576 * 10) / 10 : null }); })()`;
const light = async () => JSON.parse(await js(LIGHT));
const INSTALL = `(() => { const api = window.__GAME_UI__.api; const T = window.__r48 = { seekCalls: 0, installedAt: Math.round(performance.now()) }; const orig = api.seekFrame.bind(api); api.seekFrame = (...a) => { T.seekCalls++; return orig(...a); }; return JSON.stringify(T); })()`;
const BTN_RECT = `(() => { const b = document.querySelector('#btn-play'); const r = b.getBoundingClientRect(); return JSON.stringify({ x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height, vis: !!b.offsetParent, label: b.getAttribute('aria-label') }); })()`;
async function clickButton() {
  const rect = JSON.parse(await js(BTN_RECT));
  const x = Math.round(rect.x), y = Math.round(rect.y);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', pointerType: 'mouse' }, 10000);
  await cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1, pointerType: 'mouse' }, 10000);
  await cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1, pointerType: 'mouse' }, 10000);
  return rect;
}
async function pointerNeutral() { await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 1000, y: 600, button: 'none', pointerType: 'mouse' }, 10000); }
async function waitStable(ms = 250, timeout = 6000) { await waitFor(async () => { const a = await light(); await sleep(ms); const b = await light(); return (a.renders === b.renders && a.frame === b.frame && b.frame === b.dataFrame && !b.playing) ? b : null; }, timeout, 'render stable'); }

async function newTarget() {
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }, 15000, true);
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true }, 15000, true)).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable', {}, 15000);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, 15000);
  await cdp('Page.bringToFront', {}, 15000).catch(() => {});
  return targetId;
}
async function loadDefault() {
  const tLoad = Date.now();
  await cdp('Page.navigate', { url: origin + '/' }, 30000);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null', true, 15000).catch(() => null); return s && s.ready ? s : null; }, 120000, 'ready', 250);
  await sleep(700);
  await js('window.__GAME_UI__.api.waitAssets(20000)', true, 30000);
  await sleep(800);
  const s0 = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())'));
  return { loadMs: Date.now() - tLoad, s0 };
}
function cmpFile(rel) {
  const a = path.join(PUB, rel), b = path.join(SNAP, rel);
  if (!fs.existsSync(b)) return { rel, missing: true };
  const ha = sha(fs.readFileSync(a)), hb = sha(fs.readFileSync(b));
  return { rel, shaPub: ha, shaSnap: hb, bytesPub: fs.statSync(a).size, equal: ha === hb };
}
function walk(root) { const out = []; const rec = (d, pre) => { for (const n of fs.readdirSync(d)) { const p = path.join(d, n); const s = fs.statSync(p); if (s.isDirectory()) rec(p, pre + n + '/'); else out.push(pre + n); } }; rec(root, ''); return out.sort(); }
function verifySnapshot() {
  const rels = walk(PUB); const snapRels = walk(SNAP);
  const missing = snapsOnlyMissing(rels, snapRels); // public files absent from snapshot
  const extra = snapRels.filter((r) => !rels.includes(r) || r === 'hp-window-drops.json' || r === 'app.js.base0710984e');
  const mism = []; let n = 0;
  // every public file other than app.js must be byte-identical to the snapshot entry (shared read-only file)
  for (const r of rels) { if (r === 'app.js' || r === 'app.js.orig') continue; const c = cmpFile(r); n++; if (!c.equal) mism.push(r); }
  const app = { rel: 'app.js', shaPub: sha(fs.readFileSync(path.join(PUB, 'app.js'))), shaSnap: sha(fs.readFileSync(path.join(SNAP, 'app.js'))), bytesSnap: fs.statSync(path.join(SNAP, 'app.js')).size };
  const appOk = app.shaSnap === EXPECT_APP_SHA && app.bytesSnap === EXPECT_APP_BYTES;
  const pubOk = app.shaPub === PUBLIC_APP_SHA;
  const drops = fs.existsSync(path.join(SNAP, 'hp-window-drops.json')) ? sha(fs.readFileSync(path.join(SNAP, 'hp-window-drops.json'))) : null;
  return { checkedAt: stamp(), publicFiles: rels.length, snapshotFiles: snapRels.length, compared: n, missing, extra, mismatches: mism, app, publicUnchanged: pubOk, appOk, dropsSha256: drops, ok: missing.length === 0 && mism.length === 0 && appOk && pubOk };
}
function snapsOnlyMissing(rels, snapRels) { return rels.filter((r) => !snapRels.includes(r)); }

let exitCode = 0;
let phaseN = { ran: false, anchors: [] };
let phaseS = { ran: false, seeks: [] };
let probeEnd = null;
const runStartedAt = Date.now();
try {
  const tLock0 = Date.now();
  while (!tryLock()) { if (Date.now() - tLock0 > 20 * 60 * 1000) throw new Error('chrome lock timeout'); await sleep(2000); }
  lockOwned = true;
  log(`LOCK acquired after ${Math.round((Date.now() - tLock0) / 1000)}s`);
  const snapStart = verifySnapshot();
  log(`SNAP start ok=${snapStart.ok} files=${snapStart.publicFiles}/${snapStart.snapshotFiles} app=${snapStart.app.shaSnap.slice(0, 8)} bytes=${snapStart.app.bytesSnap} pub=${snapStart.app.shaPub.slice(0,8)} mism=${snapStart.mismatches.length}`);
  fs.writeFileSync(path.join(RESULTS, 'snapshot-verify-start.json'), JSON.stringify(snapStart, null, 2));
  if (!snapStart.ok) throw new Error('snapshot/public mismatch at start: ' + JSON.stringify({ missing: snapStart.missing.slice(0, 5), extra: snapStart.extra.slice(0, 5), mism: snapStart.mismatches.slice(0, 5) }));

  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  let ul = ''; upstream.stdout.on('data', (d) => ul += d); upstream.stderr.on('data', (d) => ul += d);
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(ul); if (m) { upPort = +m[1]; return true; } return false; }, 20000, 'upstream port');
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
  profile = path.join(TMP, 'profile-align-' + run); cacheDir = path.join(TMP, 'cache-align-' + run);
  fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cacheDir, { recursive: true });
  const chromeArgs = ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cacheDir, 'about:blank'];
  chrome = spawn(CHROME, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (evt) => {
    const m = JSON.parse(typeof evt.data === 'string' ? evt.data : Buffer.from(evt.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); return; }
    const push = (type, text, extra = {}) => { evCounts[type]++; if (evSamples.length < 60) evSamples.push({ type, text: String(text).slice(0, 300), ...extra }); cdpEvents.push({ at: stamp(), type }); };
    if (m.method === 'Runtime.exceptionThrown') push('exception', m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '');
    else if (m.method === 'Runtime.consoleAPICalled') { const text = (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400); if (m.params.type === 'error') push('consoleError', text); }
    else if (m.method === 'Log.entryAdded') { const e = m.params.entry; if (e.level === 'error') push('logError', e.text || '', { url: e.url || '' }); }
    else if (m.method === 'Network.loadingFailed') { if (!m.params.canceled) { netFailed.push({ errorText: m.params.errorText, type: m.params.type }); push('networkFailure', m.params.errorText || ''); } }
    else if (m.method === 'Network.responseReceived') { if (m.params.response.status >= 400) { netBad.push({ status: m.params.response.status, url: m.params.response.url.slice(0, 160) }); push('httpError', m.params.response.status + ' ' + m.params.response.url.slice(0, 120)); } }
  });
  ws.addEventListener('close', () => { for (const [id, p] of pending) { pending.delete(id); try { p.rej(new Error('websocket closed')); } catch (_) {} } });

  // ============================ PHASE N: natural playback + real pause ============================
  const targetN = await newTarget();
  const loadN = await loadDefault();
  await js(INSTALL);
  log(`N READY loadMs=${loadN.loadMs} initial=${JSON.stringify({ frame: loadN.s0.frame, frameCount: loadN.s0.frameCount, playing: loadN.s0.playing, preset: loadN.s0.preset, debug: loadN.s0.debug, renders: loadN.s0.renders })}`);
  const s0 = await light();
  if (s0.frame !== 0 || s0.playing) throw new Error('natural target did not start paused at frame 0');
  phaseN.ran = true; phaseN.initial = { frame: s0.frame, frameCount: loadN.s0.frameCount, preset: loadN.s0.preset, debug: loadN.s0.debug, playing: s0.playing };
  const tPlay = Date.now();
  const clickRectStart = await clickButton();
  await waitFor(async () => { const x = await light(); return x.playing ? x : null; }, 5000, 'playing true after click', 80);
  log(`N PLAYING started clickRect=${JSON.stringify(clickRectStart)}`);
  let ti = 0;
  while (ti < ANCHORS.length && Date.now() - runStartedAt < 15 * 60 * 1000) {
    const s = await light();
    if (s.frame >= ANCHORS[ti]) {
      const target = ANCHORS[ti]; ti++;
      const before = s;
      const rect = await clickButton();
      const q = await waitFor(async () => { const x = await light(); return (!x.playing && x.dataFrame === x.frame && x.interpT === 0) ? x : null; }, 8000, 'paused settled', 80);
      await pointerNeutral();
      await sleep(350);
      await waitStable(250, 6000).catch((e) => log('WARN stable ' + e.message));
      const pre = await light();
      const btnOk = pre.btn === 'Normal';
      const sh = await shot(`nat-${String(pre.frame).padStart(4, '0')}.png`);
      const post = await light();
      const camEq = pre.track ? (Math.abs(pre.cam.u - pre.track.u) < 1e-9 && Math.abs(pre.cam.v - pre.track.v) < 1e-9) : null;
      const rec = { target, frame: pre.frame, shot: sh, beforeClick: { frame: before.frame, dataFrame: before.dataFrame, interpT: before.interpT, renders: before.renders, perf: before.perf }, paused: { frame: q.frame, dataFrame: q.dataFrame, interpT: q.interpT, renders: q.renders, perf: q.perf }, preShot: pre, postShotFrame: post.frame, postShotRenders: post.renders, shotStable: post.frame === pre.frame && post.renders === pre.renders, btnNormal: btnOk, camEqualsTrack: camEq, camDelta: pre.track ? { du: pre.cam.u - pre.track.u, dv: pre.cam.v - pre.track.v } : null, clickRect: rect, wallElapsedMs: Date.now() - tPlay, eligibleForPixelRegression: !!btnOk && camEq === true, seekCallsDuringNatural: pre.seekCalls };
      phaseN.anchors.push(rec);
      log(`N PAUSED target=${target} frame=${pre.frame} camEq=${camEq} btnNormal=${btnOk} shot=${sh.sha256.slice(0, 12)}/${sh.bytes} cam=${JSON.stringify(pre.cam)} track=${JSON.stringify(pre.track)}`);
      fs.writeFileSync(path.join(RESULTS, 'phaseN-natural-paused.json'), JSON.stringify(phaseN, null, 2));
      if (ti < ANCHORS.length) {
        await clickButton();
        await waitFor(async () => { const x = await light(); return x.playing ? x : null; }, 5000, 'resumed', 80);
      }
    } else await sleep(70);
  }
  // supplemental: let natural playback run to its automatic end state (frame 9486 + end prompt)
  if (ti >= ANCHORS.length) {
    try {
      const endS = await waitFor(async () => { const x = await light(); return (!x.playing && x.frame >= 9486) ? x : null; }, 60000, 'natural end 9486', 250);
      await sleep(1200);
      const pre = await light();
      const sh = await shot('nat-end-9486.png');
      const post = await light();
      probeEnd = { reachedAt: stamp(), wallElapsedMs: Date.now() - tPlay, pre, shot: sh, postFrame: post.frame, postEndDrawn: post.endDrawn };
      log(`N END frame=${pre.frame} endOpen=${pre.endOpen} endDrawn=${pre.endDrawn} shot=${sh.sha256.slice(0, 12)}`);
    } catch (e) { probeEnd = { error: e.message }; log('N END probe failed: ' + e.message); }
  }
  fs.writeFileSync(path.join(RESULTS, 'phaseN-natural-paused.json'), JSON.stringify(phaseN, null, 2));

  // ============================ PHASE S: seek to the same real frame (paused) ============================
  try { await cdp('Target.closeTarget', { targetId: targetN }, 10000, true); } catch (_) {}
  await sleep(1200);
  const targetS = await newTarget();
  const loadS = await loadDefault();
  await js(INSTALL);
  log(`S READY loadMs=${loadS.loadMs} frame=${loadS.s0.frame}`);
  phaseS.ran = true;
  const frames = phaseN.anchors.map((a) => a.frame);
  if (probeEnd && probeEnd.pre) frames.push(probeEnd.pre.frame);
  for (const f of [...new Set(frames)].sort((a, b) => a - b)) {
    const st = JSON.parse(await js(`JSON.stringify(window.__GAME_UI__.api.seekFrame(${Number(f)}))`, true, 90000));
    await waitFor(async () => { const x = await light(); return (!x.playing && x.dataFrame === x.frame) ? x : null; }, 20000, 'seek settled ' + f, 120);
    await js('window.__GAME_UI__.api.waitAssets(8000)', true, 20000).catch(() => {});
    await sleep(700);
    await waitStable(250, 6000).catch(() => {});
    const pre = await light();
    const sh = await shot(`seek-${String(f).padStart(4, '0')}.png`);
    const post = await light();
    const camEq = pre.track ? (Math.abs(pre.cam.u - pre.track.u) < 1e-9 && Math.abs(pre.cam.v - pre.track.v) < 1e-9) : null;
    const rec = { frame: f, shot: sh, preShot: pre, postShotFrame: post.frame, postShotRenders: post.renders, camEqualsTrack: camEq, camDelta: pre.track ? { du: pre.cam.u - pre.track.u, dv: pre.cam.v - pre.track.v } : null, seekReturnFrame: st && st.frame };
    phaseS.seeks.push(rec);
    log(`S SEEK f=${f} frame=${pre.frame} dataFrame=${pre.dataFrame} camEq=${camEq} renders=${pre.renders} endOpen=${pre.endOpen} endDrawn=${pre.endDrawn} shot=${sh.sha256.slice(0, 12)}/${sh.bytes}`);
    fs.writeFileSync(path.join(RESULTS, 'phaseS-seek.json'), JSON.stringify(phaseS, null, 2));
  }
  fs.writeFileSync(path.join(RESULTS, 'phaseS-seek.json'), JSON.stringify(phaseS, null, 2));

  // integrity at end
  const snapEnd = verifySnapshot();
  fs.writeFileSync(path.join(RESULTS, 'snapshot-verify-end.json'), JSON.stringify(snapEnd, null, 2));
  const env = { node: process.version, platform: process.platform, arch: process.arch, cpus: os.cpus().length, totalmemMB: Math.round(os.totalmem() / 1048576), freeMBStart: Math.round(os.freemem() / 1048576), loadavgStart: os.loadavg().map((x) => Math.round(x * 100) / 100), chromeArgs, headless: true, runStartedAt: new Date(runStartedAt).toISOString(), runFinishedAt: stamp() };
  let chromeVersion = null; try { chromeVersion = (await cdp('Browser.getVersion', {}, 5000, true)).product; } catch (_) {}
  env.chromeVersion = chromeVersion;
  const summary = { schema: 'aoe-r50-hpwin-merge-e1b-run/1', generatedAt: stamp(), workDir: 'playback/game-ui/work/r50/hpwin-merge', target: { appSha256: EXPECT_APP_SHA, appBytes: EXPECT_APP_BYTES, url: 'default (no query)', snapshot: 'work/r50/hpwin-merge/cand/snapshot (public 0710984e + HPWIN default-on patch; verified at start/end vs EXPECT_APP_SHA)' }, env, snapshot: { start: snapStart, end: snapEnd }, phaseN, phaseS, probeEnd, events: { counts: evCounts, samples: evSamples, netFailed, netBad }, lock: { dir: LOCK, acquiredAfterMs: Date.now() - tLock0 } };
  fs.writeFileSync(path.join(RESULTS, 'run-summary.json'), JSON.stringify(summary, null, 2));
  log(`RUN DONE snapEnd=${snapEnd.ok} events=${JSON.stringify(evCounts)} netFailed=${netFailed.length} netBad=${netBad.length}`);
  exitCode = (snapStart.ok && snapEnd.ok && phaseN.anchors.length >= 3 && phaseS.seeks.length >= 3) ? 0 : (phaseN.anchors.length >= 3 ? 10 : 2);
  summary.exitCode = exitCode;
  fs.writeFileSync(path.join(RESULTS, 'run-summary.json'), JSON.stringify(summary, null, 2));
} catch (e) {
  exitCode = 2; log('FATAL ' + String(e?.stack || e).split('\n').slice(0, 4).join(' | '));
  try { fs.writeFileSync(path.join(RESULTS, 'fatal.json'), JSON.stringify({ at: stamp(), error: String(e?.stack || e).slice(0, 4000) }, null, 2)); } catch (_) {}
} finally {
  try { if (ws && ws.readyState === 1) await Promise.race([cdp('Browser.close', {}, 3000, true), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill('SIGKILL'); } catch (_) {}
  try { upstream?.kill('SIGKILL'); } catch (_) {}
  try { proxy?.close(); } catch (_) {}
  releaseLock();
  await sleep(600);
  const cleaned = [];
  for (const d of [profile, cacheDir]) {
    if (!d) continue;
    try { if (d.startsWith(TMP + path.sep) && fs.existsSync(d)) { const du = duKB(d); fs.rmSync(d, { recursive: true, force: true }); cleaned.push({ path: d, KB: du, removed: !fs.existsSync(d) }); } } catch (e) { cleaned.push({ path: d, error: String(e) }); }
  }
  try { fs.writeFileSync(path.join(RESULTS, 'cleanup.json'), JSON.stringify({ at: stamp(), tmpDir: TMP, cleaned, lockReleased: !lockOwned }, null, 2)); } catch (_) {}
  log('CLEANUP ' + JSON.stringify(cleaned));
}
function duKB(d) { let n = 0; const rec = (p) => { for (const e of fs.readdirSync(p, { withFileTypes: true })) { const q = path.join(p, e.name); if (e.isDirectory()) rec(q); else { try { n += fs.statSync(q).size; } catch (_) {} } } }; try { rec(d); } catch (_) {} return Math.round(n / 1024); }
process.exit(exitCode);
