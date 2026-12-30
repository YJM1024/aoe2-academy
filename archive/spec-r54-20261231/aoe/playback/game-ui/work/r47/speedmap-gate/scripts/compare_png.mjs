#!/usr/bin/env node
// R47 speedmap gate — pixel comparison of two 1920x1080 PNG screenshots using only Node built-ins (zlib).
// Decodes PNG (8-bit RGB/RGBA, filter types 0-4), compares: byte-identical, differing pixels, max abs channel diff,
// mean abs diff, and grayscale SSIM (windowed 8x8 with uniform filter; luminance = 0.299R+0.587G+0.114B).
// Usage: node compare_png.mjs a.png b.png [--json]
import fs from 'node:fs';
import zlib from 'node:zlib';

export function decodePng(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32BE(0) !== 0x89504e47) throw new Error('not png ' + file);
  let off = 8; let w = 0, h = 0, bit = 0, ct = 0, inter = 0; const idat = [];
  while (off < b.length) {
    const len = b.readUInt32BE(off); const type = b.toString('ascii', off + 4, off + 8);
    const data = b.subarray(off + 8, off + 8 + len); off += 12 + len;
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); bit = data[8]; ct = data[9]; inter = data[12]; }
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') break;
  }
  if (bit !== 8 || inter !== 0 || (ct !== 2 && ct !== 6)) throw new Error(`unsupported png format bit=${bit} ct=${ct} inter=${inter}`);
  const ch = ct === 6 ? 4 : 3;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = w * ch; const out = Buffer.alloc(w * h * ch);
  const prev = Buffer.alloc(stride); let p = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[p++]; const line = raw.subarray(p, p + stride); p += stride; const cur = out.subarray(y * stride, (y + 1) * stride);
    for (let x = 0; x < stride; x++) {
      const a = x >= ch ? cur[x - ch] : 0; const bU = prev[x]; const c = x >= ch ? prev[x - ch] : 0; let v = line[x];
      if (ft === 1) v += a; else if (ft === 2) v += bU; else if (ft === 3) v += (a + bU) >> 1;
      else if (ft === 4) { const pa = Math.abs(bU - c), pb = Math.abs(a - c), pc = Math.abs(a + bU - 2 * c); v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? bU : c); }
      cur[x] = v & 255;
    }
    cur.copy(prev);
  }
  return { w, h, ch, data: out };
}

function gray(img) {
  const { w, h, ch, data } = img; const g = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) { const o = i * ch; g[i] = 0.299 * data[o] + 0.587 * data[o + 1] + 0.114 * data[o + 2]; }
  return g;
}

export function ssim(a, b, imgW, imgH) {
  const ga = gray(a), gb = gray(b); const B = 8; let tot = 0, n = 0;
  const C1 = (0.01 * 255) ** 2, C2 = (0.03 * 255) ** 2;
  for (let y0 = 0; y0 < imgH; y0 += B) for (let x0 = 0; x0 < imgW; x0 += B) {
    const y1 = Math.min(imgH, y0 + B), x1 = Math.min(imgW, x0 + B); let sa = 0, sb = 0, saa = 0, sbb = 0, sab = 0, k = 0;
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const i = y * imgW + x; const va = ga[i], vb = gb[i]; sa += va; sb += vb; saa += va * va; sbb += vb * vb; sab += va * vb; k++; }
    const ma = sa / k, mb = sb / k; const va = saa / k - ma * ma, vb = sbb / k - mb * mb, cov = sab / k - ma * mb;
    tot += ((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma * ma + mb * mb + C1) * (va + vb + C2)); n++;
  }
  return tot / n;
}

export function compare(fileA, fileB, withSsim = true) {
  const a = decodePng(fileA), b = decodePng(fileB);
  const res = { a: fileA, b: fileB, dims: [a.w, a.h, b.w, b.h], ch: [a.ch, b.ch], identical: false };
  if (a.w !== b.w || a.h !== b.h || a.ch !== b.ch) return res;
  const n = a.w * a.h; let diffPx = 0, maxDiff = 0, sumDiff = 0; let minx = 1e9, miny = 1e9, maxx = -1, maxy = -1;
  for (let i = 0; i < n; i++) {
    const o = i * a.ch; let d = 0;
    for (let c = 0; c < 3; c++) { const dd = Math.abs(a.data[o + c] - b.data[o + c]); if (dd > d) d = dd; }
    if (d > 0) { diffPx++; sumDiff += d; if (d > maxDiff) maxDiff = d; const x = i % a.w, y = (i / a.w) | 0; if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y; }
  }
  res.identical = diffPx === 0;
  res.diffPixels = diffPx; res.totalPixels = n; res.diffPct = Math.round((diffPx / n) * 1e6) / 1e4;
  res.maxChannelDiff = maxDiff; res.meanAbsDiffAllPixels = Math.round((sumDiff / n) * 1e4) / 1e4;
  res.meanAbsDiffDiffPixels = diffPx ? Math.round((sumDiff / diffPx) * 100) / 100 : 0;
  res.diffBBox = diffPx ? [minx, miny, maxx, maxy] : null;
  if (withSsim) res.ssimGray = Math.round(ssim(a, b, a.w, a.h) * 1e6) / 1e6;
  return res;
}

if (process.argv[1] && process.argv[1].endsWith('compare_png.mjs')) {
  const [fa, fb] = process.argv.slice(2).filter((x) => !x.startsWith('--'));
  console.log(JSON.stringify(compare(fa, fb), null, 1));
}
