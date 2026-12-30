#!/usr/bin/env python3
"""w3-stats-audit helper (read-only): hint-bar / text-zone SSIM + ink statistics for a stats-tab pair.

Usage:
  .venv-mac/bin/python playback/engine-spec/work/w3-stats/verify_hint.py \
      --ref playback/reference/supplement/game/05-final-stats-military.png \
      --cand <new-full-page-screenshot.png> [--label mil]

It reuses the exact metric implementation from verification/pixel-baseline/measure_ssim.py
(ssim_map_luma: BT.709 luma, 11x11 sigma 1.5 Gaussian, L=255). Prints:
  full-page SSIM/MAE, hint-bar (1420,1039,500,41) SSIM/MAE, text zone (1420,1047,280,21) SSIM/MAE,
  bright-ink statistics (pixels with mean RGB > 120), and the idealized full SSIM if the hint bar were perfect.
Exit code 0 always (diagnostic). No files are written.
"""
import argparse, importlib.util, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
MS = ROOT / 'verification/pixel-baseline/measure_ssim.py'


def load_metrics():
    spec = importlib.util.spec_from_file_location('pb_measure_ssim', MS)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ink_stats(im):
    reg = im[1040:1080, 1420:1920].mean(axis=2)
    mask = reg > 120
    ys, xs = np.where(mask)
    return {
        'bright_px': int(mask.sum()),
        'bright_mean_luma': float(reg[mask].mean()) if mask.any() else float('nan'),
        'luma_sum_over_bg12': float((reg - 12).clip(0).sum()),
        'bbox': [1420 + int(xs.min()), 1040 + int(ys.min()), 1420 + int(xs.max()), 1040 + int(ys.max())] if mask.any() else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', required=True)
    ap.add_argument('--cand', required=True)
    ap.add_argument('--label', default='')
    a = ap.parse_args()
    m = load_metrics()
    R = np.array(Image.open(a.ref).convert('RGB')).astype(np.float32)
    C = np.array(Image.open(a.cand).convert('RGB')).astype(np.float32)
    if R.shape != C.shape:
        sys.exit(f'size mismatch ref {R.shape} cand {C.shape}')
    H, W = R.shape[:2]
    G = m.ssim_map_luma(m.rgb_to_luma(R), m.rgb_to_luma(C))
    full = float(G.mean())
    mae_full = float(np.abs(R - C).mean())
    boxes = {
        'hint_all': (1420, 1039, 500, 41),
        'hint_text_rows_1045_1067': (1420, 1045, 280, 23),
        'hint_bar_right_empty': (1700, 1041, 220, 39),
        'hint_top_row_1039': (1420, 1039, 500, 1),
        'hint_rows_1040_1044': (1420, 1040, 500, 5),
    }
    print(f'== {a.label or Path(a.cand).name}')
    for k, (x, y, w, h) in boxes.items():
        s = float(G[y:y + h, x:x + w].mean())
        e = float(np.abs(R[y:y + h, x:x + w] - C[y:y + h, x:x + w]).mean())
        print(f'  {k:30s} ssim {s:.6f}  MAE_RGB {e:.4f}')
    hint = float(G[1039:1080, 1420:1920].mean())
    nh = 41 * 500
    ideal = full + (1.0 - hint) * nh / (H * W)
    print(f'  full_page                       ssim {full:.6f}  MAE_RGB {mae_full:.6f}')
    print(f'  idealized_full_if_hint_perfect  ssim {ideal:.6f}  (+{ideal - full:.6f})')
    for lab, im in (('ref', R), ('cand', C)):
        s = ink_stats(im)
        print(f'  {lab:4s} bright(>120) px {s["bright_px"]:5d}  mean_bright_luma {s["bright_mean_luma"]:.1f}  luma_sum_over_bg {s["luma_sum_over_bg12"]:.0f}  bbox {s["bbox"]}')
    rr, cc = ink_stats(R), ink_stats(C)
    print(f'  cand/ref ink ratio: bright_px {cc["bright_px"] / rr["bright_px"]:.3f}, luma_sum {cc["luma_sum_over_bg12"] / rr["luma_sum_over_bg12"]:.3f}, mean_bright_luma {cc["bright_mean_luma"] / rr["bright_mean_luma"]:.3f}')
    print('  (gate reference: full >= 0.980000 for the tabs; military adds only ~0.00085 remaining gap => hint ssim must reach ~0.946)')


if __name__ == '__main__':
    main()
