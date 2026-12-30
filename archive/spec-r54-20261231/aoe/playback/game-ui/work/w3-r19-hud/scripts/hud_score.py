#!/usr/bin/env python3
"""W3-R19 HUD scoring: official measure_ssim.py + fixed gap-r11 ROIs, 18 reference cameras.
A = shots/<base_tag>/<base_tag>-hd-XX.png (must be current default c6b32502, checked separately).
B = shots/<tag>/<tag>-hd-XX.png.
Usage: hud_score.py --base base --variants tag1,tag2 --json results/score.json [--diag]
"""
import json, sys, argparse
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = ROOT / 'playback/game-ui/work/w3-r19-hud'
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

DIAG = [
    # topbar sub-bands
    ('top_res_icons', 0, 0, 220, 48), ('top_res_text', 220, 0, 690, 48),
    ('top_clock', 820, 0, 1130, 48), ('top_age_zone', 1130, 0, 1600, 48),
    # bottomleft controls
    ('bl_watch_row', 22, 922, 194, 943), ('bl_check_warfog', 18, 956, 44, 981), ('bl_label3', 40, 975, 130, 995),
    ('bl_buttons', 0, 996, 256, 1080),
    # bottomcenter table
    ('bc_head', 256, 884, 900, 925), ('bc_rows', 256, 925, 900, 1040),
    ('bc_leftcol', 256, 925, 360, 1040), ('bc_numbers', 360, 925, 900, 1040),
    # right scoreboard
    ('pl_rows', 1560, 720, 1916, 892), ('pl_head', 1560, 684, 1916, 720),
    # idle icons row
    ('idle_strip', 0, 48, 360, 122),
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
                mae_luma=float(sum(row['rois'][n]['mae_luma'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_rgb=float(sum(row['rois'][n]['mae_rgb'] * row['rois'][n]['area'] for n in HUD_ROIS) / area), area=area)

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

def base_rows_for(refs, base_dir, base_tag):
    imgs = {}; rows = {}
    for r in refs:
        i = r['id']; hid = i if i.startswith('hd-') else 'hd-' + i
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        B = ms.load_rgb_1920x1080(str(base_dir / f'{base_tag}-{hid}.png')); imgs[i] = B
        row = dict(id=i, rois={}, diag={})
        for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row); rows[i] = row
    return imgs, rows

def score(tag, shotsdir, refs, base_imgs, base_rows):
    frames = []
    for r in refs:
        i = r['id']; hid = i if i.startswith('hd-') else 'hd-' + i
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        B = ms.load_rgb_1920x1080(str(shotsdir / f'{tag}-{hid}.png'))
        row = dict(id=i, rois={}, diag={})
        for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row)
        row['diff_vs_base'] = diffinfo(base_imgs[i], B)
        frames.append(row)
    out = {'tag': tag, 'n': len(frames), 'summary': {}, 'diag_summary': {}, 'frames': frames}
    names = [n for n, *_ in ROIS] + ['full', 'hud_union']
    for n in names:
        vals = [f['rois'][n] if n in f['rois'] else f[n] for f in frames]
        s = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
        s['luma_min'] = float(min(v['luma_ssim'] for v in vals)); s['luma_max'] = float(max(v['luma_ssim'] for v in vals))
        out['summary'][n] = s
    for n, *_ in DIAG:
        vals = [f['diag'][n] for f in frames]; b = [base_rows[f['id']]['diag'][n] for f in frames]
        out['diag_summary'][n] = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
    out['delta_mean_vs_base'] = {}
    for n in HUD_ROIS + ['world_roi', 'full', 'hud_union']:
        b = [base_rows[f['id']]['rois'][n] if n in base_rows[f['id']]['rois'] else base_rows[f['id']][n] for f in frames]
        out['delta_mean_vs_base'][n] = {k: out['summary'][n][k] - float(np.mean([v[k] for v in b])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
    out['diag_delta_mean_vs_base'] = {}
    for n, *_ in DIAG:
        b = [base_rows[f['id']]['diag'][n] for f in frames]
        out['diag_delta_mean_vs_base'][n] = {k: out['diag_summary'][n][k] - float(np.mean([v[k] for v in b])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', default='base'); ap.add_argument('--variants', required=True); ap.add_argument('--json', default='results/score.json'); a = ap.parse_args()
    refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    base_imgs, base_rows = base_rows_for(refs, WORK / 'shots' / a.base, a.base)
    res = {'schema': 'w3-r19-hud/1', 'base_tag': a.base, 'base_n': len(base_rows), 'base_summary': {}, 'base_diag_summary': {}, 'variants': {}}
    names = [n for n, *_ in ROIS] + ['full', 'hud_union']
    for n in names:
        if n in base_rows['01']['rois']: vals = [base_rows[i]['rois'][n] for i in base_rows]
        else: vals = [base_rows[i][n] for i in base_rows]
        res['base_summary'][n] = {k: float(np.mean([v[k] for v in vals])) for k in vals[0] if k != 'area'}
    for n, *_ in DIAG:
        rows = [base_rows[i]['diag'][n] for i in base_rows]
        res['base_diag_summary'][n] = {k: float(np.mean([r[k] for r in rows])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
    for tag in a.variants.split(','):
        d = WORK / 'shots' / tag
        if not all((d / f'{tag}-hd-{r["id"]}.png').exists() for r in refs): print('missing', tag); continue
        res['variants'][tag] = score(tag, d, refs, base_imgs, base_rows)
    Path(a.json if a.json.startswith('/') else WORK / a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('BASE n=%d' % len(base_rows))
    for n in ['hud_union', 'full', 'world_roi', 'topbar', 'top_resources', 'top_age_time', 'top_buttons', 'topleft_idleicons', 'topleft_log', 'bottomleft_controls', 'bottomcenter_panel', 'bottom_bar', 'playerlist_right', 'minimap']:
        s = res['base_summary'][n]; print(f'  base {n:20s} luma={s["luma_ssim"]:.4f} rgb={s["rgb_ssim"]:.4f} maeL={s["mae_luma"]:.2f}')
    for tag, v in res['variants'].items():
        print(f'VARIANT {tag}:')
        for n in ['hud_union', 'full', 'world_roi'] + HUD_ROIS:
            s = v['summary'][n]; ds = v['delta_mean_vs_base'][n]
            print(f'  {n:20s} luma={s["luma_ssim"]:.5f} (d={ds["luma_ssim"]:+.5f}) rgb={s["rgb_ssim"]:.5f} (d={ds["rgb_ssim"]:+.5f}) maeL={s["mae_luma"]:.3f} (d={ds["mae_luma"]:+.3f})')
        fr = v['frames']
        print('  per-frame hud d:', ' '.join(f'{f["hud_union"]["luma_ssim"]-base_rows[f["id"]]["hud_union"]["luma_ssim"]:+.5f}' for f in fr))
        print('  diff:', [(f['id'], f['diff_vs_base']['changed_px'], f['diff_vs_base']['world_roi_changed_px'], f['diff_vs_base']['outside_hud_px']) for f in fr][:18])

if __name__ == '__main__':
    main()
