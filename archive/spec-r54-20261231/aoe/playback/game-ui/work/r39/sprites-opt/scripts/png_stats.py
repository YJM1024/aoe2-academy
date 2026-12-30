import sys
from PIL import Image
import numpy as np

for sid in sys.argv[1:]:
    for name in ['atlas-main.png', 'atlas-mask.png', 'atlas-shadow.png']:
        p = 'playback/assetpack/sprites/%s/%s' % (sid, name)
        im = Image.open(p)
        a = np.asarray(im)
        print(sid, name, im.mode, a.shape, 'min', int(a.min()), 'max', int(a.max()))
        if name == 'atlas-main.png' and a.ndim == 3 and a.shape[-1] == 4:
            al = a[..., 3]
            print('  alpha uniq', [int(x) for x in np.unique(al)[:8]], 'count<128', int((al < 128).sum()), 'total', al.size)
            rgb = a[..., :3]
            print('  grayscale?', bool((rgb[..., 0] == rgb[..., 1]).all() and (rgb[..., 1] == rgb[..., 2]).all()))
