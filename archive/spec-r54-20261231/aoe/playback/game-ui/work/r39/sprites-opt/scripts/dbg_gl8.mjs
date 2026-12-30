import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  async function run(name, srcLoader, opts = {}) {
    const c = document.createElement('canvas'); c.width = 344; c.height = 280;
    const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false, ...(opts.attrs||{}) });
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = vec4(t.rgb, 1.0); }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    try { const src = await srcLoader(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, src); } catch (e) { out[name] = 'ERR ' + String(e).slice(0, 120); return; }
    gl.viewport(0,0,c.width,c.height); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const px = new Uint8Array(4); gl.readPixels(131, c.height-1-4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    out[name] = { px: Array.from(px), err: gl.getError() };
  }
  const loadHttp = async () => { const i = new Image(); i.src = '/assetpack/sprites/10/atlas-main.png'; await i.decode(); return i; };
  const loadDataUrl = async () => { const r = await fetch('/assetpack/sprites/10/atlas-main.png'); const b = await r.blob(); const u = URL.createObjectURL(b); const i = new Image(); i.src = u; await i.decode(); return i; };
  await run('httpImg', loadHttp);
  await run('blobImg', loadDataUrl);
  await run('httpImg2', loadHttp);
  await run('canvas2d', async () => { const i = await loadHttp(); const cv = document.createElement('canvas'); cv.width = i.naturalWidth; cv.height = i.naturalHeight; const x = cv.getContext('2d'); x.drawImage(i, 0, 0); return cv; });
  await run('offscreenCanvas', async () => { const i = await loadHttp(); const cv = new OffscreenCanvas(i.naturalWidth, i.naturalHeight); const x = cv.getContext('2d'); x.drawImage(i, 0, 0); return cv; });
  await run('imgWithPremulFalse', loadHttp, { attrs: { premultipliedAlpha: false } });
  // small data-url png via toDataURL
  await run('dataUrlPng', async () => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64; const x = cv.getContext('2d'); x.fillStyle = '#c86432'; x.fillRect(0,0,64,64); const i = new Image(); i.src = cv.toDataURL(); await i.decode(); return i; });
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
