#!/usr/bin/env node
// R38-SP playback perf: boots the candidate, plays the replay at 1x for SEC seconds from frame 0,
// records rendered frames vs timeline frames and render ms. Usage: node perf.mjs --query "?r38=1" --tag on --sec 10
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startTransport } from '../../../r37/merge2/scripts/transport.mjs';

for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const snap = path.resolve(WORK, 'cand');
const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const query = arg('query', '?r38=1');
const tag = arg('tag', 'on');
const sec = Number(arg('sec','10'));
const report = { schema: 'r38-sprites/perf/1', generatedAt: new Date().toISOString(), snap, query, tag, sec };

let server, transport, child = null;
let nid = 0; const pending = new Map();
let ws, sessionId;
function send(method, params = {}) {
  return new Promise((res, rej) => {
    const id = ++nid; const ms = method === 'Page.navigate' ? 120000 : 180000;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + method)); }, ms);
    pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); } });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
}
async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(250); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

const STATE = `(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, errors: s.errors || null, renders: s.renders }; })()`;
const R38 = `(() => { const s = window.__GAME_UI__.state || {}; const ims=[]; for (const [u,e] of (s.apImgs||[])) if (e.role==='player'||e.role==='shadow') ims.push({u,role:e.role,err:!!e.err,img:!!e.img}); return { failedImgs: s.apFailedImgs, loadedImgs: s.apLoadedImgs, layerImgs: ims.slice(0,40), r38Exact: s.r38Exact, calls: s.r38Calls || 0, pixels: s.r38Pixels || 0, shadowCalls: s.r38ShadowCalls || 0, liteLayers: s.liteLayers, layers: s.layers, apPlan: (s.apPlanSnapshot || null) }; })()`;

try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  let serverLog = ''; let upPort = 0;
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  transport = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
  const tmp = path.join(WORK, 'tmp', 'chrome'); fs.mkdirSync(tmp, { recursive: true });
  const prof = path.join(tmp, 'smoke-' + Date.now() + '-' + tag); fs.mkdirSync(prof, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
  child = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore'], env });
  const devFile = path.join(prof, 'DevToolsActivePort');
  await waitFor(() => fs.existsSync(devFile), 20000, 'DevToolsActivePort');
  const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/);
  ws = new WebSocket(`ws://127.0.0.1:${l[0]}${l[1]}`);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  report.exceptions = [];
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); } else if (m.method === 'Runtime.exceptionThrown') { report.exceptions.push(String(m.params?.exceptionDetails?.exception?.description || m.params?.exceptionDetails?.text || '').slice(0, 400)); } });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  sessionId = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) await send(d + '.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const evalp = async (expression, awaitPromise = true) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' :: ' + expression.slice(0, 120)); return r.result?.value; };
  const t0 = Date.now();
  await send('Page.navigate', { url: transport.origin + '/' + query });
  await waitFor(async () => { const s = await evalp(STATE, false); return s && s.ready ? s : null; }, 240000, 'ready');
  report.bootMs = Date.now() - t0;
  await waitFor(async () => { const f = await evalp(`(() => { const f = window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null; return f && f.pages === 6 && f.decodes === 6 ? f : null; })()`, false); return f; }, 180000, 'fonts');
  await evalp(`window.__GAME_UI__.api.waitAssets(30000)`, true); await sleep(800);
  report.hashes = { app: sha(path.join(snap, 'app.js')), css: sha(path.join(snap, 'app.css')), index: sha(path.join(snap, 'index.html')) };
  report.initial = await evalp(STATE, false);
  report.r38Initial = await evalp(R38, false);
  await evalp(`window.__GAME_UI__.api.setSpeed(1)`); await evalp(`window.__GAME_UI__.api.seekFrame(0)`);
  await waitFor(async () => { const s = await evalp(STATE, false); return s && s.playing === false && s.frame === 0; }, 60000, 'seek 0');
  await sleep(1200);
  const s0 = await evalp(STATE, false);
  const r0 = await evalp(R38, false);
  await evalp(`window.__t38 = performance.now(); window.__GAME_UI__.api.play(); 1`, false);
  // long-frame probe: sample render durations once a second from the page
  await evalp(`window.__samp38 = []; window.__si38 = setInterval(() => { const s = window.__GAME_UI__.api.getState(); window.__samp38.push({ t: Math.round(performance.now()), f: s.frame, r: s.renders, lastMs: s.lastRenderMs }); }, 1000); 1`, false);
  await sleep(sec * 1000);
  const samp = await evalp(`(() => { clearInterval(window.__si38); const s = window.__GAME_UI__.api.getState(); return { frame: s.frame, renders: s.renders, renderMsAvg: s.renderMsAvg, lastRenderMs: s.lastRenderMs, playing: s.playing, errors: s.errors || null, samples: window.__samp38 }; })()`, false);
  await evalp(`window.__GAME_UI__.api.pause()`, false);
  report.perf = { start: s0, end: samp, r38: await evalp(R38, false), sec };
  console.log('perf', tag, 'startFrame', s0.frame, 'endFrame', samp.frame, 'renders', samp.renders - s0.renders, 'renderMsAvg', samp.renderMsAvg, 'lastMs', samp.lastRenderMs, 'errors', samp.errors ? 'YES' : 'no');
  report.exceptionsFinal = report.exceptions;
  report.ok = !report.exceptions.length && !(report.perf && report.perf.end.errors);
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e);
  console.error('SMOKE ERROR:', e && e.stack || e);
} finally {
  try { ws && ws.close(); } catch (_) {}
  try { child && child.kill('SIGKILL'); } catch (_) {}
  try { server && server.kill('SIGKILL'); } catch (_) {}
  try { transport && transport.close && transport.close(); } catch (_) {}
  report.finishedAt = new Date().toISOString();
  fs.mkdirSync(path.join(WORK, 'results'), { recursive: true });
  fs.writeFileSync(path.join(WORK, 'results', `perf-${tag}.json`), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ ok: report.ok, fatal: report.fatal ? report.fatal.slice(0, 400) : undefined, bootMs: report.bootMs }));
  process.exit(report.ok ? 0 : 1);
}
