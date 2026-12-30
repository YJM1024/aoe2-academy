#!/usr/bin/env python3
"""W1-R8-PERF: pixel diff between two paused frame-1200 screenshots.
usage: shot_diff.py <new.png> <old.png> <out.json>
"""
import sys, json, hashlib, os
import numpy as np
from PIL import Image

new, old, out = sys.argv[1], sys.argv[2], sys.argv[3]

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

a = np.array(Image.open(new).convert('RGB')).astype(np.int16)
b = np.array(Image.open(old).convert('RGB')).astype(np.int16)
assert a.shape == b.shape, (a.shape, b.shape)
d = np.abs(a - b)
anychg = d.max(axis=2) > 0
ys, xs = np.where(anychg)
maxd = d.max(axis=2)
r = {
    'new': {'file': new, 'sha256': sha(new), 'bytes': os.path.getsize(new), 'size': [int(a.shape[1]), int(a.shape[0])]},
    'old': {'file': old, 'sha256': sha(old), 'bytes': os.path.getsize(old), 'size': [int(b.shape[1]), int(b.shape[0])]},
    'identical_bytes': sha(new) == sha(old),
    'identical_pixels': bool(np.array_equal(a, b)),
    'changed_pixels': int(anychg.sum()),
    'total_pixels': int(anychg.size),
    'changed_pct': round(float(anychg.mean() * 100), 4),
    'max_abs_diff_overall': int(d.max()),
    'max_abs_diff_by_channel_RGB': [int(d[..., c].max()) for c in range(3)],
    'mean_abs_diff_per_channel_over_all_pixels_RGB': [round(float(d[..., c].mean()), 4) for c in range(3)],
    'mean_abs_diff_over_changed_pixels': round(float(d[anychg].mean()), 4) if len(xs) else 0.0,
    'bbox_xyxy_changed': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
    'new_mean_rgb': [round(float(a[..., c].mean()), 4) for c in range(3)],
    'old_mean_rgb': [round(float(b[..., c].mean()), 4) for c in range(3)],
    'new_minus_old_mean_rgb': [round(float(a[..., c].mean() - b[..., c].mean()), 4) for c in range(3)],
    'changed_pixels_hist_maxdiff_ge': {str(t): int((maxd >= t).sum()) for t in (1, 2, 4, 8, 16, 32, 64, 128)},
}
json.dump(r, open(out, 'w'), indent=1)
print(json.dumps(r, indent=1))
