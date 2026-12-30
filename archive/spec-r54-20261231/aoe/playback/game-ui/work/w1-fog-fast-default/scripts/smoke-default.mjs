#!/usr/bin/env node
// W1-FOG-FAST-DEFAULT smoke (read-only; isolated preview server expected on <origin>).
// Proves: (1) no-query default really turns live fog ON (state + fetched/applies), (2) ?fog=live still live,
// (3) ?fog=off / ?fog=legacy / unknown are genuine off (no live, no fit, no fetch, applies 0),
// (4) ?fog=fit still uses the embedded 18-frame reference, (5) ?fogp=p1 still selects policy p1 (default + explicit live).
// Usage: node scripts/smoke-default.mjs [origin=http://127.0.0.1:54432] [outJson]
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const W = path.dirname(SCRIPT_DIR);
const ORIGIN = (process.argv[2] || 'http://127.0.0.1:54432').replace(/\/$/, '');
const OUT = process.argv[3] || path.join(W, 'results', 'smoke-default.json');
const TMP = path.join(W, 'tmp', 'smoke'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = process.env.SMOKE_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const CASES = [
  { name: 'no-query(default)', query: '', expect: { live: true, mode: 'live', policy: 'union' } },
  { name: 'fog=live', query: '?fog=live', expect: { live: true, mode: 'live', policy: 'union' } },
  { name: 'fog=off', query: '?fog=off', expect: { live: false, mode: null } },
  { name: 'fog=legacy', query: '?fog=legacy', expect: { live: false, mode: null } },
  { name: 'fog=bogus', query: '?fog=bogus', expect: { live: false, mode: null } },
  { name: 'fog=fit', query: '?fog=fit', frame: 1425, expect: { live: false, mode: 'fit' } },
  { name: 'fogp=p1(default live)', query: '?fogp=p1', expect: { live: true, mode: 'live', policy: 'p1' } },
  { name: 'fog=live&fogp=p1', query: '?fog=live&fogp=p1', expect: { live: true, mode: 'live', policy: 'p1' } },
];
const report = { schema: 'aoe-w1-fog-fast-default-smoke/1', at: new Date().toISOString(), origin: ORIGIN, cases: [] };
let chrome = null, ws = null, sessionId = null, nextId = 1; const pending = new Map(); let allErrors = [], navs = 0;
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const api = (method, ...a) => js(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`);
async function waitFor(fn, timeout = 90000, label = 'condition') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(150); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }
try {
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  const profile = path.join(TMP, 'profile-' + RUN), cache = path.join(TMP, 'cache-' + RUN); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--disk-cache-dir=' + cache, '--crash-dumps-dir=' + path.join(TMP, 'crash'), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  chrome.stderr.on('data', () => {});
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 25000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Page.frameNavigated' && !m.params.frame.parentId) navs++;
    if (m.method === 'Runtime.exceptionThrown') allErrors.push('exception: ' + (m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || '').slice(0, 300));
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') allErrors.push('console.error: ' + (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  for (const c of CASES) {
    const url = ORIGIN + '/' + c.query; const frame = c.frame || 1200; const errStart = allErrors.length; const navStart = navs; const t0 = Date.now();
    await cdp('Page.navigate', { url });
    await waitFor(() => navs > navStart, 20000, 'frameNavigated ' + c.name);
    await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : (s && s.errors && s.errors.length ? (() => { throw new Error('page error ' + JSON.stringify(s.errors)); })() : null); }, 90000, 'ready ' + c.name);
    const readyMs = Date.now() - t0;
    await api('waitAssets', 20000); await sleep(250);
    await api('seekFrame', frame); await sleep(150); await api('apReset'); await sleep(150); await api('cameraReset'); await sleep(150); await api('waitAssets', 20000); await sleep(300);
    let paused = null;
    if (c.expect.mode !== null) {
      await api('play'); await sleep(1800);
      paused = await js(`(() => { const ms = performance.now(); window.__GAME_UI__.api.pause(); return ms; })()`);
      await sleep(350);
    } else {
      await sleep(500); // give any (incorrect) fetch a chance to appear
    }
    const fog = await api('getFogState'); const s = await api('getState');
    const errors = allErrors.slice(errStart); const ok = {};
    ok.live = fog.live === c.expect.live; ok.mode = (fog.mode === undefined ? null : fog.mode) === c.expect.mode;
    if ('policy' in c.expect) ok.policy = fog.policy === c.expect.policy;
    if (c.expect.live) { ok.applies = fog.applies >= 1; ok.fetched = fog.fetched >= 1; ok.fetchErrors = fog.fetchErrors === 0; ok.failed = (fog.failed || 0) === 0; ok.compositor = fog.compositor === 'canvas-2d-source-over+multiply'; }
    else if (c.expect.mode === null) { ok.applies0 = fog.applies === 0; ok.fetched0 = fog.fetched === 0; ok.cache0 = fog.cacheSize === 0; }
    // fit mode renders the embedded grid (fitReady/fitFrames) and never fetches; FOG_LIVE stats only count live applies (checked by visuals).
    if (c.expect.mode === 'fit') { ok.fitReady = fog.fitReady === true; ok.fitFrames = fog.fitFrames === 18; ok.fetched0 = fog.fetched === 0; }
    ok.noPageErrors = s.errors == null || (Array.isArray(s.errors) && s.errors.length === 0); ok.noConsoleErrors = errors.length === 0; ok.ready = s.ready === true;
    const row = { name: c.name, url, frame, readyMs, playMs: paused ? 1800 : 0, ok, allOk: Object.values(ok).every(Boolean), errors, state: { ready: s.ready, errors: s.errors || null, frame: s.frame, rows: s.rows, renders: s.renders, playing: s.playing }, fog };
    report.cases.push(row);
    console.log('SMOKE', c.name, 'allOk=' + row.allOk, 'live=' + fog.live, 'mode=' + fog.mode, 'policy=' + fog.policy, 'applies=' + fog.applies, 'fetched=' + fog.fetched, 'fetchErrors=' + fog.fetchErrors, 'fitReady=' + fog.fitReady, 'fitFrames=' + fog.fitFrames, 'readyMs=' + readyMs, 'errors=' + errors.length, JSON.stringify(ok));
  }
  report.allOk = report.cases.every((c) => c.allOk); report.errors = allErrors;
  fs.mkdirSync(path.dirname(OUT), { recursive: true }); fs.writeFileSync(OUT, JSON.stringify(report, null, 2));
  console.log('SMOKE ALL_OK=' + report.allOk, '->', OUT);
  try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {} try { ws.close(); } catch (_) {} chrome = null;
  process.exit(report.allOk ? 0 : 1);
} catch (e) {
  report.fatal = String(e.stack || e); report.errors = allErrors; fs.mkdirSync(path.dirname(OUT), { recursive: true }); fs.writeFileSync(OUT, JSON.stringify(report, null, 2));
  console.error('SMOKE ERROR', e.stack || e); try { chrome?.kill(); } catch (_) {} process.exit(1);
}
