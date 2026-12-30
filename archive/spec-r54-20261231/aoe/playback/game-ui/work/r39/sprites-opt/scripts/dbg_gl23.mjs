import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  async function run(name, w, h, src) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = vec4(t.rgb, 1.0); }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    try { if (typeof src === 'function') await src(w, h, gl, t); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, src); } catch (e) { out[name] = 'ERR ' + e; return; }
    gl.viewport(0,0,w,h); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const px = new Uint8Array(4); gl.readPixels(Math.floor(w/2), Math.floor(h/2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const ctx = cv.getContext('2d', { willReadFrequently: true }); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,w,h);
    ctx.drawImage(c, 0, 0); const d = Array.from(ctx.getImageData(Math.floor(w/2), Math.floor(h/2), 1, 1).data);
    out[name] = { gl: Array.from(px), d };
  }
  const grad = (w, h) => { const a = new Uint8Array(w*h*4); for (let y=0;y<h;y++) for (let x=0;x<w;x++) { const i=(y*w+x)*4; a[i]=(x*7+y*3)&255; a[i+1]=(x*5+y*11)&255; a[i+2]=(x+y)&255; a[i+3]=255; } return a; };
  await run('grad16', 16, 16, async (w,h,gl,t) => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, grad(w,h)));
  await run('grad64', 64, 64, async (w,h,gl,t) => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, grad(w,h)));
  await run('grad344', 344, 280, async (w,h,gl,t) => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, grad(w,h)));
  await run('crop64', 64, 64, async (w,h,gl,t) => { const cv=document.createElement('canvas'); cv.width=w; cv.height=h; const x=cv.getContext('2d'); x.drawImage(im, 0, 0, w, h, 0, 0, w, h); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, cv); });
  await run('scaled344to64', 64, 64, async (w,h,gl,t) => { const cv=document.createElement('canvas'); cv.width=w; cv.height=h; const x=cv.getContext('2d'); x.drawImage(im, 0, 0, 344, 280, 0, 0, w, h); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, cv); });
  await run('full344', 344, 280, async (w,h,gl,t) => { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); });
  await run('dataUrl344', 344, 280, async (w,h,gl,t) => { const cv=document.createElement('canvas'); cv.width=344; cv.height=280; cv.getContext('2d').drawImage(im,0,0); const i2=new Image(); i2.src=cv.toDataURL(); await i2.decode(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, i2); });
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
for (const [k, v] of Object.entries(r)) console.log(k, JSON.stringify(v));
await H.close();
