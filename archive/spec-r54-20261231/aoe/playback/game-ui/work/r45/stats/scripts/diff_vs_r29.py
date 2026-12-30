#!/usr/bin/env python3
"""R45 vs R29 stats screenshots: per-pixel diff stats and clustered diff bounding boxes (numpy)."""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/r45/stats'
OLD = ROOT / 'playback/game-ui/work/r29/stats/shots/fresh-r27-stats1-tab{}.png'
NEW = WORK / 'shots/r45-stats1-tab{}.png'
OUT = WORK / 'results/diff-vs-r29.json'

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)

def clusters(mask, step=16):
    """cluster a boolean mask into 16px grid cells and merge adjacent cells (8-neighbour)"""
    h, w = mask.shape
    gh, gw = (h + step - 1)//step, (w + step - 1)//step
    cells = np.zeros((gh, gw), bool)
    ys, xs = np.nonzero(mask)
    cells[(ys//step)[:], (xs//step)[:]] = True
    seen = np.zeros_like(cells)
    boxes = []
    for cy in range(gh):
        for cx in range(gw):
            if cells[cy, cx] and not seen[cy, cx]:
                stack = [(cy, cx)]; seen[cy, cx] = True; pts = []
                while stack:
                    y, x = stack.pop(); pts.append((y, x))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = y+dy, x+dx
                            if 0 <= ny < gh and 0 <= nx < gw and cells[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True; stack.append((ny, nx))
                ys_ = [p[0] for p in pts]; xs_ = [p[1] for p in pts]
                boxes.append({'bbox': [min(xs_)*step, min(ys_)*step, min(w, (max(xs_)+1)*step), min(h, (max(ys_)+1)*step)], 'cells': len(pts)})
    boxes.sort(key=lambda b: -b['cells'])
    return boxes

res = {'schema': 'aoe-r45-diff-vs-r29/1', 'generated_at_utc': datetime.now(timezone.utc).isoformat(), 'rows': {}}
for t in range(1, 6):
    o, n = load(str(OLD).format(t)), load(str(NEW).format(t))
    d = np.abs(n - o).max(axis=-1)
    row = {
        'diff_pixels_any': int((d > 0).sum()), 'frac_any': float((d > 0).mean()),
        'gt4': int((d > 4).sum()), 'gt16': int((d > 16).sum()), 'gt64': int((d > 64).sum()),
        'max_channel_diff': int(d.max()), 'mean_abs_diff_all_channels': float(np.abs(n - o).mean()),
        'clusters_gt4': clusters(d > 4)[:15],
        'clusters_any': clusters(d > 0)[:10],
    }
    res['rows'][str(t)] = row
    print(t, row['diff_pixels_any'], f"{row['frac_any']:.4f}", row['gt4'], row['gt16'], row['gt64'], row['max_channel_diff'],
          'top cluster', row['clusters_gt4'][0]['bbox'] if row['clusters_gt4'] else None)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('wrote', OUT)
