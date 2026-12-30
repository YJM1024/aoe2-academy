import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  async function probe(sid, pts) {
    const meta = await (await fetch('/data/assetpack/sprite-' + sid + '.json')).json(); const pg = meta.pages[0];
    const ld = async (u) => { const i = new Image(); i.src = '/assetpack/' + u; await i.decode(); return i; };
    const main = await ld(pg.main), mask = await ld(pg.player), shadow = await ld(pg.shadow);
    const w = main.naturalWidth, h = main.naturalHeight;
    const t = document.createElement('canvas'); t.width = w; t.height = h; const x = t.getContext('2d', { willReadFrequently: true });
    x.drawImage(main, 0, 0); const d = x.getImageData(0,0,w,h).data;
    x.clearRect(0,0,w,h); x.drawImage(mask, 0, 0); const kd = x.getImageData(0,0,w,h).data;
    x.clearRect(0,0,w,h); x.drawImage(shadow, 0, 0); const sd = x.getImageData(0,0,w,h).data;
    const res = { sid, w, h, mainMode: main.naturalWidth, pts: [] };
    for (const [px, py] of pts) { const j = (py*w+px)*4; res.pts.push({ px, py, main: Array.from(d.slice(j,j+4)), mask: Array.from(kd.slice(j,j+4)), shadow: Array.from(sd.slice(j,j+4)) }); }
    // GL samples of mask.r and shadow.r at those points (via 1x1 readPixels into FBO)
    const c = document.createElement('canvas'); c.width = w; c.height = h; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true });
    const sh = (ty, s) => { const o = gl.createShader(ty); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = vec4(t.r, t.g, t.b, t.a); }';
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.viewport(0,0,w,h); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0);
    for (const [name, img, fmt] of [['mask', mask, 'r8'], ['shadow', shadow, 'r8'], ['main', main, 'rgba8']]) {
      const tx = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tx);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      if (fmt === 'rgba8') gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, img);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      out['gl_' + name + '_' + sid] = []; const a = new Uint8Array(4);
      for (const [px, py] of pts) { gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, a); out['gl_' + name + '_' + sid].push(Array.from(a)); }
    }
    out['p_' + sid] = res;
  }
  await probe('171', [[290,149],[450,294],[451,294],[450,295]]);
  await probe('1288', [[1417,28],[746,389],[744,391]]);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r, null, 1).replace(/\n\s+/g, ' ').slice(0, 6000));
await H.close();
