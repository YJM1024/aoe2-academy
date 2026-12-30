#!/usr/bin/env node
// R34 color2opt micro-benchmark #3: lightmap sampling 2D vs GL bilinear (find offset/boundary difference).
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
const prof = fs.mkdtempSync(path.join(TMP, 'prof3-'));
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
  const out = await js(`(async () => {
    const W = 360, H = 360;
    const L = document.createElement('canvas'); L.width = W; L.height = H; const lc = L.getContext('2d'); const li = lc.createImageData(W, H);
    let seed = 12345; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    for (let i = 0; i < li.data.length; i += 4) { li.data[i] = Math.round(180 + rnd() * 40); li.data[i + 1] = Math.round(120 + rnd() * 60); li.data[i + 2] = Math.round(100 + rnd() * 80); li.data[i + 3] = 255; }
    lc.putImageData(li, 0, 0);
    const pK = 44, cx = 960, cy = 540, camU = 60, camV = 30;
    const a = pK / 3, c2 = pK / 3, b = -pK / 6, d2 = pK / 6, e = cx - camU * pK, f = cy - camV * pK;
    // 2D sampling of the lightmap alone over black
    const R = document.createElement('canvas'); R.width = 1920; R.height = 1080; const rc = R.getContext('2d');
    rc.fillStyle = '#000'; rc.fillRect(0, 0, 1920, 1080);
    rc.imageSmoothingEnabled = true; rc.setTransform(a, b, c2, d2, e, f); rc.drawImage(L, 0, 0);
    const r2d = rc.getImageData(0, 0, 1920, 1080).data;
    // GL: just sample lightmap with same normalized mapping
    const G = document.createElement('canvas'); G.width = 1920; G.height = 1080; const gl = G.getContext('webgl2', { alpha: false, antialias: false });
    const VERT = '#version 300 es\\n void main(){ vec2 p = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2)); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }';
    const FR = '#version 300 es\\n precision highp float; uniform sampler2D uLight; uniform int uH; uniform float uOW; uniform float uOH; uniform vec2 uE; uniform vec2 uAC; uniform vec2 uBD; uniform float uDet; out vec4 o; void main(){ vec2 q = vec2(gl_FragCoord.x - uE.x, (float(uH) - gl_FragCoord.y) - uE.y); float px = (uBD.y * q.x - uAC.y * q.y) / uDet; float py = (-uBD.x * q.x + uAC.x * q.y) / uDet; if (px < 0.0 || px > uOW || py < 0.0 || py > uOH) { o = vec4(0.0,0.0,0.0,1.0); return; } o = vec4(texture(uLight, vec2(px / uOW, py / uOH)).rgb, 1.0); }';
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FR)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, L);
    gl.useProgram(p); gl.viewport(0, 0, 1920, 1080); gl.uniform1i(gl.getUniformLocation(p, 'uLight'), 0); gl.uniform1i(gl.getUniformLocation(p, 'uH'), 1080); gl.uniform1f(gl.getUniformLocation(p, 'uOW'), 360); gl.uniform1f(gl.getUniformLocation(p, 'uOH'), 360);
    gl.uniform2f(gl.getUniformLocation(p, 'uE'), e, f); gl.uniform2f(gl.getUniformLocation(p, 'uAC'), a, c2); gl.uniform2f(gl.getUniformLocation(p, 'uBD'), b, d2); gl.uniform1f(gl.getUniformLocation(p, 'uDet'), a * d2 - b * c2);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    const T = document.createElement('canvas'); T.width = 1920; T.height = 1080; const tc = T.getContext('2d'); tc.drawImage(G, 0, 0); const rgl = tc.getImageData(0, 0, 1920, 1080).data;
    let max = 0, sum = 0, n = 0, hist = {}; const worst = [];
    for (let i = 0; i < r2d.length; i += 4) for (let k = 0; k < 3; k++) { const df = Math.abs(r2d[i + k] - rgl[i + k]); if (df > max) max = df; sum += df; n++; if (df) hist[df] = (hist[df] || 0) + 1; if (df >= 8 && worst.length < 30) worst.push([(i / 4) % 1920, Math.floor(i / 4 / 1920), k, r2d[i + k], rgl[i + k]]); }
    // also inspect where light covers: pixel bounds
    let minx = 1e9, maxx = -1, miny = 1e9, maxy = -1; for (let y = 0; y < 1080; y++) for (let x = 0; x < 1920; x++) { const i = (y * 1920 + x) * 4; if (r2d[i] + r2d[i + 1] + r2d[i + 2] > 0) { if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y; } }
    // specific row sample
    const row = 40; const xs = [400, 500, 638, 639, 640, 641, 800, 1000]; const samples = xs.map((x) => { const i = (row * 1920 + x) * 4; return [x, r2d[i], rgl[i], r2d[i + 1], rgl[i + 1]]; });
    return { max, mean: +(sum / n).toFixed(4), hist, worst, bounds: [minx, maxx, miny, maxy], samples };
  })()`);
  console.log(JSON.stringify(out, null, 1));
  fs.writeFileSync(path.join(ROOT, 'results', 'micro3.json'), JSON.stringify(out, null, 1));
} catch (e) { console.error('MICRO3 ERROR', e.stack || e); process.exitCode = 1; }
finally { try { await send('Browser.close').catch(() => {}); } catch (_) {} try { ws && ws.close(); } catch (_) {} await sleep(500); try { chrome.kill('SIGKILL'); } catch (_) {} await sleep(300); fs.rmSync(prof, { recursive: true, force: true }); }
