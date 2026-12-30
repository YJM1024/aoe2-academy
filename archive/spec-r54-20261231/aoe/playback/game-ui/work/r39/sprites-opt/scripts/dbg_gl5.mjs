import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const c = document.createElement('canvas'); c.width = 64; c.height = 64;
  const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
  gl.clearColor(1, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  const px = new Uint8Array(4); gl.readPixels(10, 10, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  out.clearRead = Array.from(px);
  const cv = document.createElement('canvas'); cv.width = 100; cv.height = 100; const ctx = cv.getContext('2d'); ctx.fillStyle = '#0000ff'; ctx.fillRect(0,0,100,100);
  ctx.drawImage(c, 0, 0); out.afterDraw2d = Array.from(ctx.getImageData(10,10,1,1).data);
  await new Promise(r => requestAnimationFrame(r)); await new Promise(r => requestAnimationFrame(r));
  ctx.fillStyle = '#0000ff'; ctx.fillRect(0,0,100,100); ctx.drawImage(c, 0, 0); out.afterRaf = Array.from(ctx.getImageData(10,10,1,1).data);
  gl.readPixels(10, 10, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.clearRead2 = Array.from(px);
  // canvas2d -> canvas2d
  const cv2 = document.createElement('canvas'); cv2.width = 64; cv2.height = 64; cv2.getContext('2d').fillStyle = '#00ff00'; cv2.getContext('2d').fillRect(0,0,64,64);
  ctx.fillStyle = '#0000ff'; ctx.fillRect(0,0,100,100); ctx.drawImage(cv2, 0, 0); out.canvas2dCopy = Array.from(ctx.getImageData(10,10,1,1).data);
  // offscreen
  try { const oc = new OffscreenCanvas(64, 64); const ogl = oc.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true }); ogl.clearColor(0,1,0,1); ogl.clear(ogl.COLOR_BUFFER_BIT); const bmp = oc.transferToImageBitmap(); ctx.fillStyle='#0000ff'; ctx.fillRect(0,0,100,100); ctx.drawImage(bmp, 0, 0); out.offscreen = Array.from(ctx.getImageData(10,10,1,1).data); } catch (e) { out.offscreenErr = String(e); }
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
console.log('gl renderer', JSON.stringify(await H.ev(`(() => { const c=document.createElement('canvas'); const g=c.getContext('webgl2'); const d=g.getExtension('WEBGL_debug_renderer_info'); return {renderer: d?g.getParameter(d.UNMASKED_RENDERER_WEBGL):null, attrs: g.getContextAttributes()}; })()`)));
await H.close();
