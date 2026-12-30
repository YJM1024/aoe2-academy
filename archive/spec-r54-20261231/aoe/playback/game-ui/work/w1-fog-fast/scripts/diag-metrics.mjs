#!/usr/bin/env node
// W5 perf bench (read-only w.r.t. production files).
// One fresh upstream game-ui server (port 0) + one in-process static proxy that serves a SNAPSHOTTED
// app.js/index.html/app.css (work/w5-perf/app.before-p1.js or --app + work/w5-perf/snapshot/*) so concurrent edits to
// playback/game-ui/public never affect a run and this script never writes production files.
// One fresh headless Chrome (same flags as verify-run29-hud.mjs / verify-decay-tight.mjs on this Mac).
// Usage:
//   node work/w5-perf/bench.mjs --label after-p1-1 --app work/w5-perf/app.after-p1.js --shot work/w5-perf/results/shot-after-p1.png
//   node work/w5-perf/bench.mjs --label grade-warm --app work/w5-perf/app.after-p1.js --query '?grade=warm' --shot work/w5-perf/results/shot-after-grade-warm.png
//   node work/w5-perf/bench.mjs --label phases --app work/w5-perf/variants/phases.js
// Output: work/w5-perf/results/<label>.json (+ optional PNG screenshot)
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { spawn, execFileSync } from 'node:child_process';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

