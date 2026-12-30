#!/usr/bin/env node
// Visualise pixel differences between two screenshots: writes a PNG (same size) where differing pixels are
// painted red (intensity scaled by max channel diff) on a dimmed grayscale copy of the first image.
// Usage: node diffviz_r47.mjs <a.png> <b.png> <out.png> [threshold]
import fs from 'node:fs';
import zlib from 'node:zlib';
function decodePng(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not png');
  let off = 8, w = 0, h = 0, bitDepth = 0, colorType = 0, interlace = 0; const idat = [];
  while (off < buf.length) { const len = buf.readUInt32BE(off); const type = buf.toString('ascii', off + 4, off + 8); const data = buf.subarray(off + 8, off + 8 + len); if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); bitDepth = data[8]; colorType = data[9]; interlace = data[12]; } else if (type === 'IDAT') idat.push(data); else if (type === 'IEND') break; off += 12 + len; }
  if (bitDepth !== 8 || interlace !== 0 || (colorType !== 2 && colorType !== 6)) throw new Error('unsupported png');
  const bpp = colorType === 2 ? 3 : 4; const stride = w * bpp; const raw = zlib.inflateSync(Buffer.concat(idat)); const out = Buffer.alloc(w * bpp * h); let p = 0;
  for (let y = 0; y < h; y++) { const ft = raw[p++]; const row = raw.subarray(p, p + stride); p += stride; const o = y * stride, prev = o - stride; for (let x = 0; x < stride; x++) { const a = x >= bpp ? out[o + x - bpp] : 0; const b = y > 0 ? out[prev + x] : 0; const c = x >= bpp && y > 0 ? out[prev + x - bpp] : 0; let v = row[x]; if (ft === 1) v += a; else if (ft === 2) v += b; else if (ft === 3) v += (a + b) >> 1; else if (ft === 4) { const pp = a + b - c; const pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; } else if (ft !== 0) throw new Error('bad filter ' + ft); out[o + x] = v & 255; } }
  return { w, h, bpp, px: out };
}
function crc32(buf) { let c, crc = 0xffffffff; for (let n = 0; n < buf.length; n++) { c = (crc ^ buf[n]) & 0xff; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; crc = (crc >>> 8) ^ c; } return (crc ^ 0xffffffff) >>> 0; }
function chunk(type, data) { const len = Buffer.alloc(4); len.writeUInt32BE(data.length); const td = Buffer.concat([Buffer.from(type, 'ascii'), data]); const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td)); return Buffer.concat([len, td, crc]); }
function encodePng(w, h, rgb) { const sig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]); const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2; ihdr[10] = 0; ihdr[11] = 0; ihdr[12] = 0; const stride = w * 3; const raw = Buffer.alloc((stride + 1) * h); for (let y = 0; y < h; y++) { raw[y * (stride + 1)] = 0; rgb.copy(raw, y * (stride + 1) + 1, y * stride, (y + 1) * stride); } return Buffer.concat([sig, chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]); }
const [a, b, out, thrRaw] = process.argv.slice(2); const thr = Number(thrRaw || 1);
const A = decodePng(fs.readFileSync(a)), B = decodePng(fs.readFileSync(b));
const rgb = Buffer.alloc(A.w * 3 * A.h); let n = 0;
for (let y = 0; y < A.h; y++) for (let x = 0; x < A.w; x++) { const i = (y * A.w + x) * A.bpp, j = (y * B.w + x) * B.bpp; let d = 0; for (let c = 0; c < 3; c++) { const v = Math.abs(A.px[i + c] - B.px[j + c]); if (v > d) d = v; } const g = (A.px[i] + A.px[i + 1] + A.px[i + 2]) / 6 | 0; const o = (y * A.w + x) * 3; if (d >= thr) { rgb[o] = 255; rgb[o + 1] = g >> 1; rgb[o + 2] = g >> 1; n++; } else { rgb[o] = g; rgb[o + 1] = g; rgb[o + 2] = g; } }
fs.writeFileSync(out, encodePng(A.w, A.h, rgb)); console.log(JSON.stringify({ a, b, out, threshold: thr, diff: n }));
