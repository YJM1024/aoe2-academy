#!/usr/bin/env python3
"""R49 A4: alpha-domain SSIM and official hint_all on the fresh R49 stats screenshots,
same formula as work/r45/stats/scripts/verify_a4_hint_alpha.py (R25 formula).
Reads snapshot/app.js hash. Writes results/r49-hint-alpha-recheck.json."""
import hashlib, importlib.util, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
GUI = ROOT / 'playback/game-ui'
WORK = GUI / 'work/r49/visual'
REFDIR = ROOT / 'playback/reference/supplement/game'
REFS = {2: '05-final-stats-military.png', 3: '06-final-stats-economy.png',
        4: '07-final-stats-technology.png', 5: '09-final-stats-timeline.png'}
THRESH_ALPHA = 0.975
THRESH_HINT = 0.95
HINT_ALL_BOX = (1420, 1039, 500, 41)
R45 = json.loads((GUI / 'work/r45/stats/results/r45-hint-alpha-recheck.json').read_text())

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)

def alpha(im):
    L = im.mean(-1)
    bg = np.median(L[1041:1071, 1740:1900])
    return np.clip((L[1041:1071, 1420:1700] - bg) / (255 - bg), 0, 1)

def ssim(a, b):
    c1, c2 = 1e-4, 9e-4
    ma, mb = a.mean(), b.mean(); va, vb = a.var(), b.var()
    cov = ((a - ma) * (b - mb)).mean()
    return ((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))

spec = importlib.util.spec_from_file_location('pb_measure_ssim', ROOT / 'verification/pixel-baseline/measure_ssim.py')
ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)

out = {'schema': 'aoe-r49-hint-alpha-recheck/1', 'generated_at_utc': datetime.now(timezone.utc).isoformat(),
       'note': 'R49: same formula as R45 verify_a4_hint_alpha.py (R25 formula). alpha = clip((L-bg)/(255-bg)) on mean-RGB luma box y[1041:1071] x[1420:1700], bg=median x[1740:1900]; global SSIM c1=1e-4 c2=9e-4. hint_all = official measure_ssim ssMap_luma BT.709 box (x1420,y1039,w500,h41). Thresholds alpha>=0.975, hint_all>=0.95.',
       'app_js_sha256': sha(WORK / 'snapshot/app.js'),
       'thresholds': {'alpha': THRESH_ALPHA, 'hint_all_official': THRESH_HINT}, 'rows': {}}
all_pass = True
for t in (2, 3, 4, 5):
    ref = REFDIR / REFS[t]; cand = WORK / 'shots' / f'r49-stats1-tab{t}.png'
    r = load(ref); c = load(cand)
    assert r.shape == c.shape == (1080, 1920, 3)
    ar, ac = alpha(r), alpha(c)
    a_ssim = float(ssim(ac, ar)); a_mae = float(np.abs(ac - ar).mean()); ink = float(ac.sum() / ar.sum())
    G = ms.ssim_map_luma(ms.rgb_to_luma(r), ms.rgb_to_luma(c))
    x, y, w, h = HINT_ALL_BOX; hint = float(G[y:y+h, x:x+w].mean())
    pa, ph = bool(a_ssim >= THRESH_ALPHA), bool(hint >= THRESH_HINT)
    r45row = R45['rows'][str(t)]
    row = {'ref': REFS[t], 'ref_sha256': sha(ref), 'cand': str(cand.relative_to(ROOT)), 'cand_sha256': sha(cand),
           'alpha_ssim': round(a_ssim, 4), 'alpha_ssim_full': round(a_ssim, 6), 'alpha_mae': round(a_mae, 4),
           'inkMassRatio': round(ink, 3), 'hint_all_official': round(hint, 6),
           'threshold_alpha': THRESH_ALPHA, 'threshold_hint_all': THRESH_HINT,
           'pass_alpha': pa, 'pass_hint_all': ph, 'pass_both': bool(pa and ph),
           'r45_alpha_ssim': r45row['alpha_ssim'], 'r45_hint_all_official': r45row['hint_all_official'],
           'delta_alpha_ssim_vs_r45': round(round(a_ssim, 4) - r45row['alpha_ssim'], 4),
           'delta_hint_all_vs_r45': round(round(hint, 6) - r45row['hint_all_official'], 6),
           'r45_cand_sha256': r45row['cand_sha256'], 'shot_byte_identical_r45': sha(cand) == r45row['cand_sha256']}
    out['rows'][str(t)] = row; all_pass = all_pass and row['pass_both']
    print(t, row['alpha_ssim'], row['alpha_mae'], row['inkMassRatio'], row['hint_all_official'], 'PASS' if row['pass_both'] else 'FAIL', 'identical_r45', row['shot_byte_identical_r45'])
out['all_pass'] = all_pass; out['n_pass'] = sum(1 for r in out['rows'].values() if r['pass_both'])
outp = WORK / 'results/r49-hint-alpha-recheck.json'; outp.write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote', outp, 'all_pass=', all_pass)
