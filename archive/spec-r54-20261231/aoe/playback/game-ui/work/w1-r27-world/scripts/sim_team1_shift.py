import json, numpy as np, sys
sys.path.insert(0,'scripts')
from sim_fogp2 import load, grid, score, specs, DIM, DARK, hasoog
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
    for mode in ('noshift','shift'):
        ss=[]
        for i,sp in enumerate(specs):
            ref,cand=load(i); kk=48*sp['s']
            shy=kk if (mode=='shift' and hasoog(sp)) else 0
            cl=cls_at(sp,pol,shy)
            out=cand.copy(); out[cl==0]*=DARK; out[cl==1]*=DIM
            ss.append(score(out,ref))
        res[f'{pol}_{mode}']=ss
        print(pol,mode,round(float(np.mean(ss)),6),[round(x,4) for x in ss],flush=True)
json.dump(res,open('analysis/sim_team1_shift.json','w'),indent=1)
