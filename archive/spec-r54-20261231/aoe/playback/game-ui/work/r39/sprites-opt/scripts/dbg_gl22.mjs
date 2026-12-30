import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport, sleep } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const c = document.createElement('canvas'); c.width = 344; c.height = 280; const gl = c.getContext('webgl2', { preserveDrawingBuffer: true, alpha: true, antialias: false });
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const p = gl.createProgram(); const VS = '#version 300 es\\nin vec2 aPos; out vec2 vUv; void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.,1.); }';
  const FS = '#version 300 es\\nprecision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uMain; void main(){ vec4 t = texture(uMain, vUv); o = vec4(t.rgb, 1.0); }';
  gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(p, 'aPos'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
  gl.viewport(0,0,344,280); gl.useProgram(p); gl.uniform1i(gl.getUniformLocation(p,'uMain'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  // dest A: normal 2d canvas (detached)
  const cv = document.createElement('canvas'); cv.width = 344; cv.height = 280; const ctx = cv.getContext('2d'); ctx.fillStyle = '#123456'; ctx.fillRect(0,0,344,280);
  const attrs = ctx.getContextAttributes ? ctx.getContextAttributes() : null;
  ctx.drawImage(c, 0, 0);
  out.attrs = attrs;
  out.getImageData = Array.from(ctx.getImageData(131, 4, 1, 1).data);
  out.toDataURLHead = cv.toDataURL().slice(0, 60);
  out.toDataURLLen = cv.toDataURL().length;
  const cv2 = document.createElement('canvas'); cv2.width = 344; cv2.height = 280; const ctx2 = cv2.getContext('2d'); ctx2.drawImage(cv, 0, 0);
  out.viaCanvas2 = Array.from(ctx2.getImageData(131, 4, 1, 1).data);
  try { const b = await createImageBitmap(cv); out.viaBitmap = true; } catch (e) { out.viaBitmap = String(e); }
  // put in DOM at top-left for screenshot
  cv.style.position = 'fixed'; cv.style.left = '0px'; cv.style.top = '0px'; cv.style.zIndex = '999999'; document.body.appendChild(cv);
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  await new Promise(r => setTimeout(r, 300));
  out.domAttrs = attrs;
  // also a DOM-attached WebGL canvas + 2nd dest
  const cv3 = document.createElement('canvas'); cv3.width = 344; cv3.height = 280; cv3.style.position='fixed'; cv3.style.left='350px'; cv3.style.top='0px'; cv3.style.zIndex='999999'; document.body.appendChild(cv3); const ctx3 = cv3.getContext('2d');
  ctx3.drawImage(c, 0, 0);
  out.domDest = Array.from(ctx3.getImageData(131, 4, 1, 1).data);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r));
await sleep(300);
await H.cdp('Page.captureScreenshot', { format: 'png' }).then(s => fs.writeFileSync(path.join(HERE, '..', 'results', 'gl22-shot.png'), Buffer.from(s.data, 'base64')));
await H.close();
