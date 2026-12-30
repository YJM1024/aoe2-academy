import json, numpy as np, sys
sys.path.insert(0,'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image
refs=['playback/reference/'+r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
def rgb(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)
sl=(slice(100,940),slice(340,1530))
frames=list(range(1,19))
R={i:M.rgb_to_luma(rgb(refs[i-1]))[sl] for i in frames}
C={i:rgb(f'playback/game-ui/work/w3-r24-hud-repair/shots/cand/cand-hd-{i:02d}.png')[sl] for i in frames}
Y={i:M.rgb_to_luma(C[i]) for i in frames}
base=np.array([M.mean_ssim_luma(R[i],Y[i]) for i in frames]); print('base',base.mean().round(5))
def shoulder(y,T,s):
    y=np.clip(y,0,255); o=y.copy(); m=y>T
    o[m]=T+(255-T)*(1-np.exp(-(y[m]-T)*s/(255-T))); return o
def lift(y,a,w):
    # smooth shadow lift: add a*exp(-(y/w)^2) plus ramp
    return y + a*np.exp(-(y/w)**2)
def test(name,fn):
    v=np.array([M.mean_ssim_luma(R[i],fn(C[i],Y[i])) for i in frames]); d=v-base
    print(f'{name}: mean {v.mean():.5f} d {d.mean():+.5f} min {d.min():+.4f} neg {(d<0).sum()}',flush=True)
    return v,d
# per-channel vs luma-mult
for T,s in [(110,0.5),(110,0.45),(110,0.55),(105,0.5),(115,0.5),(100,0.6),(120,0.45),(110,0.6)]:
    test(f'chan T={T} s={s}', lambda c,y,T=T,s=s: M.rgb_to_luma(shoulder(c,T,s)))
for T,s in [(110,0.5),(110,0.45),(100,0.6)]:
    test(f'luma-mult T={T} s={s}', lambda c,y,T=T,s=s: np.clip(c*(shoulder(y,T,s)/np.maximum(y,1))[...,None],0,255))
