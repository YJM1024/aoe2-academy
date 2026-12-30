#!/usr/bin/env python3
"""R39b: pixel-difference summary between base (public ?r38=1) and cand (cached) 18-frame captures."""
import sys, os, glob, json
from PIL import Image, ImageChops


def stats(a, b):
    A = Image.open(a).convert('RGBA')
    B = Image.open(b).convert('RGBA')
    if A.size != B.size:
        return {'a': a, 'b': b, 'sizeA': A.size, 'sizeB': B.size, 'diffPixels': -1}
    d = ImageChops.difference(A, B)
    px = d.load()
    w, h = d.size
    n = 0
    bbox = [w, h, 0, 0]
    mx = 0
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p != (0, 0, 0, 0):
                n += 1
                m = max(p)
                if m > mx:
                    mx = m
                if x < bbox[0]:
                    bbox[0] = x
                if y < bbox[1]:
                    bbox[1] = y
                if x > bbox[2]:
                    bbox[2] = x
                if y > bbox[3]:
                    bbox[3] = y
    return {'a': a, 'b': b, 'w': w, 'h': h, 'diffPixels': n,
            'diffPct': round(100.0 * n / (w * h), 4), 'maxChannelDiff': mx,
            'bbox': bbox if n else None}


if __name__ == '__main__':
    base_dir, cand_dir = sys.argv[1], sys.argv[2]
    out = []
    for b in sorted(glob.glob(os.path.join(base_dir, '*.png'))):
        name = os.path.basename(b)
        c = os.path.join(cand_dir, name.replace('base-', 'cand-') if name.startswith('base-') else name)
        if not os.path.exists(c):
            out.append({'name': name, 'missing': c}); continue
        s = stats(b, c); s['name'] = name; out.append(s)
        print(name, 'diffPixels', s['diffPixels'], 'max', s.get('maxChannelDiff'), 'bbox', s.get('bbox'))
    total = sum(x.get('diffPixels', -1) for x in out)
    print('TOTAL diffPixels', total, 'over', len(out), 'frames')
    json.dump({'total': total, 'frames': out}, open(sys.argv[3], 'w'), indent=1)
