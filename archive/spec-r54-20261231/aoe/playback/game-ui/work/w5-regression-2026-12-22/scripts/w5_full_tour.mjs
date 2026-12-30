#!/usr/bin/env node
// W5 final-viewer: full 9487-frame sequential traversal on the DEFAULT path (no query).
// Own ephemeral server (port 0) + one fresh headless Chrome. In-page loop calls api.seekFrame(i) for i=0..9486 in order,
// records per-frame wall time, lastFetchMs, rows, draw delta, failures; polls progress/liveness. Read-only: no files in public/.
// Writes results/full-tour.json + results/full-tour-perframe.json + logs/full-tour-server.log. Progress -> stdout.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import crypto from 'node:crypto';
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const OUTDIR = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const EXPECT_APP_SHA = 'd3536477772b8602d099894079b19256c24d46e6d1d983812e98278b5109fded';
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const TMP = path.join(OUTDIR, 'tmp', 'tour'); fs.mkdirSync(TMP, { recursive: true });
const hashOf = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const report = { schema: 'aoe-w5-full-tour/1', generatedAt: new Date().toISOString(), node: process.version, platform: process.platform, browser: CHROME,
  loadavgAtStart: os.loadavg(), checks: [], hashes: {}, exceptions: [], consoleErrors: [], logEntries: [], networkFailures: [] };
