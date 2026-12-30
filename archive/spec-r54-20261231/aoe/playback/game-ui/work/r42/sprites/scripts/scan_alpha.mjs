#!/usr/bin/env node
// r42-sprites SP-21: scan lite/decay-lite main pages for alpha values that are neither 0 nor 255.
// A binary alpha page makes "direct drawImage" identical to the shader's >=0.5 hard cut.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PB = path.resolve(HERE, '..', '..', '..', '..', '..'); // playback/
const roots = [
  path.join(PB, 'assetpack-lite', 'pages'),
  path.join(PB, 'renderpack', 'decay-lite-tight', 'pages'),
  path.join(PB, 'renderpack', 'decay-lite', 'pages'),
];
function walk(dir, out) { for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, e.name); if (e.isDirectory()) walk(p, out); else out.push(p); } return out; }
function alphaHist(file) {
  const d = fs.readFileSync(file);
  let pos = 8, w = 0, h = 0, ct = 0, bd = 0; const idat = [];
  while (pos < d.length) {
    const len = d.readUInt32BE(pos); const typ = d.toString('latin1', pos + 4, pos + 8); const c = d.subarray(pos + 8, pos + 8 + len); pos += 12 + len;
    if (typ === 'IHDR') { w = c.readUInt32BE(0); h = c.readUInt32BE(4); bd = c[8]; ct = c[9]; if (c[12]) return { err: 'interlaced' }; }
    else if (typ === 'IDAT') idat.push(c);
  }
  if (bd !== 8 || (ct !== 6 && ct !== 2)) return { ct, bd, nonBinary: 0, note: 'no alpha channel' };
  const ch = ct === 6 ? 4 : 3, bpp = ch, stride = w * ch;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const out = Buffer.alloc(stride * h); let prev = Buffer.alloc(stride); let p = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[p++]; const line = Buffer.from(raw.subarray(p, p + stride)); p += stride;
    if (ft === 1) for (let i = bpp; i < stride; i++) line[i] = (line[i] + line[i - bpp]) & 255;
    else if (ft === 2) for (let i = 0; i < stride; i++) line[i] = (line[i] + prev[i]) & 255;
    else if (ft === 3) for (let i = 0; i < stride; i++) { const a = i >= bpp ? line[i - bpp] : 0; line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255; }
    else if (ft === 4) for (let i = 0; i < stride; i++) { const a = i >= bpp ? line[i - bpp] : 0; const b = prev[i]; const cc = i >= bpp ? prev[i - bpp] : 0; const pa = Math.abs(b - cc), pb = Math.abs(a - cc), pc = Math.abs(a + b - 2 * cc); line[i] = (line[i] + (pa <= pb && pa <= pc ? a : (pb <= pc ? b : cc))) & 255; }
    line.copy(out, y * stride); prev = line;
  }
  if (ct !== 6) return { ct, bd, nonBinary: 0, note: 'opaque RGB' };
  let nonBinary = 0, semi = 0, half = 0;
  for (let i = 3; i < out.length; i += 4) { const a = out[i]; if (a !== 0 && a !== 255) { nonBinary++; if (a < 128) semi++; else if (a === 128) half++; } }
  return { ct, bd, nonBinary, below128: semi, eq128: half };
}
const res = { scannedAt: new Date().toISOString(), roots: {} };
for (const root of roots) {
  if (!fs.existsSync(root)) { res.roots[root] = { missing: true }; continue; }
  const files = walk(root, []).filter((f) => f.endsWith('.png') && (/[_/-]main\.png$/.test(f) || /\/p\d+\.png$/.test(f) || /[-_]main[-_]/i.test(path.basename(f))));
  const r = { files: files.length, nonBinaryFiles: 0, maxNonBinary: 0, below128Total: 0, examples: [] };
  for (const f of files) {
    let h; try { h = alphaHist(f); } catch (e) { r.errors = (r.errors || 0) + 1; continue; }
    if (h.nonBinary > 0) { r.nonBinaryFiles++; if (h.nonBinary > r.maxNonBinary) r.maxNonBinary = h.nonBinary; r.below128Total += h.below128 || 0; if (r.examples.length < 8) r.examples.push({ file: path.relative(PB, f), nonBinary: h.nonBinary, below128: h.below128, eq128: h.eq128 }); }
  }
  res.roots[path.relative(PB, root)] = r;
}
fs.writeFileSync(path.join(HERE, '..', 'results', process.env.R42_ALPHA_OUT || 'r42-alpha-scan.json'), JSON.stringify(res, null, 2));
console.log(JSON.stringify(res, null, 1));
