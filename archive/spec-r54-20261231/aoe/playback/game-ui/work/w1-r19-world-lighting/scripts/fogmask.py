import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
specs=json.load(open(W/'scripts/specs18.json'))
def grid(f):
    b=np.frombuffer(open(W/f'analysis/vis-{f}-union.bin','rb').read(),dtype=np.uint8)
    idx=np.arange(120*120); c=((b[idx>>2]>>((idx&3)*2))&3).reshape(120,120); return c
def masks(sp):
    f=sp['frame']; g=grid(f); yy,xx=np.mgrid[0:1080,0:1920].astype(np.float64)
    a=(xx-960)/(48*sp['s']); b=(yy-540)/(48*sp['s'])
    U=sp['u']+a; V=sp['v']+b
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    cl=np.full(yy.shape,-1,dtype=int); cl[ing]=g[ty[ing],tx[ing]]
    return cl
if __name__=='__main__':
    out={}
    for sp in specs:
        cl=masks(sp)
        r=cl[y0:y1,x0:x1]
        d={k:int((r==k).sum()) for k in (-1,0,1,2)}
        out[sp['name']]=d
        print(sp['name'],sp['frame'],d)
    json.dump(out,open(W/'analysis'/'fogmask-classes.json','w'),indent=1)
