#!/usr/bin/env python3
"""R46-world-gap: per-frame comparison of comp vs aa shots and AA pass diagnostics."""
import json, glob, os, statistics
from PIL import Image, ImageChops
import numpy as np

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {"frames": []}
sc = json.load(open(os.path.join(W, 'results/score_comp_vs_aa.json')))
cap = json.load(open(os.path.join(W, 'results/capture18.json')))

for f in sorted(glob.glob(os.path.join(W, 'shots/comp/*.png'))):
    hid = os.path.basename(f)[len('comp-'):-4]
    g = os.path.join(W, 'shots/aa/aa-' + hid + '.png')
    a = Image.open(f).convert('RGB'); b = Image.open(g).convert('RGB')
    d = np.asarray(ImageChops.difference(a, b)).astype(int)
    # world ROI 340,100-1530,940
    dw = d[100:940, 340:1530]
    row = {
        'id': hid, 'diffpx': int((d.sum(axis=2) > 0).sum()), 'diffpx_world': int((dw.sum(axis=2) > 0).sum()),
        'meanAbs': round(float(d.mean()), 4), 'meanAbsWorld': round(float(dw.mean()), 4),
        'max': int(d.max()), 'bbox': list(ImageChops.difference(a, b).getbbox()) if ImageChops.difference(a, b).getbbox() else None,
        'world_luma_comp': sc['sets']['comp'][hid]['r28']['world_roi']['luma_ssim'],
        'world_luma_aa': sc['sets']['aa'][hid]['r28']['world_roi']['luma_ssim'],
        'full_luma_comp': sc['sets']['comp'][hid]['r28']['full']['luma_ssim'],
        'full_luma_aa': sc['sets']['aa'][hid]['r28']['full']['luma_ssim'],
    }
    row['d_world_luma'] = round(row['world_luma_aa'] - row['world_luma_comp'], 6)
    row['d_full_luma'] = round(row['full_luma_aa'] - row['full_luma_comp'], 6)
    out['frames'].append(row)

out['summary'] = {
    'diffpx_total': sum(r['diffpx'] for r in out['frames']),
    'pixels_total': 18 * 1920 * 1080,
    'diffpx_min': min(r['diffpx'] for r in out['frames']),
    'diffpx_max': max(r['diffpx'] for r in out['frames']),
    'diffpx_median': statistics.median([r['diffpx'] for r in out['frames']]),
    'world_luma_comp_mean': sc['summary']['comp']['world_roi_luma']['mean'],
    'world_luma_aa_mean': sc['summary']['aa']['world_roi_luma']['mean'],
    'full_luma_comp_mean': sc['summary']['comp']['full_luma']['mean'],
    'full_luma_aa_mean': sc['summary']['aa']['full_luma']['mean'],
    'frames_world_luma_better': sum(r['d_world_luma'] > 0 for r in out['frames']),
    'frames_full_luma_better': sum(r['d_full_luma'] > 0 for r in out['frames']),
    'world_luma_delta_mean': round(statistics.mean(r['d_world_luma'] for r in out['frames']), 6),
    'full_luma_delta_mean': round(statistics.mean(r['d_full_luma'] for r in out['frames']), 6),
}
# AA diagnostics from the capture records (aa variant)
aa = {}
for r in cap['records']:
    if r.get('variant') != 'aa': continue
    d = r.get('aaDiag') or {}
    aa[r['id']] = {'calls': d.get('calls'), 'err': d.get('err'), 'composeOn': d.get('composeOn')}
ms = [ (r.get('stateAfterShot') or {}).get('aaPost', {}).get('ms') for r in cap['records'] if r.get('variant')=='aa' ]
ms = [m for m in ms if isinstance(m, (int, float))]
out['aaDiag'] = {'perFrame': aa, 'ms_samples': ms, 'ms_mean': round(statistics.mean(ms), 2) if ms else None, 'ms_max': max(ms) if ms else None}
json.dump(out, open(os.path.join(W, 'results/analyze_aa.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out['summary'], indent=1))
print('aaDiag ms mean/max', out['aaDiag']['ms_mean'], out['aaDiag']['ms_max'], 'n', len(ms))
for r in out['frames']:
    print(r['id'], 'diffpx', r['diffpx'], 'bbox', r['bbox'], 'dWorldLuma', r['d_world_luma'], 'dFull', r['d_full_luma'])
