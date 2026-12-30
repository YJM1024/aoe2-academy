#!/usr/bin/env python3
"""R39-OV-04 pixel check: default-vs-nobars and classic-vs-nobars at f1463.

For every bar rectangle reported by the probe (results/probe-hpcolor.json), compare the screenshot with
and without HP bars. Under canvas source-over the frame/trough rectangle (index 0, alpha 0x80) turns each
background channel c into round(c*0.5) and the fill region turns it into round(c*0.5 + F*0.5) before the
second black quad... order per SubmitStatusBar: frame (full), trough (inner, black 0x80), fill.
"""
import json, sys, os
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = json.load(open(os.path.join(HERE, 'results', 'probe-hpcolor.json')))
rec = [b for b in res['measurements']['bars'] if b['name'] == 'default'][0]
bars = rec['info']['hp']['bars']
base = Image.open(os.path.join(HERE, 'shots', 'hpcolor-nobars-f1463.png')).convert('RGB')
dflt = Image.open(os.path.join(HERE, 'shots', 'hpcolor-default-f1463.png')).convert('RGB')
clas = Image.open(os.path.join(HERE, 'shots', 'hpcolor-classic-f1463.png')).convert('RGB')
out = {'bars': [], 'imageSize': [base.width, base.height], 'note': 'screenshots are 1920x1080 (deviceScaleFactor 1)'}
def px(im, x, y):
    return im.getpixel((int(round(x)), int(round(y))))
for b in bars:
    x, y, w, h, bd = b['x'], b['y'], b['w'], b['h'], b['border']
    cy = y + h / 2
    fillW = max(0, min(b['fillW'], round(b['fillW'] * b['ratio'])))
    # sample columns: frame left border (x+1), trough-only (right part of inner rect when not filled), fill middle
    xs_frame = x + 1
    xs_trough = x + w - bd - 1 if fillW < b['fillW'] - 2 else x + bd + fillW + 1
    xs_fill = x + bd + max(1, fillW // 2)
    rec1 = {'id': b['id'], 'owner': b['owner'], 'color': b['color'], 'ratio': round(b['ratio'], 4), 'rect': [x, y, w, h, bd],
            'samples': {}}
    for label, sx in (('frame', xs_frame), ('trough', xs_trough), ('fill', xs_fill)):
        bp = px(base, sx, cy); dp = px(dflt, sx, cy); cp = px(clas, sx, cy)
        rec1['samples'][label] = {'x': sx, 'bg': bp, 'default': dp, 'classic': cp}
    out['bars'].append(rec1)
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, 'results', 'pixel-measure.json'), 'w'), indent=1)

# global pixel-difference statistics
import numpy as np
a = np.asarray(base).astype(int); d = np.asarray(dflt).astype(int); c = np.asarray(clas).astype(int)
diff = np.abs(a - d).sum(axis=2) > 0
ys, xs = np.nonzero(diff)
out2 = {'defaultChangedPixels': int(diff.sum()), 'classicChangedPixels': int((np.abs(a - c).sum(axis=2) > 0).sum()),
        'defaultChangedBBox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None}
print(json.dumps(out2))
json.dump(out2, open(os.path.join(HERE, 'results', 'pixel-stats.json'), 'w'), indent=1)
