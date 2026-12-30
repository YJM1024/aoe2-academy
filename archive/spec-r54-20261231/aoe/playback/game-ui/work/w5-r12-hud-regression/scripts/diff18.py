#!/usr/bin/env python3
"""W5-R12: pixel diff of two 18-frame capture sets (PNG, 1920x1080).
Usage: diff18.py <dirA> <prefixA> <dirB> <prefixB> <out.json> [label]
Reports per-frame identical / changed px / bbox / max & mean abs diff, plus aggregate."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

dirA, pA, dirB, pB, outp = sys.argv[1:6]
label = sys.argv[6] if len(sys.argv) > 6 else f'{pA}-vs-{pB}'
names = [f'hd-{i:02d}' for i in range(1, 19)]
out = {'label': label, 'A': f'{dirA}/{pA}-hd-*.png', 'B': f'{dirB}/{pB}-hd-*.png', 'frames': [], 'summary': {}}
tot_changed = 0; ident = 0; worst = 0
for n in names:
    fa = Path(dirA) / f'{pA}-{n}.png'; fb = Path(dirB) / f'{pB}-{n}.png'
    a = np.asarray(Image.open(fa).convert('RGB')).astype(np.int16)
    b = np.asarray(Image.open(fb).convert('RGB')).astype(np.int16)
    assert a.shape == b.shape, (a.shape, b.shape)
    d = np.abs(a - b).max(axis=2)
    ys, xs = np.nonzero(d)
    rec = {'name': n, 'shaA': hashlib.sha256(fa.read_bytes()).hexdigest(), 'shaB': hashlib.sha256(fb.read_bytes()).hexdigest(),
           'byte_identical': fa.read_bytes() == fb.read_bytes(),
           'changed_pixels': int(len(xs)), 'total_pixels': int(d.size),
           'changed_pct': round(len(xs) / d.size * 100, 4),
           'max_abs_diff': int(d.max()), 'mean_abs_diff': round(float(np.abs(a - b).mean()), 4)}
    if len(xs):
        rec['bbox_xyxy'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    out['frames'].append(rec)
    tot_changed += len(xs); ident += 1 if rec['changed_pixels'] == 0 else 0; worst = max(worst, rec['max_abs_diff'])
    print(f"{label} {n}: changed={rec['changed_pixels']} max={rec['max_abs_diff']} mean={rec['mean_abs_diff']} byte={rec['byte_identical']} bbox={rec.get('bbox_xyxy')}")
out['summary'] = {'frames': 18, 'identical_frames': ident, 'identical_bytes_frames': sum(1 for f in out['frames'] if f['byte_identical']),
                  'total_changed_pixels': tot_changed, 'max_channel_diff': worst}
print('SUMMARY', json.dumps(out['summary']))
Path(outp).write_text(json.dumps(out, indent=1))
