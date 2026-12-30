import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const tmpC = document.createElement('canvas'); tmpC.width=344; tmpC.height=280; const tcx = tmpC.getContext('2d'); tcx.drawImage(im, 0, 0); const dd = tcx.getImageData(0,0,344,280).data;
  const c = document.createElement('canvas'); c.width = 344; c.height = 280; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = vec4(t.rgb, 1.0); }';
  gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const a = new Uint8Array(dd);
  for (let i=3;i<a.length;i+=4) a[i]=255;
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, a);
  out.errUpload = gl.getError();
  gl.viewport(0,0,344,280); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  out.errDraw = gl.getError();
  const glpx = new Uint8Array(4); gl.readPixels(131, 4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, glpx); out.glp = Array.from(glpx);
  const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080; const ctx = cv.getContext('2d', { willReadFrequently: true }); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080);
  ctx.drawImage(c, 0, 0, 344, 280, 10, 10, 344, 280);
  const full = ctx.getImageData(10, 10, 344, 280).data;
  let nonzero = 0, diffbg = 0; let samples = [];
  for (let i = 0; i < full.length; i += 4) { if (full[i]||full[i+1]||full[i+2]) nonzero++; if (full[i] !== 18 || full[i+1] !== 52 || full[i+2] !== 86) diffbg++; }
  for (const [x,y] of [[0,0],[10,4],[131,4],[200,100],[343,279]]) { const k = (y*344+x)*4; samples.push({x,y,v:Array.from(full.slice(k,k+4))}); }
  out.stats = { nonzero, diffbg, samples };
  const cv2 = document.createElement('canvas'); cv2.width = 344; cv2.height = 280; const c2 = cv2.getContext('2d', { willReadFrequently: true }); c2.drawImage(c, 0, 0);
  const f2 = c2.getImageData(0, 0, 344, 280).data; let n2 = 0; for (let i=0;i<f2.length;i+=4) if (f2[i]||f2[i+1]||f2[i+2]||f2[i+3]) n2++;
  out.directCopy = { nonzero: n2, p: Array.from(f2.slice((4*344+131)*4, (4*344+131)*4+4)) };
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
