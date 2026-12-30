#!/usr/bin/env python3
"""W3-R27 HUD: per-ROI / per-frame error attribution on the 18 default screenshots vs reference.

Reads:  playback/reference/game/*.png (via reference-cameras.json), work/w5-r26-promotion-gate/shots/new/new-hd-XX.png
Writes: results/attribution.json, analysis/views/*.png (crops), results/report tables.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

SHOTS = ROOT / 'playback/game-ui/work/w5-r26-promotion-gate/shots/new'
REFS = ROOT / 'playback/reference'
CAMS = ROOT / 'playback/engine-spec/camera/reference-cameras.json'

ROIS = [
    ('topbar', 0, 0, 1920, 48), ('top_resources', 0, 0, 690, 48), ('top_age_time', 690, 0, 1600, 48),
    ('top_buttons', 1600, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560),
    ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080),
    ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892),
    ('minimap', 1500, 894, 1920, 1080), ('world_roi', 340, 100, 1530, 940),
]
HUD_ROIS = [r[0] for r in ROIS if r[0] not in ('world_roi', 'top_resources', 'top_age_time', 'top_buttons')]

# finer sub-ROIs for attribution inside the worst ROIs (chosen after looking at the crops)
DIAG = [
    ('top_res_icons', 0, 0, 220, 48), ('top_res_text', 220, 0, 690, 48),
    ('top_clock', 820, 0, 1130, 48), ('top_age_zone', 1130, 0, 1600, 48),
    ('bl_watch_row', 22, 922, 194, 943), ('bl_check_warfog', 18, 956, 44, 981), ('bl_label3', 40, 975, 130, 995),
    ('bl_buttons', 0, 996, 256, 1080),
    ('bc_head', 256, 884, 900, 925), ('bc_rows', 256, 925, 900, 1040),
    ('bc_leftcol', 256, 925, 360, 1040), ('bc_numbers', 360, 925, 900, 1040),
    ('pl_rows', 1560, 720, 1916, 892), ('pl_head', 1560, 684, 1916, 720),
    ('idle_strip', 0, 48, 360, 122), ('log_area', 0, 150, 336, 560),
    ('mm_map', 1500, 894, 1920, 1080),
]


def load(p):
    return ms.load_rgb_1920x1080(str(p))


def metrics(A, B, box):
    x0, y0, x1, y1 = box
    a = A[y0:y1, x0:x1]; b = B[y0:y1, x0:x1]
    ya = ms.rgb_to_luma(a); yb = ms.rgb_to_luma(b)
    rgb = float(np.mean([ms.mean_ssim_luma(a[..., c].astype(np.float64), b[..., c].astype(np.float64)) for c in range(3)]))
    return dict(luma_ssim=float(ms.mean_ssim_luma(ya, yb)), rgb_ssim=rgb,
                mae_luma=float(np.abs(ya - yb).mean()), mae_rgb=float(np.abs(a.astype(np.float64) - b.astype(np.float64)).mean()),
                area=int((x1 - x0) * (y1 - y0)),
                mean_ref=float(ya.mean()), mean_our=float(yb.mean()), bias=float((yb - ya).mean()))


def union(row):
    area = sum(row['rois'][n]['area'] for n in HUD_ROIS)
    return dict(luma_ssim=float(sum(row['rois'][n]['luma_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                rgb_ssim=float(sum(row['rois'][n]['rgb_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_luma=float(sum(row['rois'][n]['mae_luma'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_rgb=float(sum(row['rois'][n]['mae_rgb'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                bias=float(sum(row['rois'][n]['bias'] * row['rois'][n]['area'] for n in HUD_ROIS) / area), area=area)


def main():
    refs = json.loads(CAMS.read_text())['references'][:18]
    out = {'frames': {}, 'rois': [r[0] for r in ROIS]}
    for i, r in enumerate(refs):
        hid = f'hd-{i+1:02d}'
        A = load(REFS / r['path']); B = load(SHOTS / f'new-{hid}.png')
        row = {'rois': {}, 'diag': {}}
        for n, x0, y0, x1, y1 in ROIS:
            row['rois'][n] = metrics(A, B, (x0, y0, x1, y1))
        for n, x0, y0, x1, y1 in DIAG:
            row['diag'][n] = metrics(A, B, (x0, y0, x1, y1))
        row['full'] = metrics(A, B, (0, 0, 1920, 1080))
        row['hud_union'] = union(row)
        diff_abs = np.abs(A.astype(np.int16) - B.astype(np.int16)).mean(axis=2)
        row['mae_rgb_full'] = float(diff_abs.mean())
        out['frames'][hid] = row

    ks = list(out['frames'])
    def agg(vals):
        d = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb', 'bias')}
        if 'area' in vals[0]: d['area'] = vals[0]['area']
        return d

    out['summary'] = {n: agg([out['frames'][k]['rois'][n] for k in ks]) for n, *_ in ROIS}
    out['summary']['full'] = agg([out['frames'][k]['full'] for k in ks])
    out['summary']['hud_union'] = agg([out['frames'][k]['hud_union'] for k in ks])
    out['diag_summary'] = {n: agg([out['frames'][k]['diag'][n] for k in ks]) for n, *_ in DIAG}
    (WORK / 'results/attribution.json').write_text(json.dumps(out, indent=1))

    # ---- print tables ----
    print('=== ROI summary (mean over 18) ===')
    print(f"{'ROI':24s} {'area':>7s} {'luma':>7s} {'rgb':>7s} {'MAE-L':>7s} {'bias':>7s} {'weight%':>7s} {'contrib_pt':>9s}")
    tot_area = out['summary']['hud_union']['area']
    for n, *_ in ROIS:
        s = out['summary'][n]; w = s_area = None
        a = [x for x in ROIS if x[0] == n][0]
        area = (a[3] - a[1]) * (a[4] - a[2])
        wt = area / tot_area * 100 if n in HUD_ROIS else 0
        contrib = (s['luma_ssim'] * area / tot_area) if n in HUD_ROIS else 0
        print(f"{n:24s} {area:7d} {s['luma_ssim']:7.4f} {s['rgb_ssim']:7.4f} {s['mae_luma']:7.2f} {s['bias']:+7.2f} {wt:7.2f} {contrib:9.4f}")
    print(f"{'full':24s} {1920*1080:7d} {out['summary']['full']['luma_ssim']:7.4f} {out['summary']['full']['rgb_ssim']:7.4f} {out['summary']['full']['mae_luma']:7.2f}")
    print(f"{'hud_union':24s} {tot_area:7d} {out['summary']['hud_union']['luma_ssim']:7.4f} {out['summary']['hud_union']['rgb_ssim']:7.4f} {out['summary']['hud_union']['mae_luma']:7.2f}")
    print('\n=== DIAG summary ===')
    for n, *_ in DIAG:
        s = out['diag_summary'][n]
        print(f"{n:20s} {s['luma_ssim']:7.4f} {s['rgb_ssim']:7.4f} MAE {s['mae_luma']:6.2f} bias {s['bias']:+6.2f}")
    print('\n=== per-frame hud_union ===')
    for k in ks:
        f = out['frames'][k]
        print(k, f"{f['hud_union']['luma_ssim']:.4f} full {f['full']['luma_ssim']:.4f} mae {f['hud_union']['mae_luma']:.2f}")
    print('\n=== per-ROI per-frame luma SSIM ===')
    hdr = ' '.join(k[-2:] for k in ks)
    print(f"{'ROI':22s} {hdr}")
    for n, *_ in ROIS:
        print(f"{n:22s} " + ' '.join(f"{out['frames'][k]['rois'][n]['luma_ssim']*100:3.0f}" for k in ks))
    print('\n=== per-ROI per-frame MAE-luma ===')
    for n, *_ in ROIS:
        print(f"{n:22s} " + ' '.join(f"{out['frames'][k]['rois'][n]['mae_luma']:3.0f}" for k in ks))


if __name__ == '__main__':
    main()
