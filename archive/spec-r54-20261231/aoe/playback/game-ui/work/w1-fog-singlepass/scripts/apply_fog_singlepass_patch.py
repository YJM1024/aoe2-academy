#!/usr/bin/env python3
"""Build work/w1-fog-singlepass/variants/fog-singlepass.js from base-default-19cefd45.js (default-on, two drawImage
compositor). Single semantic change: ONE multiply drawImage of ONE RGBA offscreen canvas per applied frame.
  class 1 (explored-not-visible): RGB(191,171,148,255) -> dest * (191,171,148)/255   (unchanged)
  class 0 (unexplored) / out-of-grid: RGB(K0,K1,K2,255) -> dest * K/255              (was opaque (8,4,0) source-over)
  class 2 (visible): alpha 0 -> multiply leaves destination untouched
Writes variant, unified diff, prints sha256; asserts base sha."""
import hashlib, sys, difflib
from pathlib import Path
W = Path(__file__).resolve().parent.parent
BASE = W / 'base-default-19cefd45.js'
OUT = W / 'variants' / 'fog-singlepass.js'
DIFF = W / 'variants' / 'fog-singlepass.diff'
BASE_SHA = '19cefd450ca2a3b136abab17ac6b442ba84957a0460f815d648f572d1c699897'
# class0 multiply colour (R,G,B). Tuned by scripts/simulate_singlepass.py sweep + 18-ref capture verification.
K = (128, 64, 0)
if len(sys.argv) >= 5:
    K = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
src = BASE.read_text()
assert hashlib.sha256(src.encode()).hexdigest() == BASE_SHA, 'base sha mismatch'

old_comment = """// ---- W1-FOG-FAST: tile layers composited on the canvas instead of a per-pixel JS loop -----------------------------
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
"""
new_comment = """// ---- W1-FOG-SINGLEPASS: ONE multiply drawImage of ONE RGBA tile-window canvas per fogged frame --------------------
// Experiment on top of W1-FOG-FAST-DEFAULT (19cefd45): the two-pass compositor (opaque 'source-over' dark layer +
// 'multiply' dim layer = two full-window drawImage calls per frame) is collapsed into a single 'multiply' pass:
//   class 1 (explored, not visible): RGB(191,171,148,255) -> dest * (191,171,148)/255   (same dim as W1-FOG-FAST)
//   class 0 (unexplored) or tx/ty outside the 120x120 grid: RGB(K0,K1,K2,255) -> dest * K/255 (was opaque (8,4,0)
//       source-over; now multiplicative so it can share the same single layer; K tuned, see W1-FOG-SINGLEPASS report)
//   class 2 (visible): alpha 0 -> multiply leaves the destination untouched (separable blend formula, alpha_s=0)
// Same affine tile->screen mapping as the old loop inverted (sx=960+(tx+ty-u)*48s, sy=540+((ty-tx)/2-v)*48s),
// nearest-neighbour sampling (imageSmoothingEnabled=false), window cached per grid (LRU 8), rebuilt on camera change.
"""
old_consts = """const FOG_FAST_CAP = 8;
const FOG_FAST_DIM_BYTES = [191, 171, 148, 255], FOG_FAST_DARK_BYTES = [8, 4, 0, 255];
const FOG_FAST_LAYERS = new Map();  // Uint8Array grid -> {tx0, ty0, w, h, dimCv, darkCv}
"""
new_consts = """const FOG_FAST_CAP = 8;
const FOG_FAST_DIM_BYTES = [191, 171, 148, 255], FOG_FAST_DARK_BYTES = [%d, %d, %d, 255];   // W1-FOG-SINGLEPASS class0 multiply colour
const FOG_FAST_LAYERS = new Map();  // Uint8Array grid -> {tx0, ty0, w, h, fogCv}  (single RGBA layer)
""" % K
old_body = """  const n = w * h, dimData = new Uint8Array(n * 4), darkData = new Uint8Array(n * 4);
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
"""
new_body = """  const n = w * h, fogData = new Uint8Array(n * 4);   // default all-zero: class 2 stays transparent
  for (let ly = 0; ly < h; ly++) {
    const ty = ty0 + ly;
    for (let lx = 0; lx < w; lx++) {
      const tx = tx0 + lx;
      const c = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120) ? grid[ty * 120 + tx] : 0;
      const p = (ly * w + lx) * 4;
      if (c === 1) { fogData[p] = FOG_FAST_DIM_BYTES[0]; fogData[p + 1] = FOG_FAST_DIM_BYTES[1]; fogData[p + 2] = FOG_FAST_DIM_BYTES[2]; fogData[p + 3] = 255; }
      else if (c === 0) { fogData[p] = FOG_FAST_DARK_BYTES[0]; fogData[p + 1] = FOG_FAST_DARK_BYTES[1]; fogData[p + 2] = FOG_FAST_DARK_BYTES[2]; fogData[p + 3] = 255; }
    }
  }
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const cx = cv.getContext('2d'); const im = cx.createImageData(w, h); im.data.set(fogData); cx.putImageData(im, 0, 0);
  L = { tx0, ty0, w, h, fogCv: cv };
"""
old_draw = """    ctx.imageSmoothingEnabled = false;
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(L.darkCv, 0, 0);      // class 0 + out-of-map -> RGB(8,4,0)
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(L.dimCv, 0, 0);       // class 1 -> dest * (191,171,148)/255 ; class 2 transparent in both layers
    ctx.restore();"""
new_draw = """    ctx.imageSmoothingEnabled = false;
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(L.fogCv, 0, 0);       // W1-FOG-SINGLEPASS: one multiply layer: class1 * (191,171,148)/255, class0/out-of-map * (%d,%d,%d)/255, class2 transparent
    ctx.restore();""" % K
old_cc = "compositor: 'canvas-2d-source-over+multiply'"
new_cc = "compositor: 'canvas-2d-multiply-single'"
for name, a, b in [('comment', old_comment, new_comment), ('consts', old_consts, new_consts), ('body', old_body, new_body), ('draw', old_draw, new_draw), ('compositor', old_cc, new_cc)]:
    n = src.count(a)
    assert n == 1, f'{name}: anchor count {n}'
    src = src.replace(a, b)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(src)
diff = ''.join(difflib.unified_diff(BASE.read_text().splitlines(True), src.splitlines(True), fromfile='a/playback/game-ui/public/app.js', tofile='b/playback/game-ui/public/app.js', n=2))
DIFF.write_text(diff)
print('K =', K)
print('bytes', len(src.encode()), 'lines', len(src.splitlines()))
print('sha256', hashlib.sha256(src.encode()).hexdigest())
print(diff[:6000])
