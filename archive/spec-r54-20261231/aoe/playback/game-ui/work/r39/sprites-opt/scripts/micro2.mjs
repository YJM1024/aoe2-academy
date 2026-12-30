import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport, sleep } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const mk = new Image(); mk.src = '/assetpack/sprites/10/atlas-mask.png'; await mk.decode();
  const map = document.getElementById('map'); const mctx = map.getContext('2d');
  function mkScratch(cpu) { const c = document.createElement('canvas'); c.width = 500; c.height = 300; c._x = cpu ? c.getContext('2d', { willReadFrequently: true }) : c.getContext('2d'); return c; }
  const time = (label, fn, n = 20) => { const t0 = performance.now(); for (let i = 0; i < n; i++) fn(i); out[label] = Math.round((performance.now() - t0) / n * 100) / 100; };
  const sizes = [[404,236],[300,200],[180,120],[512,300],[250,160]];
  // varying-size realloc (current code behaviour)
  const cA = mkScratch(false), cB = mkScratch(false);
  time('vary_realloc_gpu', (i) => { const [w,h] = sizes[i % 5]; if (cA.width !== w || cA.height !== h) { cA.width = w; cA.height = h; } const x = cA.getContext('2d'); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; x.putImageData(new ImageData(new Uint8ClampedArray(d), w, h), 0, 0); mctx.drawImage(cA, 0,0,w,h, 10,10,w,h); });
  const cC = mkScratch(true), cD = mkScratch(true);
  time('vary_realloc_cpu', (i) => { const [w,h] = sizes[i % 5]; if (cC.width !== w || cC.height !== h) { cC.width = w; cC.height = h; } const x = cC.getContext('2d', { willReadFrequently: true }); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; x.putImageData(new ImageData(new Uint8ClampedArray(d), w, h), 0, 0); mctx.drawImage(cC, 0,0,w,h, 10,10,w,h); });
  // fixed size grow-only
  const cE = mkScratch(false), cF = mkScratch(false);
  time('fixed_gpu', (i) => { const [w,h] = sizes[i % 5]; const x = cE.getContext('2d'); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; x.putImageData(new ImageData(new Uint8ClampedArray(d), w, h), 0, 0); x.drawImage(mk, 10, 10, w, h, 0, 0, w, h); const k = x.getImageData(0,0,w,h).data; mctx.drawImage(cE, 0,0,w,h, 10,10,w,h); });
  const cG = mkScratch(true), cH = mkScratch(true);
  time('fixed_cpu', (i) => { const [w,h] = sizes[i % 5]; const x = cG.getContext('2d', { willReadFrequently: true }); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; x.putImageData(new ImageData(new Uint8ClampedArray(d), w, h), 0, 0); x.drawImage(mk, 10, 10, w, h, 0, 0, w, h); const k = x.getImageData(0,0,w,h).data; mctx.drawImage(cG, 0,0,w,h, 10,10,w,h); });
  // forced sync to force real work
  time('vary_realloc_gpu_readback', (i) => { const [w,h] = sizes[i % 5]; if (cA.width !== w || cA.height !== h) { cA.width = w; cA.height = h; } const x = cA.getContext('2d'); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; mctx.getImageData(0,0,1,1); }, 20);
  time('vary_realloc_cpu_readback', (i) => { const [w,h] = sizes[i % 5]; if (cC.width !== w || cC.height !== h) { cC.width = w; cC.height = h; } const x = cC.getContext('2d'); x.clearRect(0,0,w,h); x.drawImage(im, 10, 10, w, h, 0, 0, w, h); const d = x.getImageData(0,0,w,h).data; mctx.getImageData(0,0,1,1); }, 20);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r, null, 1));
await H.close();
