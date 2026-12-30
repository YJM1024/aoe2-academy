#!/usr/bin/env node
// W5-R18 exploratory probe: can this Mac run the production viewer in a *headed* Chrome with
// hardware acceleration, what GPU does Chrome report, and what rAF cadence results?
// Read-only: only GETs the production viewer at --url; own temp profile; own process; closes itself.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, '..');
const TMP = path.join(ROOT, 'tmp', 'probe'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const stage = (m) => console.error('[probe ' + new Date().toISOString().slice(11, 23) + '] ' + m);

const argv = process.argv.slice(2);
const arg = (name, def = null) => { const i = argv.indexOf('--' + name); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def; };
const URL_ = arg('url', 'http://127.0.0.1:54420/');
const HEADFUL = !argv.includes('--headless');
const DISABLE_GPU = argv.includes('--disable-gpu');
const OUT = arg('out', path.join(ROOT, 'results', 'probe-gpu.json'));

const report = { schema: 'aoe-w5-r18-probe/1', at: new Date().toISOString(), url: URL_, headless: !HEADFUL, disableGpu: DISABLE_GPU, loadavgAtStart: os.loadavg() };
let chrome = null, ws = null, sessionId = null, nextId = 1, pending = new Map();
function send(method, params = {}, useSession = true) { return new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(useSession && sessionId ? { sessionId } : {}) })); }); }
const cdp = (method, params = {}) => send(method, params, true);
const bcdp = (method, params = {}) => send(method, params, false);
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
async function waitFor(fn, timeout = 60000, label = 'cond') { const t = Date.now(); let le = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { le = e; } await sleep(100); } throw new Error('timeout ' + label + (le ? ': ' + le.message : '')); }

