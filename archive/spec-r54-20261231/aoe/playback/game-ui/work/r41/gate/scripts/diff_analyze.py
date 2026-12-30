import sys, json, os
from PIL import Image
import numpy as np
a_dir, b_dir, preA, preB = sys.argv[1:5]; ids = sys.argv[5:]
out = {}
for i in ids:
    A = np.asarray(Image.open(os.path.join(a_dir, preA + i + '.png')).convert('RGB')).astype(np.int16)
    B = np.asarray(Image.open(os.path.join(b_dir, preB + i + '.png')).convert('RGB')).astype(np.int16)
    d = np.abs(A - B).max(axis=2)
    mask = d > 0
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        out[i] = {'n': 0}; continue
    # row runs: group by rows; report distinct horizontal bands of diff rows (gap>2 rows split)
    rows = sorted(set(ys.tolist()))
    bands = []
    start = prev = rows[0]
    for r in rows[1:]:
        if r - prev > 2:
            bands.append((start, prev)); start = r
        prev = r
    bands.append((start, prev))
    colsA = {}
    colsB = {}
    for y, x in list(zip(ys, xs))[:5000]:
        k = tuple(int(v) for v in A[y, x]); colsA[k] = colsA.get(k, 0) + 1
        k2 = tuple(int(v) for v in B[y, x]); colsB[k2] = colsB.get(k2, 0) + 1
    out[i] = {'n': int(len(xs)), 'bands': len(bands), 'bandRows': bands[:12],
              'A_top': sorted(colsA.items(), key=lambda kv: -kv[1])[:3],
              'B_top': sorted(colsB.items(), key=lambda kv: -kv[1])[:3]}
    print(i, json.dumps(out[i]))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'diff-r40-vs-r39-analysis.json'), 'w'), indent=1)
