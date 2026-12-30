# r51-gates: for the scenarios whose sha differs between cand (2ec6dd0a) and base (0710984e), measure the pixel difference.
from PIL import Image, ImageChops
import json, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cmp = json.load(open(os.path.join(G, 'results/r51-gates-capture-compare.json')))
out = {'differing': [], 'same': 0}
for row in cmp['rows']:
    if row['same']:
        out['same'] += 1; continue
    a = Image.open(os.path.join(G, 'shots/cand/cand-%s.png' % row['id'])).convert('RGB')
    b = Image.open(os.path.join(G, 'shots/base/base-%s.png' % row['id'])).convert('RGB')
    d = ImageChops.difference(a, b)
    bbox = d.getbbox()
    px = d.load(); w, h = d.size
    xs = {}; ys = {}; cnt = 0
    for y in range(h):
        for x in range(w):
            if px[x, y] != (0, 0, 0):
                cnt += 1; xs[x] = xs.get(x, 0) + 1; ys[y] = ys.get(y, 0) + 1
    out['differing'].append({'id': row['id'], 'frame': row['frame'], 'expect': row['expect'], 'bbox': bbox, 'changedPixels': cnt,
        'xrange': [min(xs), max(xs)] if xs else None, 'yrange': [min(ys), max(ys)] if ys else None,
        'yhist_top': sorted(ys.items(), key=lambda kv: -kv[1])[:8]})
json.dump(out, open(os.path.join(G, 'results/r51-gates-capture-diff.json'), 'w'), indent=1)
print(json.dumps(out, indent=1)[:4000])
