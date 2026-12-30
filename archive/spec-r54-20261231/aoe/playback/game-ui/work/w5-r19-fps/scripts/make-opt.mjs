// W5-R19 candidate generator: builds work-only instrumented variants from the frozen snapshot.
// Usage: node scripts/make-opt.mjs  → variants/app.opt1-tintcache.js, variants/app.opt2-cellcache.js
// Candidate patches (no timing code added, so A/B timing against stock snapshot/app.js is apples-to-apples):
//  opt1: cache the runtime team-colour overlay for lite L8 mask players (key: main page cell + mask cell + team + half-res size).
//  opt2: additionally cache the fully composed player cell (main cell + team overlay at native cell size) so a cache hit is ONE drawImage.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const ROOT = path.resolve(import.meta.dirname, '..');
const SRC = path.join(ROOT, 'snapshot', 'app.js');
const stock = fs.readFileSync(SRC, 'utf8');
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');

const once = (hay, needle, label) => { const n = hay.split(needle).length - 1; if (n !== 1) throw new Error(label + ': expected exactly 1 match, found ' + n); return hay.indexOf(needle); };

function opt1(s) {
  const skip = "                    const tTint = performance.now();\n                    const tw = Math.max(1, Math.ceil(gw / 2)), th = Math.max(1, Math.ceil(gh / 2));\n";
  const i0 = once(s, skip, 'opt1 skip');
  const c0 = i0 + skip.length;
  const endMarker = "                    bc.putImageData(ST.apTintOut, 0, 0);\n";
  const e0 = s.indexOf(endMarker, c0); if (e0 < 0) throw new Error('opt1 end missing');
  if (s.indexOf(endMarker, e0 + 1) >= 0) throw new Error('opt1 end not unique');
  const compute = s.slice(c0, e0 + endMarker.length);
  if (!compute.includes('ac.getImageData(0, 0, tw, th).data')) throw new Error('opt1 compute slice unexpected');
  const newSeg = [
    "                    const tTint = performance.now();",
    "                    const tw = Math.max(1, Math.ceil(gw / 2)), th = Math.max(1, Math.ceil(gh / 2));",
    "                    // W5-R19 opt1: team-colour overlay is a pure function of (main cell, mask cell, team colour); cache it per key.",
    "                    if (!ST.apTintCache) ST.apTintCache = new Map();",
    "                    const __tk = fr.url + '|' + gx + ',' + gy + ',' + gw + ',' + gh + '|' + want.player.url + '|' + (want.player.srcW || gw / 2) + ',' + (want.player.srcH || gh / 2) + '|' + cid + '|' + tw + 'x' + th;",
    "                    let __tc = ST.apTintCache.get(__tk);",
    "                    if (__tc && (__tc.width !== tw || __tc.height !== th)) __tc = null;",
    "                    if (!__tc) {",
    compute.replace(/^/gm, '  '),
    "                      __tc = document.createElement('canvas'); __tc.width = tw; __tc.height = th;",
    "                      __tc.getContext('2d', { willReadFrequently: true }).putImageData(ST.apTintOut, 0, 0);",
    "                      ST.apTintCache.set(__tk, __tc);",
    "                      if (ST.apTintCache.size > 1536) { for (const __k of [...ST.apTintCache.keys()].slice(0, 256)) ST.apTintCache.delete(__k); }",
    "                    }",
    "                    sc.drawImage(__tc, 0, 0, tw, th, 0, 0, gw, gh);",
    "",
  ].join('\n');
  let restIdx = e0 + endMarker.length;
  const drawB = '                    sc.drawImage(ST.apTintB, 0, 0, tw, th, 0, 0, gw, gh);\n';
  if (!s.startsWith(drawB, restIdx)) throw new Error('opt1: expected old tint blit right after putImageData');
  restIdx += drawB.length;
  return s.slice(0, i0) + newSeg + s.slice(restIdx);
}

