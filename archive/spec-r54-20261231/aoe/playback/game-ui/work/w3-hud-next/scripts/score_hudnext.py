#!/usr/bin/env python3
"""W3-HUD-NEXT scoring (isolated copy). Fixed 18 reference cameras, official measure_ssim.py, gap-r11 ROIs.
A = isolated copy default shots (verified byte-identical to R12 production live18 default).
B = opt-in ?hudnext=... shots from the same isolated copy (port 54512). Also pixel-diff locality vs world ROI."""
import json, sys, argparse
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w3-hud-next'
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
# Diagnostic sub-ROIs (not used for the headline score): minimap icon boxes fitted in scripts/fit_icons.py, label/checkbox bands.
DIAG = [
    ('mm_tl_flare', 1565, 920, 1599, 954), ('mm_tr_stats', 1860, 920, 1895, 955), ('mm_br_filter', 1861, 1015, 1895, 1049),
    ('mm_bl_globe_unfixable', 1548, 1012, 1606, 1070), ('mm_old_tl_placeholder', 1555, 891, 1578, 913),
    ('bl_watch_row', 22, 922, 194, 943), ('bl_check_warfog', 18, 956, 44, 981), ('bl_label3', 40, 975, 130, 995),
]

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
    if len(xs) == 0: return dict(changed_px=0, bbox=None, max_channel_diff=0, outside_hud_px=0, world_roi_changed_px=0, per_roi_px={})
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

