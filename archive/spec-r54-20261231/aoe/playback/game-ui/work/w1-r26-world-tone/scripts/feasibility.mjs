#!/usr/bin/env node
// R26-B feasibility probe: does Chrome apply ctx.filter='url(#svgToneFilter)' (feComponentTransfer table) to drawImage,
// how many pixels are exact, and what does a self-drawImage cost (headless, --disable-gpu by default, --gpu for control)?
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const TMP = path.join(DIR, 'tmp-feas'); fs.mkdirSync(TMP, { recursive: true });
for (const k of ['http_proxy','HTTP_PROXY','https_proxy','HTTPS_PROXY','all_proxy','ALL_PROXY','NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = '127.0.0.1,localhost';
const GPU = process.argv.includes('--gpu');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RUN = new Date().toISOString().replace(/[:.]/g, '-');
const profile = path.join(TMP, 'p-' + RUN); fs.mkdirSync(profile, { recursive: true });
const args = ['--headless=new', ...(GPU ? [] : ['--disable-gpu']), '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'];
const chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'pipe'] }); chrome.stderr.on('data', () => {});
let ws, nextId = 1; const pending = new Map(); let sessionId = null;
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej, method }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const js = async (expression) => { const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };
try {
  const devFile = path.join(profile, 'DevToolsActivePort');
  let dev = null; for (let i = 0; i < 100 && !dev; i++) { if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } if (!dev) await sleep(150); }
  ws = new WebSocket('ws://127.0.0.1:' + dev.port + dev.path); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.method + ': ' + m.error.message)) : p.res(m.result); } });
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
  sessionId = (await cdp('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  for (const d of ['Runtime', 'Page']) await cdp(d + '.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const res = await js(`(async () => {
    const out = {};
    const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    // LUT tables: simple non-linear test curve
    const T = (x) => Math.min(255, Math.round(x < 11 ? x : (x * 1.1 + 3)));
    const tbl = []; for (let i = 0; i < 256; i++) tbl.push(T(i));
    const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute;left:0;top:0"><defs><filter id="tf" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%"><feComponentTransfer><feFuncR type="table" tableValues="' + tbl.map(v => (v/255).toFixed(6)).join(' ') + '"/><feFuncG type="table" tableValues="' + tbl.map(v => (v/255).toFixed(6)).join(' ') + '"/><feFuncB type="table" tableValues="' + tbl.map(v => (v/255).toFixed(6)).join(' ') + '"/></feComponentTransfer></filter></defs></svg>';
    document.body.innerHTML = svg;
    out.hasFilterEl = !!document.getElementById('tf');
    const cv = mk(1920, 1080); document.body.appendChild(cv);
    cv.style.position = 'absolute'; cv.style.left = '0'; cv.style.top = '0';
    const ctx = cv.getContext('2d');
    // deterministic pseudo-random image
    let s = 12345; const rnd = () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
    const img = ctx.createImageData(1920, 1080); const d = img.data;
    for (let i = 0; i < d.length; i += 4) { d[i] = Math.floor(rnd() * 256); d[i+1] = Math.floor(rnd() * 256); d[i+2] = Math.floor(rnd() * 256); d[i+3] = 255; }
    ctx.putImageData(img, 0, 0);
    out.origProbe = [d[0], d[1], d[2]];
    // expected
    const exp = new Uint8Array(1920 * 1080 * 3); let k = 0;
    for (let i = 0; i < d.length; i += 4) { exp[k++] = T(d[i]); exp[k++] = T(d[i+1]); exp[k++] = T(d[i+2]); }
    // ctx.filter self-draw
    ctx.save(); ctx.filter = 'url(#tf)'; out.filterApplied = ctx.filter; ctx.drawImage(cv, 0, 0); ctx.restore();
    let got = ctx.getImageData(0, 0, 1920, 1080).data;
    let eq = 0, diff = 0, maxd = 0, alpha0 = 0; for (let i = 0, j = 0; i < got.length; i += 4) { for (let ch = 0; ch < 3; ch++) { const dd = Math.abs(got[i+ch] - exp[j++]); if (dd === 0) eq++; else { diff++; if (dd > maxd) maxd = dd; } } if (got[i+3] === 0) alpha0++; }
    out.ctxFilter = { eq, diff, maxd, alpha0, sampleGot: [got[0], got[1], got[2]], sampleExp: [exp[0], exp[1], exp[2]] };
    // timing: 12 self-draws in rAF-ish loop, no readback between
    const times = [];
    for (let r = 0; r < 12; r++) { const t0 = performance.now(); ctx.save(); ctx.filter = 'url(#tf)'; ctx.drawImage(cv, 0, 0); ctx.restore(); times.push(performance.now() - t0); }
    out.ctxFilterTimes = times;
    // plain drawImage self (no filter) timing
    const times0 = []; for (let r = 0; r < 12; r++) { const t0 = performance.now(); ctx.drawImage(cv, 0, 0); times0.push(performance.now() - t0); }
    out.plainTimes = times0;
    // readback sanity after timings
    // CSS filter variant: restore image then set cv.style.filter
    ctx.putImageData(img, 0, 0);
    cv.style.filter = 'url(#tf)';
    await new Promise(r => setTimeout(r, 300));
    out.cssFilterSet = getComputedStyle(cv).filter;
    window.__CV__ = cv;
    return out;
  })()`);
  console.log(JSON.stringify({ gpu: GPU, ...res }, null, 1));
  // screenshot to test CSS filter path
  const shot = await cdp('Page.captureScreenshot', { format: 'png', fromSurface: true });
  fs.writeFileSync(path.join(DIR, GPU ? 'feas-css-gpu.png' : 'feas-css-nogpu.png'), Buffer.from(shot.data, 'base64'));
  await cdp('Browser.close');
} catch (e) { console.error('FEAS ERROR', e.stack || e); try { chrome.kill(); } catch (_) {} process.exit(1); }
process.exit(0);
