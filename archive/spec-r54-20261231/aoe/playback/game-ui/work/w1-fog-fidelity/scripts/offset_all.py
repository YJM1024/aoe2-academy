import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
offs=[-1.0,-0.5,0.0,0.5,0.75,1.0,1.25,1.5,2.0]
def iou(pred,obs,valid): 
    a=(pred&obs&valid).sum(); b=(pred&valid).sum()+(obs&valid).sum()-a
    return a/max(1,b)
for rid in range(1,19):
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    dark=ratio<0.25; dim=(ratio>=0.25)&(ratio<0.85)
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    union_e=(hi&0x1fe)!=0; union_v=(lo&0x1fe)!=0
    p1_e=(hi&2)!=0; p1_v=(lo&2)!=0
    if rid==18: e1=p1_e; e0=~p1_e; v0=~p1_v
    else: e1=union_e&~union_v; e0=~(union_e|union_v); v0=~union_v
    row=[]
    for off in offs:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        predD=ing&e0[ty2,tx2]; predDim=ing&e1[ty2,tx2]
        row.append(f"{off:+.2f}:D{iou(predD,dark,valid&ing):.3f}/m{iou(predDim,dim,valid&ing):.3f}")
    print(f"ref{rid:02d} "+' '.join(row))
