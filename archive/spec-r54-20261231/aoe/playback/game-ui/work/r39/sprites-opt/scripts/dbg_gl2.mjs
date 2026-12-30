import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const out = {};
  const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
  const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: false, alpha: true });
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ o = texture(uMain, vUv); }';
  gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
  gl.viewport(0,0,c.width,c.height); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080; const ctx = cv.getContext('2d'); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080);
  ctx.drawImage(c, 0, 0, c.width, c.height, 10, 10, c.width, c.height);
  const d = ctx.getImageData(10 + 131, 10 + 4, 1, 1).data; out.px2d = Array.from(d);
  // original canvas compare
  const oc = document.createElement('canvas'); oc.width = c.width; oc.height = c.height; const octx = oc.getContext('2d', { willReadFrequently: true }); octx.drawImage(im, 0, 0); out.pxOrig = Array.from(octx.getImageData(131,4,1,1).data);
  // timing: 20 drawImage calls per frame pattern
  const t0 = performance.now(); for (let i = 0; i < 200; i++) { gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); ctx.drawImage(c, 0, 0, 300, 200, 10, 10, 300, 200); } out.msPer200 = performance.now() - t0;
  ctx.getImageData(0,0,1,1);
  out.err = gl.getError();
  // offscreen variant test? skip
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
