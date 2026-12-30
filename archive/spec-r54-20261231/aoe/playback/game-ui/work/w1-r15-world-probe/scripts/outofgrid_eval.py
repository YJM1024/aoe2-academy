import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(W/'scripts')); from fogmask import masks, specs, ROI, x0,y0,x1,y1
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
def luma(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
rows=[]
for k,sp in enumerate(specs):
    n=f'{k+1:02d}'; cl=masks(sp); O=(cl==-1)
    R=np.asarray(Image.open(ROOT/'playback/reference'/CAM[k]['path']).convert('RGB'),dtype=np.float32)
    D=np.asarray(Image.open(W/'../w5-r14-hudnext/shots/live18'/f'default-hd-{n}.png').convert('RGB'),dtype=np.float32)
    F=np.asarray(Image.open(W/'shots/fogoff'/f'fogoff-hd-{n}.png').convert('RGB'),dtype=np.float32)
    r=luma(R); d=luma(D); f=luma(F)
    eff=(np.abs(D-F).max(2)>3)
    OO=np.zeros_like(O); OO[y0:y1,x0:x1]=O[y0:y1,x0:x1]
    idx=OO&eff
    if OO.sum()==0: continue
    mae_d=np.abs(r[idx]-d[idx]).mean() if idx.sum() else float('nan'); mae_f=np.abs(r[idx]-f[idx]).mean() if idx.sum() else float('nan')
    # signed mean brightness: ref vs def vs off
    rows.append((n,int(OO.sum()),int(idx.sum()),float(r[idx].mean()) if idx.sum() else 0,float(d[idx].mean()) if idx.sum() else 0,float(f[idx].mean()) if idx.sum() else 0,float(mae_d),float(mae_f)))
    print(f'{n} out-of-grid px {int(OO.sum()):6d} fog-affected {int(idx.sum()):6d} | luma ref {rows[-1][3]:6.1f} def {rows[-1][4]:6.1f} off {rows[-1][5]:6.1f} | MAE def {mae_d:5.1f} off {mae_f:5.1f}')
