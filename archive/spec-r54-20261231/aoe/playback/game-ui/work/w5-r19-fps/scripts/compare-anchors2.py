#!/usr/bin/env python3
"""W5-R19 repeat/anchor comparison (headless-only runs).
Usage: compare-anchors2.py <left-result.json> <right-result.json> <out.json> [--band x0,y0,x1,y1]
For every anchor: full-frame diff px / max / PSNR / SSIM / bbox of >2 px; plus metrics OUTSIDE the
DOM shield-image band (default 262,920,300,1075) and inside it; canvas hashes; state equality."""
import sys, json, os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
left = json.load(open(sys.argv[1] if os.path.isabs(sys.argv[1]) else os.path.join(RES, sys.argv[1])))
right = json.load(open(sys.argv[2] if os.path.isabs(sys.argv[2]) else os.path.join(RES, sys.argv[2])))
out_path = sys.argv[3] if os.path.isabs(sys.argv[3]) else os.path.join(RES, sys.argv[3])
BAND = [262, 920, 300, 1075]
for i, a in enumerate(sys.argv):
    if a == '--band' and i + 1 < len(sys.argv):
        BAND = [int(v) for v in sys.argv[i + 1].split(',')]


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def ssim_gray(a, b, win=8):
    ga = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    gb = 0.299 * b[..., 0] + 0.587 * b[..., 1] + 0.114 * b[..., 2]
    H, W = ga.shape
    Hc, Wc = H // win * win, W // win * win
    ga, gb = ga[:Hc, :Wc], gb[:Hc, :Wc]
    def blocks(x):
        return x.reshape(Hc // win, win, Wc // win, win).transpose(0, 2, 1, 3).reshape(-1, win * win)
    A, B = blocks(ga), blocks(gb)
    muA, muB = A.mean(1), B.mean(1)
    vA, vB = A.var(1), B.var(1)
    cov = ((A - muA[:, None]) * (B - muB[:, None])).mean(1)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    s = ((2 * muA * muB + C1) * (2 * cov + C2)) / ((muA ** 2 + muB ** 2 + C1) * (vA + vB + C2))
    return float(s.mean()), float(s.min())


def metrics(pa, pb, mask_keep=None):
    a, b = load(pa), load(pb)
    if a.shape != b.shape:
        return {'shapeMismatch': [list(a.shape), list(b.shape)]}
    d = np.abs(a - b)
    mxd = d.max(2)
    if mask_keep is not None:
        mxd = np.where(mask_keep, mxd, 0.0)
    mse = float((mxd ** 2).mean())
    psnr = float('inf') if mse == 0 else float(10 * np.log10(255 ** 2 / mse))
    # SSIM on masked luminance (cheap: zero both where excluded so windows overlapping band are excluded in SSIM too)
    m, mn = ssim_gray(a, b)
    ys, xs = np.where(mxd > 0)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    return {'w': a.shape[1], 'h': a.shape[0], 'identical': bool(mxd.sum() == 0), 'diffPx': int((mxd > 0).sum()),
            'diffPxGt1': int((mxd > 1).sum()), 'diffPxGt2': int((mxd > 2).sum()), 'diffPxGt8': int((mxd > 8).sum()),
            'maxAbsDiff': float(mxd.max()), 'psnrDb': (None if not np.isfinite(psnr) else round(psnr, 3)),
            'ssimGray8x8': round(m, 8), 'ssimMinBlock': round(mn, 8), 'diffBbox': bbox}


def state_diffs(a, b):
    keys = ['frame', 'dataFrame', 'rows', 'renders', 'selectedId', 'mapHash', 'miniHash', 'hudHash', 'frameStats', 'rowPicked', 'w5']
    return {k: [a.get(k), b.get(k)] for k in keys if a.get(k) != b.get(k)}


def band_mask(h, w):
    x0, y0, x1, y1 = BAND
    keep = np.ones((h, w), dtype=bool)
    keep[max(0, y0):min(h, y1 + 1), max(0, x0):min(w, x1 + 1)] = False
    return keep


out = {'schema': 'aoe-w5-r19-anchor-compare2/1', 'left': os.path.basename(sys.argv[1]), 'right': os.path.basename(sys.argv[2]),
       'band': BAND, 'anchors': [], 'summary': {}}
agg = {'full': [], 'outside': [], 'band': []}
for ra in left.get('anchors', []):
    rb = next((x for x in right.get('anchors', []) if x.get('name') == ra.get('name')), None)
    if rb is None:
        out['anchors'].append({'name': ra.get('name'), 'missing': True}); continue
    e = {'name': ra.get('name'), 'frame': ra.get('frame')}
    for tag in ['main', 'selection']:
        ka = ra.get(tag) if tag == 'main' else (ra.get('selection') or {}).get('shot')
        kb = rb.get(tag) if tag == 'main' else (rb.get('selection') or {}).get('shot')
        if not ka or not kb:
            continue
        # full frame
        mfull = metrics(ka['file'], kb['file'])
        if 'w' in mfull:
            keep = band_mask(mfull['h'], mfull['w'])
            mout = metrics(ka['file'], kb['file'], keep)
            mband = metrics(ka['file'], kb['file'], ~keep)
            agg['full'].append(mfull); agg['outside'].append(mout); agg['band'].append(mband)
        else:
            mout = mband = None
        e[tag] = {'full': mfull, 'outsideBand': mout, 'inBand': mband,
                  'stateDiffs': state_diffs(ka, kb), 'shotShaEqual': ka.get('sha256') == kb.get('sha256'),
                  'mapHashEqual': ka.get('mapHash') == kb.get('mapHash'), 'miniHashEqual': ka.get('miniHash') == kb.get('miniHash'),
                  'hudHashEqual': ka.get('hudHash') == kb.get('hudHash'), 'rows': ka.get('rows'),
                  'frames': [ka.get('frame'), kb.get('frame')], 'selIds': [ka.get('selectedId'), kb.get('selectedId')],
                  'rowPicked': [ka.get('rowPicked'), kb.get('rowPicked')],
                  'frameStatsEqual': ka.get('frameStats') == kb.get('frameStats')}
    out['anchors'].append(e)


def aggfun(ms):
    ms = [m for m in ms if m and 'diffPx' in m]
    if not ms:
        return None
    return {'n': len(ms), 'allIdentical': all(m['identical'] for m in ms), 'maxDiffPx': max(m['diffPx'] for m in ms),
            'maxDiffPxGt2': max(m['diffPxGt2'] for m in ms), 'maxDiffPxGt8': max(m['diffPxGt8'] for m in ms),
            'maxAbsDiff': max(m['maxAbsDiff'] for m in ms), 'minPsnrDb': (min([m['psnrDb'] for m in ms if m['psnrDb'] is not None]) if any(m['psnrDb'] is not None for m in ms) else None),
            'minSsim': min(m['ssimGray8x8'] for m in ms), 'minSsimBlock': min(m['ssimMinBlock'] for m in ms),
            'sumDiffPx': sum(m['diffPx'] for m in ms), 'totalPx': sum(m['w'] * m['h'] for m in ms)}


out['summary'] = {'full': aggfun(agg['full']), 'outsideBand': aggfun(agg['outside']), 'inBand': aggfun(agg['band'])}
out['summary']['left'] = {'label': left.get('label'), 'okCount': left.get('okCount'), 'load': [left.get('loadavgAtStart'), left.get('loadavgAtEnd')], 'headless': left.get('inputs', {}).get('headless'), 'mode': left.get('inputs', {}).get('mode'), 'extraFlags': left.get('inputs', {}).get('extraFlags')}
out['summary']['right'] = {'label': right.get('label'), 'okCount': right.get('okCount'), 'load': [right.get('loadavgAtStart'), right.get('loadavgAtEnd')], 'headless': right.get('inputs', {}).get('headless'), 'mode': right.get('inputs', {}).get('mode'), 'extraFlags': right.get('inputs', {}).get('extraFlags')}
json.dump(out, open(out_path, 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out['summary'], indent=1, ensure_ascii=False))
for e in out['anchors']:
    if 'main' not in e:
        print(e['name'], 'MISSING'); continue
    m = e['main']['full']; mo = e['main']['outsideBand']; mi = e['main']['inBand']
    print('%-6s f=%-5d FULL diffPx=%4d >2=%3d max=%.0f | OUTSIDE diffPx=%4d >2=%2d max=%.0f bbox=%s | INBAND diffPx=%4d max=%.0f | mapEq=%s miniEq=%s hudEq=%s' % (
        e['name'], e['frame'], m['diffPx'], m['diffPxGt2'], m['maxAbsDiff'], mo['diffPx'], mo['diffPxGt2'], mo['maxAbsDiff'], mo['diffBbox'], mi['diffPx'], mi['maxAbsDiff'], e['main']['mapHashEqual'], e['main']['miniHashEqual'], e['main']['hudHashEqual']))
