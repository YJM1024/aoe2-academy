#!/usr/bin/env python3
"""W1-FOG-FAST deterministic patch: production app.js (fog=live JS pixel loop) -> Canvas/GPU compositor candidate.

Reads  work/w1-fog-fast/snapshot/app.js  (sha256 8907e56c... = production opt-in fog build)
Writes work/w1-fog-fast/variants/fog-fast.js
No production file is modified.

Only these regions change:
  A) after `const FOG_LIVE_STATS = {...};` add the tile-window layer builder + compositor constants.
  B) inside draw(): replace the getImageData + per-pixel Math.floor inverse-projection loop + putImageData
     with two transformed drawImage passes (source-over for dark class 0 + out-of-map, multiply for dim class 1).
The ?fog=fit path (18 embedded grids, same fitted field) is routed through the same compositor.
"""
import hashlib
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
W = HERE.parent
SRC = W / "snapshot" / "app.js"
OUT = W / "variants" / "fog-fast.js"
EXPECT_SRC = "8907e56cba944b193fcf3df304deb909850b8a8801c45ba7b0e157726e0907a2"

src = SRC.read_text()
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == EXPECT_SRC, "unexpected source app.js hash"

HELPERS = r'''
// ---- W1-FOG-FAST: tile layers composited on the canvas instead of a per-pixel JS loop -----------------------------
// Old fog pass: ctx.getImageData(0,0,1920,1080) + a 2,073,600-iteration Math.floor inverse-projection loop +
// ctx.putImageData (~46 ms of JS per draw in headless --disable-gpu; W5 N=5: true draw 10.58 -> 56.56 ms).
// Here the 120x120 class grid is turned, per visible tile window, into two small RGBA canvases and drawn onto #map
// with the same affine tile->screen mapping the old loop inverted (sx=960+(tx+ty-u)*48s, sy=540+((ty-tx)/2-v)*48s),
// nearest-neighbour sampling (imageSmoothingEnabled=false), so every screen pixel reads the same tile class:
//   class 1 (explored, not visible): opaque RGB(191,171,148) via globalCompositeOperation='multiply' (dest *= 191/255,171/255,148/255)
//   class 0 (unexplored) or tx/ty outside the 120x120 grid: opaque RGB(8,4,0) via 'source-over'
//   class 2 (visible): alpha 0 in both layers -> untouched
// The JS cost per draw becomes two drawImage calls; rasterisation/blending is Canvas2D/Skia work, not a JS pixel loop.
// Colours are the 8-bit representable form of the fitted field (.75,.67,.58) -> (191,171,148); per channel the 8-bit
// multiply can differ from the old float multiply by at most 1/255 (measured: max |diff| = 1 on in-map frames).
// Layer windows are cached per grid (LRU 8) and rebuilt only when the camera changes the needed tile window.
const FOG_FAST_CAP = 8;
const FOG_FAST_DIM_BYTES = [191, 171, 148, 255], FOG_FAST_DARK_BYTES = [8, 4, 0, 255];
const FOG_FAST_LAYERS = new Map();  // Uint8Array grid -> {tx0, ty0, w, h, dimCv, darkCv}
function fogFastLayersFor(grid, tx0, ty0, w, h) {
  let L = FOG_FAST_LAYERS.get(grid);
  if (L && L.tx0 === tx0 && L.ty0 === ty0 && L.w === w && L.h === h) return L;
  const t0 = performance.now();
  const n = w * h, dimData = new Uint8Array(n * 4), darkData = new Uint8Array(n * 4);
  for (let ly = 0; ly < h; ly++) {
    const ty = ty0 + ly;
    for (let lx = 0; lx < w; lx++) {
      const tx = tx0 + lx;
      const c = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120) ? grid[ty * 120 + tx] : 0;
      const p = (ly * w + lx) * 4;
      if (c === 1) { dimData[p] = FOG_FAST_DIM_BYTES[0]; dimData[p + 1] = FOG_FAST_DIM_BYTES[1]; dimData[p + 2] = FOG_FAST_DIM_BYTES[2]; dimData[p + 3] = 255; }
      else if (c === 0) { darkData[p] = FOG_FAST_DARK_BYTES[0]; darkData[p + 1] = FOG_FAST_DARK_BYTES[1]; darkData[p + 2] = FOG_FAST_DARK_BYTES[2]; darkData[p + 3] = 255; }
    }
  }
  const mk = (data) => {
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const cx = cv.getContext('2d'); const im = cx.createImageData(w, h); im.data.set(data); cx.putImageData(im, 0, 0);
    return cv;
  };
  L = { tx0, ty0, w, h, dimCv: mk(dimData), darkCv: mk(darkData) };
  FOG_FAST_LAYERS.delete(grid); FOG_FAST_LAYERS.set(grid, L);
  while (FOG_FAST_LAYERS.size > FOG_FAST_CAP) FOG_FAST_LAYERS.delete(FOG_FAST_LAYERS.keys().next().value);
  if (FOG_LIVE) { const tb = performance.now() - t0; FOG_LIVE_STATS.fastLayersBuilt++; FOG_LIVE_STATS.lastFastBuildMs = Math.round(tb * 10) / 10; FOG_LIVE_STATS.fastBuildMsTotal += tb; }
  return L;
}
'''

