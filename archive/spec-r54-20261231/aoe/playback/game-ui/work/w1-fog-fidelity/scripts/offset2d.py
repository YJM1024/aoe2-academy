import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def iou(pred,obs,valid):
    a=(pred&obs&valid).sum(); b=(pred&valid).sum()+(obs&valid).sum()-a; return a/max(1,b)
for rid in [1,9,11,14,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0
    if rid==18: c0=((hi&2)==0); c1=((hi&2)!=0)&((lo&2)==0); obs_dark=ratio<.20; obs_dim=ratio<.70
    else: c0=~(ue|uv); c1=ue&~uv; obs_dark=ratio<.20; obs_dim=ratio<.70
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    res=[]
    for ox in np.arange(-1.5,1.51,.25):
        for oy in np.arange(-1.5,1.51,.25):
            tx=np.floor(U/2-V+ox).astype(int); ty=np.floor(U/2+V+oy).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
            m0=ing&c0[ty2,tx2]; m1=ing&c1[ty2,tx2]
            sm=0
            if m0.sum()>2000: sm+=iou(m0,obs_dark,valid&ing)
            if m1.sum()>2000: sm+=iou(m1,obs_dim,valid&ing)
            res.append((sm,ox,oy,iou(m0,obs_dark,valid&ing) if m0.sum()>2000 else 0,iou(m1,obs_dim,valid&ing) if m1.sum()>2000 else 0))
    res.sort(reverse=True)
    print(f'ref{rid:02d} top6:', ' | '.join(f'(ox={ox:+.2f},oy={oy:+.2f}) score={sc:.3f} darkIoU={a:.3f} dimIoU={b:.3f}' for sc,ox,oy,a,b in res[:6]))
