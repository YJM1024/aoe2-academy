import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const meta = await (await fetch('/data/assetpack/sprite-171.json')).json(); const pg = meta.pages[0];
  const ld = async (u) => { const i = new Image(); i.src = '/assetpack/' + u; await i.decode(); return i; };
  const main = await ld(pg.main), mask = await ld(pg.player);
  const w = main.naturalWidth, h = main.naturalHeight;
  const c = document.createElement('canvas'); c.width = w; c.height = h; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true });
  const sh = (ty, s) => { const o = gl.createShader(ty); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; uniform sampler2D uMask; void main(){ vec4 m = texture(uMain, vUv); float M = texture(uMask, vUv).r; float L = 0.299*m.r + 0.587*m.g + 0.114*m.b; float t1 = 1.0 + M*(0.5-1.0); float t2 = 0.5 + M*(1.0-0.5); float u = L<t1 ? L/t1 : (1.0-L)/(1.0-t1); float fac = L<t1 ? 2.0*t2 : 2.0*((2.0*L-1.0)*(0.5-t2)+t2); o = vec4(M, L, u, t1); }';
  const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const t1 = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t1); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, main);
  const t2 = gl.createTexture(); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t2); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, mask);
  gl.viewport(0,0,w,h); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.uniform1i(gl.getUniformLocation(p,'uMask'), 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  out.pts = [];
  for (const [x,y] of [[290,149],[450,294],[451,294],[450,295]]) { const a = new Uint8Array(4); gl.readPixels(x, y, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, a); out.pts.push({ x, y, M: a[0]/255, L: a[1]/255, u: a[2]/255, t1: a[3]/255 }); }
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
