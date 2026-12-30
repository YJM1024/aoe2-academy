import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  out.dim = [im.naturalWidth, im.naturalHeight];
  function back(gl) { const a = new Uint8Array(4); gl.readPixels(131, 275, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, a); return Array.from(a); }
  function mk() { const c = document.createElement('canvas'); c.width = 344; c.height = 280; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false }); return { c, gl }; }
  function setup(gl) {
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ o = vec4(1., 0., 0., 1.); }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.viewport(0,0,344,280); gl.useProgram(p);
    return p;
  }
  { const { c, gl } = mk(); const p = setup(gl); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); out.solidRed = back(gl); }
  { const { c, gl } = mk(); const p = setup(gl); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); out.afterTexUpload = back(gl); out.err = gl.getError(); }
  { const { c, gl } = mk(); const p = setup(gl); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); out.solidRed2 = back(gl); }
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