def score(tag, shotsdir, rids, refs, base_imgs, base_rows):
    frames = []
    for r in refs:
        i = r['id']; hid = i if i.startswith('hd-') else 'hd-' + i
        if hid not in rids: continue
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        B = ms.load_rgb_1920x1080(str(shotsdir / f'{tag}-{hid}.png'))
        row = dict(id=i, camera=r['camera'], frame=r['frame'], ref=r['path'], rois={}, diag={})
        for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row)
        row['delta_vs_base'] = {n: dict(luma_ssim=row['rois'][n]['luma_ssim'] - base_rows[i]['rois'][n]['luma_ssim'], rgb_ssim=row['rois'][n]['rgb_ssim'] - base_rows[i]['rois'][n]['rgb_ssim'], mae_luma=row['rois'][n]['mae_luma'] - base_rows[i]['rois'][n]['mae_luma']) for n in HUD_ROIS + ['world_roi']}
        row['delta_vs_base']['hud_union'] = dict(luma_ssim=row['hud_union']['luma_ssim'] - base_rows[i]['hud_union']['luma_ssim'], rgb_ssim=row['hud_union']['rgb_ssim'] - base_rows[i]['hud_union']['rgb_ssim'], mae_luma=row['hud_union']['mae_luma'] - base_rows[i]['hud_union']['mae_luma'])
        row['delta_vs_base']['full'] = dict(luma_ssim=row['full']['luma_ssim'] - base_rows[i]['full']['luma_ssim'], rgb_ssim=row['full']['rgb_ssim'] - base_rows[i]['full']['rgb_ssim'], mae_luma=row['full']['mae_luma'] - base_rows[i]['full']['mae_luma'])
        row['diff_vs_base'] = diffinfo(base_imgs[i], B)
        frames.append(row)
    out = {'tag': tag, 'n': len(frames), 'ids': [f['id'] for f in frames], 'summary': {}, 'diag_summary': {}, 'delta_mean_vs_base': {}, 'diag_delta_mean_vs_base': {}, 'frames': frames}
    names = [n for n, *_ in ROIS] + ['full', 'hud_union']
    for n in names:
        vals = [f['rois'][n] if n in f['rois'] else f[n] for f in frames]
        s = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb') if k in vals[0]}
        s['luma_min'] = float(min(v['luma_ssim'] for v in vals)); s['luma_max'] = float(max(v['luma_ssim'] for v in vals))
        out['summary'][n] = s
    for n in HUD_ROIS + ['world_roi', 'full', 'hud_union']:
        b = [base_rows[f['id']]['rois'][n] if n in base_rows[f['id']]['rois'] else base_rows[f['id']][n] for f in frames]
        out['delta_mean_vs_base'][n] = {k: out['summary'][n][k] - float(np.mean([v[k] for v in b])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma') if k in out['summary'][n] and k in b[0]}
    for n, *_ in DIAG:
        vals = [f['diag'][n] for f in frames]; b = [base_rows[f['id']]['diag'][n] for f in frames]
        out['diag_summary'][n] = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
        out['diag_delta_mean_vs_base'][n] = {k: out['diag_summary'][n][k] - float(np.mean([v[k] for v in b])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--json', default=str(WORK / 'results/hudnext-metrics.json')); a = ap.parse_args()
    refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    base_dir = WORK / 'shots/base'
    base_imgs = {}; base_rows = {}
    for r in refs:
        i = r['id']; hid = i if i.startswith('hd-') else 'hd-' + i; p = base_dir / f'base-{hid}.png'
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path'])); B = ms.load_rgb_1920x1080(str(p)); base_imgs[i] = B
        row = dict(id=i, rois={}, diag={})
        for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row); base_rows[i] = row
    def agg(n):
        first = base_rows[next(iter(base_rows))]
        if n in first['rois']: rows = [base_rows[i]['rois'][n] for i in base_rows]
        elif n in first['diag']: rows = [base_rows[i]['diag'][n] for i in base_rows]
        else: rows = [base_rows[i][n] for i in base_rows]
        return {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if k != 'area'}
    res = {'schema': 'w3-hud-next/1', 'base_n': len(base_rows),
           'base_summary': {n: agg(n) for n in [x[0] for x in ROIS] + ['full', 'hud_union']},
           'base_diag_summary': {n: agg(n) for n, *_ in DIAG},
           'variants': {}}
    all_ids = {'hd-' + r['id'] for r in refs}
    variants = [('all', WORK / 'shots/all'), ('mm', WORK / 'shots/mm'), ('ctl', WORK / 'shots/ctl'), ('bogus', WORK / 'shots/bogus'), ('def2', WORK / 'shots/def2')]
    for tag, d in variants:
        if not all((d / f'{tag}-{i}.png').exists() for i in all_ids): print('missing', tag); continue
        v = score(tag, d, all_ids, refs, base_imgs, base_rows); res['variants'][tag] = v
    Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('BASE n=%d' % len(base_rows))
    for n in ['hud_union', 'full', 'minimap', 'bottomleft_controls', 'bottom_bar', 'topbar', 'world_roi']:
        s = res['base_summary'][n]; print(f'  base {n:20s} luma={s["luma_ssim"]:.4f} rgb={s["rgb_ssim"]:.4f} maeL={s["mae_luma"]:.2f}')
    for n in res['base_diag_summary']:
        s = res['base_diag_summary'][n]; print(f'  base-diag {n:24s} luma={s["luma_ssim"]:.4f} maeL={s["mae_luma"]:.2f}')
    for tag, v in res['variants'].items():
        print(f'\nVARIANT {tag} n={v["n"]}')
        for n in ['hud_union', 'full', 'minimap', 'bottomleft_controls', 'world_roi']:
            s = v['summary'][n]; dd = v['delta_mean_vs_base'][n]
            print(f'  {n:20s} luma={s["luma_ssim"]:.4f} (Δ{dd["luma_ssim"]:+.4f}) rgb={s["rgb_ssim"]:.4f} (Δ{dd["rgb_ssim"]:+.4f}) maeL={s["mae_luma"]:.2f} (Δ{dd["mae_luma"]:+.2f}) range=[{s["luma_min"]:.3f},{s["luma_max"]:.3f}]')
        for n in v['diag_summary']:
            s = v['diag_summary'][n]; dd = v['diag_delta_mean_vs_base'][n]
            print(f'    diag {n:24s} luma={s["luma_ssim"]:.4f} (Δ{dd["luma_ssim"]:+.4f}) maeL={s["mae_luma"]:.2f}')
        di = [f['diff_vs_base'] for f in v['frames']]
        print('  diff changed_px:', [x['changed_px'] for x in di])
        print('  bbox:', [x['bbox'] for x in di])
        print('  outside_hud_px:', [x['outside_hud_px'] for x in di], 'world_roi_changed_px:', [x['world_roi_changed_px'] for x in di], 'max_channel_diff:', [x['max_channel_diff'] for x in di])
        print('  per_frame_hud_union_luma:', [(f['id'], round(f['hud_union']['luma_ssim'], 4), round(f['delta_vs_base']['hud_union']['luma_ssim'], 4)) for f in v['frames']])
if __name__ == '__main__': main()
