#!/usr/bin/env python3
"""R38-PROMOTE: pixel-difference summary between pairs of 1920x1080 flag screenshots."""
import sys, json
from PIL import Image, ImageChops


def stats(a, b):
    A = Image.open(a).convert('RGB')
    B = Image.open(b).convert('RGB')
    d = ImageChops.difference(A, B)
    px = d.load()
    w, h = d.size
    n = 0
    bbox = [w, h, 0, 0]
    for y in range(h):
        for x in range(w):
            if px[x, y] != (0, 0, 0):
                n += 1
                if x < bbox[0]:
                    bbox[0] = x
                if y < bbox[1]:
                    bbox[1] = y
                if x > bbox[2]:
                    bbox[2] = x
                if y > bbox[3]:
                    bbox[3] = y
    return {'a': a, 'b': b, 'w': w, 'h': h, 'diffPixels': n,
            'diffPct': round(100.0 * n / (w * h), 4), 'bbox': bbox if n else None}


if __name__ == '__main__':
    print(json.dumps(stats(sys.argv[1], sys.argv[2])))
