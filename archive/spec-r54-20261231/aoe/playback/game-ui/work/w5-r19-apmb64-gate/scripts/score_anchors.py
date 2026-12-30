#!/usr/bin/env python3
"""W5-R19 APMB64 GATE — score 18-anchor captures with the official measure_ssim (same ROI as W1 ab.py).
Usage: python3 scripts/score_anchors.py --base-dir shots/anchors-base-a --base-pattern '{name}.png' \
         --cand-dir shots/anchors-cand-a --cand-pattern '{name}.png' --out results/ssim-x.json
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
GATE = HERE.parent
ROOT = GATE.parents[3]          # playback/game-ui/work/<gate>/scripts -> repo root
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

X0, Y0, X1, Y1 = 340, 100, 1530, 940


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-dir', required=True)
    ap.add_argument('--base-pattern', default='{name}.png')
    ap.add_argument('--cand-dir', required=True)
    ap.add_argument('--cand-pattern', default='{name}.png')
    ap.add_argument('--specs', default=str(HERE / 'specs18.json'))
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    specs = json.load(open(a.specs))
    cams = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
    bd, cd = Path(a.base_dir), Path(a.cand_dir)
    if not bd.is_absolute(): bd = GATE / bd
    if not cd.is_absolute(): cd = GATE / cd
    rows = []
    for i, sp in enumerate(specs):
        n = sp['name']
        R = ms.rgb_to_luma(ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / cams[i]['path'])))
        B = ms.rgb_to_luma(ms.load_rgb_1920x1080(str(bd / a.base_pattern.format(name=n))))
        C = ms.rgb_to_luma(ms.load_rgb_1920x1080(str(cd / a.cand_pattern.format(name=n))))
        wb = float(ms.mean_ssim_luma(R[Y0:Y1, X0:X1], B[Y0:Y1, X0:X1]))
        wc = float(ms.mean_ssim_luma(R[Y0:Y1, X0:X1], C[Y0:Y1, X0:X1]))
        fb = float(ms.mean_ssim_luma(R, B))
        fc = float(ms.mean_ssim_luma(R, C))
        rows.append(dict(i=i + 1, name=n, frame=sp['frame'], wb=wb, wc=wc, dw=wc - wb, fb=fb, fc=fc, df=fc - fb))
    dw = [r['dw'] for r in rows]; df = [r['df'] for r in rows]
    out = dict(
        base_dir=str(bd), cand_dir=str(cd), pattern=[a.base_pattern, a.cand_pattern], roi=[X0, Y0, X1, Y1],
        mean=dict(wb=float(np.mean([r['wb'] for r in rows])), wc=float(np.mean([r['wc'] for r in rows])), dw=float(np.mean(dw)),
                  fb=float(np.mean([r['fb'] for r in rows])), fc=float(np.mean([r['fc'] for r in rows])), df=float(np.mean(df))),
        world_pos=sum(1 for x in dw if x > 0), world_neg=sum(1 for x in dw if x < 0), world_zero=sum(1 for x in dw if x == 0),
        full_pos=sum(1 for x in df if x > 0), wmin=float(min(dw)), wmax=float(max(dw)), argmin=rows[int(np.argmin(dw))]['name'], argmax=rows[int(np.argmax(dw))]['name'],
        fmin=float(min(df)), fmax=float(max(df)),
        rows=rows,
    )
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(a.out, 'w'), indent=1)
    m = out['mean']
    print(f"world base {m['wb']:.6f} cand {m['wc']:.6f} dW {m['dw']:+.6f} | full base {m['fb']:.6f} cand {m['fc']:.6f} dF {m['df']:+.6f}")
    print(f"world pos/neg/zero {out['world_pos']}/{out['world_neg']}/{out['world_zero']} min {out['wmin']:+.6f} ({out['argmin']}) max {out['wmax']:+.6f} ({out['argmax']}) | full pos {out['full_pos']}/18 min {out['fmin']:+.6f} max {out['fmax']:+.6f}")
    for r in rows:
        print(f"{r['name']} f{r['frame']} world {r['wb']:.6f}->{r['wc']:.6f} ({r['dw']:+.6f})  full {r['fb']:.6f}->{r['fc']:.6f} ({r['df']:+.6f})")


if __name__ == '__main__':
    main()
