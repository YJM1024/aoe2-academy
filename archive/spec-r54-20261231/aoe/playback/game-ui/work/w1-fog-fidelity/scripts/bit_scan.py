import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
OFF=1.0
for rid in [9,10,11,14,17,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),0)
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+OFF).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120)
    dark=(ratio<0.25)&ing&valid; dim=(ratio>=0.25)&(ratio<0.85)&ing&valid
    print(f'=== ref{rid} darkpx={int(dark.sum())} dimpx={int(dim.sum())}  bits set in or: {hex(int(vv.reshape(-1).max()))}')
    for k in list(range(0,15))+list(range(16,31)):
        c0=((vv>>k)&1)==0; c1=((vv>>k)&1)==1
        pred=c0[ty2,tx2]; predD=c1[ty2,tx2]
        inter=(pred&dark).sum(); iou=inter/ max(1,(pred&ing).sum()+dark.sum()-inter)
        interD=(predD&dim).sum(); iouD=interD/max(1,(predD&ing).sum()+dim.sum()-interD)
        if iou>.10 or iouD>.12:
            print(f'  bit{k:2d}: c0-vs-dark IoU={iou:.3f}  c1-vs-dim IoU={iouD:.3f}  set={int(((vv>>k)&1).sum())}')
