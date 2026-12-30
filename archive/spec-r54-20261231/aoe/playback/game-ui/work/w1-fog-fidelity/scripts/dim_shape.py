import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def dil(m,k):
    out=m.copy()
    for _ in range(k):
        p=np.pad(out,1); out=p[1:-1,1:-1]|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:]|p[:-2,:-2]|p[:-2,2:]|p[2:,:-2]|p[2:,2:]
    return out
for rid in [1,4,9,11,14,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0
    if rid==18: e0=((hi&2)==0); c1=((hi&2)!=0)&((lo&2)==0)
    else: e0=~(ue|uv); c1=ue&~uv
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    print(f'=== ref{rid} in-ROI union-c1-tile count: ', end='')
    for off in [0.0,1.0]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        print(f'c1tiles@off{off}={len(np.unique(ty2[ing&c1[ty2,tx2]]*120+tx2[ing&c1[ty2,tx2]]))} c0tiles={len(np.unique(ty2[ing&e0[ty2,tx2]]*120+tx2[ing&e0[ty2,tx2]]))}', end='; ')
    print()
    obs=valid&ing
    for th in [0.85,0.70,0.60,0.50]:
        dim=(ratio<th)&obs
        row=[]
        for off,extra in [(0.0,0),(1.0,0),(0.0,1),(1.0,1)]:
            tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off+extra).astype(int); ing2=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
            m=ing2&c1[ty2,tx2]
            a=(m&dim&obs).sum(); b=(m&obs).sum()+dim.sum()-a
            row.append(f'off{off:+.0f}{"+dil" if extra else ""}: IoU={a/max(1,b):.3f}')
        print(f'  th<{th}: n={int(dim.sum())//1000}k  '+' | '.join(row))
