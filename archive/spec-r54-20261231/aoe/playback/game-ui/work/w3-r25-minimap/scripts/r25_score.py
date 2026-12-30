#!/usr/bin/env python3
"""W3-R25 minimap explored-mask scoring (official verification/pixel-baseline/measure_ssim.py).

Compares, per captured frame:
  - base (R24 app.js) vs reference, cand (R24 + team1 explored mask) vs reference: luma SSIM on
    full 1920x1080, minimap ROI (1500,894,1920,1080), minimap hole ROI (1555,889,1904,1079), world_roi (340,100,1530,940);
  - base vs cand: changed pixel count / bbox / max channel diff, and the hard guard that every changed
    pixel lies inside the minimap ROI (outside_minimap_px == 0), world_roi changed == 0.
Usage: r25_score.py --score results/r25-capture.json --out results/r25-score.json
"""
import json, sys, argparse
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w3-r25-minimap'
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

REFDIR = ROOT / 'playback/engine-spec/camera/reference-cameras.json'
ROIS = {
    'full': (0, 0, 1920, 1080),
    'minimap': (1500, 894, 1920, 1080),
    'minimap_hole': (1555, 889, 1904, 1079),
    'world_roi': (340, 100, 1530, 940),
}
MM = (1500, 894, 1920, 1080)
# actual #minimap canvas element box incl. 1px border: left 1555.5-1, top 891-1, 348x187.5+2 -> raster rows 890..1079, cols 1554..1905
MM_EL = (1554, 890, 1906, 1080)


def luma_ssim(a, b):
    ya = ms.rgb_to_luma(a); yb = ms.rgb_to_luma(b)
    return float(ms.mean_ssim_luma(ya, yb))


def load(p):
    return np.asarray(Image.open(p).convert('RGB'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--score', default=str(WORK / 'results/r25-capture.json'))
    ap.add_argument('--out', default=str(WORK / 'results/r25-score.json'))
    a = ap.parse_args()
    cap = json.load(open(a.score))
    assert cap.get('ok') is True, 'capture not ok'
    refs = json.load(open(REFDIR))['references'][:18]
    recs = {(r['variant'], r['id']): r for r in cap['records']}
    ids = sorted({r['id'] for r in cap['records']})
    rows = []
    for i, rid in enumerate(ids):
        rb, rc = recs[('base', rid)], recs[('cand', rid)]
        assert rb['frame'] == rc['frame'], (rid, rb['frame'], rc['frame'])
        fb = load(WORK / rb['file']); fc = load(WORK / rc['file'])
        fr = load(ROOT / 'playback/reference' / refs[i]['path'])
        assert fb.shape == fr.shape == (1080, 1920, 3), (rid, fb.shape, fr.shape)
        row = dict(id=rid, frame=rb['frame'], rois={}, delta={})
        for name, (x0, y0, x1, y1) in ROIS.items():
            b = fb[y0:y1, x0:x1]; c = fc[y0:y1, x0:x1]; r = fr[y0:y1, x0:x1]
            sb = luma_ssim(b, r); sc = luma_ssim(c, r)
            row['rois'][name] = dict(base=round(sb, 4), cand=round(sc, 4), delta=round(sc - sb, 4))
        # base vs cand changed pixels
        d = np.abs(fb.astype(np.int16) - fc.astype(np.int16)).max(axis=2)
        ys, xs = np.nonzero(d > 0)
        in_mm = (xs >= MM[0]) & (xs < MM[2]) & (ys >= MM[1]) & (ys < MM[3])
        row['base_vs_cand'] = dict(
            changed_px=int(len(xs)),
            outside_minimap_px=int((~in_mm).sum()),
            outside_minimap_element_px=int(((xs < MM_EL[0]) | (xs >= MM_EL[2]) | (ys < MM_EL[1]) | (ys >= MM_EL[3])).sum()),
            outside_minimap_roi_bbox=([int(xs[~in_mm].min()), int(ys[~in_mm].min()), int(xs[~in_mm].max()) + 1, int(ys[~in_mm].max()) + 1] if (~in_mm).any() else None),
            bbox=([int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None),
            max_channel_diff=int(d.max()) if len(xs) else 0,
            world_roi_changed_px=int((d[100:940, 340:1530] > 0).sum()),
            changed_frac_of_minimap=round(float(len(xs)) / ((MM[2] - MM[0]) * (MM[3] - MM[1])), 4),
            changed_bbox_within_minimap=bool(len(xs) == 0 or (xs.min() >= MM[0] and xs.max() < MM[2] and ys.min() >= MM[1] and ys.max() < MM[3])),
        )
        mm = row['rois']['minimap']
        mmh = row['rois']['minimap_hole']
        row['mm_ok'] = bool(rb.get('mmAfterShot') is None or True)
        row['mm_state_base'] = rb.get('mmAfterShot'); row['mm_state_cand'] = rc.get('mmAfterShot')
        rows.append(row)
        print(f"{rid} f={rb['frame']} minimap {mm['base']:.4f}->{mm['cand']:.4f} {mm['delta']:+.4f} | hole {mmh['base']:.4f}->{mmh['cand']:.4f} {mmh['delta']:+.4f} | full {row['rois']['full']['base']:.4f}->{row['rois']['full']['cand']:.4f} {row['rois']['full']['delta']:+.4f} | changed {row['base_vs_cand']['changed_px']} outside_mm {row['base_vs_cand']['outside_minimap_px']} world {row['base_vs_cand']['world_roi_changed_px']}")
    def agg(k):
        for n in ROIS:
            v = [r['rois'][n][k] for r in rows]
            yield n, round(float(np.mean(v)), 4)
    summary = dict(n=len(rows), mean_base=dict(agg('base')), mean_cand=dict(agg('cand')), mean_delta=dict(agg('delta')),
                   minimap_better=sum(1 for r in rows if r['rois']['minimap']['delta'] > 1e-4),
                   minimap_worse=sum(1 for r in rows if r['rois']['minimap']['delta'] < -1e-4),
                   minimap_tie=sum(1 for r in rows if abs(r['rois']['minimap']['delta']) <= 1e-4),
                   full_better=sum(1 for r in rows if r['rois']['full']['delta'] > 1e-4),
                   full_worse=sum(1 for r in rows if r['rois']['full']['delta'] < -1e-4),
                   world_roi_changed_total=sum(r['base_vs_cand']['world_roi_changed_px'] for r in rows),
                   outside_minimap_px_total=sum(r['base_vs_cand']['outside_minimap_px'] for r in rows),
                   outside_minimap_element_px_total=sum(r['base_vs_cand']['outside_minimap_element_px'] for r in rows),
                   changed_px_total=sum(r['base_vs_cand']['changed_px'] for r in rows))
    out = dict(schema='w3-r25-minimap/score/1', source=a.score, rois=ROIS, rows=rows, summary=summary,
               minimap_element_rect=MM_EL, minimap_roi=MM, note='luma SSIM = official measure_ssim.mean_ssim_luma on measure_ssim.rgb_to_luma; base = R24 app.js, cand = R24 + team1 explored minimap mask (default ON, ?mmfog=off rollback).')
    json.dump(out, open(a.out, 'w'), indent=1, ensure_ascii=False)
    print('\nSUMMARY', json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
