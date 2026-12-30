// Minimal PNG decoder + survey of raw sprite pages: colour modes, grayscale-ness of main in player zones.
import fs from 'node:fs';
import zlib from 'node:zlib';

export function decodePng(file) {
  const b = fs.readFileSync(file);
  let pos = 8, w = 0, h = 0, ct = 0, bd = 0, idat = [], plte = null, trns = null;
  while (pos < b.length) {
    const len = b.readUInt32BE(pos), type = b.toString('ascii', pos + 4, pos + 8);
    const data = b.subarray(pos + 8, pos + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); bd = data[8]; ct = data[9]; if (data[12] !== 0) throw new Error('interlaced ' + file); }
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'PLTE') plte = data;
    else if (type === 'tRNS') trns = data;
    pos += 12 + len;
  }
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4, 3: 1 }[ct];
  if (ct === 3) throw new Error('paletted ' + file);
  if (bd !== 8) throw new Error('bitdepth ' + bd + ' ' + file);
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
  return { w, h, ch, ct, data: out };
}

if (process.argv[1] && process.argv[1].endsWith('png_probe.mjs')) {
  const dir = 'playback/assetpack/sprites';
  const sids = fs.readdirSync(dir);
  const stats = { sprites: 0, withPlayer: 0, maskModes: {}, shadowModes: {}, mainModes: {}, nonGrayInMask: [], mainDimMismatch: 0, maskDimMismatch: 0, totalMaskPositive: 0, totalMaskPx: 0, alphaNotBinary: [] };
  for (const sid of sids) {
    const mf = `${dir}/${sid}/meta.json`; if (!fs.existsSync(mf)) continue;
    const meta = JSON.parse(fs.readFileSync(mf, 'utf8')); stats.sprites++;
    for (const pg of meta.pages || []) {
      const f = pg.files || {};
      if (!f.player) continue; stats.withPlayer++;
      const mp = `${dir}/${sid}/${f.main.path.split('/').pop()}`;
      if (!fs.existsSync(mp)) continue;
      const mi = decodePng(mp), mk = decodePng(`${dir}/${sid}/${f.player.path.split('/').pop()}`);
      stats.mainModes[mi.ct] = (stats.mainModes[mi.ct] || 0) + 1; stats.maskModes[mk.ct] = (stats.maskModes[mk.ct] || 0) + 1;
      if (f.shadow) { const s = decodePng(`${dir}/${sid}/${f.shadow.path.split('/').pop()}`); stats.shadowModes[s.ct] = (stats.shadowModes[s.ct] || 0) + 1; }
      if (mi.w !== mk.w || mi.h !== mk.h || mi.w !== pg.width || mi.h !== pg.height) stats.mainDimMismatch++;
      let nongray = 0, npos = 0;
      for (let i = 0; i < mi.w * mi.h; i++) {
        const a = mi.data[i * mi.ch + 3]; const M = mk.data[i * mk.ch];
        if (mi.ch === 4 && a !== 0 && a !== 255) { if (stats.alphaNotBinary.length < 5) stats.alphaNotBinary.push([sid, a]); }
        if (M > 0) { npos++; stats.totalMaskPositive++; if (mi.data[i * mi.ch] !== mi.data[i * mi.ch + 1] || mi.data[i * mi.ch + 1] !== mi.data[i * mi.ch + 2]) nongray++; }
        stats.totalMaskPx++;
      }
      if (nongray) stats.nonGrayInMask.push({ sid, page: pg.index, nongray, npos });
    }
  }
  stats.nonGrayInMaskCount = stats.nonGrayInMask.length; stats.nonGrayInMask = stats.nonGrayInMask.slice(0, 20);
  console.log(JSON.stringify(stats, null, 1));
}
