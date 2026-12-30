#!/usr/bin/env python3
"""R33 terrain-mesh capture comparison: old (public copy) vs new (candidate) per frame, plus world ROI."""
import sys
from pathlib import Path
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms
import numpy as np

WORK = Path(__file__).resolve().parent.parent
ids = sys.argv[1:] or ['hd-01', 'hd-09']
rows = []
for hid in ids:
    A = ms.load_rgb_1920x1080(str(WORK / 'shots' / 'old' / f'old-{hid}.png'))
    B = ms.load_rgb_1920x1080(str(WORK / 'shots' / 'new' / f'new-{hid}.png'))
    ya, yb = ms.rgb_to_luma(A), ms.rgb_to_luma(B)
    d = np.abs(A.astype(np.int16) - B.astype(np.int16)).max(axis=2)
    a = A[100:940, 340:1530]; b = B[100:940, 340:1530]
    row = dict(id=hid, full_luma_ssim=float(ms.mean_ssim_luma(ya, yb)),
               world_luma_ssim=float(ms.mean_ssim_luma(ms.rgb_to_luma(a), ms.rgb_to_luma(b))),
               changed_px=int((d > 0).sum()), world_changed_px=int((d[100:940, 340:1530] > 0).sum()),
               max_channel_diff=int(d.max()), mean_abs_rgb=float(np.abs(A.astype(np.float64) - B.astype(np.float64)).mean()))
    rows.append(row)
    print(hid, row)
import json
out = WORK / 'results' / 'score-mesh.json'
out.write_text(json.dumps(rows, indent=1))
