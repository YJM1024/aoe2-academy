#!/usr/bin/env python3
"""R45-AB: score a set of 18-frame shot directories against the 18 official reference anchors.
Reuses the official verification/pixel-baseline/measure_ssim.py functions and the R28-GATE ROI
definitions (r28_score.py) so the numbers are directly comparable with R28/R29 readings.
Read-only: does not modify any shot or public file.
Usage: score_shotsets.py --set label=glob-or-dir [--set ...] --out results/xxx.json
"""
import json, sys, argparse, copy
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r51/visual/scripts')
import measure_ssim as ms
import r28_score as r28

ap = argparse.ArgumentParser(); ap.add_argument('--set', action='append', required=True); ap.add_argument('--out', required=True); ap.add_argument('--no-keyhud', action='store_true')
a = ap.parse_args()
regions = json.loads((ROOT / 'verification/pixel-baseline/regions.json').read_text())
refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]

def off_metrics(A, B):
    ya = ms.rgb_to_luma(A); yb = ms.rgb_to_luma(B)
    full = float(np.mean(ms.ssim_map_luma(ya, yb)))
    out = {'full_ssim': full}
    if not a.no_keyhud:
        kh = {}
        for r in regions['key_hud_regions']:
            x, y, w, h = r['x'], r['y'], r['w'], r['h']
            kh[r['id']] = float(ms.mean_ssim_luma(ya[y:y+h, x:x+w], yb[y:y+h, x:x+w]))
        out['key_hud'] = kh
    return out

res = {'schema': 'r45-ab/shotset-score/1', 'sets': {}}
for spec in a.set:
    label, pat = spec.split('=', 1)
    d = {}
    for r in refs:
        hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
        p = Path(pat.replace('{id}', hid)) if '{id}' in pat else Path(pat) / (Path(pat).name + '-' + hid + '.png')
        if not p.exists(): raise SystemExit('missing shot: ' + str(p))
        A = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        B = ms.load_rgb_1920x1080(str(p))
        row = {'file': str(p), 'frame': r.get('frame')}
        rois = {}
        for name, x0, y0, x1, y1 in r28.ROIS:
            rois[name] = r28.metrics(A, B, (x0, y0, x1, y1))
        hu = r28.union({'rois': rois})
        row['r28'] = {'world_roi': rois['world_roi'], 'full': r28.metrics(A, B, (0, 0, 1920, 1080)), 'hud_union': hu}
        row['r28']['regions'] = {n: rois[n] for n in r28.HUD_ROIS}
        row['official'] = off_metrics(A, B)
        import hashlib
        row['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        d[hid] = row
    res['sets'][label] = d

# summary
summ = {}
for label, d in res['sets'].items():
    rows = list(d.values())
    s = {}
    def agg(vals): return {'mean': float(np.mean(vals)), 'min': float(min(vals)), 'max': float(max(vals))}
    s['world_roi_luma'] = agg([r['r28']['world_roi']['luma_ssim'] for r in rows])
    s['full_luma'] = agg([r['r28']['full']['luma_ssim'] for r in rows])
    s['hud_union_luma'] = agg([r['r28']['hud_union']['luma_ssim'] for r in rows])
    s['hud_union_rgb'] = agg([r['r28']['hud_union']['rgb_ssim'] for r in rows])
    s['full_official_ssim'] = agg([r['official']['full_ssim'] for r in rows])
    s['frames_world_ge_0.98'] = int(sum(r['r28']['world_roi']['luma_ssim'] >= 0.98 for r in rows))
    s['frames_full_ge_0.98'] = int(sum(r['official']['full_ssim'] >= 0.98 for r in rows))
    if 'key_hud' in rows[0]['official']:
        reg = {}
        allv = []
        for k in rows[0]['official']['key_hud']:
            vals = [r['official']['key_hud'][k] for r in rows]; allv += vals
            reg[k] = {'mean': float(np.mean(vals)), 'min': float(min(vals)), 'max': float(max(vals))}
        s['key_hud'] = reg
        s['key_hud_all'] = agg(allv)
        s['key_hud_regions_ge_0.95'] = int(sum(v >= 0.95 for v in allv))
        s['key_hud_regions_total'] = len(allv)
    summ[label] = s
res['summary'] = summ
out = Path(a.out)
out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
print('set, world_luma_mean, full_luma_mean, hud_union_luma_mean, off_full_mean, world_min,max, hud_min,max, >=.98 world/full, keyhud mean min,max, regions>=.95')
for label, s in summ.items():
    print(label, '%.6f %.6f %.6f %.6f | w[%.6f,%.6f] h[%.6f,%.6f] | %d/18 %d/18 | kh mean %.4f [%.4f,%.4f] %d/%d' % (
        s['world_roi_luma']['mean'], s['full_luma']['mean'], s['hud_union_luma']['mean'], s['full_official_ssim']['mean'],
        s['world_roi_luma']['min'], s['world_roi_luma']['max'], s['hud_union_luma']['min'], s['hud_union_luma']['max'],
        s['frames_world_ge_0.98'], s['frames_full_ge_0.98'],
        s.get('key_hud_all', {}).get('mean', float('nan')), s.get('key_hud_all', {}).get('min', float('nan')), s.get('key_hud_all', {}).get('max', float('nan')),
        s.get('key_hud_regions_ge_0.95', -1), s.get('key_hud_regions_total', -1)))
