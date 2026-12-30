#!/usr/bin/env node
// W3-R24 HUD repair: state-correct headless capture.
// - refs hd-01..hd-08 are PLAYING-state reference looks, hd-09..hd-18 are PAUSED-state looks.
// - base and candidate are captured from frozen snapshot dirs served through the loopback gzip transport.
// - PLAYING frames: seek to the reference frame + manual camera, then REALLY CLICK #btn-play with CDP Input.dispatchMouseEvent.
//   The pending rAF callbacks are captured in a queue for the duration of the shot so tick() cannot advance the clock away
//   from the reference frame; the click itself goes through the page's normal togglePlay -> setPlaying(true) path.
//   After the shot the queue is flushed (tick discarded) and the original rAF restored.
// - PAUSED frames: normal api.seekFrame + api.setManualCamera, capture.
// Usage: node r25_capture.mjs (W5-R25 promotion gate: snapshot-new = promoted R25 public; base = R24 ccf4f90c snapshot)
// Usage: node r24_capture.mjs --ids hd-01,hd-04,hd-08 --variants base,cand [--query ""] [--tag-suffix ""]
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
// ---- R46 Chrome mutex (mkdir) ----
const ROOT46 = path.resolve(WORK, '..');
const LOCK = path.join(ROOT46, '.chrome-lock');
function tryLock() { try { fs.mkdirSync(LOCK); fs.writeFileSync(path.join(LOCK, 'owner'), 'r47-aa-alpha ' + new Date().toISOString() + ' pid=' + process.pid + '\n'); return true; } catch (e) { return false; } }
function lockOwner() { try { return fs.readFileSync(path.join(LOCK, 'owner'), 'utf8').trim(); } catch (e) { return ''; } }
let locked = tryLock();
const lockStart = Date.now();
while (!locked && Date.now() - lockStart < 10 * 60 * 1000) { process.stderr.write('waiting chrome lock owner=' + lockOwner() + '\n'); await new Promise((r) => setTimeout(r, 3000)); locked = tryLock(); }
if (!locked) { console.error('cannot acquire chrome lock'); process.exit(2); }
process.stderr.write('chrome lock acquired ' + LOCK + '\n');
function releaseLock() { try { const o = lockOwner(); if (o.includes('r47-aa-alpha') && o.includes('pid=' + process.pid)) { for (const f of fs.readdirSync(LOCK)) fs.unlinkSync(path.join(LOCK, f)); fs.rmdirSync(LOCK); } } catch (e) {} }

const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'; // r32/world-hud (script lives deeper)
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const argv = process.argv.slice(2);
const arg = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 ? argv[i + 1] : def; };
const only = arg('ids', 'hd-01,hd-02,hd-03,hd-04,hd-05,hd-06,hd-07,hd-08,hd-09,hd-10,hd-11,hd-12,hd-13,hd-14,hd-15,hd-16,hd-17,hd-18').split(',').map((s) => s.trim()).filter(Boolean);
const variantArg = arg('variants', 'cand').split(',').map((s) => s.trim()).filter(Boolean);
const query = arg('query', '');
const filePrefix = arg('file-prefix', '');
const outFile = arg('out', 'results/capture.json');
const specs = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts/specs18.json'), 'utf8')).filter((s) => only.includes(s.name));
if (!specs.length) throw new Error('no specs for ' + only.join(','));
if (!argv.includes('--headless=new')) { /* chrome args are fixed below and asserted */ }

const SNAPS = { aa: path.resolve(WORK, 'cand'), comp: path.resolve(WORK, 'cand'), raw: path.resolve(WORK, 'cand') }; // R46: candidate = public + colorantialias.js
const report = { schema: 'w3-r24-hud-repair/capture/1', round: 'R47-AA-ALPHA', generatedAt: new Date().toISOString(), work: WORK, query, filePrefix, ids: only, variants: variantArg,
  node: process.version, platform: process.platform, chrome: CHROME, records: [], network: {}, hashes: {} };

let server = null; let serverLog = ''; let upPort = 0;
const transports = {}; const tabs = [];

function assertHeadless(args) { if (!args.includes('--headless=new')) throw new Error('REFUSING: chrome args lack --headless=new'); return args; }

