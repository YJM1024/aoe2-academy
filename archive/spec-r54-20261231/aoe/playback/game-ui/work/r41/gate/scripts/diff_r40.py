import sys, json, os
from PIL import Image
import numpy as np
# usage: diff_r40.py <dirA> <dirB> <prefixA> <prefixB> <outName> [ids...]
dirA, dirB, prefA, prefB, outName = sys.argv[1:6]
ids = sys.argv[6:]
out = []
for i in ids:
    a = os.path.join(dirA, prefA + i + '.png'); b = os.path.join(dirB, prefB + i + '.png')
    A = np.asarray(Image.open(a).convert('RGB')).astype(np.int16)
    B = np.asarray(Image.open(b).convert('RGB')).astype(np.int16)
    d = np.abs(A - B).max(axis=2)
    ys, xs = np.nonzero(d)
    rec = {'id': i, 'w': int(A.shape[1]), 'h': int(A.shape[0]), 'diffPixels': int(len(xs)), 'diffPct': round(100.0*len(xs)/(A.shape[0]*A.shape[1]), 4), 'maxChannelDiff': int(d.max())}
    if len(xs):
        rec['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1]
    out.append(rec)
    print(json.dumps(rec))
outp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', outName)
json.dump(out, open(outp, 'w'), indent=1)
