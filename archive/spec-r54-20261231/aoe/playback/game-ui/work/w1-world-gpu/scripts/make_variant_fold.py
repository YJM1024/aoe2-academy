#!/usr/bin/env python3
"""W1-WORLD-GPU follow-up: fold the warm tint INTO the existing fog singlepass layer (no extra draw op at all).
class2 pixels: multiply by T/255; class1: DIM*T/255; class0/out-of-map: DARK*T/255. Default t3; ?tint=off -> exact 419 colors."""
from pathlib import Path
W=Path(__file__).resolve().parent.parent
src=(W/'snapshot/app.js').read_text()
old="""const GRADE_MODE = GRADE_PRESETS[GRADE_Q] ? GRADE_Q : null;
"""
new="""const GRADE_MODE = GRADE_PRESETS[GRADE_Q] ? GRADE_Q : null;
// W1-WORLD-GPU-FOLD: warm tint folded into the fog singlepass layer (zero extra draw calls; no getImageData / no extra fillRect).
// Default ON (no ?tint= param): t3 = [255,236,212]. ?tint=off or unknown -> untouched 419 fog colours. Evidence: engine-spec/W1-WORLD-GPU-2026-12-22.md.
const TINT_Q = new URLSearchParams(location.search).get('tint');
const TINT_PRESETS = { t1: [255, 225, 204], t2: [255, 231, 204], t3: [255, 236, 212], t4: [255, 241, 216], t5: [255, 246, 221], t6: [255, 225, 198], t7: [255, 228, 210], t8: [251, 225, 204] };
const TINT_MODE = TINT_Q === null ? 't3' : (TINT_PRESETS[TINT_Q] ? TINT_Q : null);
"""
assert src.count(old)==1; src=src.replace(old,new)
old2="""  const n = w * h, fogData = new Uint8Array(n * 4);   // default all-zero: class 2 stays transparent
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
"""
new2="""  const n = w * h, fogData = new Uint8Array(n * 4);   // default all-zero: class 2 stays transparent (when no tint)
  // W1-WORLD-GPU-FOLD: fold the warm tint (separable multiply T/255) into the SAME multiply layer: no second full-screen op.
  const TW = TINT_MODE ? TINT_PRESETS[TINT_MODE] : null;
  const DIM = TW ? [Math.round(FOG_FAST_DIM_BYTES[0] * TW[0] / 255), Math.round(FOG_FAST_DIM_BYTES[1] * TW[1] / 255), Math.round(FOG_FAST_DIM_BYTES[2] * TW[2] / 255)] : FOG_FAST_DIM_BYTES;
  const DARK = TW ? [Math.round(FOG_FAST_DARK_BYTES[0] * TW[0] / 255), Math.round(FOG_FAST_DARK_BYTES[1] * TW[1] / 255), Math.round(FOG_FAST_DARK_BYTES[2] * TW[2] / 255)] : FOG_FAST_DARK_BYTES;
  const VIS = TW || [0, 0, 0, 0];
  for (let ly = 0; ly < h; ly++) {
    const ty = ty0 + ly;
    for (let lx = 0; lx < w; lx++) {
      const tx = tx0 + lx;
      const c = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120) ? grid[ty * 120 + tx] : 0;
      const p = (ly * w + lx) * 4;
      if (c === 1) { fogData[p] = DIM[0]; fogData[p + 1] = DIM[1]; fogData[p + 2] = DIM[2]; fogData[p + 3] = 255; }
      else if (c === 0) { fogData[p] = DARK[0]; fogData[p + 1] = DARK[1]; fogData[p + 2] = DARK[2]; fogData[p + 3] = 255; }
      else if (TW) { fogData[p] = VIS[0]; fogData[p + 1] = VIS[1]; fogData[p + 2] = VIS[2]; fogData[p + 3] = 255; }
    }
  }
"""
assert src.count(old2)==1; src=src.replace(old2,new2)
out=W/'variants/gpu-fogfold.js'; out.write_text(src)
import difflib
d=list(difflib.unified_diff((W/'snapshot/app.js').read_text().splitlines(), src.splitlines(), 'snapshot/app.js (419c943a)','gpu-fogfold.js', n=3, lineterm=''))
(W/'variants/gpu-fogfold.diff').write_text('\n'.join(d)+'\n')
print('wrote',out,len(src),'bytes; diff lines',len(d))
