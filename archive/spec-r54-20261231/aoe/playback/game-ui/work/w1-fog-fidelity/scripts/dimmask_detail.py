import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]
W=np.array([0.299,0.587,0.114],dtype=np.float32)
for rid in [1,4,9,10,11,14,17,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    Lr=ref@W; Lb=base@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    idx=ty*120+tx
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120)
    lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    valid=ing&(Lb>25)
    ratio=np.where(valid, Lr/np.maximum(Lb,1), np.nan)
    med=np.full(14400,np.nan); cnt=np.zeros(14400,int)
    ti=idx[ing]; rr=ratio[ing]
    order=np.argsort(ti,kind='stable'); ti_s=ti[order]; rr_s=rr[order]; bounds=np.searchsorted(ti_s,np.arange(14401))
    for t in range(14400):
        a=bounds[t]; b=bounds[t+1]
        if b-a>=80:
            v2=rr_s[a:b]; v2=v2[~np.isnan(v2)]
            if len(v2)>=60: med[t]=np.median(v2); cnt[t]=len(v2)
    med=med.reshape(120,120); roi=(cnt.reshape(120,120)>0)
    print('=== ref',rid,'frame',r['frame'])
    # cross tab per player class x buckets
    for p in range(1,9):
        lo=vv&0x7fff; hi=(vv>>16)&0x7fff
        c=np.zeros((120,120),np.int8); c[(hi&(1<<p))!=0]=1; c[(lo&(1<<p))!=0]=2
        line=[]
        for cl in [0,1,2]:
            m=(c==cl)&roi&~np.isnan(med); vals=med[m]
            line.append(f"c{cl}: n={len(vals)} dim={float((vals<0.85).mean()):.2f} black={float((vals<0.25).mean()):.2f} med={float(np.median(vals)):.2f}" if len(vals) else f"c{cl}:n=0")
        print(' p%d '%p,' | '.join(line))
    # list very dark tiles (med<0.25) with union/p1 classes
    ys,xs=np.where((med<0.25)&roi)
    print(' black tiles(med<0.25):',len(ys))
    ucl=uc[ys,xs]; pcl=pc[ys,xs]
    import collections
    print('  union class counts:',collections.Counter(ucl.tolist()),' p1 class counts:',collections.Counter(pcl.tolist()))
    print('  coords:',sorted(zip(xs.tolist(),ys.tolist()))[:80])
    ys,xs=np.where((med>=0.25)&(med<0.85)&roi)
    print(' dim tiles(.25-.85):',len(ys),' union cls:',collections.Counter(uc[ys,xs].tolist()),' p1 cls:',collections.Counter(pc[ys,xs].tolist()))
