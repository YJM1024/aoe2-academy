#!/usr/bin/env python3
"""W3-R19-HUD: same-environment A/B for frames hd-16..18.
The world/camera snapshot rendered by the default app changed between the early baseline capture (shots/base, r19b)
and later runs (r19c, p16..p18) WITHOUT any change to app code (pristine control p16 shows the same world as r19c).
This script compares candidate (r19c) against the pristine-default control captured in the same environment, and
both against the 18 reference frames, using the same ROIs / measure_ssim.py as hud_score.py.
Usage: ctrl_score.py [--json results/ctrl-score.json]
"""
import json, sys
from pathlib import Path
import numpy as np
import hud_score as hs
ROOT, WORK, ms = hs.ROOT, hs.WORK, hs.ms
REFS = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
CTRL = {'15': 'shots/p15/p15-hd-15.png', '16': 'shots/p16/p16-hd-16.png', '17': 'shots/pctrl/pctrl-hd-17.png', '18': 'shots/pctrl/pctrl-hd-18.png'}
out = {'schema': 'w3-r19-hud/ctrl/1', 'frames': {}}
agg = {k: {n: [] for n in ('hud_union', 'full', 'world_roi', 'bottomleft_controls', 'bottomcenter_panel', 'topbar', 'topleft_idleicons', 'playerlist_right', 'minimap')} for k in ('oldbase', 'ctrl', 'r19c')}
for r in REFS[14:18]:
    i = r['id'].replace('hd-', '')
    Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
    def rowof(img):
        row = dict(rois={}, diag={})
        for name, x0, y0, x1, y1 in hs.ROIS: row['rois'][name] = hs.metrics(Aref, img, (x0, y0, x1, y1))
        for name, x0, y0, x1, y1 in hs.DIAG: row['diag'][name] = hs.metrics(Aref, img, (x0, y0, x1, y1))
        row['full'] = hs.metrics(Aref, img, (0, 0, 1920, 1080)); row['hud_union'] = hs.union(row); return row
    if not (WORK / CTRL[i]).exists(): print(f'hd-{i}: control missing, skip'); continue
    old = ms.load_rgb_1920x1080(str(WORK / 'shots/base' / f'base-hd-{i}.png'))
    ctrl = ms.load_rgb_1920x1080(str(WORK / CTRL[i])); cand = ms.load_rgb_1920x1080(str(WORK / 'shots/r19c' / f'r19c-hd-{i}.png'))
    rows = {'oldbase': rowof(old), 'ctrl': rowof(ctrl), 'r19c': rowof(cand)}
    for k, row in rows.items():
        for n in agg[k]:
            v = row['rois'][n] if n in row['rois'] else row[n]
            agg[k][n].append(dict(luma=v['luma_ssim'], rgb=v['rgb_ssim'], mae=v['mae_luma']))
    d = np.abs(cand.astype(np.int16) - ctrl.astype(np.int16)).max(axis=2)
    hud_mask = np.zeros(d.shape, bool)
    for n, x0, y0, x1, y1 in hs.ROIS:
        if n in hs.HUD_ROIS: hud_mask[y0:y1, x0:x1] = True
    ys, xs = np.nonzero(d > 0)
    dd = np.abs(cand.astype(np.int16) - old.astype(np.int16)).max(axis=2)
    fr = dict(ref=r['path'], control='shots/' + CTRL[i].split('shots/')[1],
              hud_union={k: {kk: rows[k]['hud_union'][kk] for kk in ('luma_ssim', 'rgb_ssim', 'mae_luma')} for k in rows},
              full={k: rows[k]['full']['luma_ssim'] for k in rows},
              world_roi={k: rows[k]['rois']['world_roi']['luma_ssim'] for k in rows},
              cand_vs_ctrl=dict(changed_px=int(len(xs)), bbox=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                                outside_hud_px=int(((d > 0) & ~hud_mask).sum()), world_roi_changed_px=int((d[100:940, 340:1530] > 0).sum()),
                                oldworld_changed_px=int((dd[100:940, 340:1530] > 0).sum())),
              rois={n: {k: dict(luma=rows[k]['rois'][n]['luma_ssim'], mae=rows[k]['rois'][n]['mae_luma']) for k in rows} for n, *_ in hs.ROIS},
              diag={n: {k: dict(luma=rows[k]['diag'][n]['luma_ssim'], mae=rows[k]['diag'][n]['mae_luma']) for k in rows} for n, *_ in hs.DIAG})
    out['frames'][i] = fr
    print(f"hd-{i}: hud_union luma  oldbase={rows['oldbase']['hud_union']['luma_ssim']:.5f} ctrl={rows['ctrl']['hud_union']['luma_ssim']:.5f} r19c={rows['r19c']['hud_union']['luma_ssim']:.5f}  d(r19c-ctrl)={rows['r19c']['hud_union']['luma_ssim']-rows['ctrl']['hud_union']['luma_ssim']:+.5f}")
    print(f"       full luma {rows['oldbase']['full']['luma_ssim']:.5f} {rows['ctrl']['full']['luma_ssim']:.5f} {rows['r19c']['full']['luma_ssim']:.5f}; world {rows['oldbase']['rois']['world_roi']['luma_ssim']:.5f} {rows['ctrl']['rois']['world_roi']['luma_ssim']:.5f} {rows['r19c']['rois']['world_roi']['luma_ssim']:.5f}")
    print(f"       r19c vs ctrl changed={len(xs)} outsideHUD={int(((d>0)&~hud_mask).sum())} bbox={fr['cand_vs_ctrl']['bbox']}; oldbase vs ctrl world changed px={fr['cand_vs_ctrl']['oldworld_changed_px']}")
for n in ('bottomleft_controls', 'bottomcenter_panel', 'topbar', 'topleft_idleicons', 'playerlist_right', 'minimap'):
    print(f"[{n}] luma oldbase/ctrl/r19c:", ' '.join(f"{np.mean([x['luma'] for x in agg[k][n]]):.4f}" for k in ('oldbase', 'ctrl', 'r19c')), ' d(r19c-ctrl)=%+.4f' % (np.mean([x['luma'] for x in agg['r19c'][n]]) - np.mean([x['luma'] for x in agg['ctrl'][n]])), ' MAE:', ' '.join(f"{np.mean([x['mae'] for x in agg[k][n]]):.2f}" for k in ('oldbase', 'ctrl', 'r19c')))
Path(WORK / 'results/ctrl-score.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
