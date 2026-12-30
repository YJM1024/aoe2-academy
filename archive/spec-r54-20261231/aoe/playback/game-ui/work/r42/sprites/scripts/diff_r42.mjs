#!/usr/bin/env node
// r42-sprites: pixel diff between two PNG captures (RGBA/RGB 8-bit, non-interlaced), pure node zlib.
import fs from 'node:fs';
import zlib from 'node:zlib';

export function decodePng(file) {
  const d = fs.readFileSync(file);
  if (d.readUInt32BE(0) !== 0x89504e47) throw new Error('not png ' + file);
  let pos = 8, w = 0, h = 0, ct = 0, bd = 0; const idat = [];
  while (pos < d.length) {
    const len = d.readUInt32BE(pos); const typ = d.toString('latin1', pos + 4, pos + 8); const c = d.subarray(pos + 8, pos + 8 + len); pos += 12 + len;
    if (typ === 'IHDR') { w = c.readUInt32BE(0); h = c.readUInt32BE(4); bd = c[8]; ct = c[9]; if (c[12]) throw new Error('interlaced not supported'); }
    else if (typ === 'IDAT') idat.push(c);
  }
  if (bd !== 8) throw new Error('bd ' + bd);
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4 }[ct]; const bpp = ch; const stride = w * bpp;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const out = Buffer.alloc(stride * h); let prev = Buffer.alloc(stride); let p = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[p++]; const line = Buffer.from(raw.subarray(p, p + stride)); p += stride;
    if (ft === 1) for (let i = bpp; i < stride; i++) line[i] = (line[i] + line[i - bpp]) & 255;
    else if (ft === 2) for (let i = 0; i < stride; i++) line[i] = (line[i] + prev[i]) & 255;
    else if (ft === 3) for (let i = 0; i < stride; i++) { const a = i >= bpp ? line[i - bpp] : 0; line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255; }
    else if (ft === 4) for (let i = 0; i < stride; i++) { const a = i >= bpp ? line[i - bpp] : 0; const b = prev[i]; const cc = i >= bpp ? prev[i - bpp] : 0; const pa = Math.abs(b - cc), pb = Math.abs(a - cc), pc = Math.abs(a + b - 2 * cc); const pr = pa <= pb && pa <= pc ? a : (pb <= pc ? b : cc); line[i] = (line[i] + pr) & 255; }
    line.copy(out, y * stride); prev = line;
  }
  return { w, h, ch, data: out };
}

export function diff(a, b) {
  const A = decodePng(a), B = decodePng(b);
  if (A.w !== B.w || A.h !== B.h || A.ch !== B.ch) throw new Error('size mismatch');
  const n = A.w * A.h; let changed = 0, sumAbs = 0, maxAbs = 0; let minX = 1e9, minY = 1e9, maxX = -1, maxY = -1;
  const hist = new Array(8).fill(0); const rows = new Array(A.h).fill(0);
  for (let i = 0; i < n; i++) {
    let dd = 0;
    for (let c = 0; c < 3; c++) dd = Math.max(dd, Math.abs(A.data[i * A.ch + c] - B.data[i * A.ch + c]));
    if (A.ch === 4) dd = Math.max(dd, Math.abs(A.data[i * A.ch + 3] - B.data[i * A.ch + 3]));
    if (dd > 0) { changed++; sumAbs += dd; if (dd > maxAbs) maxAbs = dd; hist[Math.min(7, dd > 64 ? 7 : Math.floor(Math.log2(dd)) + 1)]++; rows[Math.floor(i / A.w)]++; const x = i % A.w, y = Math.floor(i / A.w); if (x < minX) minX = x; if (y < minY) minY = y; if (x > maxX) maxX = x; if (y > maxY) maxY = y; }
  }
  // bands of 60 rows to show where changes are
  const bands = []; for (let y = 0; y < A.h; y += 60) bands.push({ y, n: rows.slice(y, y + 60).reduce((s, v) => s + v, 0) });
  return { w: A.w, h: A.h, changed, pct: +(changed * 100 / n).toFixed(4), meanAbsMaxChan: changed ? +(sumAbs / changed).toFixed(3) : 0, maxAbs, bbox: changed ? [minX, minY, maxX, maxY] : null, hist: { '1': hist[1], '2-3': hist[2], '4-7': hist[3], '8-15': hist[4], '16-31': hist[5], '32-63': hist[6], '64+': hist[7] }, bands: bands.filter((b) => b.n > 0) };
}


if (process.argv[1] && process.argv[1].endsWith('diff_r42.mjs')) {
  const pairs = process.argv.slice(2);
  const res = {};
  for (let i = 0; i + 1 < pairs.length; i += 2) {
    res[pairs[i]] = diff(pairs[i], pairs[i + 1]);
    console.log(pairs[i], 'vs', pairs[i + 1], JSON.stringify(res[pairs[i]]));
  }
  fs.writeFileSync(process.env.R42_DIFF_OUT || 'results/r42-diff.json', JSON.stringify(res, null, 2));

}