async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error ' + (e?.message || e?.type))); }, { once: true }); });
  let nid = 0; const pending = new Map(); const listeners = [];
  ws.addEventListener('close', () => { for (const [, p] of pending) { try { p.rej(new Error('ws closed while awaiting ' + p.method)); } catch (_) {} } pending.clear(); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; }
    for (const fn of listeners) { try { fn(m); } catch (_) {} }
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const id = ++nid; const ms = method === 'Page.navigate' ? 120000 : 60000;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + ms + 'ms: ' + method)); }, ms);
    pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  return { ws, send, onEvent: (fn) => listeners.push(fn) };
}

async function launchChrome() {
  const tmp = path.join(WORK, 'tmp', 'chrome'); fs.mkdirSync(tmp, { recursive: true });
  const prof = path.join(tmp, 'prof-' + Date.now() + '-' + Math.random().toString(36).slice(2, 7)); fs.mkdirSync(prof, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = env.no_proxy = '127.0.0.1,localhost';
  const args = assertHeadless(['--headless=new', '--no-proxy-server', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist', '--enable-webgl', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank']);
  const proc = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env });
  proc.stderr.on('data', () => {});
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no DevToolsActivePort for ' + prof);
  cdpPort = dev.port; cdpPath = dev.path;
  const conn = await cdpConnect();
  return { proc, prof, args, conn };
}
let cdpPort = 0, cdpPath = '';

const DOM_EXPR = `(() => {
  const info = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { id: el.id || null, tag: el.tagName, cls: String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')), rect: { x: Math.round(r.x * 100) / 100, y: Math.round(r.y * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 }, display: cs.display, visibility: cs.visibility, opacity: cs.opacity, title: el.title || null, aria: el.getAttribute && el.getAttribute('aria-label'), src: el.getAttribute && el.getAttribute('src'), currentSrc: el.currentSrc || null, naturalWidth: el.naturalWidth || null, complete: el.complete === undefined ? null : el.complete }; };
  const pb = document.querySelector('#btn-play');
  const r = pb.getBoundingClientRect(); const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
  const hit = document.elementFromPoint(cx, cy);
  return {
    play: info(pb), playIcon: info(document.querySelector('#play-icon')),
    hit: hit ? { id: hit.id || null, tag: hit.tagName, cls: String(hit.className || ''), parentId: hit.parentElement ? hit.parentElement.id : null } : null,
    clickPoint: { x: cx, y: cy },
    playGo: info(document.querySelector('#btn-play-go')),
    speeds: [...document.querySelectorAll('.speed-btn')].map((b) => ({ speed: b.dataset.speed, on: b.classList.contains('on'), ...info(b), img: info(b.querySelector('img')) })),
    seekbar: info(document.querySelector('#seekbar')), speedGroup: info(document.querySelector('#speed-group')),
    clockSpeed: document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null,
    btnPlayAriaPressed: pb.getAttribute('aria-pressed'), activeElement: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null,
    speedGroupVisibleButtons: [...document.querySelectorAll('#speed-group button')].map((b) => ({ speed: b.dataset.speed, visible: !!b.offsetParent, display: getComputedStyle(b).display }))
  };
})()`;

const STATE_EXPR = `(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, speed: s.speed, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, timeMs: s.timeMs, renders: s.renders, errors: s.errors || null, preset: s.preset, debug: s.debug, seekbarVisible: !!(s.hudVisibility && s.hudVisibility.seekbar), cam: s.cam && s.cam.cam, cameraManual: !!(s.cam && s.cam.manual), interpEnabled: !!s.interpEnabled }; })()`;

async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

