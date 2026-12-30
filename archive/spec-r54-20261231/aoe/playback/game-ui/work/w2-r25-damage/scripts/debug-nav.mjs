#!/usr/bin/env node
// Smoke debug: navigate to origin, log console/network and poll state for 30s.
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const TMP = path.join(DIR, 'tmp'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const origin = process.argv[2] || 'http://127.0.0.1:54500';
const q = process.argv[3] || '';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RUN = Date.now();
const profile = path.join(TMP, 'dbg-profile-' + RUN);
const chrome = spawn(CHROME, ['--headless=new', '--no-proxy-server', '--disable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
chrome.stderr.on('data', () => {});
let dev = null;
for (let i = 0; i < 100 && !dev; i++) { await sleep(200); const f = path.join(profile, 'DevToolsActivePort'); if (fs.existsSync(f)) { const l = fs.readFileSync(f, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
console.log('dev', dev);
const ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path);
await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
let nid = 0; const pending = new Map();
ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); return; } if (m.method === 'Runtime.consoleAPICalled') console.log('CONSOLE', m.params.type, (m.params.args || []).map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300)); if (m.method === 'Runtime.exceptionThrown') console.log('EXC', JSON.stringify(m.params.exceptionDetails).slice(0, 500)); if (m.method === 'Network.responseReceived') { const r = m.params.response; if (r.status >= 400) console.log('HTTP', r.status, r.url.slice(0, 200)); } });
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = ++nid; const t = setTimeout(() => { pending.delete(id); rej(new Error('cdp timeout ' + method)); }, 30000); pending.set(id, { res: (v) => { clearTimeout(t); res(v); }, rej: (e) => { clearTimeout(t); rej(e); } }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
let sessionId = null;
const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
for (const d of ['Runtime', 'Page', 'Network']) await cdp(d + '.enable');
await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
const url = origin + '/?' + q; console.log('navigate', url);
await cdp('Page.navigate', { url });
for (let i = 0; i < 20; i++) {
  await sleep(2000);
  try {
    const r = await cdp('Runtime.evaluate', { expression: `(()=>{const g=window.__GAME_UI__; if(!g) return {no:(document.body&&document.body.innerText||'').slice(0,200), rdy:document.readyState}; const s=g.state; return {ready:s.ready,booting:s.booting,frame:s.frame,renders:s.renders,error:s.error,loadMs:s.loadMs,rows:s.rows.length,apLoading:s.apLoading,apLoadedMeta:s.apLoadedMeta,dmgMode:!!s.dmgMode};})()`, returnByValue: true });
    console.log(i, JSON.stringify(r.result?.value ?? r));
  } catch (e) { console.log(i, 'ERR', e.message); }
}
try { chrome.kill(); } catch (_) {}
process.exit(0);
