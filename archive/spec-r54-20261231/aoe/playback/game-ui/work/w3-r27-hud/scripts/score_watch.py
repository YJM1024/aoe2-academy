#!/usr/bin/env python3
"""W3-R27 HUD: score base vs cand shots against the 18 reference HUD frames.
Reports watch-row ROI, bottomleft_controls, HUD union and full-frame luma SSIM, per frame and mean."""
import json, sys, argparse
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms
refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
REFS = ROOT / 'playback/reference'
HUD = [('topbar', 0, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560), ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080), ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892), ('minimap', 1500, 894, 1920, 1080)]
ROIS = {'watch_row': (20, 920, 196, 945), 'watch_only': (22, 922, 194, 943)}


def lssim(a, b):
    return float(ms.mean_ssim_luma(ms.rgb_to_luma(a), ms.rgb_to_luma(b)))


def score(img, ref, box):
    x0, y0, x1, y1 = box
    return lssim(ref[y0:y1, x0:x1], img[y0:y1, x0:x1])


def hudunion(img, ref):
    tot = sum((b[3] - b[1]) * (b[4] - b[2]) for b in HUD)
    return sum(score(img, ref, (b[1], b[2], b[3], b[4])) * (b[3] - b[1]) * (b[4] - b[2]) for b in HUD) / tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shots', default=str(WORK / 'shots'))
    ap.add_argument('--variants', default='base,cand')
    ap.add_argument('--prefix', default='')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    shots = Path(a.shots)
    variants = [v for v in a.variants.split(',') if v]
    out = {'shots': str(shots), 'variants': {}}
    for tag in variants:
        rows = []
        for i in range(18):
            p = shots / tag / f'{a.prefix}{tag}-hd-{i+1:02d}.png'
            A = ms.load_rgb_1920x1080(str(REFS / refs[i]['path']))
            B = ms.load_rgb_1920x1080(str(p))
            rows.append(dict(i=i + 1, watch_row=score(B, A, ROIS['watch_row']), watch_only=score(B, A, ROIS['watch_only']),
                             bl=score(B, A, (0, 884, 256, 1080)), hud=hudunion(B, A), full=lssim(A, B),
                             watch_mae=float(np.abs(B[922:943, 22:194].astype(float) - A[922:943, 22:194].astype(float)).mean())))
        agg = {k: float(np.mean([r[k] for r in rows])) for k in ['watch_row', 'watch_only', 'bl', 'hud', 'full', 'watch_mae']}
        out['variants'][tag] = {'mean': agg, 'per': rows}
        print(f"{tag:5s} watch_row {agg['watch_row']:.5f} watch_only {agg['watch_only']:.5f} mae {agg['watch_mae']:.2f} bl {agg['bl']:.5f} hud {agg['hud']:.5f} full {agg['full']:.5f}")
    if len(variants) == 2:
        b, c = out['variants'][variants[0]]['mean'], out['variants'][variants[1]]['mean']
        out['delta'] = {k: c[k] - b[k] for k in b}
        print('delta', {k: round(v, 5) for k, v in out['delta'].items()})
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    main()
