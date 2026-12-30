import json, numpy as np, sys
sys.path.insert(0,'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image
refs=['playback/reference/'+r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
def rgb(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)
sl=(slice(100,940),slice(340,1530))
frames=list(range(1,19))
R={i:rgb(refs[i-1])[sl] for i in frames}
C={i:rgb(f'playback/game-ui/work/w3-r24-hud-repair/shots/cand/cand-hd-{i:02d}.png')[sl] for i in frames}
RL={i:M.rgb_to_luma(R[i]) for i in frames}
lut=np.load('playback/game-ui/work/w1-r25-world/analysis/lut-fit-channels.npy')
def apply(c,guard=None):
    o=np.stack([np.interp(c[...,ch],np.arange(256),lut[ch]) for ch in range(3)],-1).astype(np.float32)
    if guard=='max10': m=c.max(-1)<=10
    elif guard=='rle12': m=(c[...,0]<=12)&(c[...,1]<=8)
    elif guard=='max14': m=c.max(-1)<=14
    elif guard=='lum12': m=(c@np.array([.2126,.7152,.0722],dtype=np.float32))<=12
    else: m=None
    if m is not None: o[m]=c[m]
    return o
base=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(C[i])) for i in frames])
for guard in (None,'max10','rle12','max14','lum12'):
    out={i:apply(C[i],guard) for i in frames}
    v=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(out[i])) for i in frames]); d=v-base
    mae=np.mean([np.abs(out[i]-R[i]).mean() for i in frames])
    per=' '.join(f'{x:+.4f}' for x in d)
    print(f'guard={guard}: world {v.mean():.5f} d{d.mean():+.5f} min{d.min():+.4f} MAE {mae:.3f} f18 {d[17]:+.4f}')
    print('  ',per,flush=True)
# guard for near black: preserve only if all channels below thr AND max above? also test lifting using luma-preserving additive rather than channel LUT for dark.
