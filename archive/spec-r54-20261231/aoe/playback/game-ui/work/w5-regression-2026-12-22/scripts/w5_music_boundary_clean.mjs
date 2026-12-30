#!/usr/bin/env node
// W5 clean re-run of run29 #43 (t90: playing across the A->B world boundary switches to track B by world time).
// Same Chrome flags as run29_mac (autoplay allowed), fresh profile, own port0 server, DEFAULT path (no query).
// NO Shift key / gesture is injected (run29's failing sequence prepended a real Shift keyDown/keyUp); an rAF counter
// proves the page's render loop is alive. Writes results/music-boundary-clean.json. Read-only for public/.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const OUTDIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TMP = path.join(OUTDIR, 'tmp', 'music-b-clean'); fs.mkdirSync(TMP, { recursive: true });
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const out = { schema: 'aoe-w5-music-boundary-clean/1', generatedAt: new Date().toISOString(), loadavgAtStart: os.loadavg(), samples: [], errors: [] };
let ch = null, srv = null, ws = null;
try {
  srv = spawn(process.execPath, ['server.mjs', '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  const serverLog = []; let port = 0;
  srv.stdout.on('data', (d) => { serverLog.push(d.toString()); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog.join('')); if (m && !port) port = +m[1]; });
  srv.stderr.on('data', (d) => serverLog.push(d.toString()));
  while (!port) await sleep(100);
  const origin = 'http://127.0.0.1:' + port; out.origin = origin;
  const prof = path.join(TMP, 'p-' + Date.now());
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k]; env.NO_PROXY = '127.0.0.1,localhost'; env.no_proxy = env.NO_PROXY; env.NODE_USE_ENV_PROXY = '0';
  ch = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-default-apps', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-breakpad', '--disable-crash-reporter', '--password-store=basic', '--use-mock-keychain', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + prof, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env });
  ch.stderr.on('data', () => {});
  let dev = null; while (!dev) { await sleep(150); const f = path.join(prof, 'DevToolsActivePort'); if (fs.existsSync(f)) { const l = fs.readFileSync(f, 'utf8').trim().split(/\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((r) => ws.addEventListener('open', r, { once: true }));
  let id = 1; const pend = new Map(); ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
  let sessionId = null; const cdp = (method, params = {}) => new Promise((res) => { const i = id++; pend.set(i, res); ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) })); });
  const js = async (expression, awaitPromise = true) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.text + ' ' + (r.result.exceptionDetails.exception?.description || '')); return r.result?.result?.value; };
  const tid = (await cdp('Target.createTarget', { url: 'about:blank' })).result.targetId; sessionId = (await cdp('Target.attachToTarget', { targetId: tid, flatten: true })).result.sessionId;
  for (const d of ['Runtime', 'Page', 'Network']) { const r = await cdp(d + '.enable'); if (r.error) throw new Error(d + '.enable ' + JSON.stringify(r.error)); }
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }); await cdp('Page.bringToFront');
  await cdp('Page.navigate', { url: origin + '/' });
  let ready = false; for (let i = 0; i < 300 && !ready; i++) { await sleep(300); ready = !!(await js('window.__GAME_UI__ && window.__GAME_UI__.api.getState().ready')); }
  if (!ready) throw new Error('not ready'); await sleep(800); await js('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(400);
  await js('(() => { window.__w5raf = 0; (function f(){ window.__w5raf++; requestAnimationFrame(f); })(); window.__w5errs = []; window.addEventListener("error", e => window.__w5errs.push(String(e.message||e))); return 1; })()');
  const tl = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getTimeline())'));
  const fB = tl.findIndex((v, i) => v < 62884.5 && i + 1 < tl.length && tl[i + 1] >= 62884.5);
  out.media = { fB, tl_fB: tl[fB], tl_next: tl[fB + 1], frameCount: tl.length };
  await js(`window.__GAME_UI__.api.seekFrame(${fB}); 1`); await sleep(400);
  const ma = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getMusicState())'));
  out.pausedState = { world: ma.worldMs, track: ma.currentTrack, cur: ma.currentTime, target: ma.targetFileS, playing: ma.playing, paused: ma.paused, ready: ma.readyState, err: ma.error, gesture: ma.userGesture };
  const raf0 = await js('window.__w5raf');
  const t0 = Date.now();
  await js('window.__GAME_UI__.api.play(); 1');
  for (let i = 0; i < 60; i++) {
    await sleep(200);
    const me = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getMusicState())'));
    const st = JSON.parse(await js('JSON.stringify(window.__GAME_UI__.api.getState())'));
    const raf = await js('window.__w5raf');
    out.samples.push({ ms: Date.now() - t0, world: me.worldMs, frame: st.frame, playingState: st.playing, track: me.currentTrack, cur: Math.round(me.currentTime * 1000) / 1000, target: me.targetFileS == null ? null : Math.round(me.targetFileS * 1000) / 1000, audioPlaying: me.playing, paused: me.paused, ready: me.readyState, err: me.error, raf });
    if (me.worldMs >= 62884.5 && me.currentTrack === 'B') break;
  }
  await js('window.__GAME_UI__.api.pause(); 1'); await sleep(200);
  out.rafDuring = (await js('window.__w5raf')) - raf0;
  out.pageErrors = JSON.parse(await js('JSON.stringify(window.__w5errs)'));
  out.loadavgAtEnd = os.loadavg();
  const tail = out.samples[out.samples.length - 1];
  out.last = tail;
  out.pass = !!tail && tail.audioPlaying === true && tail.world >= 62884.5 && tail.track === 'B' && Math.abs(tail.cur - tail.target) < 1.5;
  console.log('CLEAN MUSIC-BOUNDARY', JSON.stringify({ pass: out.pass, last: tail, n: out.samples.length, rafDuring: out.rafDuring, pageErrors: out.pageErrors }));
  fs.writeFileSync(path.join(OUTDIR, 'results', 'music-boundary-clean.json'), JSON.stringify(out, null, 2));
} catch (e) {
  out.fatal = String(e?.stack || e); out.pass = false; console.error('CLEAN BOUNDARY ERROR', e);
  try { fs.writeFileSync(path.join(OUTDIR, 'results', 'music-boundary-clean.json'), JSON.stringify(out, null, 2)); } catch (_) {}
} finally {
  try { if (ws) ws.close(); } catch (_) {}
  try { ch?.kill(); } catch (_) {}
  try { srv?.kill(); } catch (_) {}
  await sleep(300); process.exit(out.pass ? 0 : 2);
}
