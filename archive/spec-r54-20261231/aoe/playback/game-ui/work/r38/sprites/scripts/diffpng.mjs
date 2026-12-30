// Minimal PNG (8-bit RGB/RGBA, non-interlaced) decoder + diff between ?r38=1 and ?r38=0 screenshots.
// Usage: node diffpng.mjs a.png b.png out.json
import fs from 'node:fs';
import zlib from 'node:zlib';

function decode(file) {
  const b = fs.readFileSync(file);
  let pos = 8, w = 0, h = 0, ct = 0, idat = [];
  while (pos < b.length) {
    const len = b.readUInt32BE(pos), type = b.toString('ascii', pos + 4, pos + 8);
    const data = b.subarray(pos + 8, pos + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); ct = data[9]; if (data[8] !== 8 || data[12] !== 0) throw new Error('unsupported png ' + file); }
    else if (type === 'IDAT') idat.push(data);
    pos += 12 + len;
  }
  const ch = ct === 6 ? 4 : ct === 2 ? 3 : (() => { throw new Error('ct ' + ct); })();
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = w * ch, out = Buffer.alloc(w * h * ch);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], o = y * stride, i = y * (stride + 1) + 1;
    for (let x = 0; x < stride; x++) {
      const a = x >= ch ? out[o + x - ch] : 0, bb = y > 0 ? out[o + x - stride] : 0, c = (x >= ch && y > 0) ? out[o + x - stride - ch] : 0;
      let v = raw[i + x];
      if (f === 1) v += a; else if (f === 2) v += bb; else if (f === 3) v += (a + bb) >> 1;
      else if (f === 4) { const p = a + bb - c, pa = Math.abs(p - a), pb = Math.abs(p - bb), pc = Math.abs(p - c); v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? bb : c); }
      out[o + x] = v & 255;
    }
  }
  return { w, h, ch, data: out };
}
const [, , A, B, OUT] = process.argv;
const a = decode(A), b = decode(B);
if (a.w !== b.w || a.h !== b.h || a.ch !== b.ch) throw new Error('size mismatch');
let diffPx = 0, sumAbs = 0, maxAbs = 0, bbox = [a.w, a.h, -1, -1];
const rows = new Uint32Array(a.h);
for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) {
  const i = (y * a.w + x) * a.ch; let d = 0;
  for (let c = 0; c < 3; c++) { const v = Math.abs(a.data[i + c] - b.data[i + c]); d = Math.max(d, v); }
  if (d > 0) { diffPx++; rows[y]++; sumAbs += d; if (d > maxAbs) maxAbs = d; if (x < bbox[0]) bbox[0] = x; if (y < bbox[1]) bbox[1] = y; if (x > bbox[2]) bbox[2] = x; if (y > bbox[3]) bbox[3] = y; }
}
const res = { a: A, b: B, w: a.w, h: a.h, diffPx, diffPct: +(diffPx * 100 / (a.w * a.h)).toFixed(3), meanAbs: +(sumAbs / (diffPx || 1)).toFixed(2), maxAbs, bbox: diffPx ? bbox : null };
fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res));
