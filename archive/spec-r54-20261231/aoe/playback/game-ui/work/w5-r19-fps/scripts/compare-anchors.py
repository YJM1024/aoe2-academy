#!/usr/bin/env python3
"""W5-R19 follow-up: compare 18-anchor full-frame captures base vs opt2 (and -sel selection shots).
For each shot: full-frame diff px / max abs diff / PSNR / SSIM(8x8 gray) + bbox; in-page canvas hash
equality (#map #minimap #hudtext); frameStats / state equality. Writes results/anchor-parity.json."""
import sys, json, os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
base = json.load(open(os.path.join(RES, 'anchors-base.json')))
opt2 = json.load(open(os.path.join(RES, 'anchors-opt2.json')))
sel = sys.argv[1] if len(sys.argv) > 1 else 'anchor-parity.json'

def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)

def ssim_gray(a, b, win=8):
    ga = 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]
    gb = 0.299*b[...,0] + 0.587*b[...,1] + 0.114*b[...,2]
    H, W = ga.shape
    Hc, Wc = H//win*win, W//win*win
    ga, gb = ga[:Hc,:Wc], gb[:Hc,:Wc]
    def blocks(x):
        return x.reshape(Hc//win, win, Wc//win, win).transpose(0,2,1,3).reshape(-1, win*win)
    A, B = blocks(ga), blocks(gb)
    muA, muB = A.mean(1), B.mean(1)
    vA, vB = A.var(1), B.var(1)
    cov = ((A-muA[:,None])*(B-muB[:,None])).mean(1)
    C1, C2 = (0.01*255)**2, (0.03*255)**2
    s = ((2*muA*muB + C1)*(2*cov + C2))/((muA**2+muB**2+C1)*(vA+vB+C2))
    return float(s.mean()), float(s.min())

def metrics(pa, pb):
    a, b = load(pa), load(pb)
    if a.shape != b.shape: return {'shapeMismatch': [list(a.shape), list(b.shape)]}
    d = np.abs(a-b); mse = float(((a-b)**2).mean())
    psnr = float('inf') if mse == 0 else float(10*np.log10(255**2/mse))
    m, mn = ssim_gray(a, b)
    mxd = d.max(2)
    ys, xs = np.where(mxd > 0)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    out = {'w': a.shape[1], 'h': a.shape[0], 'identical': bool((a-b).sum() == 0), 'diffPx': int((mxd > 0).sum()), 'diffPxGt1': int((mxd > 1).sum()), 'diffPxGt2': int((mxd > 2).sum()), 'diffPxGt8': int((mxd > 8).sum()), 'maxAbsDiff': float(d.max()), 'meanAbsDiff': round(float(d.mean()), 6), 'mse': mse, 'psnrDb': (None if not np.isfinite(psnr) else round(psnr, 3)), 'ssimGray8x8': round(m, 8), 'ssimMinBlock': round(mn, 8), 'diffBbox': bbox}
    return out

def state_check(a, b):
    keys = ['frame', 'dataFrame', 'rows', 'renders', 'selectedId', 'mapHash', 'miniHash', 'hudHash', 'frameStats', 'rowPicked', 'w5']
    diffs = {}
    for k in keys:
        if a.get(k) != b.get(k): diffs[k] = [a.get(k), b.get(k)]
    return diffs

out = {'schema': 'aoe-w5-r19-anchor-parity/1', 'anchors': [], 'summary': {}}
kinds = {}
for ra in base.get('anchors', []):
    rb = next((x for x in opt2.get('anchors', []) if x.get('name') == ra.get('name')), None)
    if rb is None:
        out['anchors'].append({'name': ra.get('name'), 'missingInOpt2': True}); continue
    entry = {'name': ra.get('name'), 'frame': ra.get('frame'), 'main': None, 'selection': None}
    for tag, ka, kb in [('main', ra.get('main'), rb.get('main')), ('selection', (ra.get('selection') or {}).get('shot'), (rb.get('selection') or {}).get('shot'))]:
        if not ka or not kb: continue
        m = metrics(ka['file'], kb['file'])
        sd = state_check(ka, kb)
        entry[tag] = {'metrics': m, 'stateDiffs': sd, 'shotShaEqual': ka.get('sha256') == kb.get('sha256'), 'mapHashEqual': ka.get('mapHash') == kb.get('mapHash'), 'miniHashEqual': ka.get('miniHash') == kb.get('miniHash'), 'hudHashEqual': ka.get('hudHash') == kb.get('hudHash'), 'rows': ka.get('rows'), 'frames': [ka.get('frame'), kb.get('frame')], 'selIds': [ka.get('selectedId'), kb.get('selectedId')], 'rowPicked': [ka.get('rowPicked'), kb.get('rowPicked')], 'frameStats': ka.get('frameStats'), 'frameStatsEqual': ka.get('frameStats') == kb.get('frameStats')}
        kinds.setdefault(tag, []).append(m)
    out['anchors'].append(entry)

def agg(ms):
    ms = [m for m in ms if 'diffPx' in m]
    if not ms: return None
    return {'n': len(ms), 'allIdentical': all(m['identical'] for m in ms), 'maxDiffPx': max(m['diffPx'] for m in ms), 'maxAbsDiff': max(m['maxAbsDiff'] for m in ms), 'maxDiffPxGt2': max(m['diffPxGt2'] for m in ms), 'maxDiffPxGt8': max(m['diffPxGt8'] for m in ms), 'minPsnrDb': min(m['psnrDb'] for m in ms if m['psnrDb'] is not None), 'minSsim': min(m['ssimGray8x8'] for m in ms), 'minSsimBlock': min(m['ssimMinBlock'] for m in ms), 'sumDiffPx': sum(m['diffPx'] for m in ms), 'totalPx': sum(m['w']*m['h'] for m in ms)}
out['summary'] = {k: agg(v) for k, v in kinds.items()}
out['summary']['counts'] = {'baseOk': base.get('okCount'), 'opt2Ok': opt2.get('okCount'), 'baseExceptions': len(base.get('consoleErrors', [])), 'opt2Exceptions': len(opt2.get('consoleErrors', [])), 'baseLoad': [base.get('loadavgAtStart'), base.get('loadavgAtEnd')], 'opt2Load': [opt2.get('loadavgAtStart'), opt2.get('loadavgAtEnd')]}
out['summary']['stateDiffsAny'] = any((a.get('main') or {}).get('stateDiffs') or (a.get('selection') or {}).get('stateDiffs') for a in out['anchors'] if 'main' in a)
json.dump(out, open(os.path.join(RES, sel), 'w'), indent=1)
print(json.dumps(out['summary'], indent=1))
for a in out['anchors']:
    if 'main' not in a: continue
    m = a['main']['metrics']; s = a.get('selection', {}) or {}; ms = (s.get('metrics') or {})
    print('%-6s f=%-5d main: diffPx=%4d max=%d PSNR=%s SSIM=%.8f minBlk=%.8f mapEq=%s | sel: diffPx=%s max=%s PSNR=%s SSIM=%s mapEq=%s' % (a['name'], a['frame'], m.get('diffPx', -1), m.get('maxAbsDiff', -1), m.get('psnrDb'), m.get('ssimGray8x8', 0), m.get('ssimMinBlock', 0), a['main']['mapHashEqual'], ms.get('diffPx'), ms.get('maxAbsDiff'), ms.get('psnrDb'), ms.get('ssimGray8x8'), s.get('mapHashEqual')))
