// Node BMP diff for the two paused-interp screenshots (sips-converted), no external deps.
import fs from 'node:fs';
const A = fs.readFileSync('tmp/diff/on.bmp'), B = fs.readFileSync('tmp/diff/off.bmp');
const off = A.readUInt32LE(10); const w = A.readInt32LE(18), h = Math.abs(A.readInt32LE(22)); const bpp = A.readUInt16LE(28);
const bytes = bpp / 8; const stride = Math.ceil(w * bytes / 4) * 4;
console.log('bmp', { w, h, bpp, off, stride, sizeA: A.length, sizeB: B.length });
let diffPx = 0, max = 0, gt8 = 0, gt32 = 0;
let minX = 1e9, maxX = -1, minY = 1e9, maxY = -1;
const regions = { minimap: [0, 760, 300, 1080], 'hud-top': [0, 0, 1920, 80], res: [0, 900, 500, 1080], mapmid: [400, 200, 1500, 700], rightBottom: [1500, 800, 1920, 1080], 'hud-bottom-mid': [500, 980, 1500, 1080] };
const regCount = Object.fromEntries(Object.keys(regions).map((k) => [k, 0]));
const samples = [];
for (let y = 0; y < h; y++) {
  for (let x = 0; x < w; x++) {
    const i = off + y * stride + x * bytes, j = off + y * stride + x * bytes;
    const db = Math.abs(A[i] - B[j]), dg = Math.abs(A[i + 1] - B[j + 1]), dr = Math.abs(A[i + 2] - B[j + 2]);
    const d = Math.max(db, dg, dr);
    if (d > 0) {
      diffPx++; if (d > max) max = d; if (d > 8) gt8++; if (d > 32) gt32++;
      if (x < minX) minX = x; if (x > maxX) maxX = x; if (y < minY) minY = y; if (y > maxY) maxY = y;
      for (const [k, [x0, y0, x1, y1]] of Object.entries(regions)) if (x >= x0 && x < x1 && y >= y0 && y < y1) regCount[k]++;
      if (samples.length < 12) samples.push({ x, y, on: [A[i + 2], A[i + 1], A[i]], off: [B[j + 2], B[j + 1], B[j]] });
    }
  }
}
console.log(JSON.stringify({ diffPx, max, gt8, gt32, bbox: [minX, minY, maxX, maxY], regCount, samples }, null, 0));
