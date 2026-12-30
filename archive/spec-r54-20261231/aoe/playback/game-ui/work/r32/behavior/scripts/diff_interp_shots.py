import sys
import collections
import numpy as np
from PIL import Image

ON = 'shots/run29/run29-interp-paused-on-1920x1080.png'
OFF = 'shots/run29/run29-interp-paused-off-1920x1080.png'
a = np.asarray(Image.open(ON).convert('RGB')).astype(int)
b = np.asarray(Image.open(OFF).convert('RGB')).astype(int)
d = np.abs(a - b).max(axis=2)
print('diff pixels', int((d > 0).sum()), 'max', int(d.max()), 'gt8', int((d > 8).sum()), 'gt32', int((d > 32).sum()))
ys, xs = np.where(d > 0)
if len(xs):
    print('bbox x', int(xs.min()), int(xs.max()), 'y', int(ys.min()), int(ys.max()))
for name, (x0, y0, x1, y1) in {
    'minimap': (0, 760, 300, 1080),
    'hud-top': (0, 0, 1920, 80),
    'res': (0, 900, 500, 1080),
    'mapmid': (400, 200, 1500, 700),
    'right-bottom': (1500, 800, 1920, 1080),
}.items():
    print(name, int((d[y0:y1, x0:x1] > 0).sum()))
if (d > 0).any():
    sel = np.argwhere(d > 0)
    c = collections.Counter(tuple(int(v) for v in a[y, x]) for y, x in sel[:8000])
    print('top colours on', c.most_common(5))
    print('first coords', [(int(x), int(y)) for y, x in sel[:15]])
