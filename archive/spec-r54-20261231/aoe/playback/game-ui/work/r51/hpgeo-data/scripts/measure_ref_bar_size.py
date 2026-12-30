#!/usr/bin/env python3
# R51 r51-hpgeo-data: read-only measurement of original-reference HP bar outer size
# (pure black frame pixels) in 1920x1080 reference screenshots, to show which UI
# magnitude s14 the reference used (w = trunc(s0*32)*s14, h = (trunc(s0*4)+3)*s14).
# Reads only; writes JSON to stdout.
import json
import sys
from PIL import Image

MAN = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r45/ab/results/pairs18.manifest.json'
IDS = ['hd-02', 'hd-04', 'hd-07', 'hd-08']
m = json.load(open(MAN))
pairs = {p['id']: p for p in m['pairs']}
out = {'manifest': MAN, 'frames': {}}
for pid in IDS:
    p = pairs[pid]
    im = Image.open(p['ref']).convert('RGB')
    px = im.load(); W, H = im.size
    # horizontal pure-black runs of exactly bar width in the world band (above HUD panels)
    runs = {}
    for y in range(250, 560):
        x = 0
        while x < W:
            if px[x, y] == (0, 0, 0):
                s = x
                while x < W and px[x, y] == (0, 0, 0):
                    x += 1
                ln = x - s
                if ln == 32:
                    runs.setdefault(s, []).append(y)
            else:
                x += 1
    bars = []
    for s, ys in runs.items():
        ys = sorted(set(ys))
        bars.append({'x': s, 'width': 32, 'black_rows': ys, 'top': min(ys), 'bottom': max(ys)})
    bars.sort(key=lambda b: b['top'])
    out['frames'][pid] = {'ref': p['ref'], 'size': [W, H], 'black_runs_width32': len(bars), 'bars': bars}
print(json.dumps(out, indent=1))
