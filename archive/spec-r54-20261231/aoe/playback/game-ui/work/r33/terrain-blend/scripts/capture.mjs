#!/usr/bin/env node
// r33-cliffs headless capture: base (public app.js) vs candidate (snap/app.js).
// Private ephemeral game-ui server + loopback gzip static proxy (same helper as w5-r22-hud-gate).
// ONE headless Chrome at a time, sequential variants, closes + exits at the end.
// Usage: node capture.mjs --variants base,cand --frames 8700,8950,8138,2462,9486 --tag default
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport, staticRoots } from './transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = path.resolve(WORK, '..', '..', '..');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');

const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const only = arg('frames', '2462').split(',').map(Number);
const variantArg = arg('variants', 'base,cand').split(',').filter(Boolean);
const query = arg('query', '');
const tag = arg('tag', 'default');
const SNAPS = { base: path.join(WORK, 'base-snap'), cand: path.join(WORK, 'snap') };
const report = { schema: 'r33-cliffs/capture/1', generatedAt: new Date().toISOString(), query, tag, frames: only, variants: variantArg, hashes: {}, records: [], network: {} };

let cdpPort = 0, cdpPath = '';
async function cdpConnect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 15000); ws.addEventListener('open', () => { clearTimeout(t); res(); }, { once: true }); ws.addEventListener('error', (e) => { clearTimeout(t); rej(new Error('ws error')); }, { once: true }); });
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
  const args = ['--headless=new', '--no-proxy-server', '--disable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank'];
  const proc = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env });
  proc.stderr.on('data', () => {});
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no DevToolsActivePort for ' + prof);
  cdpPort = dev.port; cdpPath = dev.path;
  const conn = await cdpConnect();
  return { proc, prof, conn };
}

