#!/usr/bin/env python3
"""R32 A4 hint-bar alpha-domain SSIM recheck (reads only, writes JSON).

Recomputes the R25 alpha-domain formula (work/w3-ui-assets/compare_e2e.py; lab.html) and the
official hint_all box [y 1039:1080, x 1420:1920] BT.709 SSIM from
verification/pixel-baseline/measure_ssim.py on the R32 fresh stats1 screenshots
(work/r33/stats/shots/r33-stats-stats1-tab{2..5}.png, app.js 37ddf06e).
Output: work/r33/stats/results/r33-hint-alpha-recheck.json
"""
import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
GUI = ROOT / 'playback/game-ui'
WORK = GUI / 'work/r33/stats'
REFDIR = ROOT / 'playback/reference/supplement/game'
REFS = {2: '05-final-stats-military.png', 3: '06-final-stats-economy.png',
        4: '07-final-stats-technology.png', 5: '09-final-stats-timeline.png'}
THRESH_ALPHA = 0.975
THRESH_HINT = 0.95
HINT_ALL_BOX = (1420, 1039, 500, 41)  # x, y, w, h


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def alpha(im):
    """R25 formula (compare_e2e.py): mean-RGB luma; bg = median of L[1041:1071,1740:1900];
    alpha = clip((L[1041:1071,1420:1700]-bg)/(255-bg), 0, 1)."""
    L = im.mean(-1)
    bg = np.median(L[1041:1071, 1740:1900])
    return np.clip((L[1041:1071, 1420:1700] - bg) / (255 - bg), 0, 1)


def ssim(a, b):
    """R25 formula (compare_e2e.py): global single-window SSIM c1=1e-4 c2=9e-4."""
    c1 = 1e-4
    c2 = 9e-4
    ma = a.mean(); mb = b.mean(); va = a.var(); vb = b.var()
    cov = ((a - ma) * (b - mb)).mean()
    return ((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))


def main():
    spec = importlib.util.spec_from_file_location('pb_measure_ssim', ROOT / 'verification/pixel-baseline/measure_ssim.py')
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)

    r25 = json.loads((ROOT / 'playback/engine-spec/metrics/r25-hint-alpha-recheck.json').read_text(encoding='utf-8'))
    out = {
        'schema': 'aoe-r33-hint-alpha-recheck/1',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'note': ('recomputed on R33 fresh stats1 screenshots (work/r33/stats/shots/r33-stats-stats1-tab{2..5}.png) '
                 'R33 default snapshot app.js 99df0376 (R33 hint-bar sub-pixel backdrop refit; STATFIT=false default). alpha_ssim/alpha_mae/inkMassRatio: '
                 'same formula as playback/game-ui/work/w3-ui-assets/compare_e2e.py (global SSIM c1=1e-4 c2=9e-4 on '
                 'alpha map from mean-RGB luma box y[1041:1071] x[1420:1700], bg=median x[1740:1900]); '
                 'hint_all_official: verification/pixel-baseline/measure_ssim.py ssim_map_luma BT.709 '
                 'box (x1420,y1039,w500,h41). Thresholds as R25: alpha >= 0.975, hint_all >= 0.95.'),
        'app_js_sha256': sha(WORK / 'snap/app.js'),
        'r25_source': 'playback/engine-spec/metrics/r25-hint-alpha-recheck.json',
        'r25_source_sha256': sha(ROOT / 'playback/engine-spec/metrics/r25-hint-alpha-recheck.json'),
        'thresholds': {'alpha': THRESH_ALPHA, 'hint_all_official': THRESH_HINT},
        'rows': {},
    }
    all_pass = True
    for t in (2, 3, 4, 5):
        ref = REFDIR / REFS[t]
        cand = WORK / 'shots' / f'r33-stats-stats1-tab{t}.png'
        r = load(ref); c = load(cand)
        assert r.shape == c.shape == (1080, 1920, 3), (r.shape, c.shape)
        ar, ac = alpha(r), alpha(c)
        a_ssim = float(ssim(ac, ar))
        a_mae = float(np.abs(ac - ar).mean())
        ink = float(ac.sum() / ar.sum())
        G = ms.ssim_map_luma(ms.rgb_to_luma(r), ms.rgb_to_luma(c))
        x, y, w, h = HINT_ALL_BOX
        hint = float(G[y:y + h, x:x + w].mean())
        pass_a = a_ssim >= THRESH_ALPHA
        pass_h = hint >= THRESH_HINT
        r25row = r25['rows'][str(t)]
        row = {
            'ref': REFS[t],
            'ref_sha256': sha(ref),
            'cand': str(cand.relative_to(ROOT)),
            'cand_sha256': sha(cand),
            'alpha_ssim': round(a_ssim, 4),
            'alpha_ssim_full': round(a_ssim, 6),
            'alpha_mae': round(a_mae, 4),
            'inkMassRatio': round(ink, 3),
            'hint_all_official': round(hint, 6),
            'threshold_alpha': THRESH_ALPHA,
            'threshold_hint_all': THRESH_HINT,
            'pass_alpha': bool(pass_a),
            'pass_hint_all': bool(pass_h),
            'pass_both': bool(pass_a and pass_h),
            'r25_alpha_ssim': r25row['alpha_ssim'],
            'r25_hint_all_official': r25row['hint_all_official'],
            'delta_alpha_ssim_vs_r25': round(round(a_ssim, 4) - r25row['alpha_ssim'], 4),
            'delta_hint_all_vs_r25': round(round(hint, 6) - r25row['hint_all_official'], 6),
            'r25_cand_sha256': r25row['cand_sha256'],
            'shot_byte_identical_r25': sha(cand) == r25row['cand_sha256'],
        }
        out['rows'][str(t)] = row
        all_pass = all_pass and row['pass_both']
        print(t, row['alpha_ssim'], row['alpha_mae'], row['inkMassRatio'], row['hint_all_official'],
              'PASS' if row['pass_both'] else 'FAIL',
              'delta_alpha', row['delta_alpha_ssim_vs_r25'], 'delta_hint', row['delta_hint_all_vs_r25'])
    out['all_pass'] = all_pass
    outp = WORK / 'results/r33-hint-alpha-recheck.json'
    outp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', outp, 'all_pass=', all_pass)


if __name__ == '__main__':
    main()
