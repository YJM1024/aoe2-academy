#!/usr/bin/env python3
# R42-merge: generic 18-frame byte/pixel comparator.
# usage: cmp18.py <nameA> <prefixA> <nameB> <prefixB> <outname>
#   reads shots/<nameA>/<prefixA><nameA>-hd-NN.png and shots/<nameB>/<prefixB><nameB>-hd-NN.png
#   writes results/<outname> (per-frame sha256, identical flag, diffPixels, diffPct, maxAbs, meanAbsDiff, bbox)
import sys, json, os, hashlib
from PIL import Image
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
nA, pA, nB, pB, outname = sys.argv[1:6]
out = {'schema': 'r42-merge/cmp18/1', 'A': f'{nA}/{pA}', 'B': f'{nB}/{pB}', 'frames': []}
for i in range(1, 19):
    fa = os.path.join(ROOT, 'shots', nA, f'{pA}{nA}-hd-{i:02d}.png')
    fb = os.path.join(ROOT, 'shots', nB, f'{pB}{nB}-hd-{i:02d}.png')
    ba = open(fa, 'rb').read(); bb = open(fb, 'rb').read()
    same_bytes = ba == bb
    a = Image.open(fa).convert('RGB'); b = Image.open(fb).convert('RGB')
    A = np.asarray(a).astype(np.int16); B = np.asarray(b).astype(np.int16)
    d = np.abs(A - B).max(axis=2); ys, xs = np.nonzero(d); n = d.size
    rec = {'id': f'hd-{i:02d}', 'size': list(a.size), 'byteIdentical': same_bytes,
           'shaA': hashlib.sha256(ba).hexdigest(), 'shaB': hashlib.sha256(bb).hexdigest(),
           'diffPixels': int(len(xs)), 'diffPct': round(100 * len(xs) / n, 4), 'maxAbs': int(d.max()),
           'meanAbsDiff': round(float(np.abs(A - B).mean()), 4)}
    if len(xs):
        rec['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        rec['world_rows0_700'] = int((ys < 700).sum()); rec['rows700plus'] = int((ys >= 700).sum())
    out['frames'].append(rec)
diffs = [f['diffPct'] for f in out['frames']]
out['summary'] = {'frames': 18, 'byteIdenticalFrames': sum(1 for f in out['frames'] if f['byteIdentical']),
                  'zeroPixelDiffFrames': sum(1 for f in out['frames'] if f['diffPixels'] == 0),
                  'minDiffPct': min(diffs), 'maxDiffPct': max(diffs), 'meanDiffPct': round(sum(diffs) / 18, 4)}
json.dump(out, open(os.path.join(ROOT, 'results', outname), 'w'), indent=1)
print(json.dumps(out['summary']))
for f in out['frames']:
    print(f['id'], 'bytes=' + ('SAME' if f['byteIdentical'] else 'DIFF'), f['diffPixels'], f['diffPct'], f['maxAbs'], f['meanAbsDiff'], f.get('bbox'))
