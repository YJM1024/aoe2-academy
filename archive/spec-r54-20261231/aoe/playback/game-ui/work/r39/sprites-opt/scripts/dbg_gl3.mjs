import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport, sleep } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const out = {};
  async function variant(name, attrs, inDom, useFbo) {
    const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight; if (inDom) { c.style.position='fixed'; c.style.left='0'; c.style.top='0'; c.style.zIndex='99999'; document.body.appendChild(c); }
    const gl = c.getContext('webgl2', attrs); if (!gl) { out[name] = 'nogl'; return; }
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ o = texture(uMain, vUv); }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
    let fbo = null, tex2 = null;
    if (useFbo) { fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); tex2 = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex2); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, c.width, c.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex2, 0); }
    gl.viewport(0,0,c.width,c.height); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const px = new Uint8Array(4); gl.readPixels(131, c.height-1-4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080; const ctx = cv.getContext('2d'); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080);
    ctx.drawImage(c, 0, 0, c.width, c.height, 10, 10, c.width, c.height);
    const d = ctx.getImageData(10 + 131, 10 + 4, 1, 1).data;
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080);
    ctx.drawImage(c, 0, 0, c.width, c.height, 10, 10, c.width, c.height);
    const d2 = ctx.getImageData(10 + 131, 10 + 4, 1, 1).data;
    out[name] = { px: Array.from(px), d: Array.from(d), d2: Array.from(d2), err: gl.getError(), lost: gl.isContextLost() };
    if (inDom) c.remove();
  }
  await variant('default', { preserveDrawingBuffer: true }, false, false);
  await variant('alphaFalse', { preserveDrawingBuffer: true, alpha: false }, false, false);
  await variant('premulTrue', { preserveDrawingBuffer: true, premultipliedAlpha: true }, false, false);
  await variant('inDom', { preserveDrawingBuffer: true }, true, false);
  await variant('fbo', { preserveDrawingBuffer: true }, false, true);
  await variant('fboAlphaFalse', { preserveDrawingBuffer: true, alpha: false }, false, true);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r, null, 1));
await H.close();