// The harness shell exports http_proxy=127.0.0.1:50310 + NODE_USE_ENV_PROXY=1; Node WebSocket and Chrome would route loopback through it
// and hang. This bench only talks to its own 127.0.0.1 servers, so strip proxy env before any client is created.
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const GUI = path.resolve(SCRIPT_DIR, '..', '..', '..');
const SNAP = path.join(SCRIPT_DIR, '..', 'snapshot');
const RESULTS = path.join(SCRIPT_DIR, '..', 'results', 'perf'); fs.mkdirSync(RESULTS, { recursive: true });
const TMP = path.join(SCRIPT_DIR, '..', 'tmp', 'perf'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const stage = (m) => console.error('[stage ' + new Date().toISOString().slice(11, 23) + '] ' + m);
const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');

const argv = process.argv.slice(2);
const arg = (name, def = null) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const flag = (name) => argv.includes('--' + name);
const LABEL = arg('label', 'baseline');
const APP = path.resolve(arg('app', path.join(SCRIPT_DIR, 'app.before-p1.js')));
const QUERY_RAW = arg('query', '');
const QUERY = QUERY_RAW && !QUERY_RAW.startsWith('?') ? '?' + QUERY_RAW : QUERY_RAW;
const FRAME = Number(arg('frame', 1200));
const TRACE_ID = Number(arg('traceId', 2959));
const PLAY_MS = Number(arg('playMs', 6000));
const SHOT = arg('shot', null);
const GPU = flag('gpu');

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const report = {
  schema: 'aoe-w5-perf-bench/1', generated_at: new Date().toISOString(), label: LABEL, loadavgAtStart: os.loadavg(),
  inputs: {
    app: APP, appSha256: sha256(fs.readFileSync(APP)),
    frozenSnapshot: SNAP,
    indexHtml: path.join(SNAP, 'index.html'), indexHtmlSha256: sha256(fs.readFileSync(path.join(SNAP, 'index.html'))),
    appCssSha256: sha256(fs.readFileSync(path.join(SNAP, 'app.css'))),
    uiFontsJsSha256: sha256(fs.readFileSync(path.join(SNAP, 'ui-fonts.js'))),
    serverMjs: path.join(GUI, 'server.mjs'), serverMjsSha256: sha256(fs.readFileSync(path.join(GUI, 'server.mjs'))),
    query: QUERY, frame: FRAME, traceId: TRACE_ID, playMs: PLAY_MS, chromeHeadless: true, disableGpu: !GPU,
  },
  consoleErrors: [],
};

let upstream = null, upPort = 0; let proxy = null, origin = '';
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map();
let upLog = '';
function cdp(method, params = {}) { return new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
const state = () => api('getState');
async function waitFor(fn, timeout = 80000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }

function pickState(s) {
  return {
    frame: s.frame, playing: s.playing, rows: s.rows, renders: s.renders, renderMsAvg: s.renderMsAvg, lastRenderMs: s.lastRenderMs,
    renderMsTotal: s.renderMsTotal, renderTotalMs: s.renderTotalMs, renderTotalMsAvg: s.renderTotalMsAvg, lastRenderTotalMs: s.lastRenderTotalMs,
    minimapMs: s.minimapMs, minimapMsAvg: s.minimapMsAvg, lastMinimapMs: s.lastMinimapMs,
    heapMB: s.heap ? Math.round(s.heap.usedJSHeapSize / 104857.6) / 10 : null,
    liteEnabled: s.ap?.liteEnabled, maxImgs: s.ap?.maxImgs, pageSlots: s.ap?.pageSlots, budgetMB: s.ap?.budgetMB,
    liteLayers: s.ap?.liteLayers, liteDrawCalls: s.ap?.liteDrawCalls, decayLite: s.ap?.decayLite,
    layerDraws: s.ap?.layerDraws, layerWanted: s.ap?.layerWanted, layerNotReady: s.ap?.layerNotReady,
  };
}
function stats(arr) { if (!arr.length) return null; const a = [...arr].sort((x, y) => x - y); const q = (p) => a[Math.min(a.length - 1, Math.floor(p * (a.length - 1)))]; return { n: arr.length, min: a[0], p50: q(0.5), p90: q(0.9), p99: q(0.99), max: a[a.length - 1], mean: Math.round(arr.reduce((x, y) => x + y, 0) / arr.length * 100) / 100 }; }

try {
  // 1) upstream: real game-ui server, port 0, data read-only. Its public/ is never requested by Chrome (proxy overrides).
  upstream = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  upstream.stdout.on('data', (d) => { upLog += d.toString(); });
  upstream.stderr.on('data', (d) => { upLog += d.toString(); });
  await waitFor(() => { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(upLog); if (m) { upPort = Number(m[1]); return true; } return false; }, 15000, 'upstream port');
  report.upstream = { port: upPort, pid: upstream.pid }; stage('upstream ' + upPort);

  // 2) snapshot proxy: /app.js -> variant file; /, /index.html, /app.css -> snapshot copies; everything else -> upstream.
  proxy = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x');
    const override = u.pathname === '/app.js' ? APP : (u.pathname === '/' || u.pathname === '/index.html') ? path.join(SNAP, 'index.html') : u.pathname === '/app.css' ? path.join(SNAP, 'app.css') : u.pathname === '/ui-fonts.js' ? path.join(SNAP, 'ui-fonts.js') : null;
    if (override && req.method === 'GET') {
      let body; try { body = fs.readFileSync(override); } catch (e) { res.writeHead(404); return res.end('missing ' + override); }
      res.writeHead(200, { 'content-type': MIME[path.extname(override)] || 'application/octet-stream', 'content-length': body.length, 'cache-control': 'no-store' }); return res.end(body);
    }
    const p = http.request({ host: '127.0.0.1', port: upPort, path: req.url, method: req.method, headers: { ...req.headers, host: '127.0.0.1:' + upPort } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    p.on('error', (e) => { res.writeHead(502); res.end(String(e)); }); req.pipe(p);
  });
  await new Promise((res) => proxy.listen(0, '127.0.0.1', res));
  origin = `http://127.0.0.1:${proxy.address().port}`; report.url = origin + '/' + QUERY;

  // 3) fresh headless Chrome, flags copied from verify-decay-tight.mjs (--disable-gpu = same as run29 baseline).
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  const profile = path.join(TMP, `w5-profile-${LABEL}-${RUN}`), cache = path.join(TMP, `w5-cache-${LABEL}-${RUN}`); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  const args = ['--headless=new', ...(GPU ? [] : ['--disable-gpu']), '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profile}`, `--disk-cache-dir=${cache}`, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'];
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') report.consoleErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  });
  stage('ws open');
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); stage('target ' + targetId);
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  stage('attached ' + sessionId);
  for (const d of ['Runtime', 'Page', 'Network']) { await cdp(d + '.enable'); stage('enabled ' + d); }
  await cdp('Performance.enable'); stage('enabled Performance');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }); stage('metrics');
  await cdp('Page.navigate', { url: report.url }); stage('navigate ' + report.url);
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  stage('ready'); await sleep(700); await api('waitAssets', 20000); await sleep(250); stage('settled');

  // 4) same gotoFrame(1200) sequence as verify-run29-hud.mjs / verify-decay-tight.mjs.
  const tSeek0 = Date.now();
  await api('seekFrame', FRAME); await sleep(120); await api('apReset'); await sleep(300); await api('cameraReset'); await sleep(300); await api('waitAssets', 20000); await sleep(350);
  report.gotoFrameMs = Date.now() - tSeek0; stage('gotoFrame ' + report.gotoFrameMs + 'ms');

  if (SHOT) {
    await sleep(300);
    const r = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    const buf = Buffer.from(r.data, 'base64'); const out = path.isAbsolute(SHOT) ? SHOT : path.resolve(GUI, SHOT);
    fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, buf);
    report.shot = { file: out, bytes: buf.length, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: sha256(buf) };
  }

  stage('shot done'); const sBefore = await state(); report.before = pickState(sBefore); stage('before state');
  try { report.fogBefore = await api('getFogState'); } catch (e) { report.fogBefore = { error: String(e) }; }
  report.beforeFrameStats = await api('getFrameStats');
  report.fonts = {};
  try { report.fonts.before = await js(`(() => ({loaded: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), stats: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null, ready: !!window.__uiFontsReady, err: window.__stuifErr || null}))()`); } catch (e) { report.fonts.beforeError = String(e); }

  // 5) play exactly PLAY_MS from the settled paused state; rAF probe + interp trace + cumulative counters.
  await js(`(() => {
    const P = window.__W5PROBE__ = { on: true, frames: [] };
    const loop = (t) => { if (!P.on) return; const S = window.__GAME_UI__.state;
      P.frames.push({ t, playing: !!S.playing, frame: S.frame, tt: S.interpT || 0,
        active: !!(S.interpEnabled && S.playing && S.interpT > 0 && S.interpLook && S.interpLook.frame === S.frame + 1 && S.dataFrame === S.frame) });
      requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
    window.__W5P = null; // phase counters (phases variant) start from zero
    return true; })()`);
  await api('startInterpTrace', TRACE_ID, 20000);
  stage('probe+phase reset'); const wall0 = Date.now();
  await api('play'); stage('playing');
  const perfA = Object.fromEntries((await cdp('Performance.getMetrics')).metrics.map((m) => [m.name, m.value]));
  await sleep(PLAY_MS); stage('play sleep done');
  // pause() + pause timestamp in ONE evaluation so the "playing" window end is unambiguous.
  const pauseInfo = await js(`(() => { const ms = performance.now(); window.__GAME_UI__.api.pause(); return { pauseMs: ms, state: window.__GAME_UI__.api.getInterpState() }; })()`);
  await sleep(400);
  report.windowMs = Date.now() - wall0; stage('paused');
  try { const perfB = Object.fromEntries((await cdp('Performance.getMetrics')).metrics.map((m) => [m.name, m.value])); report.perfWindow = { a: perfA, b: perfB, delta: Object.fromEntries(Object.keys(perfB).map((k) => [k, perfB[k] - (perfA[k] ?? 0)])) }; } catch (e) { report.perfWindow = { error: String(e) }; }
  report.pause = pauseInfo;

  const trace = await api('getInterpTrace');
  const sAfter = await state();
  const probe = await js(`(() => { const P = window.__W5PROBE__; P.on = false; return { frames: P.frames }; })()`);
  const phases = await js(`window.__W5P || null`); stage('collected');

  const playingTrace = trace.filter((s) => s.ms <= pauseInfo.pauseMs);
  const activeTrace = playingTrace.filter((s) => s.active === true && s.x !== null && s.x !== undefined && s.t > 0 && s.t < 1);
  report.interp = {
    traceN: trace.length, playingDraws: playingTrace.length, activeDraws: activeTrace.length,
    activePaintRate: playingTrace.length ? Math.round(activeTrace.length / playingTrace.length * 1e4) / 1e4 : null,
    activeFrames: [...new Set(activeTrace.map((s) => s.frame))],
    fallbackReasons: {
      noLook: playingTrace.filter((s) => s.look === null).length,
      tZero: playingTrace.filter((s) => s.look !== null && !(s.t > 0)).length,
      active: activeTrace.length,
    },
    trace,
  };
  const pf = probe.frames;
  const p0 = pf.length ? pf[0].t : 0;
  const playingProbe = pf.filter((f) => f.playing);
  const probeActive = playingProbe.filter((f) => f.active);
  const intervals = []; for (let i = 1; i < playingProbe.length; i++) intervals.push(playingProbe[i].t - playingProbe[i - 1].t);
  report.liveness = {
    frameBefore: sBefore.frame, frameAfter: sAfter.frame, frameAdvance: sAfter.frame - sBefore.frame,
    rendersBefore: sBefore.renders, rendersAfter: sAfter.renders, rendersDelta: sAfter.renders - sBefore.renders,
    traceN: trace.length, playingDraws: playingTrace.length, activeDraws: activeTrace.length,
    playingRafCallbacks: playingProbe.length, activeRafCallbacks: probeActive.length,
    playingMs: report.windowMs,
  };
  report.raf = {
    totalFrames: pf.length, playingFrames: playingProbe.length, activeFrames: probeActive.length,
    activeRafRate: playingProbe.length ? Math.round(probeActive.length / playingProbe.length * 1e4) / 1e4 : null,
    intervalsMs: stats(intervals), spanMs: pf.length ? Math.round((pf[pf.length - 1].t - p0) * 10) / 10 : 0,
    framesObserved: playingProbe.map((f) => ({ dt: Math.round(f.t - p0), frame: f.frame, tt: f.tt, active: f.active })),
  };
  const dRenders = sAfter.renders - sBefore.renders;
  const totalMsDelta = sAfter.renderMsAvg * sAfter.renders - sBefore.renderMsAvg * sBefore.renders;
  const hasTotalTiming = [sBefore.renderTotalMs, sAfter.renderTotalMs, sBefore.renderMsTotal, sAfter.renderMsTotal].every((v) => typeof v === 'number');
  const hasMinimapTiming = typeof sBefore.minimapMs === 'number' && typeof sAfter.minimapMs === 'number';
  const legacyRawDelta = hasTotalTiming ? sAfter.renderMsTotal - sBefore.renderMsTotal : null;
  const totalDelta = hasTotalTiming ? sAfter.renderTotalMs - sBefore.renderTotalMs : null;
  const minimapDelta = hasMinimapTiming ? sAfter.minimapMs - sBefore.minimapMs : null;
  report.render = {
    rendersBefore: sBefore.renders, rendersAfter: sAfter.renders, drawCountInWindow: dRenders,
    cumAvgMsBefore: sBefore.renderMsAvg, cumAvgMsAfter: sAfter.renderMsAvg,
    estDrawMsInWindow: Math.round(totalMsDelta * 10) / 10,
    estDrawMsPerDraw: dRenders > 0 ? Math.round(totalMsDelta / dRenders * 100) / 100 : null,
    lastRenderMs: sAfter.lastRenderMs,
    hasTotalTiming, hasMinimapTiming,
    legacyRenderMsInWindow: legacyRawDelta !== null ? Math.round(legacyRawDelta * 100) / 100 : null,
    legacyRenderMsPerDraw: legacyRawDelta !== null && dRenders > 0 ? Math.round(legacyRawDelta / dRenders * 100) / 100 : null,
    trueDrawMsInWindow: totalDelta !== null ? Math.round(totalDelta * 100) / 100 : null,
    trueDrawMsPerDraw: totalDelta !== null && dRenders > 0 ? Math.round(totalDelta / dRenders * 100) / 100 : null,
    renderTotalMsAvgBefore: sBefore.renderTotalMsAvg, renderTotalMsAvgAfter: sAfter.renderTotalMsAvg,
    lastRenderTotalMs: sAfter.lastRenderTotalMs, lastMinimapMs: sAfter.lastMinimapMs,
    minimapMsInWindow: minimapDelta !== null ? Math.round(minimapDelta * 100) / 100 : null,
    minimapMsPerDraw: minimapDelta !== null && dRenders > 0 ? Math.round(minimapDelta / dRenders * 100) / 100 : null,
    minimapMsAvgBefore: sBefore.minimapMsAvg, minimapMsAvgAfter: sAfter.minimapMsAvg,
    note: 'estDrawMs* legacy fields use rounded renderMsAvg*renders and are kept for old reports. renderMsTotal/legacyRenderMs* end BEFORE drawMinimap (old diagnostic). renderTotalMs/trueDrawMs* measure full draw() including grade + drawMinimap. Raw cumulative values are unrounded; per-draw deltas also include non-draw time between before/after getState snapshots (all counters are accumulated only inside draw()).',
  };
  const la = sBefore.ap?.liteLayers || {}, lb = sAfter.ap?.liteLayers || {};
  report.tintWindow = {
    calls: (lb.tintCalls || 0) - (la.tintCalls || 0), pixels: (lb.tintPixels || 0) - (la.tintPixels || 0),
    ms: Math.round(((lb.tintMs || 0) - (la.tintMs || 0)) * 10) / 10,
    playerDraws: (lb.playerDraws || 0) - (la.playerDraws || 0), shadowDraws: (lb.shadowDraws || 0) - (la.shadowDraws || 0),
  };
  report.after = pickState(sAfter);
  try { report.fogAfter = await api('getFogState'); } catch (e) { report.fogAfter = { error: String(e) }; }
  report.afterFrameStats = await api('getFrameStats');
  try { report.fonts.after = await js(`(() => ({loaded: !!(window.UIFonts && window.UIFonts.isLoaded && window.UIFonts.isLoaded()), stats: window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null, ready: !!window.__uiFontsReady, err: window.__stuifErr || null}))()`); } catch (e) { report.fonts.afterError = String(e); }
  report.phases = phases;
  if (phases && phases.draws) {
    const per = {}; for (const [k, v] of Object.entries(phases.sums)) per[k] = Math.round(v / phases.draws * 1000) / 1000;
    report.phases.perDrawMs = per; report.phases.drawsCounted = phases.draws;
  }
  console.log('W5', LABEL, 'draws', dRenders, 'active', activeTrace.length + '/' + playingTrace.length, 'activePaintRate', report.interp.activePaintRate, 'rafActive', report.raf.activeRafRate, 'rafPlaying', playingProbe.length, 'interval p50/p90', report.raf.intervalsMs?.p50?.toFixed?.(1), report.raf.intervalsMs?.p90?.toFixed?.(1), 'legacyMs/draw', report.render.legacyRenderMsPerDraw, 'trueMs/draw', report.render.trueDrawMsPerDraw, 'minimapMs/draw', report.render.minimapMsPerDraw, 'fogApplies', report.fogAfter && report.fogAfter.applies, 'fogLastApplyMs', report.fogAfter && report.fogAfter.lastApplyMs, 'fogApplyTotalMs', report.fogAfter && report.fogAfter.applyMsTotal, 'fogBuilds', report.fogAfter && report.fogAfter.fastLayersBuilt, 'tintMs', report.tintWindow.ms, 'tintCalls', report.tintWindow.calls, phases ? 'phasePerDraw=' + JSON.stringify(report.phases.perDrawMs) : '');
} catch (e) {
  report.fatal = String(e?.stack || e); report.consoleErrors.push(report.fatal.slice(0, 500)); console.error('W5 BENCH ERROR:', e?.stack || e);
} finally {
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill(); } catch (_) {} await sleep(1000); } }
  try { proxy?.close(); } catch (_) {}
  if (upstream) { try { upstream.kill('SIGKILL'); } catch (_) {} const t = Date.now(); while (upstream.exitCode === null && upstream.signalCode === null && Date.now() - t < 5000) await sleep(100); }
  report.finishedAt = new Date().toISOString(); report.loadavgAtEnd = os.loadavg();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('W5 report ->', out);
  process.exit(report.fatal ? 1 : 0);
}
