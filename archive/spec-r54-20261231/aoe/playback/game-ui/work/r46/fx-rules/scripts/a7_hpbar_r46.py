#!/usr/bin/env python3
"""R46-FX-RULES: HP-bar class A7 scorer (same ROI definition as R45 A7 hp_bar class).
Reads only refs, work/w2-r25-hpbar/tmp/bar_verdicts.json PRES bars, and the given shot dir.
Writes <out>.json with per-frame and per-bar SSIM/MAE. No fitting, no mutation of R45 results."""
import json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as M
shots = Path(sys.argv[1]); out = Path(sys.argv[2]); prefix = sys.argv[3] if len(sys.argv) > 3 else 'cand-hd-'
REFS = sorted(glob.glob(str(ROOT / 'playback/reference/game/*.png')))[:18]
bv = json.load(open(ROOT / 'playback/game-ui/work/w2-r25-hpbar/tmp/bar_verdicts.json'))
BAR_PAD = 6
res = {'shots': str(shots), 'prefix': prefix, 'frames': [], 'class': 'hp_bar'}
for i in range(18):
    rid = f'{i+1:02d}'
    cf = shots / f'{prefix}{rid}.png'
    bars = [b for b in bv.get(rid, []) if b[-1] == 'PRES']
    if not cf.exists():
        res['frames'].append({'id': rid, 'missing': True, 'n_bars': len(bars)}); continue
    ref = np.asarray(Image.open(REFS[i]).convert('RGB'), dtype=np.float32)
    cand = np.asarray(Image.open(cf).convert('RGB'), dtype=np.float32)
    rl = M.rgb_to_luma(ref); cl = M.rgb_to_luma(cand)
    per = []
    for b in bars:
        bid, bx, by = b[0], b[1] + b[4], b[2] + b[5]
        x0 = max(0, bx - BAR_PAD); y0 = max(0, by - BAR_PAD); x1 = min(1920, bx + 32 + BAR_PAD); y1 = min(1080, by + 7 + BAR_PAD)
        if x1 <= x0 or y1 <= y0: continue
        a = rl[y0:y1, x0:x1]; b2 = cl[y0:y1, x0:x1]
        per.append({'id': bid, 'rect': [x0, y0, x1 - x0, y1 - y0],
                    'ssim': float(np.mean(M.ssim_map_luma(a, b2), dtype=np.float64)),
                    'mae_rgb': float(np.mean(np.abs(ref[y0:y1, x0:x1] - cand[y0:y1, x0:x1]), dtype=np.float64))})
    res['frames'].append({'id': rid, 'n_bars': len(per), 'ssim_mean': float(np.mean([p['ssim'] for p in per])) if per else None,
                          'mae_rgb_mean': float(np.mean([p['mae_rgb'] for p in per])) if per else None, 'bars': per})
frames = [f for f in res['frames'] if f.get('bars')]
allb = [b for f in frames for b in f.get('bars', [])]
res['summary'] = {'frames_with_bars': len(frames), 'bars': len(allb),
                  'ssim_mean_all_bars': float(np.mean([b['ssim'] for b in allb])) if allb else None,
                  'mae_rgb_mean_all_bars': float(np.mean([b['mae_rgb'] for b in allb])) if allb else None,
                  'bars_ge_0_95': int(sum(1 for b in allb if b['ssim'] >= 0.95)),
                  'frames_ge_0_95': int(sum(1 for f in frames if f['ssim_mean'] is not None and f['ssim_mean'] >= 0.95))}
out.write_text(json.dumps(res, indent=1))
print(json.dumps(res['summary']))
