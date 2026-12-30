#!/usr/bin/env python3
"""W2-R28 outline trial A/B analysis.

Arms: base = unmodified default app.js (20d152b9...), outline = copy with ?outline=1 opt-in pass.
Reads: 18 refs, capture shots (shots/base, shots/outline), R27 outline class ROI definition.
Writes: results/outline-ab.json (+ prints compact table).
"""
import glob, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as M

WORK = ROOT / 'playback/game-ui/work/w2-r28-outline'
REFS = sorted(glob.glob(str(ROOT / 'playback/reference/game/*.png')))[:18]
WX0, WY0, WX1, WY1 = 340, 100, 1530, 940
WORLD = (340, 100, 1190, 840)


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32)


def family(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return {
        'red': (np.abs(r - 224) <= 6) & (g <= 12) & (b <= 12),
        'green': (np.abs(r - 8) <= 6) & (np.abs(g - 158) <= 6) & (b <= 14),
        'warmwhite': (np.abs(r - 224) <= 6) & (np.abs(g - 221) <= 6) & (np.abs(b - 217) <= 8),
        'blue': (r <= 24) & (g <= 24) & (np.abs(b - 217) <= 8),
        'orange': ((np.abs(r - 224) <= 6) & ((np.abs(g - 146) <= 6) | (np.abs(g - 134) <= 6)) & (b <= 10)),
    }


def dilate1(m):
    d = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            sh = np.zeros_like(m)
            ys0, ys1 = max(0, dy), m.shape[0] + min(0, dy)
            xs0, xs1 = max(0, dx), m.shape[1] + min(0, dx)
            sh[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            d |= sh
    return d


def masked_stats(ref, cand, rect):
    x, y, w, h = rect
    x0, y0, x1, y1 = max(WX0, x), max(WY0, y), min(WX1, x + w), min(WY1, y + h)
    a = ref[y0:y1, x0:x1]; b = cand[y0:y1, x0:x1]
    s = float(np.mean(M.ssim_map_luma(M.rgb_to_luma(a), M.rgb_to_luma(b)), dtype=np.float64))
    mae = float(np.mean(np.abs(a - b)))
    return s, mae


def outlined_roi(ref_i):
    """R27 definition: union bbox of ref EXACT OutlineColors px in world; qualifying threshold per colour."""
    exact = {
        'red': (224, 4, 0), 'green': (8, 158, 10), 'blue': (17, 11, 217),
        'orange1': (224, 146, 0), 'orange8': (224, 134, 0), 'warmwhite': (224, 221, 217),
    }
    w = ref_i[WY0:WY1, WX0:WX1]
    boxes = []
    qual = {}
    for k, c in exact.items():
        m = (w[..., 0] == c[0]) & (w[..., 1] == c[1]) & (w[..., 2] == c[2])
        n = int(m.sum())
        need = 150 if k in ('orange8', 'warmwhite') else 500
        if n >= need and k != 'blue' or (k == 'blue' and n >= 500):
            ys, xs = np.nonzero(m)
            boxes.append((xs.min() + WX0, ys.min() + WY0, xs.max() + WX0, ys.max() + WY0))
            qual[k] = n
    if not boxes:
        return None, qual
    x0 = min(b[0] for b in boxes) - 16; y0 = min(b[1] for b in boxes) - 16
    x1 = max(b[2] for b in boxes) + 16; y1 = max(b[3] for b in boxes) + 16
    x0 = max(WX0, x0); y0 = max(WY0, y0); x1 = min(WX1, x1); y1 = min(WY1, y1)
    return (int(x0), int(y0), int(x1 - x0), int(y1 - y0)), qual


def main():
    out = {'schema': 'w2-r28-outline/ab/1', 'world_roi': WORLD, 'frames': {}, 'notes': {
        'base': 'default app.js sha 20d152b9...',
        'outline': 'copy + ?outline=1 (SpritesSLD_ps passID==2 formula only)',
    }}
    tot = {'base': [], 'outline': []}
    for i in range(18):
        rid = f'{i+1:02d}'
        rp = REFS[i]
        ref = load(rp)
        bp = WORK / 'shots/base' / f'base-hd-{rid}.png'
        op = WORK / 'shots/outline' / f'outline-hd-{rid}.png'
        if not (bp.exists() and op.exists()):
            continue
        base = load(bp); ol = load(op)
        rec = {}
        # world-level stats
        ws0, wm0 = masked_stats(ref, base, WORLD)
        ws1, wm1 = masked_stats(ref, ol, WORLD)
        # overlay = pixels changed by outline pass (candidate only)
        ch = (ol != base).any(axis=2)
        wch = ch[WY0:WY1, WX0:WX1]
        rec['overlay_world_px'] = int(wch.sum())
        rec['world_ssim'] = {'base': round(ws0, 6), 'outline': round(ws1, 6), 'delta': round(ws1 - ws0, 6)}
        rec['world_mae_rgb'] = {'base': round(wm0, 4), 'outline': round(wm1, 4), 'delta': round(wm1 - wm0, 4)}
        # outline class ROI
        rect, qual = outlined_roi(ref)
        rec['outline_roi'] = rect
        rec['ref_exact_qualifying'] = qual
        if rect:
            s0, m0 = masked_stats(ref, base, rect)
            s1, m1 = masked_stats(ref, ol, rect)
            # recall/precision vs ref outline family pixels (world, within ROI)
            x, y, w, h = rect
            fr = family(ref[y:y + h, x:x + w])
            rmask = np.zeros_like(fr['red'])
            for k in fr:
                rmask |= fr[k]
            ow = ch[y:y + h, x:x + w]
            rd = dilate1(rmask)
            rec['outline_class'] = {
                'roi_ssim': {'base': round(s0, 6), 'outline': round(s1, 6), 'delta': round(s1 - s0, 6)},
                'roi_mae_rgb': {'base': round(m0, 4), 'outline': round(m1, 4), 'delta': round(m1 - m0, 4)},
                'ref_outline_px_family': int(rmask.sum()),
                'overlay_px': int(ow.sum()),
                'recall': round(float((ow & rd).sum()) / max(1, int(rmask.sum())), 4),
                'recall_if_none': 0.0,
                'precision': round(float((dilate1(ow) & rmask).sum()) / max(1, int(ow.sum())), 4),
                'precision_exact': round(float((ow & rmask).sum()) / max(1, int(ow.sum())), 4),
                'roi_px': int(w * h),
            }
        tot['base'].append((ws0, wm0)); tot['outline'].append((ws1, wm1))
        out['frames'][rid] = rec
        print(rid, 'worldSSIM', rec['world_ssim']['delta'], 'MAE', rec['world_mae_rgb']['delta'],
              'overlay', rec['overlay_world_px'],
              'class', (rec.get('outline_class') or {}).get('roi_ssim', {}).get('delta'),
              'recall', (rec.get('outline_class') or {}).get('recall'),
              'precision', (rec.get('outline_class') or {}).get('precision'))
    if tot['base']:
        def m(v, i): return float(np.mean([x[i] for x in v]))
        out['aggregate'] = {
            'n_frames': len(tot['base']),
            'world_ssim': {'base': round(m(tot['base'], 0), 6), 'outline': round(m(tot['outline'], 0), 6)},
            'world_mae_rgb': {'base': round(m(tot['base'], 1), 4), 'outline': round(m(tot['outline'], 1), 4)},
        }
        print('AGG', out['aggregate'])
    (WORK / 'results/outline-ab.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
