import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  async function run(name, opts = {}) {
    const c = opts.offscreen ? new OffscreenCanvas(344, 280) : document.createElement('canvas'); if (!opts.offscreen) { c.width = 344; c.height = 280; }
    const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = t; }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const tmp = document.createElement('canvas'); tmp.width=344; tmp.height=280; const cx=tmp.getContext('2d'); cx.drawImage(im,0,0); const dd=cx.getImageData(0,0,344,280).data;
    if (opts.tex === 'img_rgba') gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
    else if (opts.tex === 'img_sub') { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, im); }
    else if (opts.tex === 'img_premulFalse') { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); }
    else if (opts.tex === 'img_flip') { gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); }
    else if (opts.tex === 'img_data') { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(dd)); }
    else if (opts.tex === 'img_canvas') { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, tmp); }
    gl.viewport(0,0,344,280); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const px = new Uint8Array(4); gl.readPixels(131, 4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    let d = null, bmp = null;
    if (opts.offscreen) { const b = c.transferToImageBitmap(); const oc = new OffscreenCanvas(4,4); const ox = oc.getContext('2d'); ox.drawImage(b, -131, -4); bmp = Array.from(ox.getImageData(0,0,1,1).data); const cv = document.createElement('canvas'); cv.width=4; cv.height=4; const cc = cv.getContext('2d'); cc.drawImage(b, -131, -4); d = Array.from(cc.getImageData(0,0,1,1).data); }
    else { const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080; const ctx = cv.getContext('2d'); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080); ctx.drawImage(c, 0, 0, 344, 280, 10, 10, 344, 280); d = Array.from(ctx.getImageData(10+131, 10+4, 1, 1).data); }
    out[name] = { d, bmp, gl: Array.from(px), err: gl.getError() };
  }
  await run('img_rgba', { tex: 'img_rgba' });
  await run('img_sub', { tex: 'img_sub' });
  await run('img_premulFalse', { tex: 'img_premulFalse' });
  await run('img_flip', { tex: 'img_flip' });
  await run('img_canvas', { tex: 'img_canvas' });
  await run('img_data', { tex: 'img_data' });
  await run('offscreen_img', { tex: 'img_rgba', offscreen: true });
  await run('offscreen_data', { tex: 'img_data', offscreen: true });
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
for (const [k, v] of Object.entries(r)) console.log(k, JSON.stringify(v));
await H.close();
