#!/usr/bin/env python3
"""Per-region SSIM decomposition of the stats screen (baseline analysis).
Uses the official measure_ssim helpers (ssim_map_luma on BT.709 luma).
Usage: analyze_regions.py <out.json> <refN> <candN> ...
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
spec = importlib.util.spec_from_file_location('m', ROOT/'verification/pixel-baseline/measure_ssim.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

# Logical regions of the stats screen (1920x1080 screen pixels).
REGIONS = {
 'title_block':   (560, 60, 1360, 190),
 'tabs_row':      (240, 0, 1730, 95),
 'time_text':     (1400, 85, 1610, 140),
 'table_area':    (270, 230, 1635, 800),
 'table_header':  (270, 232, 1635, 292),
 'table_rows':    (270, 292, 1635, 688),
 'legend_row':    (270, 688, 1635, 800),
 'footer_band':   (250, 895, 1650, 960),
 'below_table':   (270, 800, 1635, 895),
 'page_margin_l': (0, 0, 260, 1080),
 'page_margin_r': (1635, 0, 1920, 1080),
 'top_margin':    (240, 0, 1920, 60),
 'bottom_margin': (0, 960, 1920, 1080),
 'whole':         (0, 0, 1920, 1080),
}

def analyze(ref, cand):
    A = m.load_rgb_1920x1080(Path(ref)); B = m.load_rgb_1920x1080(Path(cand))
    ya = m.rgb_to_luma(A); yb = m.rgb_to_luma(B)
    smap = m.ssim_map_luma(ya, yb)
    diff = np.abs(A.astype(np.int16) - B.astype(np.int16)).max(axis=2)
    out = {'full_ssim': float(smap.mean()), 'full_mae_rgb': float(np.abs(A.astype(np.float64)-B.astype(np.float64)).mean())}
    total_loss = float((1 - smap).sum())
    regs = {}
    for name, (x0, y0, x1, y1) in REGIONS.items():
        s = smap[y0:y1, x0:x1]; d = diff[y0:y1, x0:x1]
        loss = float((1 - s).sum())
        regs[name] = {'ssim': float(s.mean()), 'loss_share_pct': 100.0*loss/total_loss if total_loss else 0.0,
                      'pixels_gt4': int((d > 4).sum()), 'pixels_gt8': int((d > 8).sum()),
                      'pixels_gt16': int((d > 16).sum()), 'pixels_gt32': int((d > 32).sum()),
                      'mean_abs_max': float(d.mean()), 'max_abs': int(d.max()),
                      'pct_gt4': 100.0*(d > 4).mean(), 'pct_gt16': 100.0*(d > 16).mean()}
    out['regions'] = regs
    # 10x10 grid of loss shares
    G = 10
    grid = []
    h, w = smap.shape
    for gy in range(G):
        row = []
        for gx in range(G):
            s = smap[gy*h//G:(gy+1)*h//G, gx*w//G:(gx+1)*w//G]
            row.append(round(100.0*float((1-s).sum())/total_loss, 2))
        grid.append(row)
    out['loss_grid_10x10_pct'] = grid
    return out

if __name__ == '__main__':
    out_path = sys.argv[1]
    pairs = sys.argv[2:]
    res = {}
    for i in range(0, len(pairs), 2):
        label = Path(pairs[i+1]).stem
        res[label] = analyze(pairs[i], pairs[i+1])
    json.dump(res, open(out_path, 'w'), indent=1, ensure_ascii=False)
    for label, r in res.items():
        print(f"== {label}: full SSIM {r['full_ssim']:.6f} MAE {r['full_mae_rgb']:.4f}")
        for name, v in sorted(r['regions'].items(), key=lambda kv: -kv[1]['loss_share_pct']):
            print(f"  {name:14s} ssim {v['ssim']:.4f} loss {v['loss_share_pct']:5.1f}%  >4:{v['pix_gt4'] if False else v['pixels_gt4']:7d} >16:{v['pixels_gt16']:7d} meanAbs {v['mean_abs_max']:.2f}")
        print('  loss grid 10x10 (%):')
        for row in r['loss_grid_10x10_pct']:
            print('   ', ' '.join(f'{x:5.1f}' for x in row))
