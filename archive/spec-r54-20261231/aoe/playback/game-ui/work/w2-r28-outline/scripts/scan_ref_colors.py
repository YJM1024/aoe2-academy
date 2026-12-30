#!/usr/bin/env python3
import numpy as np, glob, json
from PIL import Image
refs = sorted(glob.glob('/Users/yangjunmin/dsh-workspaces/aoe/playback/reference/game/*.png'))[:18]
EX = {'red': (224, 4, 0), 'green': (8, 158, 10), 'blue': (17, 11, 217),
      'orange1': (224, 146, 0), 'orange8': (224, 134, 0), 'warmwhite': (224, 221, 217)}
out = {}
for i, p in enumerate(refs):
    a = np.asarray(Image.open(p).convert('RGB'))
    rec = {}
    for k, c in EX.items():
        m = (a[..., 0] == c[0]) & (a[..., 1] == c[1]) & (a[..., 2] == c[2])
        ys, xs = np.nonzero(m)
        wm = (xs >= 340) & (xs < 1530) & (ys >= 100) & (ys < 940)
        rec[k] = {'world': int(wm.sum()), 'total': int(m.sum()),
                  'bbox': [int(xs[wm].min()), int(ys[wm].min()), int(xs[wm].max()), int(ys[wm].max())] if wm.any() else None}
    out[f'{i+1:02d}'] = rec
    print(f'{i+1:02d}', p.split('/')[-1], {k: (v['world'], v['total']) for k, v in rec.items() if v['total'] >= 100})
json.dump(out, open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r28-outline/results/ref-exact-colors.json', 'w'), indent=1)