let server = null, port = 0, origin = '', serverLog = '';
let chrome = null, ws = null, sessionId = null, nextId = 1; const pending = new Map();
function cdp(method, params = {}) { return new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
const js = async (expression, awaitPromise = true) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 60000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(200); } throw new Error('timeout waiting for ' + label + (le ? ' / ' + le.message : '')); }
const check = (name, ok, detail = '') => { const c = { name, ok: !!ok, detail: String(detail).slice(0, 800) }; report.checks.push(c); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  [${c.detail}]`); };

try {
  // hashes (read-only)
  for (const f of ['public/app.js', 'public/index.html', 'public/ui-fonts.js', 'server.mjs', 'data/timeline.json']) { const p = path.join(GUI, f); report.hashes[f] = { sha256: hashOf(p), bytes: fs.statSync(p).size }; }
  check('public/app.js on disk is d3536477… (214787B)', report.hashes['public/app.js'].sha256 === EXPECT_APP_SHA && report.hashes['public/app.js'].bytes === 214787, report.hashes['public/app.js'].sha256);

  // own server
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !port) { port = Number(m[1]); origin = `http://127.0.0.1:${port}`; } });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => port > 0, 15000, 'server port');
  report.server = { pid: server.pid, port, origin };
  const servedBuf = Buffer.from(await (await fetch(origin + '/app.js')).arrayBuffer());
  report.hashes['served:/app.js'] = { sha256: crypto.createHash('sha256').update(servedBuf).digest('hex'), bytes: servedBuf.length };
  check('served /app.js equals disk hash', report.hashes['served:/app.js'].sha256 === report.hashes['public/app.js'].sha256, report.hashes['served:/app.js'].sha256);

  // chrome (same flags as basic smoke)
  const profile = path.join(TMP, 'profile-' + RUN), cache = path.join(TMP, 'cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = '127.0.0.1,localhost'; env.no_proxy = env.NO_PROXY; env.NODE_USE_ENV_PROXY = '0';
  chrome = spawn(CHROME, ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(p.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') report.exceptions.push(String(m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 500));
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') report.consoleErrors.push((m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 500));
    else if (m.method === 'Log.entryAdded') report.logEntries.push({ level: m.params.entry.level, text: (m.params.entry.text || '').slice(0, 250), url: m.params.entry.url || '' });
    else if (m.method === 'Network.loadingFailed') report.networkFailures.push({ errorText: m.params.errorText, type: m.params.type, canceled: !!m.params.canceled });
  });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.bringToFront');

  // default path load
  await cdp('Page.navigate', { url: origin + '/' });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 120000, 'ready');
  await sleep(700); await api('waitAssets', 20000); await sleep(500);
  const s0 = await api('getState');
  report.initial = { frame: s0.frame, frameCount: s0.frameCount, preset: s0.preset, debug: s0.debug, rows: s0.rows, renders: s0.renders, loadMs: s0.loadMs, errors: s0.errors, apLoaded: s0.ap.loadedCount, heapMB: s0.heap ? Math.round(s0.heap.usedJSHeapSize / 1048576) : null };
  check('default load ready: frameCount=9487, frame=0, preset=native, debug=false', s0.ready === true && s0.frameCount === 9487 && s0.frame === 0 && s0.preset === 'native' && s0.debug === false && !s0.errors, JSON.stringify(report.initial));

  // install instrumentation + start in-page traversal loop
  const startInfo = await js(`(() => {
    const api = window.__GAME_UI__.api, ST = window.__GAME_UI__.state;
    const T = window.__w5tour = { start: performance.now(), i: -1, last: -1, done: false, stop: false, n: ST.timeline.frameTimes.length,
      ms: [], fetch: [], rows: [], rdraw: [], bad: [], raf: 0, renders0: ST.renders, maxMs: 0, maxFrame: -1, sumRows: 0, wErr: [], rej: [] };
    window.addEventListener('error', (e) => { T.wErr.push(String(e.message || e.error || '')); if (T.wErr.length > 50) T.wErr.shift(); });
    window.addEventListener('unhandledrejection', (e) => { T.rej.push(String((e.reason && e.reason.message) || e.reason)); if (T.rej.length > 50) T.rej.shift(); });
    (function rf(){ T.raf++; requestAnimationFrame(rf); })();
    (async () => {
      for (let i = 0; i < T.n; i++) {
        if (T.stop) break;
        const t0 = performance.now(); const r0 = ST.renders; let err = null;
        try { await api.seekFrame(i); } catch (e) { err = String((e && e.message) || e); }
        const dur = performance.now() - t0;
        const rows = ST.rows ? ST.rows.length : -1;
        const ok = err === null && ST.frame === i && ST.dataFrame === i && rows > 0;
        T.i = i; T.last = i;
        T.ms.push(Math.round(dur * 10) / 10); T.fetch.push(ST.lastFetchMs || 0); T.rows.push(rows); T.rdraw.push(ST.renders - r0);
        if (dur > T.maxMs) { T.maxMs = Math.round(dur * 10) / 10; T.maxFrame = i; }
        T.sumRows += Math.max(0, rows);
        if (!ok && T.bad.length < 500) { const t = document.querySelector('#toast'); T.bad.push({ i, frame: ST.frame, dataFrame: ST.dataFrame, rows, err, toast: t && !t.hidden ? t.textContent : '' }); }
      }
      T.done = true; T.end = performance.now(); T.rendersEnd = ST.renders; T.rafEnd = T.raf;
    })();
    return JSON.stringify({ n: T.n, start: T.start });
  })()`);
  console.log('tour started', startInfo);
  const t0 = Date.now(); let last = null;
  for (;;) {
    await sleep(15000);
    let pj;
    try { pj = JSON.parse(await js(`JSON.stringify({ i: window.__w5tour.i, done: window.__w5tour.done, elapsed: Math.round(performance.now() - window.__w5tour.start), raf: window.__w5tour.raf, renders: window.__GAME_UI__.state.renders, bad: window.__w5tour.bad.length, maxMs: window.__w5tour.maxMs, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, deferred: window.__GAME_UI__.state.apDeferred ? window.__GAME_UI__.state.apDeferred.size : null, evicted: window.__GAME_UI__.state.apEvicted })`)); } catch (e) { console.log('POLL ERROR', e.message); continue; }
    last = pj;
    console.log('PROGRESS', JSON.stringify({ ...pj, nodeElapsedMs: Date.now() - t0, loadavg: os.loadavg().map((x) => Math.round(x * 100) / 100) }));
    if (pj.done) break;
    if (Date.now() - t0 > 45 * 60 * 1000) { console.log('TOUR TIMEOUT 45min — requesting stop'); try { await js('window.__w5tour.stop = true; 1'); } catch (e) {} await sleep(2000); break; }
  }
  report.progressLast = last;
  // collect arrays
  const raw = JSON.parse(await js(`JSON.stringify({ n: window.__w5tour.n, i: window.__w5tour.i, done: window.__w5tour.done, start: window.__w5tour.start, end: window.__w5tour.end || null, ms: window.__w5tour.ms, fetch: window.__w5tour.fetch, rows: window.__w5tour.rows, rdraw: window.__w5tour.rdraw, bad: window.__w5tour.bad, wErr: window.__w5tour.wErr, rej: window.__w5tour.rej, raf: window.__w5tour.raf, rafEnd: window.__w5tour.rafEnd || 0, renders0: window.__w5tour.renders0, rendersEnd: window.__w5tour.rendersEnd || 0, maxMs: window.__w5tour.maxMs, maxFrame: window.__w5tour.maxFrame })`));
  const count = raw.ms.length;
  const badIdx = new Map(raw.bad.map((b) => [b.i, b]));
  const okCount = count - raw.bad.length;
  const sorted = raw.ms.slice().sort((a, b) => a - b);
  const pct = (p) => sorted.length ? sorted[Math.min(sorted.length - 1, Math.floor(p * (sorted.length - 1)))] : null;
  const sumMs = raw.ms.reduce((a, b) => a + b, 0);
  const drawsObserved = raw.rdraw.filter((d) => d > 0).length;
  const fetchSorted = raw.fetch.slice().sort((a, b) => a - b);
  const topSlow = raw.ms.map((ms, i) => ({ i, ms, fetch: raw.fetch[i], rows: raw.rows[i], draws: raw.rdraw[i] })).sort((a, b) => b.ms - a.ms).slice(0, 25);
  const rowStats = { min: Math.min(...raw.rows), max: Math.max(...raw.rows), sum: raw.rows.reduce((a, b) => a + b, 0), zero: raw.rows.filter((r) => r <= 0).length };
  const sEnd = await api('getState');
  const endState = await js('JSON.stringify(window.__GAME_UI__.api.getEndState())');
  report.coverage = { requested: raw.n, attempted: count, firstIndex: 0, lastIndex: raw.i, completedInOrder: raw.done === true && raw.i === raw.n - 1 && count === raw.n, dataOk: okCount, failed: raw.bad.length, gaps: raw.n - count, drawObservedFrames: drawsObserved, drawObservedPct: count ? Math.round((drawsObserved / count) * 10000) / 100 : 0 };
  report.timing = { wallMs: raw.end && raw.start ? Math.round(raw.end - raw.start) : null, sumSeekMs: Math.round(sumMs), avgMs: Math.round((sumMs / Math.max(1, count)) * 100) / 100, p50Ms: pct(0.5), p90Ms: pct(0.9), p95Ms: pct(0.95), p99Ms: pct(0.99), maxMs: raw.ms.length ? Math.max(...raw.ms) : null, maxFrame: raw.ms.indexOf(Math.max(...raw.ms)), sumLastFetchMs: raw.fetch.reduce((a, b) => a + b, 0), fetchP50: fetchSorted[Math.floor(fetchSorted.length * 0.5)] ?? null, fetchP95: fetchSorted[Math.floor(fetchSorted.length * 0.95)] ?? null, fetchMax: fetchSorted.length ? fetchSorted[fetchSorted.length - 1] : null };
  report.rows = rowStats;
  report.liveness = { rafCallbacksDuringTour: raw.rafEnd - 0, renders0: raw.renders0, rendersEnd: raw.rendersEnd, rendersDuringTour: (raw.rendersEnd || 0) - (raw.renders0 || 0) };
  report.after = { frame: sEnd.frame, dataFrame: sEnd.dataFrame, rows: sEnd.rows, timeMs: sEnd.timeMs, playing: sEnd.playing, renders: sEnd.renders, heapMB: sEnd.heap ? Math.round(sEnd.heap.usedJSHeapSize / 1048576) : null, ap: { loadedCount: sEnd.ap.loadedCount, deferred: sEnd.ap.deferred, evicted: sEnd.ap.evicted, admitted: sEnd.ap.admitted, peakCommittedMB: sEnd.ap.peakCommittedMB, peakLiveCount: sEnd.ap.peakLiveCount, admissionViolations: sEnd.ap.admissionViolations, failedMeta: sEnd.ap.failedMeta, failedImgs: sEnd.ap.failedImgs }, spritesFailed: sEnd.spritesFailed, missingUi: sEnd.missingUi };
  report.endPromptAtFinal = JSON.parse(endState);
  report.bad = raw.bad; report.windowErrors = raw.wErr; report.unhandledRejections = raw.rej;
  report.exceptionCount = report.exceptions.length; report.consoleErrorCount = report.consoleErrors.length; report.logEntries = report.logEntries.slice(0, 40); report.networkFailuresCount = report.networkFailures.length;
  report.loadavgAtEnd = os.loadavg();
  report.topSlow = topSlow;
  fs.writeFileSync(path.join(OUTDIR, 'results', 'full-tour-perframe.json'), JSON.stringify({ schema: 'aoe-w5-full-tour-perframe/1', count, ms: raw.ms, lastFetchMs: raw.fetch, rows: raw.rows, drawDelta: raw.rdraw }));

  check('traversal completed all 9487 frames in order 0..9486', raw.done === true && raw.i === raw.n - 1 && count === raw.n, JSON.stringify(report.coverage));
  check('every attempted frame: ST.frame===i && ST.dataFrame===i && rows>0 && no in-page error', raw.bad.length === 0, JSON.stringify(raw.bad.slice(0, 5)));
  check('no runtime exception / console.error / page window error during traversal', report.exceptions.length === 0 && report.consoleErrors.length === 0 && raw.wErr.length === 0 && raw.rej.length === 0, JSON.stringify({ exceptions: report.exceptions.slice(0, 3), consoleErrors: report.consoleErrors.slice(0, 3), wErr: raw.wErr.slice(0, 5), rej: raw.rej.slice(0, 5) }));
  check('render pipeline stayed active: rAF callbacks and draws observed during traversal', raw.rafEnd > 0 && (raw.rendersEnd || 0) > (raw.renders0 || 0), JSON.stringify(report.liveness));
  check('final frame auto-opened end prompt (title/buttons)', report.endPromptAtFinal.open === true, JSON.stringify({ open: report.endPromptAtFinal.open, title: report.endPromptAtFinal.title, buttons: report.endPromptAtFinal.buttons || report.endPromptAtFinal.btns }));
  report.ok = report.checks.every((c) => c.ok);
  console.log('SUMMARY', JSON.stringify({ ok: report.ok, coverage: report.coverage, timing: report.timing, liveness: report.liveness, rows: report.rows }));
} catch (e) {
  report.fatal = String(e?.stack || e); report.ok = false; console.error('TOUR ERROR:', e?.stack || e);
  try { report.progressAtFailure = JSON.parse(await js(`JSON.stringify({ i: window.__w5tour.i, done: window.__w5tour.done, elapsed: Math.round(performance.now() - window.__w5tour.start) })`)); } catch (_) {}
} finally {
  try { if (ws) await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  try { chrome?.kill(); } catch (_) {}
  try { server?.kill(); } catch (_) {}
  await sleep(400);
  fs.writeFileSync(path.join(OUTDIR, 'results', 'full-tour.json'), JSON.stringify(report, null, 2));
  fs.writeFileSync(path.join(OUTDIR, 'logs', 'full-tour-server.log'), serverLog);
  console.log('wrote results/full-tour.json; ok=' + report.ok);
  process.exit(report.ok ? 0 : 1);
}