async function attach(conn) {
  const { targetId } = await conn.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await conn.send('Target.attachToTarget', { targetId, flatten: true });
  const tab = { targetId, sessionId, failures: [], exceptions: [], consoleErrors: [] };
  conn.onEvent((m) => {
    const p = m.params || {}; if (m.sessionId !== sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') tab.exceptions.push(String(p.exceptionDetails?.exception?.description || p.exceptionDetails?.text || '').slice(0, 600));
    else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') tab.consoleErrors.push((p.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 400));
    else if (m.method === 'Network.loadingFailed') tab.failures.push({ url: p.requestId, errorText: p.errorText, canceled: !!p.canceled });
  });
  tab.send = (method, params = {}) => conn.send(method, params, sessionId);
  for (const d of ['Runtime', 'Page', 'Network', 'Log']) await tab.send(d + '.enable');
  await tab.send('Network.setCacheDisabled', { cacheDisabled: true });
  await tab.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  tab.eval = async (expression, awaitPromise = true) => { const r = await tab.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
  tab.api = (method, ...a) => tab.eval(`window.__GAME_UI__.api.${method}(${a.map((x) => JSON.stringify(x)).join(',')})`, true);
  tab.shot = async (file) => { const s = await tab.send('Page.captureScreenshot', { format: 'png' }); const b = Buffer.from(s.data, 'base64'); fs.writeFileSync(file, b); return b; };
  return tab;
}

async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

const STATS_EXPR = `(() => { const st = window.__GAME_UI__.state; const fs = st.frameStats || {}; return { terrBlend: window.__GAME_UI__.api.getState().ap.terrBlend || null,  frame: st.frame, rows: st.rows.length, candidates: fs.candidates, drawables: fs.drawables, apDrawables: fs.apDrawables, apLiteDrawables: fs.apLiteDrawables, apPlanSkippedCalls: fs.apPlanSkippedCalls, apPendingImg: fs.apPendingImg, apOk: true, notDrawnTop: fs.apNotDrawnTop || [], sched: st.apPlanSnapshot ? { demandPages: st.apPlanSnapshot.demandPages, selectedPages: st.apPlanSnapshot.selectedPages, selectedLitePages: st.apPlanSnapshot.selectedLitePages, skippedPages: st.apPlanSnapshot.skippedPages, selectedEntities: st.apPlanSnapshot.selectedEntities, selectedDrawables: st.apPlanSnapshot.selectedDrawables } : null, ap: { loadedImgs: st.apLoadedImgs, failedImgs: st.apFailedImgs, loading: st.apLoading, inflight: st.apInflight, queue: st.apQueue.length, pixelsMB: Math.round(st.apPixels/104857.6)/10 }, cam: st.cameraTrack ? null : null, camState: null, liteEnabled: st.liteEnabled, apMeta: [...st.apMeta.entries()].filter(([k]) => k === 1575).map(([k, v]) => [k, v ? { frameNum: v.frameNum, facetNum: v.facetNum, framesLen: v.frames ? v.frames.length : null, lite: v.lite, nonNullFrames: v.frames ? v.frames.map((r, i) => r ? i : null).filter((x) => x !== null) : null, pages: v.pages } : v]), drawnIds: st.apDrawnIds ? [...st.apDrawnIds].filter((i) => i == -1 || i == 2 || i == 3 || i == 4 || i == 6 || i == 8 || i == 10 || i == 11 || i == 12 || i == 14 || i == 16 || i == 18 || i == 19 || i == 20 || i == 22 || i == 24 || i == 26 || i == 27) : null, apDiag: fs.apNotDrawnTop }; })()`;

const CLIFFS_EXPR = `(() => { const st = window.__GAME_UI__.state; const ids = [-1,2,3,4,6,8,10,11,12,14,16,18,19,20,22,24,26,27]; const hits = window.__GAME_UI__.api.listHitEntities(600).filter((h) => ids.includes(h.id)); return { hit: hits.map((h) => ({ id: h.id, x: h.x, y: h.y, type: h.type, spriteId: h.spriteId, cx: h.cx, cy: h.cy, assetpack: h.assetpack, sprite: h.sprite, activeSprites: h.activeSprites })), cam: window.__GAME_UI__.api.getCameraState(), rows: ids.map((id) => { const r = window.__GAME_UI__.api.getEntity(id); return r ? { id: r.i, x: r.x, y: r.y, f: r.f, s: r.s, m: r.m, t: r.t, sp: r.sp || null } : null; }), plan: (() => { const p = st.apPlan; if (!p) return null; return { allowed: [...p.allowed], chosen: p.mainChosen.map((c) => ({ slot: c.slot, url: c.url, kind: c.kind, ents: [...c.ents].slice(0, 10), drawables: c.drawables, dl: c.minDl, exp: c.exp })) }; })(), apImages: [...st.apImgs.entries()].map(([u, e]) => ({ u, img: !!e.img, px: e.px, used: e.used })).filter((x) => x.u.includes('1575')), apDeferred: [...st.apDeferred].filter((u) => u.includes('1575')) }; })()`;

let server = null, serverLog = '', upPort = 0;
const transports = []; let ch = null, tabs = [];

try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  server.stderr.on('data', (d) => { serverLog += d.toString(); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');

  for (const tag of variantArg) {
    const snap = SNAPS[tag];
    const tr = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap: path.join(WORK, 'snap'), roots: [...staticRoots(GUI), ['/tb/', path.join(WORK, 'snap', 'extras')]] });
    transports.push(tr);
    const fetched = Buffer.from(await (await fetch(tr.origin + '/app.js')).arrayBuffer());
    report.hashes[tag] = { app: sha(path.join(snap, 'app.js')), servedSha: shaBuf(fetched), servedMatchesDisk: shaBuf(fetched) === sha(path.join(snap, 'app.js')), index: sha(path.join(WORK, 'snap', 'index.html')) };
    ch = await launchChrome();
    const tab = await attach(ch.conn); tabs.push(tab);
    const url = tr.origin + '/' + query;
    await tab.send('Page.navigate', { url });
    await waitFor(async () => { const s = await tab.eval('window.__GAME_UI__ && window.__GAME_UI__.api ? window.__GAME_UI__.api.getState() : null', false); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + JSON.stringify(s.errors)); return null; }, 180000, 'ready ' + tag);
    await tab.eval('window.__GAME_UI__.api.waitAssets(20000)', true);
    await sleep(800);
    for (const f of only) {
      // seek by api; then wait for assets & frameStats to settle on this frame
      await tab.eval(`window.__GAME_UI__.api.seekFrame(${f})`, true);
      await waitFor(async () => { const st = await tab.eval('(() => { const s = window.__GAME_UI__.api.getState(); return { frame: s.frame, dataFrame: s.dataFrame, rows: s.rows }; })()', false); return st.frame === f && st.dataFrame === f && st.rows > 0; }, 90000, `seek ${f}`);
      // let lazy assets settle: repeat waitAssets until frameStats stable and no loading
      let settle = null;
      for (let i = 0; i < 6; i++) {
        await tab.eval('window.__GAME_UI__.api.waitAssets(15000)', true);
        await sleep(500);
        settle = await tab.eval('(() => { const st = window.__GAME_UI__.state; return { loading: st.apLoading, inflight: st.apInflight, queue: st.apQueue.length, renders: st.renders }; })()', false);
        if (settle.loading === 0 && settle.inflight === 0 && settle.queue === 0) break;
      }
      const rec = { variant: tag, frame: f };
      rec.state = await tab.eval(STATS_EXPR, false);
      rec.cliffs = await tab.eval(CLIFFS_EXPR, false);
      const shotFile = path.join(WORK, 'shots', `${tag}${query ? '-' + query.replace(/[^a-z0-9]/gi, '_') : ''}-f${f}.png`);
      fs.mkdirSync(path.dirname(shotFile), { recursive: true });
      const buf = await tab.shot(shotFile);
      rec.shot = { file: path.relative(WORK, shotFile), sha256: shaBuf(buf), bytes: buf.length };
      report.records.push(rec);
      process.stderr.write(`shot ${tag} f=${f} drawables=${rec.state.drawables} lite=${rec.state.apLiteDrawables} skipped=${rec.state.apPlanSkippedCalls} pending=${rec.state.apPendingImg} hit=${rec.cliffs.hit.length}\n`);
    }
    report.network[tag] = { failures: tab.failures.length, exceptions: tab.exceptions, consoleErrors: tab.consoleErrors };
    try { await Promise.race([ch.conn.send('Browser.close'), sleep(2000)]); } catch (_) {}
    try { ch.conn.ws.close(); } catch (_) {}
    { const t = Date.now(); while (ch.proc.exitCode === null && ch.proc.signalCode === null && Date.now() - t < 6000) await sleep(150); if (ch.proc.exitCode === null && ch.proc.signalCode === null) { try { ch.proc.kill('SIGTERM'); } catch (_) {} await sleep(600); } }
    ch = null; tabs = [];
    await sleep(400);
  }
  report.ok = true;
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('CAPTURE ERROR:', e && e.stack || e);
} finally {
  for (const tab of tabs) { try { await Promise.race([tab.conn?.send?.('Browser.close') ?? sleep(10), sleep(1000)]); } catch (_) {} }
  if (ch) { try { ch.conn.ws.close(); } catch (_) {} const proc = ch.proc; const t = Date.now(); while (proc.exitCode === null && proc.signalCode === null && Date.now() - t < 4000) await sleep(150); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGTERM'); } catch (_) {} await sleep(800); if (proc.exitCode === null && proc.signalCode === null) { try { proc.kill('SIGKILL'); } catch (_) {} } } }
  try { server?.kill('SIGKILL'); } catch (_) {}
  for (const tr of transports) { try { tr.close(); } catch (_) {} }
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', `capture-${tag}.json`), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(WORK, 'logs', `capture-${tag}-server.log`), serverLog);
  console.log(JSON.stringify({ ok: report.ok, n: report.records.length, fatal: report.fatal ? report.fatal.slice(0, 400) : undefined, network: report.network }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
