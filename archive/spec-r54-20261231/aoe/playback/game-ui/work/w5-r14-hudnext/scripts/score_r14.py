#!/usr/bin/env python3
"""W5-R14 scoring: 18 fixed reference cameras via official measure_ssim.py + gap-r11 ROIs.
Variants: r12default (R12 promoted default shots), r13optin (R13 `?hudnext=all` candidate shots), optout (R14 live `?hudnext=0`), default (R14 live no query).
Same ROIs/thresholds as score_r12.py; locality diffs default-vs-optout, optout-vs-r12default, default-vs-r13optin; deltas vs R12 baseline."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w5-r14-hudnext'
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

ROIS = [
    ('topbar', 0, 0, 1920, 48), ('top_resources', 0, 0, 690, 48), ('top_age_time', 690, 0, 1600, 48),
    ('top_buttons', 1600, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560),
    ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080),
    ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892),
    ('minimap', 1500, 894, 1920, 1080), ('world_roi', 340, 100, 1530, 940),
]
HUD_ROIS = [r[0] for r in ROIS if r[0] not in ('world_roi', 'top_resources', 'top_age_time', 'top_buttons')]

def rgb_ssim(a, b):
    return float(np.mean([ms.mean_ssim_luma(a[..., c].astype(np.float64), b[..., c].astype(np.float64)) for c in range(3)]))

def metrics(A, B, box):
    x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]; b = B[y0:y1, x0:x1]; ya = ms.rgb_to_luma(a); yb = ms.rgb_to_luma(b)
    return dict(luma_ssim=float(ms.mean_ssim_luma(ya, yb)), rgb_ssim=rgb_ssim(a, b), mae_luma=float(np.abs(ya - yb).mean()),
                mae_rgb=float(np.abs(a.astype(np.float64) - b.astype(np.float64)).mean()), area=int((x1 - x0) * (y1 - y0)))

def union(row):
    area = sum(row['rois'][n]['area'] for n in HUD_ROIS)
    return dict(luma_ssim=float(sum(row['rois'][n]['luma_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                rgb_ssim=float(sum(row['rois'][n]['rgb_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_luma=float(sum(row['rois'][n]['mae_luma'] * row['rois'][n]['area'] for n in HUD_ROIS) / area), area=area)

def diffinfo(A, B):
    d = np.abs(A.astype(np.int16) - B.astype(np.int16)).max(axis=2)
    ys, xs = np.nonzero(d > 0)
    if len(xs) == 0: return dict(changed_px=0, bbox=None, max_channel_diff=0, outside_hud_px=0, per_roi_px={}, world_roi_changed_px=0)
    per = {}
    for n, x0, y0, x1, y1 in ROIS:
        per[n] = int((d[y0:y1, x0:x1] > 0).sum())
    hud_mask = np.zeros(d.shape, bool)
    for n, x0, y0, x1, y1 in ROIS:
        if n in HUD_ROIS: hud_mask[y0:y1, x0:x1] = True
    outside = int(((d > 0) & ~hud_mask).sum())
    return dict(changed_px=int(len(xs)), bbox=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                max_channel_diff=int(d.max()), mean_abs_rgb=float(np.abs(A.astype(np.float64) - B.astype(np.float64)).mean()),
                outside_hud_px=outside, world_roi_changed_px=int((d[100:940, 340:1530] > 0).sum()),
                per_roi_changed_px={k: v for k, v in per.items() if v})


def main():
    refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    R12 = ROOT / 'playback/game-ui/work/w5-r12-hud-regression/shots/live18'
    R13 = ROOT / 'playback/game-ui/work/w3-hud-next/shots/all'
    dirs = {'r12default': (R12, 'default'), 'r13optin': (R13, 'all'),
            'optout': (WORK / 'shots/live18', 'optout'), 'default': (WORK / 'shots/live18', 'default')}
    res = {'schema': 'aoe-w5-r14-hud-score/1', 'variants': {}}
    imgs = {}
    for tag, (d, pref) in dirs.items():
        rows = []
        for r in refs:
            i = r['id']; hid = i if i.startswith('hd-') else 'hd-' + i
            Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
            B = ms.load_rgb_1920x1080(str(d / f'{pref}-{hid}.png'))
            imgs[(tag, hid)] = B
            row = dict(id=i, camera=r['camera'], frame=r['frame'], ref=r['path'], rois={})
            for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
            row['hud_union'] = union(row)
            row['full'] = metrics(Aref, B, (0, 0, 1920, 1080))
            rows.append(row)
        summ = {}
        for n in [x[0] for x in ROIS] + ['full', 'hud_union']:
            get = (lambda row: row[n]) if n in ('full', 'hud_union') else (lambda row: row['rois'][n])
            vals = {k: float(np.mean([get(row)[k] for row in rows])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
            vals['min_luma'] = float(min(get(row)['luma_ssim'] for row in rows)); vals['max_luma'] = float(max(get(row)['luma_ssim'] for row in rows))
            vals['min_rgb'] = float(min(get(row)['rgb_ssim'] for row in rows)); vals['max_rgb'] = float(max(get(row)['rgb_ssim'] for row in rows))
            if n != 'hud_union': vals['mae_rgb'] = float(np.mean([get(row)['mae_rgb'] for row in rows]))
            summ[n] = vals
        res['variants'][tag] = {'summary': summ, 'frames': rows}
        print(tag, 'hud_union', {k: round(v, 4) for k, v in summ['hud_union'].items()}, 'full', round(summ['full']['luma_ssim'], 4), 'topbar', round(summ['topbar']['luma_ssim'], 4), 'bottom_bar', round(summ['bottom_bar']['luma_ssim'], 4), 'playerlist_right', round(summ['playerlist_right']['luma_ssim'], 4), 'minimap', round(summ['minimap']['luma_ssim'], 4), 'world', round(summ['world_roi']['luma_ssim'], 4))
    for a, b in [('default', 'r12default'), ('default', 'r13optin'), ('optout', 'r12default'), ('default', 'optout')]:
        dd = {}
        for n in [x[0] for x in ROIS] + ['full', 'hud_union']:
            dd[n] = {k: round(res['variants'][a]['summary'][n][k] - res['variants'][b]['summary'][n][k], 4) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
        res[f'delta_{a}_vs_{b}'] = dd
    loc = {}
    for label, a, b in [('default_vs_optout', 'default', 'optout'), ('optout_vs_r12default', 'optout', 'r12default'), ('default_vs_r13optin', 'default', 'r13optin')]:
        locs = []
        for r in refs:
            hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
            di = diffinfo(imgs[(a, hid)], imgs[(b, hid)])
            di['name'] = hid
            locs.append(di)
        res['locality_' + label] = locs
        res['locality_' + label + '_summary'] = {
            'world_roi_changed_px_total': sum(x['world_roi_changed_px'] for x in locs),
            'frames_world_zero': sum(1 for x in locs if x['world_roi_changed_px'] == 0),
            'frames_identical': sum(1 for x in locs if x['changed_px'] == 0),
            'outside_hud_px_range': [min(x['outside_hud_px'] for x in locs), max(x['outside_hud_px'] for x in locs)],
            'changed_px_range': [min(x['changed_px'] for x in locs), max(x['changed_px'] for x in locs)],
            'changed_px_total': sum(x['changed_px'] for x in locs),
        }
    (WORK / 'results/hud-score-r14.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('LOCALITY')
    for label in ['default_vs_optout', 'optout_vs_r12default', 'default_vs_r13optin']:
        print(' ', label, res['locality_' + label + '_summary'])
        if label == 'default_vs_optout':
            for x in res['locality_' + label]:
                print('   ', x['name'], 'changed', x['changed_px'], 'outside_hud', x['outside_hud_px'], 'world', x['world_roi_changed_px'], 'bbox', x['bbox'], 'per_roi', x['per_roi_changed_px'])
    # negative-ROI check on default vs r12default
    neg = []
    for n in HUD_ROIS + ['full', 'hud_union']:
        for k in ('luma_ssim', 'rgb_ssim', 'mae_luma'):
            d = res['delta_default_vs_r12default'][n][k]
            if (k == 'mae_luma' and d > 1e-9) or (k != 'mae_luma' and d < -1e-9): neg.append((n, k, d))
    print('negative deltas default vs r12default:', neg)
    print('per-ROI luma R12default -> R14default (delta):')
    for n in [x[0] for x in ROIS] + ['full', 'hud_union']:
        b = res['variants']['r12default']['summary'][n]['luma_ssim']; d = res['variants']['default']['summary'][n]['luma_ssim']
        print(f'  {n}: {b:.4f} -> {d:.4f} (delta {d-b:+.4f})')
    print('per-frame union luma default:', [round(r['hud_union']['luma_ssim'], 4) for r in res['variants']['default']['frames']])
    print('per-frame union luma r12default:', [round(r['hud_union']['luma_ssim'], 4) for r in res['variants']['r12default']['frames']])

if __name__ == '__main__':
    main()
