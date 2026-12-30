import json, numpy as np
from PIL import Image

W = 'playback/game-ui/work/w1-r26-world-tone'
SL = (slice(100, 940), slice(340, 1530))
def rgb(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)

out = []
for i in range(1, 19):
    f = rgb(f'{W}/shots/filter/filter-hd-{i:02d}.png')
    c = rgb(f'{W}/shots/both/both-hd-{i:02d}.png')
    b = rgb(f'{W}/shots/base/base-hd-{i:02d}.png')
    d = np.abs(f - c)
    out.append(dict(i=i, same_px=int((d.max(-1) > 0).sum()), max=int(d.max()),
                    roi_changed=int((d[SL].max(-1) > 0).sum()), roi_max=int(d[SL].max())))
    print(i, 'filter vs both: changed', out[-1]['same_px'], 'max', out[-1]['max'], 'roi', out[-1]['roi_changed'], out[-1]['roi_max'], '| filter vs base: mean abs', round(float(np.abs(f.astype(float) - b).mean()), 3))
json.dump(out, open(W + '/analysis/flake_filter_vs_both.json', 'w'), indent=1)
