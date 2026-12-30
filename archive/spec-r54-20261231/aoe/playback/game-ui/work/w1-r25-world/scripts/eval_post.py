import json, numpy as np, sys
sys.path.insert(0,'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image, ImageFilter
refs=['playback/reference/'+r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
def rgb(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)
sl=(slice(100,940),slice(340,1530))
frames=list(range(1,19))
R={i:rgb(refs[i-1])[sl] for i in frames}
C={i:rgb(f'playback/game-ui/work/w3-r24-hud-repair/shots/cand/cand-hd-{i:02d}.png')[sl] for i in frames}
RL={i:M.rgb_to_luma(R[i]) for i in frames}
lut=np.load('playback/game-ui/work/w1-r25-world/analysis/lut-fit-channels.npy')
def apply(c): return np.stack([np.interp(c[...,ch],np.arange(256),lut[ch]) for ch in range(3)],-1).astype(np.float32)
def blur(a,r):
    return np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),dtype=np.float32)
def report(name,out):
    v=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(out[i])) for i in frames]); base=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(C[i])) for i in frames])
    mae=np.mean([np.abs(out[i]-R[i]).mean() for i in frames]); bmae=np.mean([np.abs(C[i]-R[i]).mean() for i in frames])
    print(f'{name}: world {v.mean():.5f} d{v.mean()-base.mean():+.5f} min{(v-base).min():+.4f} neg{int((v<base).sum())} MAE {mae:.3f} (base {bmae:.3f})',flush=True)
print('base MAE per frame:', ' '.join(f'{np.abs(C[i]-R[i]).mean():.1f}' for i in frames),flush=True)
report('base',C)
L={i:apply(C[i]) for i in frames}
report('LUT',L)
for r in (0.3,0.4,0.5):
    report(f'LUT then blur {r}', {i:blur(L[i],r) for i in frames})
for r in (0.3,0.4):
    report(f'blur {r} then LUT', {i:apply(blur(C[i],r)) for i in frames})
