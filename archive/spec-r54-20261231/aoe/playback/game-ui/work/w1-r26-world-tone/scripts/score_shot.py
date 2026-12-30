import json, sys, numpy as np, datetime
sys.path.insert(0, 'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image

W = 'playback/game-ui/work/w1-r26-world-tone'
R25 = 'playback/game-ui/work/w1-r25-world'
refs = ['playback/reference/' + r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
SL = (slice(100, 940), slice(340, 1530))

def rgb(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)

# Optional per-variant dir override via JSON arg file: {variant: {pattern: 'shots/filter/filter-hd-{i:02d}.png'}}
pat = {
    'base':   W + '/shots/base/base-hd-{i:02d}.png',
    'css':    W + '/shots/css/css-hd-{i:02d}.png',
    'simple': W + '/shots/simple/simple-hd-{i:02d}.png',
    'noguard': W + '/shots/noguard/noguard-hd-{i:02d}.png',
    'filter': W + '/shots/filter/filter-hd-{i:02d}.png',
    'both':   W + '/shots/both/both-hd-{i:02d}.png',
    'lut':    W + '/shots/both/lut-both-hd-{i:02d}.png',
    'wtone2': R25 + '/shots/wtone2-hd-{i:02d}.png',
    'wtone2b': R25 + '/shots/wtone2b-hd-{i:02d}.png',  # retakes for 04/06
    'wtone2final': R25 + '/shots/wtone2-hd-{i:02d}.png',
}
def path_for(label, i):
    if label == 'wtone2final' and i in (4, 6): return pat['wtone2b'].format(i=i)
    return pat[label].format(i=i)
out = {}
for label in sys.argv[1:]:
    rows = []
    for i in range(1, 19):
        if label == 'wtone2b' and i not in (4, 6):
            continue
        p = path_for(label, i)
        r = rgb(refs[i - 1]); c = rgb(p)
        rl = M.rgb_to_luma(r); cl = M.rgb_to_luma(c)
        world = M.mean_ssim_luma(rl[SL], cl[SL]); full = M.mean_ssim_luma(rl, cl)
        R = r[SL]; C = c[SL]
        rows.append(dict(i=i, file=p, world=float(world), full=float(full), mae=float(np.abs(R - C).mean()), mal=float(np.abs(rl[SL] - cl[SL]).mean())))
    out[label] = rows
    w = np.array([x['world'] for x in rows]); f = np.array([x['full'] for x in rows])
    print(f'{label:8s} n={len(rows)} world {w.mean():.6f} full {f.mean():.6f} world min {w.min():.5f} max {w.max():.5f} mae {np.mean([x["mae"] for x in rows]):.3f}')
out['_at'] = datetime.datetime.now().isoformat()
json.dump(out, open(W + '/analysis/r26_scores.json', 'w'), indent=1)
