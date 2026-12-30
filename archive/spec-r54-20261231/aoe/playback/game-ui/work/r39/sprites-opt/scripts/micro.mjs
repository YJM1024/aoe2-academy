import fs from 'node:fs'; import path from 'node:path';
import { createHarness, makeReport, sleep } from '../tools/gpu_lib.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const report = makeReport('dbg', path.resolve(HERE, '..', 'cand', 'snap')); report.checks = []; report.measurements = {};
const H = createHarness(report, { snap: report.snapshot, minFree: 20, liveOrigin: 'http://127.0.0.1:54420' });
const JS = `(async () => {
  const out = {};
  const im = new Image(); im.src = '/assetpack/sprites/10/atlas-main.png'; await im.decode();
  const mk = new Image(); mk.src = '/assetpack/sprites/10/atlas-mask.png'; await mk.decode();
  const gw = 300, gh = 220, gx = 20, gy = 30;
  // (1) GPU-backed scratch path (as current R38): create canvas via getContext('2d') default
  const sc1 = document.createElement('canvas'); sc1.width = 404; sc1.height = 236; const c1 = sc1.getContext('2d');
  // (2) CPU scratch
  const sc2 = document.createElement('canvas'); sc2.width = 404; sc2.height = 236; const c2 = sc2.getContext('2d', { willReadFrequently: true });
  const mc1 = document.createElement('canvas'); mc1.width = 404; mc1.height = 236; const cm1 = mc1.getContext('2d', { willReadFrequently: true });
  const main = document.getElementById('map'); const mctx = main.getContext('2d');
  const time = (label, fn, n = 20) => { const t0 = performance.now(); for (let i = 0; i < n; i++) fn(); out[label] = Math.round((performance.now() - t0) / n * 100) / 100; };
  // baseline
  time('drawMainToCpuScratch', () => { c2.drawImage(im, gx, gy, gw, gh, 0, 0, gw, gh); });
  time('drawMainToGpuScratch', () => { c1.drawImage(im, gx, gy, gw, gh, 0, 0, gw, gh); });
  time('getImageData_scratch', () => { c2.getImageData(0, 0, gw, gh); });
  time('getImageData_gpuScratch', () => { c1.getImageData(0, 0, gw, gh); });
  let md = c2.getImageData(0, 0, gw, gh);
  time('drawMaskToCpuScratch', () => { cm1.drawImage(mk, gx, gy, gw, gh, 0, 0, gw, gh); });
  const kd = cm1.getImageData(0, 0, gw, gh).data;
  const d0 = md.data;
  const T = [0, 0, 1];
  function team(R, G, B, M) { const L = 0.299 * R + 0.587 * G + 0.114 * B; const t1 = 1 + M * (0.5 - 1), t2 = 0.5 + M * (1 - 0.5); let u, fac, sh0, sh1, sh2; if (L < t1) { u = L / t1; sh0 = u * T[0]; sh1 = u * T[1]; sh2 = u * T[2]; fac = 2 * t2; } else { u = (1 - L) / (1 - t1); sh0 = u * (T[0] - 1) + 1; sh1 = u * (T[1] - 1) + 1; sh2 = u * (T[2] - 1) + 1; fac = 2 * ((2 * L - 1) * (0.5 - t2) + t2); } const sd0 = R * fac, sd1 = G * fac, sd2 = B * fac; return [M * sh0 + (1 - M) * sd0, M * sh1 + (1 - M) * sd1, M * sh2 + (1 - M) * sd2]; }
  const d = new Uint8ClampedArray(d0);
  time('jsLoop_300x220', () => { const dd = md.data; for (let j = 0; j < dd.length; j += 4) { if (dd[j + 3] < 128) { dd[j + 3] = 0; continue; } const M = kd[j] / 255; if (M <= 0) { dd[j + 3] = 255; continue; } const o = team(dd[j] / 255, dd[j + 1] / 255, dd[j + 2] / 255, M); for (let c = 0; c < 3; c++) { const v = o[c] < 0 ? 0 : (o[c] > 1 ? 1 : o[c]); dd[j + c] = Math.round(v * 255); } dd[j + 3] = 255; } }, 10);
  time('jsLoop_noRound_toUint8Clamped', () => { const dd = md.data; for (let j = 0; j < dd.length; j += 4) { if (dd[j + 3] < 128) { dd[j + 3] = 0; continue; } const M = kd[j] / 255; if (M <= 0) { dd[j + 3] = 255; continue; } const o = team(dd[j] / 255, dd[j + 1] / 255, dd[j + 2] / 255, M); dd[j] = o[0] * 255; dd[j + 1] = o[1] * 255; dd[j + 2] = o[2] * 255; dd[j + 3] = 255; } }, 10);
  time('putImageData_cpuScratch', () => { c2.putImageData(md, 0, 0); });
  time('putImageData_gpuScratch', () => { c1.putImageData(md, 0, 0); });
  time('drawScratchCpuToMap', () => { mctx.drawImage(sc2, 0, 0, gw, gh, 10, 10, gw, gh); });
  time('drawScratchGpuToMap', () => { mctx.drawImage(sc1, 0, 0, gw, gh, 10, 10, gw, gh); });
  time('drawImgDirectToMap', () => { mctx.drawImage(im, gx, gy, gw, gh, 10, 10, gw, gh); });
  // full current R38 sequence per call
  time('currentR38_full_call', () => { c1.globalAlpha = 1; c1.globalCompositeOperation = 'source-over'; c1.clearRect(0, 0, 404, 236); c1.drawImage(im, gx, gy, gw, gh, 0, 0, gw, gh); const m2 = c1.getImageData(0, 0, gw, gh), dd = m2.data; cm1.clearRect(0, 0, gw, gh); cm1.drawImage(mk, gx, gy, gw, gh, 0, 0, gw, gh); const k2 = cm1.getImageData(0, 0, gw, gh).data; for (let j = 0; j < dd.length; j += 4) { if (dd[j + 3] < 128) { dd[j + 3] = 0; continue; } const M = k2[j] / 255; if (M <= 0) { dd[j + 3] = 255; continue; } const o = team(dd[j] / 255, dd[j + 1] / 255, dd[j + 2] / 255, M); for (let c = 0; c < 3; c++) { const v = o[c] < 0 ? 0 : (o[c] > 1 ? 1 : o[c]); dd[j + c] = Math.round(v * 255); } dd[j + 3] = 255; } c1.putImageData(m2, 0, 0); mctx.drawImage(sc1, 0, 0, gw, gh, 10, 10, gw, gh); }, 10);
  // CPU scratch variant
  time('cpuScratch_full_call', () => { c2.globalAlpha = 1; c2.globalCompositeOperation = 'source-over'; c2.clearRect(0, 0, 404, 236); c2.drawImage(im, gx, gy, gw, gh, 0, 0, gw, gh); const m2 = c2.getImageData(0, 0, gw, gh), dd = m2.data; cm1.clearRect(0, 0, gw, gh); cm1.drawImage(mk, gx, gy, gw, gh, 0, 0, gw, gh); const k2 = cm1.getImageData(0, 0, gw, gh).data; for (let j = 0; j < dd.length; j += 4) { if (dd[j + 3] < 128) { dd[j + 3] = 0; continue; } const M = k2[j] / 255; if (M <= 0) { dd[j + 3] = 255; continue; } const o = team(dd[j] / 255, dd[j + 1] / 255, dd[j + 2] / 255, M); for (let c = 0; c < 3; c++) { const v = o[c] < 0 ? 0 : (o[c] > 1 ? 1 : o[c]); dd[j + c] = Math.round(v * 255); } dd[j + 3] = 255; } c2.putImageData(m2, 0, 0); mctx.drawImage(sc2, 0, 0, gw, gh, 10, 10, gw, gh); }, 10);
  return out;
})()`;
const r = await H.start().then(() => H.goto(H.origin + '/', 'boot')).then(() => H.ev(JS, true)).catch(e => ({ err: String(e) }));
console.log(JSON.stringify(r, null, 1));
await H.close();
