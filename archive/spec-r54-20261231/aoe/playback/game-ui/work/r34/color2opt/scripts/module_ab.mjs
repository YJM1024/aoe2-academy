#!/usr/bin/env node
// R34 color2opt: module-level A/B: old colorlight.js (r33) vs candidate (GL and forced-2D) on identical synthetic canvas + real lightmap.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const k of ['http_proxy', 'HTTP_PROXY', 'https_proxy', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY', 'NODE_USE_ENV_PROXY']) delete process.env[k];
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, '..');
const TMP = path.join(ROOT, 'tmp', 'micro'); fs.mkdirSync(TMP, { recursive: true });
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const OLD = fs.readFileSync(path.join(ROOT, 'scripts', 'colorlight.orig.js'), 'utf8');
const NEW = fs.readFileSync(path.join(ROOT, 'snap', 'colorlight.js'), 'utf8');
const prof = fs.mkdtempSync(path.join(TMP, 'prof-m-'));
const args = ['--headless=new', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + prof, 'about:blank'];
const chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'ignore'] });
let ws = null, nextId = 1; const pending = new Map();
const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
let sessionId = null;
const js = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }, sessionId); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
try {
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null; for (let i = 0; i < 150 && !dev; i++) { await sleep(100); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  sessionId = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  await send('Runtime.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, sessionId);
  await send('Page.enable', {}, sessionId);
  await send('Page.navigate', { url: 'data:text/html,<html><body style="margin:0"></body></html>' }, sessionId);
  await sleep(800);
  const oldB64 = Buffer.from(OLD, 'utf8').toString('base64');
  const newB64 = Buffer.from(NEW, 'utf8').toString('base64');
  const out = await js(`(async () => {
    const dec = (b64) => { const bin = atob(b64); const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return new TextDecoder().decode(u); };
    const loadMod = (src) => { const w = {}; new Function('window', src)(w); return { R33_LIGHT: w.R33_LIGHT }; };
    // NB: module pattern: root.R33_LIGHT = api with root=window (root arg is the global we pass). We pass a fake window object.
    const OLD_SRC = dec('${oldB64}'); const NEW_SRC = dec('${newB64}');
    const W = 120, H = 120;
    // synthetic elevation/shape with variation
    let seed = 987; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    const elev = new Array(W * H); const shape = new Array(W * H);
    for (let i = 0; i < W * H; i++) { elev[i] = Math.floor(rnd() * 9); shape[i] = Math.floor(rnd() * 17); }
    const modO = loadMod(OLD_SRC), modN = loadMod(NEW_SRC);
    const Lold = modO.R33_LIGHT || modO.root && modO.root.R33_LIGHT; const Lnew = modN.R33_LIGHT;
    function mkCanvas() { const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; return c; }
    function paint(c) { const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 1920, 1080); gr.addColorStop(0, '#325'); gr.addColorStop(1, '#a73'); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); for (let i = 0; i < 500; i++) { g.fillStyle = 'rgba(' + (i * 37 % 255) + ',' + (i * 91 % 255) + ',' + (i * 53 % 255) + ',0.7)'; g.fillRect((i * 97) % 1900, (i * 53) % 1050, 40, 30); } }
    const pK = 44, cx = 960, cy = 540, camU = 60, camV = 30;
    const a0 = pK / 3, c0 = pK / 3, b0 = -pK / 6, d0 = pK / 6, e0 = cx - camU * pK, f0 = cy - camV * pK; const det = a0 * d0 - b0 * c0;
    const el = { W, H, elev, shape, camU, camV, pK, cx, cy, key: { id: 'ab' } };
    // 1) apply only
    const a1 = mkCanvas(), a2 = mkCanvas(); paint(a1); paint(a2);
    const ro = Lold.apply(a1.getContext('2d'), el); const rn = Lnew.apply(a2.getContext('2d'), el);
    const s1 = a1.getContext('2d').getImageData(0, 0, 1920, 1080).data, s2 = a2.getContext('2d').getImageData(0, 0, 1920, 1080).data; const i1 = s1, i2 = s2;
    const cmp = (A, B) => { let mx = 0, sum = 0, n = 0, cnt = 0; const hist = {}; for (let i = 0; i < A.length; i += 4) for (let k = 0; k < 3; k++) { const df = Math.abs(A[i + k] - B[i + k]); if (df > mx) mx = df; sum += df; n++; if (df) { cnt++; hist[df] = (hist[df] || 0) + 1; } } return { max: mx, mean: +(sum / n).toFixed(5), diff: cnt, hist }; };
    const applyCmp = cmp(i1, i2);
    const wp = []; for (let i = 0; i < i1.length - 4 && wp.length < 12; i += 4) { const d0 = Math.abs(i1[i] - i2[i]); if (d0 > 20) { const x = (i / 4) % 1920, y = Math.floor(i / 4 / 1920); wp.push({ x, y, old: [i1[i], i1[i + 1], i1[i + 2]], gl: [i2[i], i2[i + 1], i2[i + 2]], painted: [600, 500, 400] }); } }
    applyCmp.worst = wp;
    // per-band stats of diff
    const bandD = []; for (let yb = 0; yb < 1080; yb += 90) { let mx = 0, s = 0, n = 0; for (let y = yb; y < yb + 90; y++) for (let x = 0; x < 1920; x++) { const i = (y * 1920 + x) * 4; for (let k = 0; k < 3; k++) { const d = Math.abs(i1[i + k] - i2[i + k]); if (d > mx) mx = d; s += d; n++; } } bandD.push([yb, mx, +(s / n).toFixed(2)]); } applyCmp.bands = bandD;
    // 2) applyPost on identical copies of old-applied canvas
    const b1 = mkCanvas(), b2 = mkCanvas(); b1.getContext('2d').drawImage(a1, 0, 0); b2.getContext('2d').drawImage(a1, 0, 0);
    Lold.applyPost(b1.getContext('2d'), { W: 1920, H: 1080 }); Lnew.applyPost(b2.getContext('2d'), { W: 1920, H: 1080 });
    const j1 = b1.getContext('2d').getImageData(0, 0, 1920, 1080).data, j2 = b2.getContext('2d').getImageData(0, 0, 1920, 1080).data;
    const postCmp = cmp(j1, j2);
    // 3) new forced 2D
    Lnew._force2D = true;
    const a3 = mkCanvas(); paint(a3); Lnew.apply(a3.getContext('2d'), el); const i3 = a3.getContext('2d').getImageData(0, 0, 1920, 1080).data;
    const apply2dCmp = cmp(i1, i3);
    const b3 = mkCanvas(); b3.getContext('2d').drawImage(a1, 0, 0); Lnew.applyPost(b3.getContext('2d'), { W: 1920, H: 1080 }); const j3 = b3.getContext('2d').getImageData(0, 0, 1920, 1080).data;
    const post2dCmp = cmp(j1, j3);
    // probe: bilinear sample of new lm at given screen pixels vs old computed value
    const C = Lnew.apply.cache; const lm = C.lm; const rgba = C.rgba; const OW = lm.OW, OH = lm.OH;
    const probe = [];
    for (const [sx, sy] of [[242, 0], [960, 540], [100, 500], [1500, 800], [300, 300], [700, 200]]) {
      const qx = sx + 0.5 - e0, qy = sy + 0.5 - f0; const px = (d0 * qx - c0 * qy) / det, py = (-b0 * qx + a0 * qy) / det;
      let lr = 0, lg = 0, lb = 0;
      if (px >= 0 && py >= 0 && px < OW && py < OH) { const ix = Math.min(OW - 2, Math.max(0, Math.floor(px - 0.5))), iy = Math.min(OH - 2, Math.max(0, Math.floor(py - 0.5))); const fx = Math.min(1, Math.max(0, px - 0.5 - ix)), fy = Math.min(1, Math.max(0, py - 0.5 - iy)); for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) { const w = (dx ? fx : 1 - fx) * (dy ? fy : 1 - fy); const j = ((iy + dy) * OW + ix + dx) * 4; lr += rgba[j] * w; lg += rgba[j + 1] * w; lb += rgba[j + 2] * w; } }
      probe.push({ sx, sy, px: +px.toFixed(2), py: +py.toFixed(2), lm: [Math.round(lr), Math.round(lg), Math.round(lb)] });
    }
    return { applyCmp, postCmp, apply2dCmp, post2dCmp, ro, rn, state: Lnew._state(), probe };
  })()`);
  console.log(JSON.stringify({probe:out.probe,applyMax:out.applyCmp.max, applyMean:out.applyCmp.mean, applyDiff:out.applyCmp.diff, bands:out.applyCmp.bands, worst:out.applyCmp.worst, postMax:out.postCmp.max, postDiff:out.postCmp.diff, apply2d:out.apply2dCmp.max, post2d:out.post2dCmp.max, state:out.state}));
  fs.writeFileSync(path.join(ROOT, 'results', 'module-ab.json'), JSON.stringify(out, null, 1));
} catch (e) { console.error('MODAB ERROR', e.stack || e); process.exitCode = 1; }
finally { try { await send('Browser.close').catch(() => {}); } catch (_) {} try { ws && ws.close(); } catch (_) {} await sleep(500); try { chrome.kill('SIGKILL'); } catch (_) {} await sleep(300); fs.rmSync(prof, { recursive: true, force: true }); }
