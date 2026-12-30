import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const tmpC = document.createElement('canvas'); tmpC.width=344; tmpC.height=280; const tcx = tmpC.getContext('2d'); tcx.drawImage(im, 0, 0); const dd = tcx.getImageData(0,0,344,280).data;
  let alpha0Count = 0; for (let i=3;i<dd.length;i+=4) if (dd[i] === 0) alpha0Count++;
  out.alpha0Count = alpha0Count; out.total = dd.length / 4;
  async function run(name, opts = {}) {
    const c = document.createElement('canvas'); c.width = 344; c.height = 280; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: opts.alpha !== false, antialias: false, premultipliedAlpha: opts.pma !== false });
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
    const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = ' + (opts.expr || 't') + '; }';
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    let src = opts.src || 'data';
    if (src === 'data') gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(dd));
    else if (src === 'dataNoAlpha') { const a = new Uint8Array(dd); for (let i=3;i<a.length;i+=4) a[i]=255; gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, a); }
    else if (src === 'img') gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
    else if (src === 'const') { const a = new Uint8Array(344*280*4); for (let i=0;i<a.length;i+=4){a[i]=200;a[i+1]=100;a[i+2]=50;a[i+3]=255;} gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, a); }
    gl.viewport(0,0,344,280); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080; const ctx = cv.getContext('2d'); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,1920,1080);
    ctx.drawImage(c, 0, 0, 344, 280, 10, 10, 344, 280); const d = Array.from(ctx.getImageData(10+131, 10+4, 1, 1).data);
    out[name] = d;
  }
  await run('data', {});
  await run('dataNoAlpha', { src: 'dataNoAlpha' });
  await run('img', { src: 'img' });
  await run('const', { src: 'const' });
  await run('data_alphaFalse', { alpha: false });
  await run('img_alphaFalse', { src: 'img', alpha: false });
  await run('data_opaque', { expr: 'vec4(t.rgb, 1.0)' });
  await run('img_opaque', { src: 'img', expr: 'vec4(t.rgb, 1.0)' });
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