function makeTab(conn, variant) {
  const { tag, origin, snap } = variant;
  const tab = { tag, ...variant, conn, reqUrl: new Map(), failures: [], responses: [], exceptions: [], consoleErrors: [], logEntries: [], reqs: 0 };
  conn.onEvent((m) => {
    const p = m.params || {};
    if (m.sessionId !== tab.sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') tab.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600));
    else if (m.method === 'Runtime.consoleAPICalled' && (p.type === 'error' || p.type === 'warning')) { const t = (p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500); if (p.type === 'error') tab.consoleErrors.push(t); }
    else if (m.method === 'Log.entryAdded') tab.logEntries.push({ level: p.entry?.level, text: (p.entry?.text || '').slice(0, 250), url: (p.entry?.url || '').replace(tab.origin, '') });
    else if (m.method === 'Network.requestWillBeSent') { tab.reqs++; tab.reqUrl.set(p.requestId, p.request.url); }
    else if (m.method === 'Network.responseReceived') tab.responses.push({ url: (p.response?.url || '').replace(tab.origin, ''), status: p.response?.status, mime: p.response?.mimeType, type: p.type });
    else if (m.method === 'Network.loadingFailed') tab.failures.push({ url: (tab.reqUrl.get(p.requestId) || '').replace(tab.origin, ''), errorText: p.errorText, type: p.type, canceled: !!p.canceled, at: new Date().toISOString() });
  });
  return tab;
}

async function attachTab(tab) {
  const { conn } = tab;
  const { targetId } = await conn.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await conn.send('Target.attachToTarget', { targetId, flatten: true });
  tab.targetId = targetId; tab.sessionId = sessionId;
  tab.send = (method, params = {}) => conn.send(method, params, sessionId);
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await tab.send(d + '.enable');
  await tab.send('Network.setCacheDisabled', { cacheDisabled: true });
  await tab.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
  tab.api = (method, ...a) => tab.eval(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  tab.state = () => tab.eval(STATE_EXPR, false);
  tab.dom = () => tab.eval(DOM_EXPR, false);
  tab.shot = async (file) => { const s = await tab.send('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return b; };
}

async function goto(tab, url) {
  tab.lastGotoAt = Date.now();
  tab.lastGotoUrl = url;
  await tab.send('Page.navigate', { url });
  await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + tab.tag);
  // fonts + assets (same bounded waits the R19 capture relied on implicitly through waitAssets)
  const tf = Date.now(); let fw = null;
  while (Date.now() - tf < 180000) {
    try { fw = await tab.eval(`(() => ({ l: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), s: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null, uiReady: !!window.__uiFontsReady }))()`, false); } catch (_) { fw = null; }
    if (fw && fw.l && fw.s && fw.s.pages === 6 && fw.s.totalPages === 6 && fw.s.decodes === 6) break;
    await sleep(500);
  }
  await tab.api('waitAssets', 20000);
  await sleep(700);
  return { tab, readyMs: Date.now() - tab.lastGotoAt, fontWaitMs: Date.now() - tf, fonts: fw && fw.s ? { pages: fw.s.pages, totalPages: fw.s.totalPages, decodes: fw.s.decodes, loaded: fw.l } : fw };
}

function slim(s) { return s; }

async function mouseClick(tab, x, y) {
  await tab.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 });
  await sleep(60);
  await tab.send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 });
  await sleep(50);
  await tab.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 });
}

