#!/usr/bin/env python3
"""R5: compare fresh frame1200 screenshot vs old 8907 W5 baseline screenshot."""
import sys, json, hashlib
import numpy as np
from PIL import Image
new, old, out = sys.argv[1], sys.argv[2], sys.argv[3]
def sha(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()
a = np.array(Image.open(new).convert('RGB')).astype(np.int16)
b = np.array(Image.open(old).convert('RGB')).astype(np.int16)
assert a.shape == b.shape, (a.shape, b.shape)
d = np.abs(a - b)
anychg = d.max(axis=2) > 0
ys, xs = np.where(anychg)
r = {
  'new': {'file': new, 'sha256': sha(new), 'bytes': __import__('os').path.getsize(new), 'size': [int(a.shape[1]), int(a.shape[0])]},
  'old': {'file': old, 'sha256': sha(old), 'bytes': __import__('os').path.getsize(old), 'size': [int(b.shape[1]), int(b.shape[0])]},
  'identical': bool(np.array_equal(a, b)),
  'changed_pixels': int(anychg.sum()),
  'total_pixels': int(anychg.size),
  'changed_pct': round(float(anychg.mean()*100), 4),
  'max_abs_diff_overall': int(d.max()),
  'max_abs_diff_by_channel_RGB': [int(d[...,c].max()) for c in range(3)],
  'mean_abs_diff_per_channel_over_all_pixels_RGB': [round(float(d[...,c].mean()), 4) for c in range(3)],
  'mean_abs_diff_over_changed_pixels': round(float(d[anychg].mean()), 4),
  'bbox_xyxy_changed': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
  'changed_pixels_with_maxdiff_120': int(((d.max(axis=2) == 120)).sum()),
  'top_diff_histogram': {str(int(k)): int(v) for k, v in zip(*np.unique(d.max(axis=2), return_counts=True)) if k in (0,1,2,4,8,16,32,42,64,72,104,120,136,255)},
  'new_mean_rgb': [round(float(a[...,c].mean()), 4) for c in range(3)],
  'old_mean_rgb': [round(float(b[...,c].mean()), 4) for c in range(3)],
}
json.dump(r, open(out, 'w'), indent=1)
print(json.dumps(r, indent=1))
