#!/usr/bin/env node
// W1-R28 candidate perf probe: boots candidate with ?cc=1&vig=1 (and default for baseline), reads render timing from api.getState().
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { startTransport } from './transport.mjs';
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url)); const WORK = path.resolve(SCRIPT_DIR, '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui'; const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const SNAP = path.join(WORK, 'candidate');
const query = process.argv[2] || '';
const tag = process.argv[3] || 'q';
async function main() {
  let server = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
  let log = ''; let upPort = 0; server.stdout.on('data', (d) => { log += d; const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if (m && !upPort) upPort = +m[1]; });
  for (let i = 0; i < 100 && !upPort; i++) await sleep(150);
  const tr = await startTransport({ GUI, upPort, app: path.join(SNAP, 'app.js'), snap: SNAP });
  const tmp = path.join(WORK, 'tmp', 'chrome-perf'); fs.mkdirSync(tmp, { recursive: true });
  const prof = path.join(tmp, 'prof-' + Date.now()); fs.mkdirSync(prof, { recursive: true });
  const proc = spawn(CHROME, ['--headless=new','--no-proxy-server','--disable-gpu','--no-first-run','--no-default-browser-check','--hide-scrollbars','--mute-audio','--remote-debugging-port=0','--window-size=1920,1080','--force-device-scale-factor=1','--user-data-dir=' + prof, 'about:blank'], { stdio: ['ignore','ignore','pipe'] });
  const devFile = path.join(prof, 'DevToolsActivePort'); let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], p: l[1] }; } }
  const ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.p}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  let nid = 0; const pending = new Map();
  ws.addEventListener('message', (ev) => { const m = JSON.parse(String(ev.data)); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  await send('Page.enable', {}, sessionId); await send('Runtime.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, sessionId);
  const ev = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true }, sessionId); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
  await send('Page.navigate', { url: tr.origin + '/' + query }, sessionId);
  for (let i = 0; i < 600; i++) { try { const s = await ev('window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState()'); if (s && s.ready) break; } catch (_) {} await sleep(300); }
  await ev('window.__GAME_UI__.api.waitAssets(20000)'); await sleep(800);
  const ids = ['hd-09','hd-14','hd-01','hd-05'];
  const specs = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts/specs18.json'), 'utf8'));
  const out = { query, reads: [] };
  for (const hid of ids) { const sp = specs.find((s) => s.name === hid);
    await ev(`window.__GAME_UI__.api.setSpeed(1)`); await ev(`window.__GAME_UI__.api.seekFrame(${sp.frame})`); await sleep(1200);
    await ev(`window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s})`); await sleep(900);
    // force a few synchronous redraws via seekFrame and read timing
    const state = await ev('window.__GAME_UI__.api.getState()');
    const pp = await ev('window.__PP_STATS || null');
    out.reads.push({ id: hid, renders: state.renders, lastRenderMs: state.lastRenderMs, lastRenderTotalMs: state.lastRenderTotalMs, renderMsAvg: state.renderMsAvg, renderTotalMsAvg: state.renderTotalMsAvg, pp });
  }
  fs.writeFileSync(path.join(WORK, 'results', `perf-${tag}.json`), JSON.stringify(out, null, 1));
  console.log(JSON.stringify(out, null, 1));
  try { await send('Browser.close'); } catch (_) {} ws.close(); proc.kill('SIGKILL'); server.kill('SIGKILL'); tr.close();
}
main().then(() => process.exit(0)).catch((e) => { console.error(e); process.exit(1); });