async function captureFrame(tab, spec) {
  const playing = spec.name <= 'hd-08';
  const rec = { variant: tab.tag, id: spec.name, frame: spec.frame, expect: playing ? 'playing' : 'paused', at: new Date().toISOString() };
  await tab.api('setSpeed', 1); await sleep(120);
  await tab.api('seekFrame', spec.frame);
  await waitFor(async () => { const s = await tab.state(); return s.playing === false && s.frame === spec.frame && s.dataFrame === spec.frame && s.rows > 0; }, 90000, `seek ${tab.tag} ${spec.name}`);
  await tab.api('setManualCamera', spec.u, spec.v, spec.s); await sleep(1000);
  rec.stateSettled = await tab.state();
  rec.domSettled = await tab.dom();
  const file = path.join(WORK, 'shots', tab.tag, `${filePrefix}${tab.tag}-${spec.name}.png`); fs.mkdirSync(path.dirname(file), { recursive: true });
  if (playing) {
    // freeze the clock: queue rAF callbacks so tick() cannot run; only tick is queued by setPlaying(true)
    await tab.eval('window.__r24q = []; window.__r24origRAF = window.requestAnimationFrame; window.requestAnimationFrame = (cb) => { window.__r24q.push(cb); return 0; }; 1', false);
    await sleep(120);
    rec.domBeforeClick = await tab.dom();
    const { x, y } = rec.domBeforeClick.clickPoint;
    rec.click = { method: 'Input.dispatchMouseEvent mousePressed/mouseReleased', x, y, hit: rec.domBeforeClick.hit };
    await mouseClick(tab, x, y);
    await sleep(120);
    rec.stateAfterClick = await tab.state();
    rec.domAfterClick = await tab.dom();
    rec.clockAfterClick = await tab.eval("document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null", false);
    // flush queued rAF callbacks except tick(); restore real rAF
    rec.rafFlush = await tab.eval(`(() => { const ran = [], skipped = []; let guard = 0; while (window.__r24q && window.__r24q.length && guard++ < 20) { const q = window.__r24q.splice(0); for (const cb of q) { const nm = cb && cb.name || ''; if (nm === 'tick') { skipped.push(nm); continue; } try { cb(performance.now()); ran.push(nm || 'anonymous'); } catch (e) { ran.push('ERR:' + String(e && e.message || e)); } } } window.requestAnimationFrame = window.__r24origRAF; delete window.__r24origRAF; delete window.__r24q; return { ran, skipped, guard }; })()`, false);
    await sleep(350);
    rec.stateBeforeShot = await tab.state();
    rec.domBeforeShot = await tab.dom();
    rec.clockBeforeShot = await tab.eval("document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null", false);
    const buf = await tab.shot(file);
    rec.file = path.relative(WORK, file); rec.sha256 = shaBuf(buf); rec.bytes = buf.length;
    rec.stateAfterShot = await tab.state();
    await tab.eval("(() => { try { window.__GAME_UI__.api.pause(); } catch (e) {} return 1; })()", false);
    await sleep(150);
  } else {
    await sleep(200);
    rec.stateBeforeShot = await tab.state();
    rec.domBeforeShot = await tab.dom();
    rec.clockBeforeShot = await tab.eval("document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null", false);
    const buf = await tab.shot(file);
    rec.file = path.relative(WORK, file); rec.sha256 = shaBuf(buf); rec.bytes = buf.length;
    rec.stateAfterShot = await tab.state();
  }
  try { rec.aaDiag = JSON.parse(await tab.eval("JSON.stringify({on: window.COLOR_AA ? window.COLOR_AA.enabled : null, scene: !!(window.R42_COMPOSE && window.R42_COMPOSE.state && window.R42_COMPOSE.state.scene), calls: window.__GAME_UI__.state.aaPostCalls, err: window.__GAME_UI__.state.aaPostError || null, composeOn: window.__GAME_UI__.state.composeOn, composeCalls: window.__GAME_UI__.state.composeCalls, composeErr: window.__GAME_UI__.state.composeError || null, rcOn: window.R42_COMPOSE ? window.R42_COMPOSE.on : null, rcErr: window.R42_COMPOSE ? window.R42_COMPOSE.state.err : null, rcStats: window.R42_COMPOSE ? window.R42_COMPOSE.state.stats : null, hasInit: !!(window.__GAME_UI__.state.map && window.__GAME_UI__.state.map.initial && window.__GAME_UI__.state.map.initial.elevLevel), colorlightOn: !!window.R33_LIGHT, aaPost: window.__GAME_UI__.state.aaPost || null, aaPostCalls: window.__GAME_UI__.state.aaPostCalls || 0, cover: (window.COLOR_AA && window.COLOR_AA.state) ? window.COLOR_AA.state() : null})", false)); } catch (e) { rec.aaDiag = String(e); }
  rec.failuresSoFar = tab.failures.length;
  return rec;
}

