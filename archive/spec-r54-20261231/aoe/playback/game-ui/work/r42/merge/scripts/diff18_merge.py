#!/usr/bin/env python3
# R41-merge pixel diff: merged candidate vs public baseline, 18 frames.
# Also classifies differing pixels into coarse regions and compares with the color-terrain / hud-residual standalone results.
import sys, json, os
from PIL import Image
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUTNAME = sys.argv[1] if len(sys.argv) > 1 else 'pixdiff18-merge.json'
out = {'schema': 'r41-merge/pixdiff/1', 'frames': []}
for i in range(1, 19):
    a = Image.open(os.path.join(ROOT, f'shots/base/base-hd-{i:02d}.png')).convert('RGB')
    b = Image.open(os.path.join(ROOT, f'shots/cand/cand-hd-{i:02d}.png')).convert('RGB')
    A = np.asarray(a).astype(np.int16); B = np.asarray(b).astype(np.int16)
    d = np.abs(A - B).max(axis=2)
    ys, xs = np.nonzero(d)
    n = d.size
    rec = {'id': f'hd-{i:02d}', 'size': list(a.size), 'diffPixels': int(len(xs)),
           'diffPct': round(100 * len(xs) / n, 4), 'maxAbs': int(d.max()),
           'meanAbsDiff': round(float(np.abs(A - B).mean()), 4)}
    if len(xs):
        rec['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        rec['above700'] = int((ys < 700).sum()); rec['rows700_plus'] = int((ys >= 700).sum())
        # HUD bottom band: minimap right-bottom and command panel bottom-centre are at y >= 940 mostly; keep simple bands.
        rec['band0_700'] = int((ys < 700).sum())
        rec['band700_900'] = int(((ys >= 700) & (ys < 900)).sum())
        rec['band900_1080'] = int((ys >= 900).sum())
        # coarse 4x3 grid counts (rows of 270 px)
        rec['grid'] = [int(((ys >= r * 270) & (ys < (r + 1) * 270)).sum()) for r in range(4)]
        # exact-identical mask fraction
        rec['changedPctStrict'] = round(100 * float((d > 8).sum()) / n, 4)
    out['frames'].append(rec)
    # amplified diff preview for first changed frame of each quarter
    if i in (1, 5, 10, 18):
        amp = np.clip(np.abs(A - B) * 6, 0, 255).astype(np.uint8)
        os.makedirs(os.path.join(ROOT, 'shots', 'diff-amp'), exist_ok=True)
        Image.fromarray(amp).save(os.path.join(ROOT, 'shots', 'diff-amp', f'amp-hd-{i:02d}.png'))

# aggregate
diffs = [f['diffPct'] for f in out['frames']]
out['summary'] = {'frames': len(out['frames']), 'minDiffPct': min(diffs), 'maxDiffPct': max(diffs),
                  'meanDiffPct': round(sum(diffs) / len(diffs), 4),
                  'zeroDiffFrames': sum(1 for f in out['frames'] if f['diffPixels'] == 0)}
json.dump(out, open(os.path.join(ROOT, 'results', OUTNAME), 'w'), indent=1)
print(json.dumps(out['summary'], indent=1))
for f in out['frames']:
    print(f['id'], f['diffPixels'], f['diffPct'], f.get('above700'), f.get('rows700_plus'), f.get('band700_900'), f.get('band900_1080'))
