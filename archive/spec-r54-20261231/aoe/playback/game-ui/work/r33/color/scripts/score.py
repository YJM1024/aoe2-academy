#!/usr/bin/env python3
"""r33-color score: full-frame RGB SSIM + luma SSIM of base/cand/off against the 18 reference frames.
Uses the project's official verification/pixel-baseline/measure_ssim.py (gaussian SSIM, BT.709 luma).
Run with the bundled python that has Pillow+numpy:
/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 scripts/score.py --tag f18
"""
import sys, json, argparse
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms
WORK = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument('--tag', default='f18'); ap.add_argument('--variants', default='base,cand')
a = ap.parse_args()
cap = json.loads((WORK / 'out' / f'capture-{a.tag}.json').read_text())
specs = json.loads((ROOT / 'playback/game-ui/work/w5-r26-promotion-gate/scripts/specs18.json').read_text())
refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
assert [s['frame'] for s in specs] == [r['frame'] for r in refs]
def rgb_ssim(A, B):
    return float(np.mean([ms.mean_ssim_luma(A[..., c].astype(np.float64), B[..., c].astype(np.float64)) for c in range(3)]))
out = {'schema': 'r33-color/score/1', 'tag': a.tag, 'method': 'full-frame; RGB = mean of 3 channel SSIM via measure_ssim.mean_ssim_luma; luma = measure_ssim.rgb_to_luma', 'rows': {}, 'summary': {}}
recs = {r['variant']: {f['frame']: f for f in r['frames']} for r in cap['records']}
for v in a.variants.split(','):
    rows = []
    for s, r in zip(specs, refs):
        f = s['frame']; ref = ROOT / 'playback/reference' / r['path']
        R = ms.load_rgb_1920x1080(ref).astype(np.float64)
        B = ms.load_rgb_1920x1080(WORK / recs[v][f]['shot']).astype(np.float64)
        yr = ms.rgb_to_luma(R.astype(np.float32)); yb = ms.rgb_to_luma(B.astype(np.float32))
        rows.append({'name': s['name'], 'frame': f, 'ref': r['path'], 'rgb_ssim': rgb_ssim(R, B), 'luma_ssim': float(ms.mean_ssim_luma(yr, yb)), 'mae_rgb': float(np.abs(R - B).mean())})
    out['rows'][v] = rows
    out['summary'][v] = {'rgb_ssim_mean': float(np.mean([x['rgb_ssim'] for x in rows])), 'luma_ssim_mean': float(np.mean([x['luma_ssim'] for x in rows])), 'mae_rgb_mean': float(np.mean([x['mae_rgb'] for x in rows])), 'rgb_min': min(x['rgb_ssim'] for x in rows), 'rgb_max': max(x['rgb_ssim'] for x in rows)}
if 'base' in out['rows'] and 'cand' in out['rows']:
    d = [c['rgb_ssim'] - b['rgb_ssim'] for b, c in zip(out['rows']['base'], out['rows']['cand'])]
    out['delta_cand_minus_base'] = {'rgb_ssim_mean': float(np.mean(d)), 'per_frame': [round(x, 5) for x in d], 'improved': sum(1 for x in d if x > 0), 'worse': sum(1 for x in d if x < 0)}
out['hashes'] = cap.get('hashes')
(WORK / 'results').mkdir(exist_ok=True)
(WORK / 'results' / f'score-{a.tag}.json').write_text(json.dumps(out, indent=1))
print(json.dumps({'summary': out['summary'], 'delta': out.get('delta_cand_minus_base', {}).get('rgb_ssim_mean'), 'improved': out.get('delta_cand_minus_base', {}).get('improved'), 'worse': out.get('delta_cand_minus_base', {}).get('worse')}, indent=1))
