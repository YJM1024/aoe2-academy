#!/usr/bin/env node
// R34 color2opt micro-benchmark: cost of GPU passes on this Chrome/headless setup (isolated profile, no server).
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
const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const ITERS = Number(arg('iters', '20'));

const prof = fs.mkdtempSync(path.join(TMP, 'prof-'));
const args = ['--headless=new', '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--window-size=1920,1080', '--force-device-scale-factor=1', '--remote-debugging-port=0', '--user-data-dir=' + prof, 'about:blank'];
const chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'ignore'] });
let ws = null, nextId = 1; const pending = new Map();
const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
let sessionId = null;
const js = async (expression) => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }, sessionId); if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
try {
  const devFile = path.join(prof, 'DevToolsActivePort');
  let dev = null; for (let i = 0; i < 150 && !dev; i++) { await sleep(100); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
  if (!dev) throw new Error('no DevToolsActivePort');
  ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`); await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id) { const p = pending.get(m.id); if (!p) return; pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  sessionId = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  await send('Runtime.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, sessionId);
  await send('Page.enable', {}, sessionId);
  await send('Page.navigate', { url: 'data:text/html,<html><body style="margin:0"><canvas id="a" width="1920" height="1080" style="position:absolute;left:0;top:0"></canvas><canvas id="g" width="1920" height="1080" style="position:absolute;left:0;top:0;display:none"></canvas></body></html>' }, sessionId);
  await sleep(800);
  const out = await js(`(async () => {
    const ITERS = ${ITERS};
    const A = document.getElementById('a'), c = A.getContext('2d');
    // fill A with something non-trivial (gradient + rects + text)
    const gr = c.createLinearGradient(0, 0, 1920, 1080); gr.addColorStop(0, '#325'); gr.addColorStop(1, '#a73');
    c.fillStyle = gr; c.fillRect(0, 0, 1920, 1080);
    for (let i = 0; i < 400; i++) { c.fillStyle = 'rgba(' + (i * 37 % 255) + ',' + (i * 91 % 255) + ',' + (i * 53 % 255) + ',0.7)'; c.fillRect((i * 97) % 1900, (i * 53) % 1050, 40, 30); }
    c.drawImage(A, 0, 0);
    const G = document.getElementById('g');
    const gl = G.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
    if (!gl) return { err: 'no webgl2' };
    const info = { renderer: gl.getParameter(gl.RENDERER), vendor: gl.getParameter(gl.VENDOR), version: gl.getParameter(gl.VERSION) };
    const vs = '#version 300 es\\n in vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }';
    const fs1 = '#version 300 es\\n precision highp float; uniform sampler2D t; out vec4 o; void main(){ o = texelFetch(t, ivec2(gl_FragCoord.xy), 0); }';
    const fs2 = '#version 300 es\\n precision highp float; uniform sampler2D t; uniform sampler2D lm; out vec4 o; void main(){ vec4 s = texelFetch(t, ivec2(gl_FragCoord.xy), 0); vec2 uv = gl_FragCoord.xy / vec2(1920.,1080.); vec3 l = texture(lm, uv).rgb; o = vec4(s.rgb * l, 1.0); }';
    const fs3 = '#version 300 es\\n precision highp float; uniform sampler2D t; out vec4 o; void main(){ vec4 s = texelFetch(t, ivec2(gl_FragCoord.xy), 0); vec3 r = s.rgb; float l = dot(r, vec3(0.2126,0.7152,0.0722)); r = 0.99*(r-l)+l; r = 1.01*(r-0.5)+0.5; r = r*0.95; r = clamp(r,0.,1.); o = vec4(floor(r*255.+0.5)/255., 1.0); }';
    function mk(fs) { const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }; const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; }
    const progs = { copy: mk(fs1), mul: mk(fs2), grade: mk(fs3) };
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
    const vb = gl.getAttribLocation(progs.copy, 'p'); gl.enableVertexAttribArray(vb); gl.vertexAttribPointer(vb, 2, gl.FLOAT, false, 0, 0);
    const worldTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    // lightmap 360x360
    const L = document.createElement('canvas'); L.width = 360; L.height = 360; const lc = L.getContext('2d'); const li = lc.createImageData(360, 360); for (let i = 0; i < li.data.length; i += 4) { const v = 128 + ((i / 4) % 360); li.data[i] = 255; li.data[i + 1] = 220; li.data[i + 2] = 180 + (v % 30); li.data[i + 3] = 255; } lc.putImageData(li, 0, 0);
    const lightTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, lightTex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, L);
    const st = (a) => { const s = [...a].sort((x, y) => x - y); return { n: a.length, min: +s[0].toFixed(2), p50: +s[Math.floor(a.length * 0.5)].toFixed(2), p90: +s[Math.floor(a.length * 0.9)].toFixed(2), max: +s[s.length - 1].toFixed(2), mean: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) }; };
    const res = { info, steps: {} };
    const rec = (k, v) => { (res.steps[k] = res.steps[k] || []).push(v); };
    function upload() { gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, A); }
    function draw(prog) { gl.useProgram(prog); gl.viewport(0, 0, 1920, 1080); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.uniform1i(gl.getUniformLocation(prog, 't'), 0); if (gl.getUniformLocation(prog, 'lm')) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, lightTex); gl.uniform1i(gl.getUniformLocation(prog, 'lm'), 1); } gl.drawArrays(gl.TRIANGLES, 0, 3); }
    // warmup
    for (let i = 0; i < 3; i++) { upload(); draw(progs.copy); c.drawImage(G, 0, 0); gl.finish(); }
    for (let i = 0; i < ITERS; i++) {
      let t0 = performance.now(); upload(); gl.finish(); rec('upload', performance.now() - t0);
      t0 = performance.now(); draw(progs.copy); gl.finish(); rec('drawCopy+finish', performance.now() - t0);
      t0 = performance.now(); draw(progs.mul); gl.finish(); rec('drawMul+finish', performance.now() - t0);
      t0 = performance.now(); draw(progs.grade); gl.finish(); rec('drawGrade+finish', performance.now() - t0);
      t0 = performance.now(); c.drawImage(G, 0, 0); rec('canvas.drawImage(glCanvas)', performance.now() - t0);
      t0 = performance.now(); c.getImageData(0, 0, 1, 1); rec('getImageData(1px sync)', performance.now() - t0);
    }
    // full composite sequence: upload -> mul -> drawImage back; upload -> grade -> drawImage back
    for (let i = 0; i < ITERS; i++) {
      let t0 = performance.now(); upload(); draw(progs.mul); gl.finish(); c.drawImage(G, 0, 0); rec('full-mul-pass', performance.now() - t0);
      t0 = performance.now(); upload(); draw(progs.grade); gl.finish(); c.drawImage(G, 0, 0); rec('full-grade-pass', performance.now() - t0);
    }
    // 2D reference ops
    for (let i = 0; i < ITERS; i++) {
      let t0 = performance.now(); c.save(); c.globalCompositeOperation = 'multiply'; c.imageSmoothingEnabled = true; c.setTransform(16, -8, 16, 8, 300, 200); c.drawImage(L, 0, 0); c.restore(); t0 = performance.now() - t0; rec('2d-multiply-drawImage', t0);
      t0 = performance.now(); const im = c.getImageData(0, 0, 1920, 1080); rec('2d-getImageData', performance.now() - t0);
      t0 = performance.now(); const d = im.data; for (let k = 0; k < d.length; k += 4) { d[k] = d[k] * 0.9; } rec('js-loop-1op', performance.now() - t0);
      t0 = performance.now(); c.putImageData(im, 0, 0); rec('2d-putImageData', performance.now() - t0);
    }
    res.stats = {}; for (const k of Object.keys(res.steps)) res.stats[k] = st(res.steps[k]);
    return res;
  })()`);
  console.log(JSON.stringify(out, null, 1));
  fs.writeFileSync(path.join(ROOT, 'results', 'micro-' + arg('label', 'run') + '.json'), JSON.stringify(out, null, 1));
} catch (e) {
  console.error('MICRO ERROR', e.stack || e); process.exitCode = 1;
} finally {
  try { await send('Browser.close').catch(() => {}); } catch (_) {}
  try { ws && ws.close(); } catch (_) {}
  await sleep(500);
  try { chrome.kill('SIGKILL'); } catch (_) {}
  await sleep(300);
  fs.rmSync(prof, { recursive: true, force: true });
}
