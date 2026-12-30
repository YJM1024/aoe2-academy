import json, numpy as np, sys
sys.path.insert(0,'scripts')
from sim_fogp2 import load, grid, score, specs, DIM, DARK
def cls_of2(sp,pol,shx,shy,scale=None):
    u,v,s=sp['u'],sp['v'],sp['s']; kk=48*s
    Y,X=np.mgrid[0:1080,0:1920]
    U=u+(X-960-sgx)/kk; V=v+(Y-540-shy)/kk
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    cl=grid(pol,sp['frame']); c=np.empty(tx.shape,dtype=np.uint8); c[:]=3
    inbox=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); c[inbox]=cl[ty[inbox]*120+tx[inbox]]
    return c
spec=specs[17]
ref,cand=load(17)
print('hd-18 base', round(score(cand,ref),4))
for pol in ('team1','union'):
    for shy in (0,24,48,72,96,120):
        global sgx; sgx=0
        cl=cls_of2(spec,pol,0,shy)
        out=cand.copy(); out[cl==0]*=DARK; out[cl==1]*=DIM
        print(pol,'dy',shy, round(score(out,ref),4), 'dark px', int((cl==0).sum()), 'dim px', int((cl==1).sum()))
for shx in (-48,-24,0,24,48):
    cl=cls_of2(spec,'team1',shx,48)
    out=cand.copy(); out[cl==0]*=DARK; out[cl==1]*=DIM
    print('team1 dx',shx,'dy 48', round(score(out,ref),4))
