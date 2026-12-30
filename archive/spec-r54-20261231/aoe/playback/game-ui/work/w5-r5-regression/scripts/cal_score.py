#!/usr/bin/env python3
"""Score calibration screenshots against the official references (full-page SSIM from verification/pixel-baseline/measure_ssim.py).
Usage: cal_score.py <caldir> [--prefix base] [--json out.json] [--maps dir]
"""
import argparse, importlib.util, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
spec = importlib.util.spec_from_file_location('pb', ROOT / 'verification/pixel-baseline/measure_ssim.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
REFS = {1: '04-final-stats-score.png', 2: '05-final-stats-military.png', 3: '06-final-stats-economy.png', 4: '07-final-stats-technology.png', 5: '09-final-stats-timeline.png'}
_refs = {}
def ref(t):
    if t not in _refs:
        r = np.array(Image.open(ROOT / 'playback/reference/supplement/game' / REFS[t]).convert('RGB')).astype(np.float32)
        _refs[t] = (r, m.rgb_to_luma(r))
    return _refs[t]
def score(cand_path, tabs):
    c = np.array(Image.open(cand_path).convert('RGB')).astype(np.float32); lc = m.rgb_to_luma(c)
    out = {}
    for t in tabs:
        r, lr = ref(t)
        G = m.ssim_map_luma(lr, lc)
        out[t] = (float(G.mean()), float(np.abs(r - c).mean()), G)
    return out
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('caldir'); ap.add_argument('--prefix', default='base'); ap.add_argument('--json'); ap.add_argument('--maps'); ap.add_argument('--tabs', default='1,2,3,4,5'); ap.add_argument('--only'); a = ap.parse_args()
    tabs = [int(x) for x in a.tabs.split(',')]
    names = []
    for p in sorted(Path(a.caldir).glob('*-tab*.png')):
        n = p.name.rsplit('-tab', 1)[0]
        if n not in names: names.append(n)
    if a.only: names = [n for n in names if any(k in n for k in a.only.split(','))]
    res = {}
    for n in names:
        row = {}
        for t in tabs:
            p = Path(a.caldir) / f'{n}-tab{t}.png'
            if not p.exists(): continue
            s = score(str(p), [t])
            row[t] = {'ssim': round(s[t][0], 6), 'mae': round(s[t][1], 4)}
            if a.maps and n == a.prefix:
                Path(a.maps).mkdir(parents=True, exist_ok=True); np.save(Path(a.maps) / f'ssim-tab{t}.npy', s[t][2].astype(np.float32))
        res[n] = row
    base = res.get(a.prefix, {})
    print('variant'.ljust(28), ' '.join(('tab%d' % t).rjust(10) for t in tabs), '  delta vs base (tab2/3/4/5)')
    for n in names:
        vals = []
        for t in tabs:
            r = res[n].get(t); vals.append(('%.6f' % r['ssim']).rjust(10) if r else '         -')
        ds = []
        for t in (2, 3, 4, 5):
            if t in res[n] and t in base: ds.append('%+.6f' % (res[n][t]['ssim'] - base[t]['ssim']))
        print(n.ljust(28), ' '.join(vals), '  ', ' '.join(ds))
    if a.json: json.dump(res, open(a.json, 'w'), indent=1)
