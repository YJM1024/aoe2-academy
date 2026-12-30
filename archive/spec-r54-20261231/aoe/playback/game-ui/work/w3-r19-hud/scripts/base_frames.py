#!/usr/bin/env python3
"""W3-R19-HUD: per-frame old-baseline (shots/base, default c6b32502) metrics -> results/base-frames.json + f01-15 deltas of r19c."""
import json, sys
from pathlib import Path
import numpy as np
import hud_score as hs
ROOT, WORK, ms = hs.ROOT, hs.WORK, hs.ms
REFS = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
base = {}
for r in REFS:
    i = r['id']; A = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path'])); B = ms.load_rgb_1920x1080(str(WORK / 'shots/base' / f'base-hd-{i}.png'))
    row = dict(id=i, rois={}, diag={})
    for n, x0, y0, x1, y1 in hs.ROIS: row['rois'][n] = hs.metrics(A, B, (x0, y0, x1, y1))
    for n, x0, y0, x1, y1 in hs.DIAG: row['diag'][n] = hs.metrics(A, B, (x0, y0, x1, y1))
    row['full'] = hs.metrics(A, B, (0, 0, 1920, 1080)); row['hud_union'] = hs.union(row); base[i] = row
    print('base', i, 'hud %.5f full %.5f world %.5f' % (row['hud_union']['luma_ssim'], row['full']['luma_ssim'], row['rois']['world_roi']['luma_ssim']), flush=True)
(WORK / 'results/base-frames.json').write_text(json.dumps({'schema': 'w3-r19-hud/base-per-frame/1', 'frames': base}, ensure_ascii=False, indent=1))
# r19c frames 01-14 (clean same-session as base: zero changed px outside HUD mask) deltas
v = json.loads((WORK / 'results/score-r19c.json').read_text())['variants']['r19c']['frames']; byid = {f['id']: f for f in v}
def avg(rows, key):
    return float(np.mean([rows[i][key]['luma_ssim'] for i in rows]))
out = {}
for N in (14, 15):
    ids = [f'{k:02d}' for k in range(1, N + 1)]
    d = {}
    for n in [x[0] for x in hs.ROIS] + ['full', 'hud_union']:
        get = (lambda row, i: row[i]['rois'][n]) if n in base['01']['rois'] else (lambda row, i: row[i][n])
        b = float(np.mean([get(base, i)['luma_ssim'] for i in ids])); c = float(np.mean([get(byid, i)['luma_ssim'] for i in ids]))
        d[n] = dict(base=b, r19c=c, delta=c - b)
    out[f'frames01-{N:02d}'] = d
    print(f'--- frames 01-{N}: hud_union base {d["hud_union"]["base"]:.5f} -> r19c {d["hud_union"]["r19c"]:.5f} ({d["hud_union"]["delta"]:+.5f}); full {d["full"]["base"]:.5f} -> {d["full"]["r19c"]:.5f} ({d["full"]["delta"]:+.5f}); world_roi {d["world_roi"]["base"]:.5f} -> {d["world_roi"]["r19c"]:.5f} ({d["world_roi"]["delta"]:+.5f})')
    for n in ('topbar', 'topleft_idleicons', 'bottomleft_controls', 'bottomcenter_panel', 'playerlist_right', 'minimap', 'bottom_bar', 'topleft_log'):
        print(f'   {n:20s} base {d[n]["base"]:.5f} r19c {d[n]["r19c"]:.5f} d={d[n]["delta"]:+.5f}')
    print('   per-frame hud delta vs base:', ' '.join('%+.5f' % (byid[i]['hud_union']['luma_ssim'] - base[i]['hud_union']['luma_ssim']) for i in ids))
(WORK / 'results/r19c-deltas-clean.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