try {
  // ---------- private ephemeral upstream server ----------
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  report.upstream = { pid: server.pid, port: upPort };
  const variants = [];
  for (const tag of variantArg) {
    const snap = SNAPS[tag]; if (!snap) throw new Error('unknown variant ' + tag);
    const tr = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
    transports[tag] = tr;
    const fetched = Buffer.from(await (await fetch(tr.origin + '/app.js')).arrayBuffer());
    const vq = tag === 'aa' ? '?compose=1&aa=1' : (tag === 'raw' ? '?compose=1&aa=1&aa_cov=raw' : '?compose=1');
    const v = { tag, snap, origin: tr.origin, query: vq, url: tr.origin + '/' + vq };
    variants.push(v);
    report.hashes[tag] = { app: sha(path.join(snap, 'app.js')), css: sha(path.join(snap, 'app.css')), index: sha(path.join(snap, 'index.html')), uiFonts: sha(path.join(snap, 'ui-fonts.js')), servedApp: shaBuf(fetched), servedAppMatchesDisk: shaBuf(fetched) === sha(path.join(snap, 'app.js')) };
    if (report.hashes[tag].servedAppMatchesDisk !== true) throw new Error('served app.js mismatch for ' + tag);
  }
  report.transportNote = 'loopback gzip/static proxy (w5-r22-hud-gate/scripts/transport.mjs) in front of a private ephemeral server.mjs; serves snapshot bytes only, no content change';

  // ---------- R32: ONE headless Chrome at a time, variants strictly sequential ----------
  for (const v of variants) {
    const ch = await launchChrome();
    const tab = makeTab(ch.conn, v);
    await attachTab(tab);
    tabs.push(tab);
    v.chrome = ch;
    const info = await goto(tab, v.url);
    report['boot_' + v.tag] = info;
    report['window_' + v.tag] = await tab.eval('JSON.stringify({ w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio, q: location.search, r19: window.__R19__ || null, title: document.title })', false);
    for (const spec of specs) {
      const rec = await captureFrame(tab, spec);
      report.records.push(rec);
      process.stderr.write(`shot ${v.tag} ${spec.name} frame=${spec.frame} expect=${rec.expect} playing=${rec.stateBeforeShot && rec.stateBeforeShot.playing}\n`);
    }
    const fails = tab.failures;
    report.network[tab.tag] = {
      requests: tab.reqs, responses: tab.responses.length,
      httpErrors: tab.responses.filter((r) => r.status >= 400),
      failureTotal: fails.length, nonCanceled: fails.filter((f) => !f.canceled), canceled: fails.filter((f) => f.canceled).length,
      failures: fails.slice(0, 200), exceptions: tab.exceptions, consoleErrors: tab.consoleErrors,
      logEntries: tab.logEntries.filter((l) => l.level === 'error').slice(0, 50),
    };
    // close this Chrome before launching the next variant
    try { await Promise.race([tab.conn.send('Browser.close'), sleep(2000)]); } catch (_) {}
    try { tab.conn.ws.close(); } catch (_) {}
    { const t = Date.now(); while (ch.proc.exitCode === null && ch.proc.signalCode === null && Date.now() - t < 5000) await sleep(150); if (ch.proc.exitCode === null && ch.proc.signalCode === null) { try { ch.proc.kill('SIGTERM'); } catch (_) {} await sleep(600); } }
    tab.chrome = null;
    report['closedAt_' + v.tag] = new Date().toISOString();
    await sleep(400);
  }
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('CAPTURE ERROR:', e && e.stack || e);
  try { for (const tab of tabs) { report.network[tab.tag] = { requests: tab.reqs, responses: tab.responses.length, failureTotal: tab.failures.length, nonCanceled: tab.failures.filter((f) => !f.canceled), canceled: tab.failures.filter((f) => f.canceled).length, exceptions: tab.exceptions, consoleErrors: tab.consoleErrors }; } } catch (_) {}
} finally {
  for (const tab of tabs) {
    try { await Promise.race([tab.conn.send('Browser.close'), sleep(2000)]); } catch (_) {}
    try { tab.conn.ws.close(); } catch (_) {}
  }
  for (const tab of tabs) {
    const proc = tab.chrome?.proc; const prof = tab.chrome?.prof;
    if (proc) { const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 4000) await sleep(150); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGTERM'); } catch (_) {} await sleep(800); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGKILL'); } catch (_) {} } } }
    try { const out = (await import('node:child_process')).execFileSync('ps', ['-axo', 'pid=,command='], { encoding: 'utf8' }); for (const l of out.split('\n')) { if (!prof || !l.includes(prof) || l.includes('ps -axo')) continue; const pid = Number(l.trim().split(/\s+/)[0]); if (pid && pid !== server?.pid) { try { process.kill(pid, 'SIGKILL'); } catch (_) {} } } } catch (_) {}
  }
  try { server?.kill('SIGKILL'); } catch (_) {}
  for (const t of Object.values(transports)) { try { t.close(); } catch (_) {} }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.writeFileSync(path.resolve(WORK, outFile), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(WORK, 'logs', 'r32-capture-server.log'), serverLog);
  releaseLock();
  console.log(JSON.stringify({ ok: report.ok, n: report.records.length, fatal: report.fatal ? report.fatal.slice(0, 300) : undefined, network: Object.fromEntries(Object.entries(report.network || {}).map(([k, v]) => [k, { failures: v.failureTotal, nonCanceled: (v.nonCanceled || []).length, canceled: v.canceled, exceptions: (v.exceptions || []).length, consoleErrors: (v.consoleErrors || []).length }])) }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
