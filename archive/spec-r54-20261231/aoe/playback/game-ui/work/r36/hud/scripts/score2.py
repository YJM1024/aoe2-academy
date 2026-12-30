#!/usr/bin/env python3
"""r36 HUD gap scoring: same ROIs + metrics as work/r34/verify/world-hud/scripts/r34_score.py
(via verification/pixel-baseline/measure_ssim.py). Usage:
  score2.py --out results/x.json --shot old:shots/old:b-old --shot cand:shots/cand:c- [--ids hd-01,...]"""
import json, sys, argparse
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path(__file__).resolve().parent.parent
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
    ('top_res_icons', 0, 0, 220, 48), ('top_res_text', 220, 0, 690, 48),
    ('top_clock', 820, 0, 1130, 48), ('top_age_zone', 1130, 0, 1600, 48),
    ('bl_watch_row', 22, 922, 194, 943), ('bl_check_warfog', 18, 956, 44, 981), ('bl_label3', 40, 975, 130, 995),
    ('bl_buttons', 0, 996, 256, 1080),
    ('bc_head', 256, 884, 900, 925), ('bc_rows', 256, 925, 900, 1040),
    ('bc_leftcol', 256, 925, 360, 1040), ('bc_numbers', 360, 925, 900, 1040),
    ('pl_rows', 1560, 720, 1916, 892), ('pl_head', 1560, 684, 1916, 720),
    ('idle_strip', 0, 48, 360, 122),
]
SLOTS = [
    ('slot_x98_pause_icon', 98, 1019, 134, 1055), ('slot_x136_speed1_icon', 136, 1019, 172, 1055),
    ('slot_x60_play_icon', 60, 1019, 96, 1055), ('bl_row_996_1080', 0, 996, 256, 1080),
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
    if len(xs) == 0: return dict(changed_px=0, bbox=None, max_channel_diff=0, outside_hud_px=0, world_roi_changed_px=0, per_roi_changed_px={})
    per = {}
    for n, x0, y0, x1, y1 in ROIS + SLOTS:
        per[n] = int((d[y0:y1, x0:x1] > 0).sum())
    hud_mask = np.zeros(d.shape, bool)
    for n, x0, y0, x1, y1 in ROIS:
        if n in HUD_ROIS: hud_mask[y0:y1, x0:x1] = True
    return dict(changed_px=int(len(xs)), bbox=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                max_channel_diff=int(d.max()), mean_abs_rgb=float(np.abs(A.astype(np.float64) - B.astype(np.float64)).mean()),
                outside_hud_px=int(((d > 0) & ~hud_mask).sum()), world_roi_changed_px=int((d[100:940, 340:1530] > 0).sum()),
                per_roi_changed_px={k: v for k, v in per.items() if v})
def score_image(Aref, B, base_img=None):
    row = dict(rois={}, diag={}, slots={})
    for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    for name, x0, y0, x1, y1 in SLOTS: row['slots'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row)
    if base_img is not None: row['diff_vs_base'] = diffinfo(base_img, B)
    return row
def summarize(rows):
    out = {}
    for n in [x[0] for x in ROIS] + ['full', 'hud_union']:
        vals = [f['rois'][n] if n in f['rois'] else f[n] for f in rows]
        s = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
        s['luma_min'] = float(min(v['luma_ssim'] for v in vals)); s['luma_max'] = float(max(v['luma_ssim'] for v in vals)); out[n] = s
    diag = {n: {k: float(np.mean([f['diag'][n][k] for f in rows])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')} for n, *_ in DIAG}
    slots = {n: {k: float(np.mean([f['slots'][n][k] for f in rows])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')} for n, *_ in SLOTS}
    return out, diag, slots
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--shot', action='append', required=True, help='tag:dir:prefix'); ap.add_argument('--ids', default=''); ap.add_argument('--out', required=True); a = ap.parse_args()
    shots = [s.split(':') for s in a.shot]
    refs_all = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    refs = [r for r in refs_all if not a.ids or ('hd-' + r['id'] if not r['id'].startswith('hd-') else r['id']) in a.ids.split(',')]
    frames = {}
    for r in refs:
        hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        imgs = {}
        for tag, d, pre in shots:
            imgs[tag] = ms.load_rgb_1920x1080(str(WORK / d / f'{pre}-{hid}.png'))
        base_tag = shots[0][0]
        frames[hid] = {t: score_image(Aref, imgs[t], imgs[base_tag] if t != base_tag else None) for t in imgs}
    res = {'schema': 'r36-hud/score/1', 'ids': list(frames), 'variants': {}, 'frames': {}}
    for tag, _, _ in shots:
        s, d, sl = summarize([frames[k][tag] for k in frames])
        res['variants'][tag] = {'summary': s, 'diag_summary': d, 'slot_summary': sl}
    res['frames'] = frames
    res['per_frame'] = {k: {t: {'hud_union': frames[k][t]['hud_union'], 'full': frames[k][t]['full'], 'world_roi': frames[k][t]['rois']['world_roi'],
                                  'diff_vs_base': frames[k][t].get('diff_vs_base')} for t in frames[k]} for k in frames}
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for tag, _, _ in shots:
        s = res['variants'][tag]['summary']
        print(f'[{tag}] hud_union luma={s["hud_union"]["luma_ssim"]:.5f} rgb={s["hud_union"]["rgb_ssim"]:.5f} maeL={s["hud_union"]["mae_luma"]:.3f} | full luma={s["full"]["luma_ssim"]:.5f} maeL={s["full"]["mae_luma"]:.3f} | world={s["world_roi"]["luma_ssim"]:.5f}')
        print('  regions:', ' '.join(f'{n}={s[n]["luma_ssim"]:.4f}' for n, *_ in ROIS))
    for k in frames:
        print(k, ' '.join(f'{t}: hud={frames[k][t]["hud_union"]["luma_ssim"]:.5f} full={frames[k][t]["full"]["luma_ssim"]:.5f}' for t, _, _ in shots))
if __name__ == '__main__': main()
