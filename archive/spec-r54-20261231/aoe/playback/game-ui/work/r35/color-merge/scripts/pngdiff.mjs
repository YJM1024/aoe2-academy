#!/usr/bin/env node
// Pure-Node PNG decode + pixel compare (no dependencies). Usage: node scripts/pngdiff.mjs a.png b.png [--json out.json]
import fs from 'node:fs';
import zlib from 'node:zlib';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

function decodePNG(file) {
  const buf = fs.readFileSync(file);
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not png ' + file);
  let off = 8, ihdr = null, idat = [], plte = null, trns = null;
  while (off < buf.length) {
    const len = buf.readUInt32BE(off), type = buf.toString('ascii', off + 4, off + 8);
    const data = buf.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') ihdr = { w: data.readUInt32BE(0), h: data.readUInt32BE(4), bitDepth: data[8], colorType: data[9], interlace: data[12] };
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'PLTE') plte = Buffer.from(data);
    else if (type === 'tRNS') trns = Buffer.from(data);
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  if (!ihdr) throw new Error('no IHDR ' + file);
  if (ihdr.interlace !== 0) throw new Error('interlaced png unsupported ' + file);
  if (ihdr.bitDepth !== 8) throw new Error('bitDepth ' + ihdr.bitDepth + ' unsupported ' + file);
  const chans = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[ihdr.colorType];
  if (!chans) throw new Error('colorType ' + ihdr.colorType + ' unsupported');
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = ihdr.w * chans;
  const out = Buffer.alloc(ihdr.h * stride);
  let pos = 0;
  for (let y = 0; y < ihdr.h; y++) {
    const ft = raw[pos++];
    const line = raw.subarray(pos, pos + stride); pos += stride;
    const o = y * stride, po = o - stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= chans ? out[o + x - chans] : 0, b = y > 0 ? out[po + x] : 0, c = (y > 0 && x >= chans) ? out[po + x - chans] : 0;
      let v = line[x];
      if (ft === 1) v = (v + a) & 255; else if (ft === 2) v = (v + b) & 255; else if (ft === 3) v = (v + ((a + b) >> 1)) & 255; else if (ft === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v = (v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c)) & 255; } else if (ft !== 0) throw new Error('filter ' + ft);
      out[o + x] = v;
    }
  }
  // normalize to RGBA
  const rgba = Buffer.alloc(ihdr.w * ihdr.h * 4);
  for (let i = 0, j = 0, k = 0; i < ihdr.w * ihdr.h; i++, j += chans, k += 4) {
    if (chans === 3) { rgba[k] = out[j]; rgba[k + 1] = out[j + 1]; rgba[k + 2] = out[j + 2]; rgba[k + 3] = 255; }
    else if (chans === 4) { rgba[k] = out[j]; rgba[k + 1] = out[j + 1]; rgba[k + 2] = out[j + 2]; rgba[k + 3] = out[j + 3]; }
    else if (chans === 1) { const idx = out[j]; rgba[k] = plte ? plte[idx * 3] : idx; rgba[k + 1] = plte ? plte[idx * 3 + 1] : idx; rgba[k + 2] = plte ? plte[idx * 3 + 2] : idx; rgba[k + 3] = 255; }
    else { rgba[k] = out[j]; rgba[k + 1] = out[j]; rgba[k + 2] = out[j]; rgba[k + 3] = out[j + 1]; }
  }
  return { w: ihdr.w, h: ihdr.h, rgba };
}

export function compare(a, b) {
  if (a.w !== b.w || a.h !== b.h) throw new Error('size mismatch');
  const n = a.w * a.h * 4;
  let max = 0, sum = 0, cnt = 0, diffPx = 0; const hist = {}; const worst = [];
  let sumA = 0, sumB = 0;
  for (let i = 0; i < n; i += 4) {
    let pxd = false, pm = 0;
    for (let k = 0; k < 3; k++) {
      const df = Math.abs(a.rgba[i + k] - b.rgba[i + k]);
      if (df) { cnt++; hist[df] = (hist[df] || 0) + 1; pxd = true; if (df > max) max = df; sum += df; if (df > pm) pm = df; }
      sumA += a.rgba[i + k]; sumB += b.rgba[i + k];
    }
    if (pxd) { diffPx++; if (worst.length < 2000 && pm >= 3) worst.push([(i / 4) % a.w, Math.floor(i / 4 / a.w), pm, a.rgba[i], a.rgba[i + 1], a.rgba[i + 2], b.rgba[i], b.rgba[i + 1], b.rgba[i + 2]]); }
  }
  // per-row band max for spatial summary
  const bands = []; const bandH = Math.max(1, Math.floor(a.h / 12));
  for (let y0 = 0; y0 < a.h; y0 += bandH) {
    let bm = 0, bs = 0, bn = 0; const y1 = Math.min(a.h, y0 + bandH);
    for (let y = y0; y < y1; y++) for (let x = 0; x < a.w; x++) { const i = (y * a.w + x) * 4; for (let k = 0; k < 3; k++) { const df = Math.abs(a.rgba[i + k] - b.rgba[i + k]); if (df > bm) bm = df; bs += df; bn++; } }
    bands.push({ y0, y1, max: bm, mean: +(bs / bn).toFixed(4) });
  }
  return { width: a.w, height: a.h, channels: 3, comparedSamples: (n / 4) * 3, differingSamples: cnt, differingSamplesPct: +(cnt / ((n / 4) * 3) * 100).toFixed(4), differingPixels: diffPx, differingPixelsPct: +(diffPx / (n / 4) * 100).toFixed(4), maxAbsDiff: max, meanAbsDiff: +(sum / ((n / 4) * 3)).toFixed(5), meanChannelA: +(sumA / ((n / 4) * 3)).toFixed(3), meanChannelB: +(sumB / ((n / 4) * 3)).toFixed(3), hist, bands, worstSample: worst.slice(0, 12) };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const argv = process.argv.slice(2);
  const files = argv.filter((a) => !a.startsWith('--'));
  const ji = argv.indexOf('--json');
  const [fa, fb] = files;
  const A = decodePNG(fa), B = decodePNG(fb);
  const r = compare(A, B);
  r.fileA = fa; r.fileB = fb; r.shaA = crypto.createHash('sha256').update(fs.readFileSync(fa)).digest('hex'); r.shaB = crypto.createHash('sha256').update(fs.readFileSync(fb)).digest('hex');
  const out = JSON.stringify(r, null, 1);
  if (ji >= 0) fs.writeFileSync(argv[ji + 1], out);
  console.log('PNGDIFF', path.basename(fa), 'vs', path.basename(fb), '| differing px', r.differingPixels, '(' + r.differingPixelsPct + '%)', '| max', r.maxAbsDiff, '| mean', r.meanAbsDiff);
  console.log('bands', r.bands.map((b) => b.max).join(','));
  if (r.worstSample.length) console.log('worst', JSON.stringify(r.worstSample.slice(0, 6)));
}
