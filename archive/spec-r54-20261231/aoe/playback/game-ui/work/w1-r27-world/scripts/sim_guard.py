import json, numpy as np, sys
sys.path.insert(0,'scripts')
from sim_fogp2 import load, score, specs, DIM, DARK, hasoog, grid
lut=json.load(open('analysis/wtone_lut.json'))
LUT=np.stack([np.array(lut[k],dtype=np.uint8) for k in 'RGB'],axis=1)
def apply_lut(rgb,guard=10):
    idx=rgb.astype(np.uint8); out=np.empty(rgb.shape,np.uint8)
    for c in range(3): out[...,c]=LUT[idx[...,c],c]
    g=(idx.max(axis=2)<=guard); out[g]=idx[g]
    return out.astype(np.float64)
def cls_at(sp,pol,shy):
    u,v,s=sp['u'],sp['v'],sp['s']; kk=48*s
    Y,X=np.mgrid[0:1080,0:1920]
    U=u+(X-960)/kk; V=v+(Y-540+shy)/kk
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    cl=grid(pol,sp['frame']); c=np.empty(tx.shape,dtype=np.uint8); c[:]=3
    m=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); c[m]=cl[ty[m]*120+tx[m]]
    return c
res={}
for pol in ('team1',):
  for guard in (10,30,45,60,80,100):
    ss=[]
    for i,sp in enumerate(specs):
        ref,cand=load(i); kk=48*sp['s']
        shy=kk if hasoog(sp) else 0
        cl=cls_at(sp,pol,shy)
        out=cand.copy(); out[cl==0]*=DARK; out[cl==1]*=DIM
        out=np.round(out).clip(0,255)
        out=apply_lut(out,guard)   # css filter applies at composite: LUT after fog
        ss.append(score(out,ref))
    res[f'team1_then_wtone_guard{guard}']=ss
    print(f'guard{guard}', round(float(np.mean(ss)),6), 'hd18', round(ss[-1],4), flush=True)
json.dump(res,open('analysis/sim_guard.json','w'),indent=1)
