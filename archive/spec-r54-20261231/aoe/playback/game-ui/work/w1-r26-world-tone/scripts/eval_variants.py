import json, sys, numpy as np
sys.path.insert(0, 'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image

ROOT = 'playback/game-ui/work/w1-r26-world-tone'
refs = ['playback/reference/' + r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
def rgb(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.uint8)
SL = (slice(100, 940), slice(340, 1530))
lut = np.load('playback/game-ui/work/w1-r25-world/analysis/lut-fit-channels.npy')
LUT = np.round(lut).astype(np.int32)  # 3x256, matches wtone2.js arrays
assert LUT.min() >= 0 and LUT.max() <= 255

def apply_variant(c, mode):
    # c: uint8 HxWx3
    out = c.copy()
    for ch in range(3):
        t = LUT[ch].copy()
        if mode == 'lut':      # R25 without guard
            pass
        elif mode.startswith('ident'):
            thr = int(mode.split('_')[1])
            t[:thr + 1] = np.arange(thr + 1)
        elif mode == 'guard':  # R25 wtone2 exact
            pass
        out[..., ch] = t[c[..., ch]]
    if mode == 'guard':
        g = c.max(-1) <= 10
        out[g] = c[g]
    return out

frames = list(range(1, 19))
base = {i: rgb(f'playback/game-ui/work/w3-r24-hud-repair/shots/cand/cand-hd-{i:02d}.png') for i in frames}
ref = {i: rgb(refs[i - 1]) for i in frames}
modes = ['guard', 'lut', 'ident_10', 'ident_12', 'ident_6', 'ident_4']
res = {}
for mode in modes:
    per = []
    for i in frames:
        c = base[i]; o = apply_variant(c, mode)
        s = M.mean_ssim_luma(M.rgb_to_luma(ref[i][SL]), M.rgb_to_luma(o[SL]))
        per.append(s)
    per = np.array(per); res[mode] = per
    print(f'{mode:10s} world {per.mean():.6f} min {per.min():.5f} f18 {per[17]:.5f}')
print('guard vs lut delta per frame:', np.round(res['guard'] - res['lut'], 5))
for mode in ['ident_10', 'ident_12', 'ident_6', 'ident_4', 'lut']:
    print(f'{mode:10s} - guard: mean { (res[mode]-res["guard"]).mean():+.6f} min {(res[mode]-res["guard"]).min():+.6f} max {(res[mode]-res["guard"]).max():+.6f}')

# pixel-difference summary vs wtone2 (guard) on full frame (canvas region 0:1080 x 0:1920 approximated by full image)
print('\npixel diffs vs guard (full 1920x1080):')
for mode in ['lut', 'ident_10', 'ident_12', 'ident_6', 'ident_4']:
    nd = []; mx = []; 
    for i in frames:
        c = base[i]; a = apply_variant(c, 'guard'); b = apply_variant(c, mode)
        d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(-1)
        nd.append(int((d > 0).sum())); mx.append(int(d.max()))
    print(f'{mode:10s} changed px/frame mean {np.mean(nd):.0f} min {min(nd)} max {max(nd)} maxdiff {max(mx)}')
# how many pixels are near-black (guard region) per frame
g = [int((base[i].max(-1) <= 10).sum()) for i in frames]
print('guard-region px per frame (full frame):', g)
g2 = [int((base[i][SL].max(-1) <= 10).sum()) for i in frames]
print('guard-region px per frame (world ROI):', g2, 'of', 840*1190)
json.dump({m: [float(x) for x in res[m]] for m in modes}, open(ROOT + '/analysis/offline_variants.json', 'w'), indent=1)
