#!/usr/bin/env node
// R34 color2opt micro-benchmark #2: upload variants (flip off, texSubImage2D), GL bilinear vs 2D multiply fidelity, full GL round-trip.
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
const prof = fs.mkdtempSync(path.join(TMP, 'prof2-'));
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
  await send('Page.navigate', { url: 'data:text/html,<html><body style="margin:0"><canvas id="a" width="1920" height="1080" style="position:absolute;left:0;top:0"></canvas></body></html>' }, sessionId);
  await sleep(800);
  const out = await js(`(async () => {
    const ITERS = ${ITERS};
    const A = document.getElementById('a'), c = A.getContext('2d');
    const gr = c.createLinearGradient(0, 0, 1920, 1080); gr.addColorStop(0, '#325'); gr.addColorStop(1, '#a73');
    c.fillStyle = gr; c.fillRect(0, 0, 1920, 1080);
    for (let i = 0; i < 400; i++) { c.fillStyle = 'rgba(' + (i * 37 % 255) + ',' + (i * 91 % 255) + ',' + (i * 53 % 255) + ',0.7)'; c.fillRect((i * 97) % 1900, (i * 53) % 1050, 40, 30); }
    // G: gl canvas hidden, alpha false
    const G = document.createElement('canvas'); G.width = 1920; G.height = 1080;
    const gl = G.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
    if (!gl) return { err: 'no webgl2' };
    const vs = '#version 300 es\\n in vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }';
    // world sampled from texture (not flipped): texel y index = H-1-floor(fragCoord.y)
    const fsMul = '#version 300 es\\n precision highp float; uniform sampler2D t; uniform sampler2D lm; uniform int W; uniform int H; uniform float OW; uniform float OH; uniform vec2 e; uniform vec2 ac; uniform vec2 bd; uniform float det; out vec4 o; void main(){ ivec2 ip = ivec2(gl_FragCoord.xy); vec4 s = texelFetch(t, ivec2(ip.x, H - 1 - ip.y), 0); vec2 q = gl_FragCoord.xy - e; float px = (bd.y * q.x - ac.y * q.y) / det; float py = (-bd.x * q.x + ac.x * q.y) / det; if (px < 0.0 || px > OW || py < 0.0 || py > OH) { o = s; return; } vec3 l = texture(lm, vec2(px / OW, py / OH)).rgb; o = vec4(s.rgb * l, s.a); }';
    const fsGrade = '#version 300 es\\n precision highp float; uniform sampler2D t; uniform int H; out vec4 o; void main(){ ivec2 ip = ivec2(gl_FragCoord.xy); vec4 s = texelFetch(t, ivec2(ip.x, H - 1 - ip.y), 0); if (s.a == 0.0) { o = s; return; } float r = s.r, g = s.g, b = s.b; float luma = 0.2126 * r + 0.7152 * g + 0.0722 * b; r = 0.99 * (r - luma) + luma; g = 0.99 * (g - luma) + luma; b = 0.99 * (b - luma) + luma; r = 1.01 * (r - 0.5) + 0.5; g = 1.01 * (g - 0.5) + 0.5; b = 1.01 * (b - 0.5) + 0.5; r = r * 0.95; g = g * 0.95; b = b * 0.95; r = clamp(r, 0.0, 1.0); g = clamp(g, 0.0, 1.0); b = clamp(b, 0.0, 1.0); o = vec4(floor(r * 255.0 + 0.5) / 255.0, floor(g * 255.0 + 0.5) / 255.0, floor(b * 255.0 + 0.5) / 255.0, 1.0); }';
    function mk(fs) { const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }; const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; }
    const progMul = mk(fsMul), progGrade = mk(fsGrade);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const worldTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    // lightmap: 360x360 RGBA image
    const L = document.createElement('canvas'); L.width = 360; L.height = 360; const lc = L.getContext('2d'); const li = lc.createImageData(360, 360); let seed = 12345; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    for (let i = 0; i < li.data.length; i += 4) { li.data[i] = Math.round(180 + rnd() * 40); li.data[i + 1] = Math.round(120 + rnd() * 60); li.data[i + 2] = Math.round(100 + rnd() * 80); li.data[i + 3] = 255; } lc.putImageData(li, 0, 0);
    const lightTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, lightTex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, L);
    const st = (a) => { const s = [...a].sort((x, y) => x - y); return { n: a.length, p50: +s[Math.floor(a.length * 0.5)].toFixed(2), p90: +s[Math.floor(a.length * 0.9)].toFixed(2), max: +s[s.length - 1].toFixed(2), mean: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2) }; };
    const res = { steps: {} };
    const rec = (k, v) => { (res.steps[k] = res.steps[k] || []).push(v); };
    function upload(flip) { gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, !!flip); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, A); }
    let worldAlloc = false;
    function uploadSub() { gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); if (!worldAlloc) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, A); worldAlloc = true; } else gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, A); }
    // affine for multiply like app: pK unknown; pick pK=44 (approx), cx=960, cy=540, camU=60, camV=30
    const pK = 44, cx = 960, cy = 540, camU = 60, camV = 30;
    const a = pK / 3, c2 = pK / 3, b = -pK / 6, d2 = pK / 6, e = cx - camU * pK, f = cy - camV * pK;
    const det = a * d2 - b * c2;
    function drawMul() { gl.useProgram(progMul); gl.viewport(0, 0, 1920, 1080); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.uniform1i(gl.getUniformLocation(progMul, 't'), 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, lightTex); gl.uniform1i(gl.getUniformLocation(progMul, 'lm'), 1); gl.uniform1i(gl.getUniformLocation(progMul, 'W'), 1920); gl.uniform1i(gl.getUniformLocation(progMul, 'H'), 1080); gl.uniform1f(gl.getUniformLocation(progMul, 'OW'), 360); gl.uniform1f(gl.getUniformLocation(progMul, 'OH'), 360); gl.uniform2f(gl.getUniformLocation(progMul, 'e'), e, f); gl.uniform2f(gl.getUniformLocation(progMul, 'ac'), a, c2); gl.uniform2f(gl.getUniformLocation(progMul, 'bd'), b, d2); gl.uniform1f(gl.getUniformLocation(progMul, 'det'), det); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    function drawGrade() { gl.useProgram(progGrade); gl.viewport(0, 0, 1920, 1080); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.uniform1i(gl.getUniformLocation(progGrade, 't'), 0); gl.uniform1i(gl.getUniformLocation(progGrade, 'H'), 1080); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    for (let i = 0; i < 3; i++) { upload(false); drawMul(); c.drawImage(G, 0, 0); gl.finish(); }
    for (let i = 0; i < ITERS; i++) {
      let t0 = performance.now(); upload(false); gl.finish(); rec('upload(flip=false)', performance.now() - t0);
      t0 = performance.now(); upload(true); gl.finish(); rec('upload(flip=true)', performance.now() - t0);
      t0 = performance.now(); uploadSub(); gl.finish(); rec('uploadSub(flip=false)', performance.now() - t0);
      t0 = performance.now(); upload(false); drawMul(); gl.finish(); rec('upload+mulDraw', performance.now() - t0);
      t0 = performance.now(); c.drawImage(G, 0, 0); rec('drawBack2d', performance.now() - t0);
      t0 = performance.now(); c.getImageData(0, 0, 1, 1); rec('syncAfterDrawBack', performance.now() - t0);
      t0 = performance.now(); upload(false); drawMul(); c.drawImage(G, 0, 0); rec('mulRoundtrip(no finish)', performance.now() - t0);
      t0 = performance.now(); upload(false); drawGrade(); c.drawImage(G, 0, 0); rec('gradeRoundtrip(no finish)', performance.now() - t0);
      t0 = performance.now(); upload(false); drawMul(); c.drawImage(G, 0, 0); upload(false); drawGrade(); c.drawImage(G, 0, 0); rec('bothRoundtrips', performance.now() - t0);
      t0 = performance.now(); c.getImageData(0, 0, 1, 1); rec('syncAfterBoth', performance.now() - t0);
    }
    // ---------- fidelity check: 2D reference vs GL ----------
    const REF = document.createElement('canvas'); REF.width = 1920; REF.height = 1080; const rc = REF.getContext('2d');
    rc.drawImage(A, 0, 0);
    // reference multiply
    rc.save(); rc.globalCompositeOperation = 'multiply'; rc.imageSmoothingEnabled = true; rc.setTransform(a, b, c2, d2, e, f); rc.drawImage(L, 0, 0); rc.restore();
    const refMul = rc.getImageData(0, 0, 1920, 1080).data;
    // GL multiply: upload A, drawMul, read via 2D draw onto blank canvas
    upload(false); drawMul(); const T = document.createElement('canvas'); T.width = 1920; T.height = 1080; const tc = T.getContext('2d'); tc.drawImage(G, 0, 0); const glMul = tc.getImageData(0, 0, 1920, 1080).data;
    let mMax = 0, mSum = 0, mN = 0, mHist = {};
    for (let i = 0; i < refMul.length; i += 4) for (let k = 0; k < 3; k++) { const df = Math.abs(refMul[i + k] - glMul[i + k]); if (df > mMax) mMax = df; mSum += df; mN++; if (df) mHist[df] = (mHist[df] || 0) + 1; }
    // grade reference: reuse REF content after multiply -> JS grade
    // build ref grade: use refMul into a 2D image then grade JS
    const gim = new ImageData(new Uint8ClampedArray(refMul), 1920, 1080); rc.putImageData(gim, 0, 0);
    const rg = rc.getImageData(0, 0, 1920, 1080), gd = rg.data;
    for (let i = 0; i < gd.length; i += 4) { if (gd[i + 3] === 0) continue; let r = gd[i] / 255, g = gd[i + 1] / 255, b = gd[i + 2] / 255; const luma = 0.2126 * r + 0.7152 * g + 0.0722 * b; r = 0.99 * (r - luma) + luma; g = 0.99 * (g - luma) + luma; b = 0.99 * (b - luma) + luma; r = 1.01 * (r - 0.5) + 0.5; g = 1.01 * (g - 0.5) + 0.5; b = 1.01 * (b - 0.5) + 0.5; r = r * 0.95; g = g * 0.95; b = b * 0.95; r = r < 0 ? 0 : r > 1 ? 1 : r; g = g < 0 ? 0 : g > 1 ? 1 : g; b = b < 0 ? 0 : b > 1 ? 1 : b; gd[i] = r >= 1 ? 255 : (r * 255 + 0.5) | 0; gd[i + 1] = g >= 1 ? 255 : (g * 255 + 0.5) | 0; gd[i + 2] = b >= 1 ? 255 : (b * 255 + 0.5) | 0; }
    // GL grade from GL multiply result: upload A again, mul, draw back to canvas T2 then upload T2? For direct test: feed glMul pixels as texture
    // Simulate: set A content to refMul state? Use separate texture upload from T canvas
    upload(false); drawMul(); tc.drawImage(G, 0, 0); uploadFrom(tc.canvas); drawGrade(); tc.drawImage(G, 0, 0); const glG = tc.getImageData(0, 0, 1920, 1080).data;
    function uploadFrom(src) { gl.bindTexture(gl.TEXTURE_2D, worldTex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); }
    let gMax = 0, gSum = 0, gN = 0, gHist = {}; const gSamples = [];
    for (let i = 0; i < gd.length; i += 4) for (let k = 0; k < 3; k++) { const df = Math.abs(gd[i + k] - glG[i + k]); if (df > gMax) gMax = df; gSum += df; gN++; if (df) { gHist[df] = (gHist[df] || 0) + 1; if (gSamples.length < 10) gSamples.push([i / 4 % 1920, Math.floor(i / 4 / 1920), k, gd[i + k], glG[i + k], refMul[i + k], glMul[i + k]]); } }
    res.fidelity = { mul: { max: mMax, mean: +(mSum / mN).toFixed(4), hist: mHist }, grade: { max: gMax, mean: +(gSum / gN).toFixed(4), hist: gHist, samples: gSamples } };
    res.stats = {}; for (const k of Object.keys(res.steps)) res.stats[k] = st(res.steps[k]);
    return res;
  })()`);
  console.log(JSON.stringify(out, null, 1));
  fs.writeFileSync(path.join(ROOT, 'results', 'micro2-' + arg('label', 'run') + '.json'), JSON.stringify(out, null, 1));
} catch (e) { console.error('MICRO2 ERROR', e.stack || e); process.exitCode = 1; }
finally {
  try { await send('Browser.close').catch(() => {}); } catch (_) {}
  try { ws && ws.close(); } catch (_) {}
  await sleep(500);
  try { chrome.kill('SIGKILL'); } catch (_) {}
  await sleep(300);
  fs.rmSync(prof, { recursive: true, force: true });
}
