#!/usr/bin/env python3
"""W5-R21 anchor pixel diff: per-anchor full-page PNGs, R21 default-85 vs R19 baselines.
Usage: compare_anchors.py A_DIR B_DIR OUT.json
Metrics per image: identical/sha, changedPx (any channel differs), maxAbsDiff, meanAbsDiff, MSE, PSNR,
SSIM on BT.601 luma with 8x8 uniform blocks (mean + min block; R19 pixel-parity method), plus whole-image
luma SSIM (single window). RGB, 8-bit, 1920x1080.
"""
import sys, json, hashlib, os
import numpy as np
from PIL import Image
C1 = (0.01*255)**2
C2 = (0.03*255)**2


def luma(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def ssim8(x, y, bs=8):
    H, W = x.shape
    Hc, Wc = H - H % bs, W - W % bs
    xb = x[:Hc, :Wc].reshape(Hc // bs, bs, Wc // bs, bs).transpose(0, 2, 1, 3).reshape(Hc // bs, Wc // bs, bs * bs)
    yb = y[:Hc, :Wc].reshape(Hc // bs, bs, Wc // bs, bs).transpose(0, 2, 1, 3).reshape(Hc // bs, Wc // bs, bs * bs)
    mx = xb.mean(-1)
    my = yb.mean(-1)
    vx = xb.var(-1)
    vy = yb.var(-1)
    cov = ((xb - mx[..., None]) * (yb - my[..., None])).mean(-1)
    s = ((2 * mx * my + C1) * (2 * cov + C2)) / ((mx * mx + my * my + C1) * (vx + vy + C2))
    return float(s.mean()), float(s.min()), float(s.max())


def ssim_whole(x, y):
    mx, my = x.mean(), y.mean()
    vx, vy = x.var(), y.var()
    cov = ((x - mx) * (y - my)).mean()
    return float(((2 * mx * my + C1) * (2 * cov + C2)) / ((mx * mx + my * my + C1) * (vx + vy + C2)))


def compare(fa, fb):
    a = np.asarray(Image.open(fa).convert('RGB')).astype(np.int16)
    b = np.asarray(Image.open(fb).convert('RGB')).astype(np.int16)
    if a.shape != b.shape:
        return {'error': f'shape {a.shape} vs {b.shape}'}
    d = np.abs(a - b)
    changed = np.any(d != 0, axis=-1)
    mse = float((d.astype(np.float64) ** 2).mean())
    la, lb = luma(a.astype(np.float32)), luma(b.astype(np.float32))
    m, mn, mx = ssim8(la, lb)
    sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    return {'w': int(a.shape[1]), 'h': int(a.shape[0]), 'sha256_a': sha(fa), 'sha256_b': sha(fb), 'shaEqual': sha(fa) == sha(fb),
            'identical': bool(changed.sum() == 0), 'changedPx': int(changed.sum()), 'changedGe2': int((d.max(-1) >= 2).sum()), 'changedGt2': int((d.max(-1) > 2).sum()),
            'maxAbsDiff': float(d.max()), 'meanAbsDiff': float(d.mean()), 'mse': mse,
            'psnrDb': (float(10 * np.log10(255 * 255 / mse)) if mse > 0 else None),
            'ssimLuma8x8': m, 'ssimMinBlock': mn, 'ssimMaxBlock': mx, 'ssimLumaWhole': ssim_whole(la, lb)}


def main():
    a_dir, b_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    keys = sorted(set(f[:-4] for f in os.listdir(a_dir) if f.endswith('.png')))
    pairs = []
    for k in keys:
        fa, fb = os.path.join(a_dir, k + '.png'), os.path.join(b_dir, k + '.png')
        if not os.path.exists(fb):
            pairs.append({'key': k, 'error': 'missing in B'})
            continue
        r = compare(fa, fb)
        r['key'] = k
        r['a'] = fa
        r['b'] = fb
        pairs.append(r)
    summary = {'n': sum(1 for p in pairs if 'error' not in p), 'errors': [p for p in pairs if 'error' in p],
               'nIdentical': sum(1 for p in pairs if p.get('identical')),
               'maxAbsDiff': max([p.get('maxAbsDiff', 0) for p in pairs] or [None]),
               'maxChangedPx': max([p.get('changedPx', 0) for p in pairs] or [None]),
               'minSsimLuma8x8': min([p.get('ssimLuma8x8', 1) for p in pairs if 'error' not in p] or [None]),
               'minSsimWhole': min([p.get('ssimLumaWhole', 1) for p in pairs if 'error' not in p] or [None])}
    json.dump({'aDir': os.path.abspath(a_dir), 'bDir': os.path.abspath(b_dir), 'summary': summary, 'pairs': pairs}, open(out, 'w'), indent=1)
    print(json.dumps(summary, ensure_ascii=False))
    for p in pairs:
        if 'error' in p:
            print(p)
            continue
        if p['key'].endswith('-sel') or p['identical']:
            continue
        print(f"{p['key']:8s} changedPx={p['changedPx']:6d} max={p['maxAbsDiff']:.0f} SSIM8x8={p['ssimLuma8x8']:.9f} minBlock={p['ssimMinBlock']:.9f} whole={p['ssimLumaWhole']:.9f}")


if __name__ == '__main__':
    main()
