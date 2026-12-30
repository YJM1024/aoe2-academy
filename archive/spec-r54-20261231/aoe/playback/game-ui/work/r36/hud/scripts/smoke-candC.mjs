#!/usr/bin/env node
// R36-HUD candidate C functional self-test (headless Chrome over the loopback gzip transport).
// Verifies: watch row DOM text + rank tile; 4 checkboxes initial state (fogofwar checked per reference);
// click toggling of fogofwar (aria-pressed + Checked/Unchecked face swap + ST.r30Checks); play/pause round-trip.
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
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const snap = path.resolve(WORK, 'snap', 'cand');
const report = { schema: 'r36-hud/smoke-candC/1', generatedAt: new Date().toISOString(), snap, steps: [] };

let server, transport, conn, ws, cdpPort = 0, cdpPath = '', child = null;
let nid = 0; const pending = new Map(); const listeners = [];
function send(method, params = {}, sessionId) {
  return new Promise((res, rej) => {
    const id = ++nid; const ms = method === 'Page.navigate' ? 120000 : 60000;
    const timer = setTimeout(() => { if (pending.has(id)) pending.delete(id); rej(new Error('cdp timeout ' + method)); }, ms);
    pending.set(id, { res: (v) => { clearTimeout(timer); res(v); }, rej: (e) => { clearTimeout(timer); rej(e); }, method });
    ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
}
async function waitFor(fn, timeout, label) { const t = Date.now(); let last = null; while (Date.now() - t < timeout) { try { const v = await fn(); if (v) return v; } catch (e) { last = e; } await sleep(200); } throw new Error('timeout ' + label + (last ? ': ' + last.message : '')); }

const DOM_STATE = `(() => {
  const cb = [...document.querySelectorAll('.rg-check')].map((b) => ({ key: b.dataset.check, label: (b.textContent || '').trim(), aria: b.getAttribute('aria-label'), pressed: b.getAttribute('aria-pressed'), img: b.querySelector('img') ? b.querySelector('img').getAttribute('src') : null, imgComplete: b.querySelector('img') ? b.querySelector('img').complete : null }));
  const wn = document.querySelector('#watch-name'); const wr = document.querySelector('#watch-rank');
  const wp = document.querySelector('#watch-player');
  return { checkboxes: cb, watchName: wn ? wn.textContent : null, watchNameHidden: wn ? getComputedStyle(wn).fontSize : null, watchRank: wr ? wr.textContent : null, watchRankRect: wr ? (() => { const r = wr.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })() : null, watchText: wp ? (wp.textContent || '').replace(/\\s+/g, ' ').trim() : null, watchAria: wp ? wp.getAttribute('aria-label') : null };
})()`;
const R30 = `(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, frame: s.frame, errors: s.errors || null }; })()`;

try {
  server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  let serverLog = ''; let upPort = 0;
  server.stdout.on('data', (d) => { serverLog += d.toString(); const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(serverLog); if (m && !upPort) upPort = Number(m[1]); });
  await waitFor(() => upPort > 0, 15000, 'upstream port');
  transport = await startTransport({ GUI, upPort, app: path.join(snap, 'app.js'), snap });
  // serve the candidate index.html explicitly through the transport's snapshot override (already covered for GET files)
  const tmp = path.join(WORK, 'tmp', 'chrome'); fs.mkdirSync(tmp, { recursive: true });
  const prof = path.join(tmp, 'smoke-' + Date.now()); fs.mkdirSync(prof, { recursive: true });
  const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
  child = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--remote-debugging-port=0', '--window-size=1920,1080', '--force-device-scale-factor=1', '--user-data-dir=' + prof, 'about:blank'], { stdio: ['ignore', 'ignore', 'ignore'], env });
  const devFile = path.join(prof, 'DevToolsActivePort');
  await waitFor(() => fs.existsSync(devFile), 20000, 'DevToolsActivePort');
  const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); cdpPort = +l[0]; cdpPath = l[1];
  ws = new WebSocket(`ws://127.0.0.1:${cdpPort}${cdpPath}`);
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); if (!p) return; m.error ? p.rej(new Error((p.method || '') + ': ' + m.error.message)) : p.res(m.result); return; } for (const fn of listeners) { try { fn(m); } catch (_) {} } });
  conn = { send };
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  for (const d of ['Runtime', 'Page', 'Network']) await send(d + '.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, sessionId);
  const evalp = async (expression, awaitPromise = true) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise, userGesture: true }, sessionId); if (r.exceptionDetails) throw new Error('page eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
  await send('Page.navigate', { url: transport.origin + '/' }, sessionId);
  await waitFor(async () => { const s = await evalp(R30, false); return s && s.ready ? s : null; }, 180000, 'ready');
  // wait UIFonts pages then assets
  await waitFor(async () => { const f = await evalp(`(() => { const f = window.UIFonts && window.UIFonts.stats ? window.UIFonts.stats() : null; return f && f.pages === 6 && f.decodes === 6 ? f : null; })()`, false); return f; }, 180000, 'fonts');
  await evalp(`window.__GAME_UI__.api.waitAssets(20000)`, true); await sleep(800);
  report.hashes = { app: sha(path.join(snap, 'app.js')), css: sha(path.join(snap, 'app.css')), index: sha(path.join(snap, 'index.html')) };

  report.initial = await evalp(DOM_STATE, false);
  report.steps.push({ step: 'initial', dom: report.initial });

  // locate fog checkbox and click it twice via real CDP mouse events
  const rect = await evalp(`(() => { const b = document.querySelector('.rg-check[data-check="fogofwar"]'); const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`, false);
  const click = async (x, y) => {
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }, sessionId); await sleep(60);
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }, sessionId); await sleep(50);
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }, sessionId); await sleep(250);
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y: y - 80, button: 'none', buttons: 0 }, sessionId); await sleep(120);
  };
  report.fogClickPoint = rect;
  await click(rect.x, rect.y);
  report.afterFogClick1 = await evalp(DOM_STATE, false);
  await click(rect.x, rect.y);
  report.afterFogClick2 = await evalp(DOM_STATE, false);

  // play/pause round-trip with the real play button
  const pr = await evalp(`(() => { const b = document.querySelector('#btn-play'); const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`, false);
  await click(pr.x, pr.y);
  report.afterPlayClick = await evalp(R30, false);
  await click(pr.x, pr.y);
  report.afterPauseClick = await evalp(R30, false);

  // assertions
  const ic = report.initial;
  const fog = ic.checkboxes.find((c) => c.key === 'fogofwar');
  const a1 = report.afterFogClick1.checkboxes.find((c) => c.key === 'fogofwar');
  const a2 = report.afterFogClick2.checkboxes.find((c) => c.key === 'fogofwar');
  const checks = {
    watchNameText: ic.watchName === '狄纳欧',
    watchRankText: ic.watchRank === '1',
    watchRowTextNoLabel: !/观看/.test(ic.watchText || ''),
    fogInitiallyChecked: fog && fog.pressed === 'true' && /Checked(?!.*Unchecked)/.test(fog.img || ''),
    allVisibleWording: (ic.checkboxes.find((c) => c.key === 'allvisible') || {}).label === '全部可视',
    othersUnchecked: ic.checkboxes.filter((c) => c.key !== 'fogofwar').every((c) => c.pressed === 'false' && /Unchecked/.test(c.img || '')),
    fogTogglesOff: a1 && a1.pressed === 'false' && /Unchecked/.test(a1.img || ''),
    fogTogglesBackOn: a2 && a2.pressed === 'true' && /Checked/.test(a2.img || ''),
    playTurnsOn: report.afterPlayClick.playing === true,
    pauseTurnsOff: report.afterPauseClick.playing === false,
  };
  report.assertions = checks;
  report.ok = Object.values(checks).every(Boolean);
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
  fs.writeFileSync(path.join(WORK, 'results', 'r36-smoke-candC.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ ok: report.ok, assertions: report.assertions, fatal: report.fatal ? report.fatal.slice(0, 300) : undefined }, null, 1));
  process.exit(report.ok ? 0 : 1);
}