function opt2(s) {
  const anchor = "                  const sc = apScratchFor(gw, gh);\n                  sc.globalAlpha = 1; sc.globalCompositeOperation = 'source-over';\n";
  const a1 = once(s, anchor, 'opt2 start');
  const tailMarker = "                  ctx.drawImage(ST.apScratch, 0, 0, gw, gh, dx, dy, dw, dh);\n                  rs.apLayerCompositeCalls++;\n";
  const b1 = s.indexOf(tailMarker, a1); if (b1 < 0) throw new Error('opt2 tail missing');
  const core = s.slice(a1, b1);
  if (!core.trimEnd().endsWith("sc.globalCompositeOperation = 'source-over';")) throw new Error('opt2 core does not end with scratch reset: ' + JSON.stringify(core.slice(-80)));
  const head = [
    "                  // W5-R19 opt2: cache the fully composed player cell (main cell + team overlay) at native cell size.",
    "                  if (!ST.apCellCache) { ST.apCellCache = new Map(); ST.apCellCacheBytes = 0; }",
    "                  const __ck = fr.url + '|' + gx + ',' + gy + ',' + gw + ',' + gh + '|' + want.player.url + '|' + (want.player.srcW || gw / 2) + ',' + (want.player.srcH || gh / 2) + '|' + cid + '|' + (want.player.mask ? 'm' + Math.max(1, Math.ceil(gw / 2)) + 'x' + Math.max(1, Math.ceil(gh / 2)) : 'p');",
    "                  let __cc = ST.apCellCache.get(__ck);",
    "                  if (__cc && (__cc.width !== gw || __cc.height !== gh)) __cc = null;",
    "                  if (!__cc) {",
  ].join('\n') + '\n';
  const tail = [
    "                    __cc = document.createElement('canvas'); __cc.width = gw; __cc.height = gh;",
    "                    __cc.getContext('2d').drawImage(ST.apScratch, 0, 0);",
    "                    ST.apCellCache.set(__ck, __cc); ST.apCellCacheBytes += gw * gh * 4;",
    "                    while (ST.apCellCacheBytes > 33554432 && ST.apCellCache.size > 1) { const __k0 = ST.apCellCache.keys().next().value; const __v0 = ST.apCellCache.get(__k0); ST.apCellCache.delete(__k0); ST.apCellCacheBytes -= __v0.width * __v0.height * 4; }",
    "                  }",
    "                  ctx.drawImage(__cc, 0, 0, gw, gh, dx, dy, dw, dh);",
    "                  rs.apLayerCompositeCalls++;",
    "",
  ].join('\n');
  return s.slice(0, a1) + head + core + tail + s.slice(b1 + tailMarker.length);
}


function opt2direct(s) {
  const a0 = once(s, "                  const sc = apScratchFor(gw, gh);\n", 'opt2d scratch');
  const a1 = a0 + "                  const sc = apScratchFor(gw, gh);\n".length;
  const tailMarker = "                  ctx.drawImage(ST.apScratch, 0, 0, gw, gh, dx, dy, dw, dh);\n                  rs.apLayerCompositeCalls++;\n";
  const b1 = s.indexOf(tailMarker, a1); if (b1 < 0) throw new Error('opt2d tail missing');
  const core = s.slice(a1, b1);
  if (!core.trimEnd().endsWith("sc.globalCompositeOperation = 'source-over';")) throw new Error('opt2d core unexpected');
  const head = [
    "                  // W5-R19 opt2d: compose the player cell (main + team overlay) directly into a per-cell cache canvas, then one drawImage per frame.",
    "                  if (!ST.apCellCache) { ST.apCellCache = new Map(); ST.apCellCacheBytes = 0; }",
    "                  const __ck = fr.url + '|' + gx + ',' + gy + ',' + gw + ',' + gh + '|' + want.player.url + '|' + (want.player.srcW || gw / 2) + ',' + (want.player.srcH || gh / 2) + '|' + cid + '|' + (want.player.mask ? 'm' + Math.max(1, Math.ceil(gw / 2)) + 'x' + Math.max(1, Math.ceil(gh / 2)) : 'p');",
    "                  let __cc = ST.apCellCache.get(__ck);",
    "                  if (__cc && (__cc.width !== gw || __cc.height !== gh)) __cc = null;",
    "                  if (!__cc) {",
    "                    __cc = document.createElement('canvas'); __cc.width = gw; __cc.height = gh;",
    "                    const sc = __cc.getContext('2d');",
  ].join('\n') + '\n';
  const tail = [
    "                    ST.apCellCache.set(__ck, __cc); ST.apCellCacheBytes += gw * gh * 4;",
    "                    while (ST.apCellCacheBytes > 33554432 && ST.apCellCache.size > 1) { const __k0 = ST.apCellCache.keys().next().value; const __v0 = ST.apCellCache.get(__k0); ST.apCellCache.delete(__k0); ST.apCellCacheBytes -= __v0.width * __v0.height * 4; }",
    "                  }",
    "                  ctx.drawImage(__cc, 0, 0, gw, gh, dx, dy, dw, dh);",
    "                  rs.apLayerCompositeCalls++;",
    "",
  ].join('\n');
  return s.slice(0, a0) + head + core + tail + s.slice(b1 + tailMarker.length);
}

const opt1src = opt1(stock);
const opt2src = opt2(opt1src);
const opt2dsrc = opt2direct(opt1src);
for (const [name, src] of [['opt1-tintcache', opt1src], ['opt2-cellcache', opt2src], ['opt2-directcell', opt2dsrc]]) {
  const f = path.join(ROOT, 'variants', 'app.' + name + '.js');
  fs.writeFileSync(f, src);
  console.log(name, src.length, 'bytes', 'sha256', sha(src).slice(0, 16));
}
fs.writeFileSync(path.join(ROOT, 'variants', 'PATCHES.diff'), '');
console.log('stock app.js sha256', sha(stock));
