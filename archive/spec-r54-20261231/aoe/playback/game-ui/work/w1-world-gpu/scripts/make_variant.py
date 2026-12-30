#!/usr/bin/env python3
"""W1-WORLD-GPU: build gpu-tint.js from frozen 419 snapshot.
Only change: a single canvas 'multiply' fillRect warm tint after the vignette (no getImageData / JS pixel loop).
Default ON (when no ?tint= param); ?tint=off or any unknown value -> untouched 419 path."""
from pathlib import Path
W=Path(__file__).resolve().parent.parent
src=(W/'snapshot/app.js').read_text()
old="""const GRADE_MODE = GRADE_PRESETS[GRADE_Q] ? GRADE_Q : null;
"""
new="""const GRADE_MODE = GRADE_PRESETS[GRADE_Q] ? GRADE_Q : null;
// W1-WORLD-GPU: non-blocking warm tint via ONE canvas 'multiply' fillRect (no getImageData / JS pixel loop).
// Default ON with no ?tint= param; ?tint=off (or unknown) -> plain path identical to 419. Evidence: engine-spec/W1-WORLD-GPU-2026-12-22.md.
const TINT_Q = new URLSearchParams(location.search).get('tint');
const TINT_PRESETS = { t1: [255, 225, 204], t2: [255, 231, 204], t3: [255, 236, 212], t4: [255, 241, 216], t5: [255, 246, 221], t6: [255, 225, 198], t7: [255, 228, 210], t8: [251, 225, 204] };
const TINT_MODE = TINT_Q === null ? 't3' : (TINT_PRESETS[TINT_Q] ? TINT_Q : null);
"""
assert src.count(old)==1; src=src.replace(old,new)
old2="""  ctx.fillStyle = vg; ctx.fillRect(0, 0, 1920, 1080);
  // W1 world-gap opt-in post-grade: out_c = clip(g_c * in_c + b, 0, 255) on the world canvas only (DOM HUD untouched).
"""
new2="""  ctx.fillStyle = vg; ctx.fillRect(0, 0, 1920, 1080);
  // W1-WORLD-GPU: warm tint = one 'multiply' composite of a solid warm colour over the world canvas (after vignette, before fog/HP bars).
  // Separable multiply: out_c = in_c * T_c / 255 (R untouched, G/B cooled); GPU/compositor-friendly, zero per-pixel JS.
  if (TINT_MODE) {
    const T = TINT_PRESETS[TINT_MODE];
    ctx.save();
    ctx.globalCompositeOperation = 'multiply';
    ctx.fillStyle = 'rgb(' + T[0] + ',' + T[1] + ',' + T[2] + ')';
    ctx.fillRect(0, 0, 1920, 1080);
    ctx.restore();
  }
  // W1 world-gap opt-in post-grade: out_c = clip(g_c * in_c + b, 0, 255) on the world canvas only (DOM HUD untouched).
"""
assert src.count(old2)==1; src=src.replace(old2,new2)
out=W/'variants/gpu-tint.js'; out.write_text(src)
import difflib
d=list(difflib.unified_diff((W/'snapshot/app.js').read_text().splitlines(), src.splitlines(), 'snapshot/app.js (419c943a)','gpu-tint.js', n=3, lineterm=''))
(W/'variants/gpu-tint.diff').write_text('\n'.join(d)+'\n')
print('wrote',out,len(src),'bytes; diff lines',len(d))
