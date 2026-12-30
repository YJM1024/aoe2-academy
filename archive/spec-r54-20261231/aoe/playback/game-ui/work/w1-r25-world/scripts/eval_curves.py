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
sat=lambda a:(a.max(-1)-a.min(-1)).mean()
def report(name,out):
    v=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(out[i])) for i in frames]); base=np.array([M.mean_ssim_luma(RL[i],M.rgb_to_luma(C[i])) for i in frames])
    mae=np.mean([np.abs(out[i]-R[i]).mean() for i in frames]); bmae=np.mean([np.abs(C[i]-R[i]).mean() for i in frames])
    # color stats: mean per-channel error, saturation mean
    err=sum((out[i]-R[i]) for i in frames)/18
    print(f'{name}: world {v.mean():.5f} d{v.mean()-base.mean():+.5f} min{(v-base).min():+.4f} neg{int((v<base).sum())} | MAE {mae:.3f} (base {bmae:.3f}) | meanErr RGB {err[...,0].mean():+.1f},{err[...,1].mean():+.1f},{err[...,2].mean():+.1f} | sat {np.mean([sat(out[i]) for i in frames]):.1f} (ref {np.mean([sat(R[i]) for i in frames]):.1f}, base {np.mean([sat(C[i]) for i in frames]):.1f})',flush=True)
    return v-base
# identity
report('base',C)
# monotone per-channel LUT fit on index subset, 8-bin median pooled
def fit_chan(idxs,step=8):
    luts=[]
    for ch in range(3):
        x=np.concatenate([C[i][...,ch].ravel() for i in idxs]); y=np.concatenate([R[i][...,ch].ravel() for i in idxs])
        xs=[];ys=[]
        for a in range(0,256,step):
            m=(x>=a)&(x<a+step)
            if m.sum()>500: xs.append(x[m].mean()); ys.append(np.median(y[m]))
        lut=np.interp(np.arange(256),xs,ys); luts.append(np.maximum.accumulate(lut))
    return np.array(luts)
def apply_lut(lut):
    return {i:np.stack([np.interp(C[i][...,ch],np.arange(256),lut[ch]) for ch in range(3)],-1).astype(np.float32) for i in frames}
early=list(range(1,10)); late=list(range(10,19))
for name,idxs in [('chanLUT fit1-9',early),('chanLUT fit10-18',late),('chanLUT fitAll',frames)]:
    lut=fit_chan(idxs); out=apply_lut(lut); d=report(name,out)
    held=[i for i in frames if i not in idxs]
    if held: print('   holdout d mean',np.mean(d[[h-1 for h in held]]).round(5),'min',np.min(d[[h-1 for h in held]]).round(5),'per-frame d:',' '.join(f'{x:+.4f}' for x in d),flush=True)
# shoulder per channel sweeps
def shoulder(c,T,s):
    c=np.clip(c,0,255); o=c.copy(); m=c>T
    o[m]=T+(255-T)*(1-np.exp(-(c[m]-T)*s/(255-T))); return o
for T in [120,130,140]:
    for s in [0.3,0.45,0.6,0.8,1.0,1.5,2.0,3.0]:
        report(f'chanShoulder T={T} s={s}', {i:shoulder(C[i],T,s) for i in frames})
