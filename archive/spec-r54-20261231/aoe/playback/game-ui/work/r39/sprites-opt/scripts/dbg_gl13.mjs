import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const c = document.createElement('canvas'); c.width = 344; c.height = 280; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  out.e0 = gl.getError();
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  out.e1 = gl.getError();
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
  out.e2 = gl.getError();
  // FBO read
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  out.fbst = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
  const px = new Uint8Array(4); gl.readPixels(131, 4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.fromTex1 = Array.from(px); out.e3 = gl.getError();
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.fromTex2 = Array.from(px); out.e4 = gl.getError();
  // now data upload
  const tmp = document.createElement('canvas'); tmp.width = 344; tmp.height = 280; const cx = tmp.getContext('2d'); cx.drawImage(im, 0, 0); const dd = cx.getImageData(0, 0, 344, 280).data;
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 344, 280, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(dd));
  out.e5 = gl.getError();
  gl.readPixels(131, 4, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.fromTexData = Array.from(px);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await H.close();