try {
  const RUN = new Date().toISOString().replace(/[:.]/g, '-');
  const profile = path.join(TMP, `profile-${RUN}`), cache = path.join(TMP, `cache-${RUN}`); fs.mkdirSync(profile, { recursive: true }); fs.mkdirSync(cache, { recursive: true });
  const base = ['--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--autoplay-policy=no-user-gesture-required', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=Translate,MediaRouter,OptimizationHints,CalculateNativeWinOcclusion', '--window-size=1920,1080', '--window-position=0,0', '--force-device-scale-factor=1', '--remote-debugging-port=0', `--user-data-dir=${profile}`, `--disk-cache-dir=${cache}`, '--crash-dumps-dir=' + path.join(TMP, 'crash')];
  const args = [...(HEADFUL ? [] : ['--headless=new']), ...(DISABLE_GPU ? ['--disable-gpu'] : []), ...base, 'about:blank'];
  report.chromeArgs = args;
  report.chromeVersion = (await new Promise((res) => { const p = spawn(CHROME, ['--version']); let s = ''; p.stdout.on('data', (d) => s += d); p.on('close', () => res(s.trim())); }));
  chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, TMP, TMPDIR: TMP } });
  let errBuf = ''; chrome.stderr.on('data', (d) => { if (errBuf.length < 6000) errBuf += d.toString(); });
  const devFile = path.join(profile, 'DevToolsActivePort');
  const dev = await waitFor(() => { if (!fs.existsSync(devFile)) return null; const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); return l.length >= 2 ? { port: +l[0], path: l[1] } : null; }, 30000, 'DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); } });
  stage('ws open');
  try { const si = await bcdp('SystemInfo.getInfo'); report.systemInfo = si; stage('systemInfo ok'); } catch (e) { report.systemInfoError = String(e); }
  try { report.browserVersion = await bcdp('Browser.getVersion'); } catch (e) { report.browserVersionError = String(e); }
  try { report.processInfoBefore = await bcdp('SystemInfo.getProcessInfo'); } catch (e) { report.processInfoError = String(e); }
  const { targetId } = await bcdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await bcdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network', 'Performance']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  report.inner = await js(`({ w: innerWidth, h: innerHeight, dpr: devicePixelRatio, screen: [screen.width, screen.height, screen.availWidth, screen.availHeight], outer: [outerWidth, outerHeight], vis: document.visibilityState, focus: document.hasFocus() })`);
  report.webgl = await js(`(() => { const c = document.createElement('canvas'); const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return { ok: false }; const ext = gl.getExtension('WEBGL_debug_renderer_info'); return { ok: true, unmaskedVendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : null, unmaskedRenderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null, vendor: gl.getParameter(gl.VENDOR), renderer: gl.getParameter(gl.RENDERER), version: gl.getParameter(gl.VERSION) }; })()`);
  stage('webgl ' + JSON.stringify(report.webgl).slice(0, 200));

  // chrome://gpu feature status in a separate target (browser-level create, do not disturb the measured page)
  try {
    const g = await bcdp('Target.createTarget', { url: 'chrome://gpu/' });
    const gs = (await bcdp('Target.attachToTarget', { targetId: g.targetId, flatten: true })).sessionId;
    await sleep(1500);
    const ev = await new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method: 'gpu-eval' }); ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression: `document.body ? document.body.innerText : ''`, returnByValue: true }, sessionId: gs })); });
    report.chromeGpuText = (ev.result?.value || '').slice(0, 12000);
    await bcdp('Target.closeTarget', { targetId: g.targetId });
    stage('chrome://gpu text len ' + report.chromeGpuText.length);
  } catch (e) { report.chromeGpuError = String(e); }

  await cdp('Page.navigate', { url: URL_ });
  await waitFor(async () => { const s = await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  stage('ready');
  await sleep(700); await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(250);
  await js('window.__GAME_UI__.api.seekFrame(1200)'); await sleep(120); await js('window.__GAME_UI__.api.apReset()'); await sleep(300); await js('window.__GAME_UI__.api.cameraReset()'); await sleep(300); await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(350);
  report.stateBefore = await js(`(() => { const s = window.__GAME_UI__.api.getState(); return { frame: s.frame, frameCount: s.frameCount, renders: s.renders, renderTotalMsAvg: s.renderTotalMsAvg, heap: s.heap, ready: s.ready, errors: s.errors }; })()`);
  stage('seeked ' + JSON.stringify(report.stateBefore));
  const shot = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
  const buf = Buffer.from(shot.data, 'base64');
  report.screenshot = { bytes: buf.length, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: crypto.createHash('sha256').update(buf).digest('hex') };
  fs.writeFileSync(path.join(ROOT, 'shots', 'probe.png'), buf);

  await js(`(() => { const P = window.__PROBE_ = { on: true, frames: [] }; const loop = (t) => { if (!P.on) return; const S = window.__GAME_UI__.state; P.frames.push({ t, playing: !!S.playing, frame: S.frame }); requestAnimationFrame(loop); }; requestAnimationFrame(loop); return true; })()`);
  const wall0 = Date.now();
  await js('window.__GAME_UI__.api.play()');
  await sleep(8000);
  const pauseInfo = await js(`(() => { const ms = performance.now(); window.__GAME_UI__.api.pause(); return { pauseMs: ms }; })()`);
  await sleep(400);
  report.windowMs = Date.now() - wall0;
  const frames = await js(`(() => { const P = window.__PROBE_; P.on = false; return P.frames; })()`);
  const play = frames.filter((f) => f.playing);
  const iv = []; for (let i = 1; i < play.length; i++) iv.push(play[i].t - play[i - 1].t);
  const st = (a) => { if (!a.length) return null; const b = [...a].sort((x, y) => x - y); const q = (p) => b[Math.min(b.length - 1, Math.floor(p * (b.length - 1)))]; return { n: a.length, min: b[0], p50: q(0.5), p90: q(0.9), p99: q(0.99), max: b[b.length - 1], mean: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) }; };
  report.raf = { playingFrames: play.length, intervals: st(iv), observedFps: +(play.length / (report.windowMs / 1000)).toFixed(2), gapsOver250: iv.filter((x) => x > 250).length };
  report.stateAfter = await js(`(() => { const s = window.__GAME_UI__.api.getState(); return { frame: s.frame, renders: s.renders, renderMsAvg: s.renderMsAvg, renderTotalMsAvg: s.renderTotalMsAvg, minimapMsAvg: s.minimapMsAvg, heap: s.heap, playing: s.playing }; })()`);
  try { report.processInfoAfter = await bcdp('SystemInfo.getProcessInfo'); } catch (e) {}
  report.loadavgAtEnd = os.loadavg();
  console.log('PROBE', JSON.stringify({ headless: !HEADFUL, disableGpu: DISABLE_GPU, webgl: report.webgl, raf: report.raf, before: report.stateBefore, after: report.stateAfter, shot: report.screenshot }, null, 1));
} catch (e) {
  report.fatal = String(e?.stack || e); console.error('PROBE ERROR', e?.stack || e);
} finally {
  try { if (ws) await Promise.race([bcdp('Browser.close'), sleep(1500)]); } catch (_) {}
  try { ws?.close(); } catch (_) {}
  if (chrome) { const t = Date.now(); while (chrome.exitCode === null && chrome.signalCode === null && Date.now() - t < 8000) await sleep(150); if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill(); } catch (_) {} } }
  fs.writeFileSync(OUT, JSON.stringify(report, null, 1));
  console.log('probe report ->', OUT);
  process.exit(report.fatal ? 1 : 0);
}
