import sys, json, os
from PIL import Image
import numpy as np
d = 'shots/flags-r40'
out = {}
base = np.asarray(Image.open(d + '/d-default.png').convert('RGB')).astype(np.int16)
for f in sorted(os.listdir(d)):
    if not f.endswith('.png') or f == 'd-default.png': continue
    B = np.asarray(Image.open(d + '/' + f).convert('RGB')).astype(np.int16)
    m = np.abs(base - B).max(axis=2) > 0
    ys, xs = np.nonzero(m)
    out[f[:-4]] = {'diffPixels': int(m.sum()), 'diffPct': round(100.0 * float(m.sum()) / m.size, 3),
                   'bbox': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None}
json.dump(out, open('results/diff-r40-flags.json', 'w'), indent=1)
print(json.dumps(out))
