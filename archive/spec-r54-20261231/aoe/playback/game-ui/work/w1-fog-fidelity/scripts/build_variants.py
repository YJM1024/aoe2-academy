#!/usr/bin/env python3
"""Build isolated opt-in fog candidates from the production app.js copy (variants/base.js).
Only the work-dir candidate files are written; production is never touched."""
import hashlib, sys
from pathlib import Path
W = Path(__file__).resolve().parents[1]
BASE = (W/'variants/base.js').read_text()
assert hashlib.sha256(BASE.encode()).hexdigest() == 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b', 'base is not the production hash'

OOG_OLD = "      const c = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120) ? grid[ty * 120 + tx] : 0;\n"
OOG_NEW = ("      const inG = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120);\n"
           "      const c = inG ? grid[ty * 120 + tx] : 0;\n")
OOG_INS = ("      // W1-FOG-FIDELITY candidate (R15 OOG rule): out-of-map pixels are not fogged; only the folded warm tint applies.\n"
           "      if (!inG) { if (TW) { fogData[p] = TW[0]; fogData[p + 1] = TW[1]; fogData[p + 2] = TW[2]; fogData[p + 3] = 255; } continue; }\n")
BG_OLD = "  const bg = ctx.createLinearGradient(0, 0, 0, 1080);\n  bg.addColorStop(0, '#15130e'); bg.addColorStop(1, '#0a0a07');\n  ctx.fillStyle = bg; ctx.fillRect(0, 0, 1920, 1080);\n"
BG_NEW = "  // W1-FOG-FIDELITY candidate (R15 OOG rule): out-of-map base = (8,4,0).\n  ctx.fillStyle = '#080400'; ctx.fillRect(0, 0, 1920, 1080);\n"
DARK_OLD = "const FOG_FAST_DIM_BYTES = [191, 171, 148, 255], FOG_FAST_DARK_BYTES = [128, 64, 0, 255];   // W1-FOG-SINGLEPASS class0 multiply colour\n"
DARK_NEW = "const FOG_FAST_DIM_BYTES = [191, 171, 148, 255], FOG_FAST_DARK_BYTES = [19, 17, 8, 255];   // W1-FOG-FIDELITY candidate: unexplored multiply tuned to LS fit of true c0 cores\n"
SHIFT_OLD = "    ctx.setTransform(kk, -kk * 0.5, kk, kk * 0.5, 960 + (tx0 + ty0 - cu) * kk, 540 + ((ty0 - tx0) * 0.5 - cv) * kk);\n"
SHIFT_NEW = "    // W1-FOG-FIDELITY candidate: reference mid/late fog field is displaced kk px (48*s) upward on screen (2D scan peak ox=-1,oy=+1).\n    ctx.setTransform(kk, -kk * 0.5, kk, kk * 0.5, 960 + (tx0 + ty0 - cu) * kk, 540 + ((ty0 - tx0) * 0.5 - cv) * kk - kk);\n"
SMOOTH_OLD = "    ctx.imageSmoothingEnabled = false;\n"
SMOOTH_NEW = "    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';\n"

def oog(s):
    assert s.count(OOG_OLD) == 1 and s.count(BG_OLD) == 1
    s = s.replace(OOG_OLD, OOG_NEW).replace(BG_OLD, BG_NEW)
    pold = OOG_OLD.replace("const c = (tx >= 0 && tx < 120 && ty >= 0 && ty < 120) ? grid[ty * 120 + tx] : 0;", "const p = (ly * w + lx) * 4;")
    # OOG guard must come AFTER const p (TDZ!): R15's oogfix places it there.
    pold = "      const p = (ly * w + lx) * 4;\n"
    assert s.count(pold) == 1
    s = s.replace(pold, pold + OOG_INS)
    return s
def dark(s):
    assert s.count(DARK_OLD) == 1
    return s.replace(DARK_OLD, DARK_NEW)
def shift(s):
    assert s.count(SHIFT_OLD) == 1
    return s.replace(SHIFT_OLD, SHIFT_NEW)
def smooth(s):
    assert s.count(SMOOTH_OLD) == 1
    return s.replace(SMOOTH_OLD, SMOOTH_NEW)


GATE_SNIP = "    const eog = 21.25 / cam.s; const fogHasOOG = (txc - eog < 0) || (txc + eog >= 120) || (tyc - eog < 0) || (tyc + eog >= 120);\n"
GATED_OLD = "    ctx.setTransform(kk, -kk * 0.5, kk, kk * 0.5, 960 + (tx0 + ty0 - cu) * kk, 540 + ((ty0 - tx0) * 0.5 - cv) * kk);\n"
GATED_NEW = "    const eog = 21.25 / cam.s; const fogHasOOG = (txc - eog < 0) || (txc + eog >= 120) || (tyc - eog < 0) || (tyc + eog >= 120);\n    // W1-FOG-FIDELITY candidate: shift the fog field up by kk only when the camera view contains out-of-grid area (frames 09-18; not 01-08).\n    ctx.setTransform(kk, -kk * 0.5, kk, kk * 0.5, 960 + (tx0 + ty0 - cu) * kk, 540 + ((ty0 - tx0) * 0.5 - cv) * kk - (fogHasOOG ? kk : 0));\n"
def gshift(s):
    assert s.count(GATED_OLD) == 1
    return s.replace(GATED_OLD, GATED_NEW)

out = {}
out['fog-oog-smooth.js'] = smooth(oog(BASE))
out['fog-oog-tone-smooth.js'] = smooth(dark(oog(BASE)))
out['fog-oog-shift-smooth.js'] = smooth(shift(oog(BASE)))
out['fog-gated-tone-smooth.js'] = smooth(dark(gshift(oog(BASE))))
out['fog-gated-smooth.js'] = smooth(gshift(oog(BASE)))
out['fog-gated-tone.js'] = dark(gshift(oog(BASE)))
out['fog-gated.js'] = gshift(oog(BASE))
out['fog-shift-smooth.js'] = smooth(shift(BASE))
out['oogfix.js'] = oog(BASE)
out['fog-tone.js'] = dark(oog(BASE))
out['fog-shift.js'] = shift(BASE)
out['fog-shift-tone.js'] = dark(shift(oog(BASE)))
out['fog-shift-tone-smooth.js'] = smooth(dark(shift(oog(BASE))))
out['fog-smooth.js'] = smooth(BASE)
out['fog-tone-smooth.js'] = smooth(dark(oog(BASE)))
for name, s in out.items():
    (W/'variants'/name).write_text(s)
    print(name, len(s), hashlib.sha256(s.encode()).hexdigest())
