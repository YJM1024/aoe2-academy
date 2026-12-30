#!/usr/bin/env node
// R47 E1b shot comparison, dependency-free: minimal PNG decoder (8-bit RGB/RGBA, non-interlaced) via node:zlib,
// then byte/pixel compare of natural-play screenshots vs seek-reference screenshots of the same frame.
// Usage: node compare_pngs.mjs [--shots <dir>] [--out <file>]
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const SHOTS = arg('shots', path.join(WORK, 'results', 'shots'));
const OUT = arg('out', path.join(WORK, 'results', 'shot-compare.json'));
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');

function decodePng(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not png');
  let off = 8, w = 0, h = 0, bitDepth = 0, colorType = 0, interlace = 0; const idat = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off); const type = buf.toString('ascii', off + 4, off + 8); const data = buf.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); bitDepth = data[8]; colorType = data[9]; interlace = data[12]; }
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  if (bitDepth !== 8 || interlace !== 0 || (colorType !== 2 && colorType !== 6)) throw new Error(`unsupported png bitDepth=${bitDepth} colorType=${colorType} interlace=${interlace}`);
  const bpp = colorType === 2 ? 3 : 4; const stride = w * bpp;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const out = Buffer.alloc(w * bpp * h);
  let p = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[p++];
    const row = raw.subarray(p, p + stride); p += stride;
    const o = y * stride, prev = o - stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[o + x - bpp] : 0; const b = y > 0 ? out[prev + x] : 0; const c = x >= bpp && y > 0 ? out[prev + x - bpp] : 0;
      let v = row[x];
      if (ft === 1) v += a; else if (ft === 2) v += b; else if (ft === 3) v += (a + b) >> 1;
      else if (ft === 4) { const pp = a + b - c; const pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? b : c); }
      else if (ft !== 0) throw new Error('bad filter ' + ft);
      out[o + x] = v & 255;
    }
  }
  return { w, h, bpp, px: out };
}

function cmpPair(a, b) {
  const r = { a: path.basename(a), b: path.basename(b) };
  if (!fs.existsSync(a) || !fs.existsSync(b)) { r.ok = false; r.reason = 'missing'; return r; }
  const ba = fs.readFileSync(a), bb = fs.readFileSync(b);
  r.shaEqual = sha(ba) === sha(bb); r.bytesA = ba.length; r.bytesB = bb.length;
  let ia, ib;
  try { ia = decodePng(ba); ib = decodePng(bb); } catch (e) { r.ok = false; r.reason = 'decode: ' + e.message; return r; }
  r.size = [ia.w, ia.h]; r.sameSize = ia.w === ib.w && ia.h === ib.h;
  if (!r.sameSize) { r.ok = false; return r; }
  let changed = 0, maxAbs = 0, sumAbs = 0; let minX = ia.w, minY = ia.h, maxX = -1, maxY = -1; let alphaMismatch = 0;
  for (let y = 0; y < ia.h; y++) for (let x = 0; x < ia.w; x++) {
    const i = (y * ia.w + x) * ia.bpp, j = (y * ib.w + x) * ib.bpp;
    let dm = 0;
    for (let c = 0; c < 3; c++) { const d = Math.abs(ia.px[i + c] - ib.px[j + c]); if (d > dm) dm = d; sumAbs += d; }
    if (ia.bpp === 4 && ib.bpp === 4 && ia.px[i + 3] !== ib.px[j + 3]) { alphaMismatch++; if (ia.px[i + 3] !== ib.px[j + 3]) dm = Math.max(dm, 1); }
    if (dm > 0) { changed++; if (dm > maxAbs) maxAbs = dm; if (x < minX) minX = x; if (y < minY) minY = y; if (x > maxX) maxX = x; if (y > maxY) maxY = y; }
  }
  r.bppA = ia.bpp; r.bppB = ib.bpp;
  r.diffPixels = changed; r.totalPixels = ia.w * ia.h; r.diffPct = Math.round(1000000 * changed / r.totalPixels) / 10000;
  r.maxAbsDiff = maxAbs; r.meanAbsDiff = Math.round(10000 * sumAbs / (3 * r.totalPixels)) / 10000;
  r.bbox = changed ? [minX, minY, maxX + 1, maxY + 1] : null; r.identicalPixels = changed === 0; r.alphaMismatchPixels = alphaMismatch;
  r.ok = true;
  return r;
}

const out = { generatedAt: new Date().toISOString(), shotsDir: SHOTS, decoder: 'node zlib minimal PNG (8-bit RGB/RGBA)', pairs: {} };
const files = fs.readdirSync(SHOTS).sort();
const byFrame = (pre) => files.filter((f) => f.startsWith(pre) && f.endsWith('.png'));
for (const f of files) {
  if (f.startsWith('play-')) {
    const m = /^play-(\d{4})(?:-(.*))?\.png$/.exec(f); if (!m) continue;
    const fr = m[1];
    if (m[2] === undefined) out.pairs['play_vs_seek_' + fr] = cmpPair(path.join(SHOTS, f), path.join(SHOTS, 'seek-' + fr + '.png'));
    else out.pairs['play_' + f.slice(0, -4) + '_vs_seek_' + fr] = cmpPair(path.join(SHOTS, f), path.join(SHOTS, 'seek-' + fr + '.png'));
  }
}
for (const f of files) if (f.startsWith('natural-paused-')) {
  const fr = f.slice('natural-paused-'.length, -4);
  out.pairs['naturalpaused_vs_seek_' + fr] = cmpPair(path.join(SHOTS, f), path.join(SHOTS, 'seek-' + fr + '.png'));
}
if (fs.existsSync(OUT + '.extra.json')) {
  const ex = JSON.parse(fs.readFileSync(OUT + '.extra.json', 'utf8'));
  for (const [k, [a, b]] of Object.entries(ex)) out.pairs[k] = cmpPair(path.resolve(SHOTS, a), path.resolve(SHOTS, b));
}
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
let nIdentical = 0, nPairs = 0;
for (const [k, v] of Object.entries(out.pairs)) {
  nPairs++; if (v.identicalPixels) nIdentical++;
  console.log(k, 'ok=', v.ok, 'sameSize=', v.sameSize, 'shaEqual=', v.shaEqual, 'diffPix=', v.diffPixels, 'diffPct=', v.diffPct, 'maxAbs=', v.maxAbsDiff, 'bbox=', JSON.stringify(v.bbox), v.reason || '');
}
console.log(`TOTAL pairs=${nPairs} identical=${nIdentical}`);
