#!/usr/bin/env python3
# W3-R22 offline cross-check: which original RecordedGame asset best matches each button slot in the reference?
# (model: asset resized by scale s, placed at integer pixel; search dx,dy around R19 nominal anchors; metric RGB MAE)
import glob, os, sys, numpy as np
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
refs=sorted(glob.glob(ROOT+'/playback/reference/game/*.png'))[:18]
assets=sorted(glob.glob(ROOT+'/playback/ui/extracted/materials/RecordedGame*.png'))
assets=[a for a in assets if 'Checkbox' not in a]
SLOTS=[('top-prev',174.5,981),('top-next',212.5,981)]+[(f'bot{i}',22.5+38*i,1019) for i in range(6)]
SCALES=[0.85,0.875,0.9,0.925,0.95,0.975,1.0]
D=5
def fit(ref, nx, ny):
    res=[]
    for a in assets:
        base=Image.open(a).convert('RGB')
        for s in SCALES:
            w=int(round(40*s)); im=base.resize((w,w),Image.LANCZOS); A=np.asarray(im,dtype=np.int16)
            for dx in range(-D,D+1):
                for dy in range(-D,D+1):
                    x=int(round(nx))+dx; y=int(round(ny))+dy
                    R=ref[y:y+w,x:x+w]
                    if R.shape!=A.shape: continue
                    mae=float(np.abs(R-A).mean())
                    res.append((mae,os.path.basename(a)[12:-4],s,x,y))
    res.sort(key=lambda t:t[0])
    # best per asset
    best={}
    for m,n,s,x,y in res:
        if n not in best: best[n]=(m,s,x,y)
    return sorted([(v[0],k,v[1],v[2],v[3]) for k,v in best.items()])
for fi in [int(x) for x in (sys.argv[1:] or ['0'])]:
    ref=np.asarray(Image.open(refs[fi]).convert('RGB'),dtype=np.int16)
    print(f'=== ref {os.path.basename(refs[fi])}')
    for name,nx,ny in SLOTS:
        r=fit(ref,nx,ny)
        top='; '.join(f'{k} MAE {m:.2f} s{s} @({x},{y})' for m,k,s,x,y in r[:4])
        print(f'{name:9s} | {top}')
