#!/usr/bin/env node
// Step-wise probe (each step a separate evaluate, logged immediately) to see where ctx.filter = url(#svg) hangs.
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const TMP = path.join(DIR, 'tmp-feas2'); fs.mkdirSync(TMP, { recursive: true });
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = '127.0.0.1,localhost';
const GPU = process.argv.includes('--gpu');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const profile = path.join(TMP, 'p-' + RUN); fs.mkdirSync(profile, { recursive: true });
const chrome = spawn(CHROME, ['--headless=new', ...(GPU ? [] : ['--disable-gpu']), '--hide-scrollbars', '--mute-audio', '--no-first-run', '--disable-extensions', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] }); chrome.stderr.on('data', () => {});
let ws, nextId = 1; const pending = new Map(); let sessionId = null;
const cdp = (method, params = {}, timeout = 30000) => new Promise((res, rej) => { const id = nextId++; const tm = setTimeout(() => rej(new Error('cdp timeout ' + method)), timeout); pending.set(id, { res: (v) => { clearTimeout(tm); res(v); }, rej: (e) => { clearTimeout(tm); rej(e); }, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression, timeout) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout: timeout || 20000 }, (timeout || 20000) + 5000); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
const log = (...a) => console.log(new Date().toISOString().slice(11, 23), ...a);
try {
  const devFile = path.join(profile, 'DevToolsActivePort'); let dev = null;
  for (let i = 0; i < 100 && !dev; i++) { if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } if (!dev) await sleep(150); }
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  log('setup canvas');
  log('A', await js(`(() => { const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; document.body.appendChild(c); window.__C = c; window.__CTX = c.getContext('2d'); return 'ok'; })()`));
  log('B fill', await js(`(() => { const ctx = window.__CTX; const img = ctx.createImageData(1920, 1080); const d = img.data; let s = 1; for (let i = 0; i < d.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; d[i] = (s >> 8) & 255; s = (s * 1103515245 + 12345) & 0x7fffffff; d[i+1] = (s >> 8) & 255; s = (s * 1103515245 + 12345) & 0x7fffffff; d[i+2] = (s >> 8) & 255; d[i+3] = 255; } ctx.putImageData(img, 0, 0); window.__IMG = img; const px = ctx.getImageData(0,0,4,1).data; return [...px]; })()`));
  log('C svg', await js(`(() => { const tbl = []; for (let i = 0; i < 256; i++) tbl.push((Math.min(255, Math.round(i < 11 ? i : i * 1.1 + 3)) / 255).toFixed(6)); const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute;left:0;top:0"><defs><filter id="tf" color-interpolation-filters="sRGB"><feComponentTransfer><feFuncR type="table" tableValues="' + tbl.join(' ') + '"/><feFuncG type="table" tableValues="' + tbl.join(' ') + '"/><feFuncB type="table" tableValues="' + tbl.join(' ') + '"/></feComponentTransfer></filter></defs></svg>'; document.body.insertAdjacentHTML('beforeend', svg); return !!document.getElementById('tf'); })()`));
  log('D filter small 64x64 test', await js(`(() => { const c = document.createElement('canvas'); c.width = 64; c.height = 64; document.body.appendChild(c); const x = c.getContext('2d'); x.fillStyle = 'rgb(100,150,200)'; x.fillRect(0,0,64,64); const before = [...x.getImageData(0,0,1,1).data]; x.save(); x.filter = 'url(#tf)'; const fstr = x.filter; x.drawImage(c, 0, 0); x.restore(); const after = [...x.getImageData(0,0,1,1).data]; return {before, after, fstr}; })()`, 15000));
  log('E self-draw 1920x1080', await js(`(() => { const ctx = window.__CTX; const t0 = performance.now(); ctx.save(); ctx.filter = 'url(#tf)'; ctx.drawImage(window.__C, 0, 0); ctx.restore(); return {setMs: performance.now() - t0, filter: ctx.filter}; })()`, 15000));
  log('F readback', await js(`(() => { const d = window.__CTX.getImageData(0, 0, 1920, 1080).data; const o = window.__IMG.data; const T = (x) => Math.min(255, Math.round(x < 11 ? x : x * 1.1 + 3)); let eq = 0, ne = 0, maxd = 0, a0 = 0; for (let i = 0; i < d.length; i += 4) { for (let ch = 0; ch < 3; ch++) { const dd = Math.abs(d[i+ch] - T(o[i+ch])); if (dd === 0) eq++; else { ne++; if (dd > maxd) maxd = dd; } } if (d[i+3] === 0) a0++; } return {eq, ne, maxd, a0, first: [d[0], d[1], d[2]], exp: [T(o[0]), T(o[1]), T(o[2])]}; })()`, 20000));
  log('G timing 6 filtered self-draws', await js(`(() => { const ctx = window.__CTX, c = window.__C, ts = []; for (let i = 0; i < 6; i++) { const t0 = performance.now(); ctx.save(); ctx.filter = 'url(#tf)'; ctx.drawImage(c, 0, 0); ctx.restore(); ts.push(Math.round((performance.now() - t0) * 100) / 100); } return ts; })()`, 30000));
  log('H timing 6 plain self-draws', await js(`(() => { const ctx = window.__CTX, c = window.__C, ts = []; for (let i = 0; i < 6; i++) { const t0 = performance.now(); ctx.drawImage(c, 0, 0); ts.push(Math.round((performance.now() - t0) * 100) / 100); } return ts; })()`, 30000));
  log('I css filter', await js(`(() => { const ctx = window.__CTX; ctx.putImageData(window.__IMG, 0, 0); window.__C.style.filter = 'url(#tf)'; return getComputedStyle(window.__C).filter; })()`, 15000));
  await sleep(300);
  const shot = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true }, 30000);
  fs.writeFileSync(path.join(DIR, GPU ? 'feas-css-gpu.png' : 'feas-css-nogpu.png'), Buffer.from(shot.data, 'base64'));
  log('screenshot done');
  await cdp('Browser.close', {}, 5000);
} catch (e) { console.error('FEAS ERROR', e.stack || e); }
process.exit(0);
