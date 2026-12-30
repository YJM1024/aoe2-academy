#!/usr/bin/env python3
"""R46-world-gap: side-by-side 1:1 crops (comp | aa | reference) for changed-pixel hotspots."""
import os, json
from PIL import Image
import numpy as np

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(W, 'results/crops')
os.makedirs(OUT, exist_ok=True)
refs = json.load(open(os.path.join(ROOT, 'playback/engine-spec/camera/reference-cameras.json')))['references'][:18]
picked = []
for r in refs:
    hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
    if hid not in ('hd-01', 'hd-18'): continue
    ref = Image.open(os.path.join(ROOT, 'playback/reference', r['path'])).convert('RGB')
    comp = Image.open(os.path.join(W, 'shots/comp/comp-' + hid + '.png')).convert('RGB')
    aa = Image.open(os.path.join(W, 'shots/aa/aa-' + hid + '.png')).convert('RGB')
    d = np.abs(np.asarray(comp).astype(int) - np.asarray(aa).astype(int)).sum(axis=2)
    d[100:940, 340:1530] = 0  # keep world only
    yy, xx = np.unravel_index(np.argmax(d), d.shape)
    x0 = max(0, min(1920 - 240, int(xx) - 120)); y0 = max(0, min(1080 - 135, int(yy) - 67))
    box = (x0, y0, x0 + 240, y0 + 135)
    canvas = Image.new('RGB', (240 * 3 + 8, 135), (0, 0, 0))
    canvas.paste(comp.crop(box), (0, 0)); canvas.paste(aa.crop(box), (244, 0)); canvas.paste(ref.crop(box), (488, 0))
    p = os.path.join(OUT, hid + '-hotspot.png'); canvas.save(p)
    picked.append({'id': hid, 'crop': box, 'hotspot': [int(xx), int(yy)], 'file': 'results/crops/' + hid + '-hotspot.png'})
json.dump(picked, open(os.path.join(W, 'results/crops-index.json'), 'w'), indent=1)
print(json.dumps(picked))