anchor_a = "const FOG_LIVE_STATS = { policy: FOG_POLICY, fetched: 0, bytes: 0, fetchErrors: 0, lastError: null, lastFetchMs: 0, fetchMsTotal: 0, applies: 0, lastApplyMs: 0, applyMsTotal: 0, lastLatencyMs: null, latencySamples: 0, latencyMsTotal: 0, latencyMsMax: 0, evictions: 0 };\n"
assert src.count(anchor_a) == 1, "FOG_LIVE_STATS anchor count != 1"
old_stats = "latencySamples: 0, latencyMsTotal: 0, latencyMsMax: 0, evictions: 0 };"
new_stats = "latencySamples: 0, latencyMsTotal: 0, latencyMsMax: 0, evictions: 0, fastLayersBuilt: 0, lastFastBuildMs: 0, fastBuildMsTotal: 0 };"
assert src.count(old_stats) == 1
anchor_new = anchor_a.replace(old_stats, new_stats)
assert anchor_new != anchor_a
src = src.replace(anchor_a, anchor_new + HELPERS, 1)

start = "  if (fogGridNow) {\n    const tFog0 = performance.now();\n    const P = FOG_MODE === 'fit' ? FOG_PRESETS[FOG_MODE] : FOG_LIVE_FIELD, grid = fogGridNow"
i0 = src.find(start)
assert i0 >= 0 and src.find(start, i0 + 1) < 0, "fog apply block start not unique"
end_marker = "  // W2 HP bars: drawn after the world post-pass (vignette)"
i1 = src.find(end_marker, i0)
assert i1 > i0, "end marker not found"
old_block = src[i0:i1]
assert "getImageData(0, 0, 1920, 1080)" in old_block and "putImageData(im, 0, 0)" in old_block, "old block mismatch"

NEW_BLOCK = r'''  if (fogGridNow) {
    const tFog0 = performance.now();
    const kk = 48 * cam.s, cu = cam.u, cv = cam.v;
    // W1-FOG-FAST: same tile<->screen affine map the old inverse loop used, applied to two small layers.
    //   tx = floor(U/2 - V), ty = floor(U/2 + V)   <=>   sx = 960 + (tx + ty - u)*48s, sy = 540 + ((ty - tx)/2 - v)*48s
    // Tile window covering every screen pixel (tx centre = cu/2-cv, ty centre = cu/2+cv, half-extent 1020/kk):
    // out-of-grid tiles are class 0 (unexplored) exactly like the old `: 0` fallback.
    const txc = cu * 0.5 - cv, tyc = cu * 0.5 + cv, half = 1020 / kk;
    const tx0 = Math.floor(txc - half) - 1, ty0 = Math.floor(tyc - half) - 1;
    const w = Math.ceil(txc + half) + 2 - tx0, h = Math.ceil(tyc + half) + 2 - ty0;
    const L = fogFastLayersFor(fogGridNow, tx0, ty0, w, h);
    ctx.save();
    ctx.setTransform(kk, -kk * 0.5, kk, kk * 0.5, 960 + (tx0 + ty0 - cu) * kk, 540 + ((ty0 - tx0) * 0.5 - cv) * kk);
    ctx.imageSmoothingEnabled = false;
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(L.darkCv, 0, 0);      // class 0 + out-of-map -> RGB(8,4,0)
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(L.dimCv, 0, 0);       // class 1 -> dest * (191,171,148)/255 ; class 2 transparent in both layers
    ctx.restore();
    if (FOG_LIVE) {
      const tf = performance.now() - tFog0;
      FOG_LIVE_STATS.applies++; FOG_LIVE_STATS.lastApplyMs = Math.round(tf * 10) / 10; FOG_LIVE_STATS.applyMsTotal += tf;
      FOG_LIVE_STATS.lastAppliedFrame = f; FOG_LIVE_STATS.lastAppliedAt = Math.round(performance.now());
      const rq = FOG_LIVE_REQAT.get(f);
      if (rq != null) { FOG_LIVE_REQAT.delete(f); const lat = performance.now() - rq; FOG_LIVE_STATS.latencySamples++; FOG_LIVE_STATS.latencyMsTotal += lat; FOG_LIVE_STATS.lastLatencyMs = Math.round(lat * 10) / 10; if (lat > FOG_LIVE_STATS.latencyMsMax) FOG_LIVE_STATS.latencyMsMax = Math.round(lat * 10) / 10; }
    }
  }
'''
src = src[:i0] + NEW_BLOCK + src[i1:]

old_state = "getFogState() { return { mode: FOG_MODE || (FOG_LIVE ? 'live' : null), live: FOG_LIVE,"
new_state = "getFogState() { return { mode: FOG_MODE || (FOG_LIVE ? 'live' : null), live: FOG_LIVE, compositor: 'canvas-2d-source-over+multiply',"
assert src.count(old_state) == 1
src = src.replace(old_state, new_state, 1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(src)
print("wrote", OUT, len(src.encode()), "bytes sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
