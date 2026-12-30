import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
for rid in [9,11,14,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    Lr=ref@W; Lb=base@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    print('=== ref',rid)
    for off in [-1.5,-1.25,-1.0,-0.75,-0.5,-0.25,0,0.25,0.5,0.75,1.0,1.25,1.5,1.75,2.0,2.25]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
        valid=ing&(Lb>25); ratio=np.where(valid, Lr/np.maximum(Lb,1), np.nan)
        c=pc[ty.clip(0,119),tx.clip(0,119)]; uc_=uc[ty.clip(0,119),tx.clip(0,119)]
        dark=valid&(ratio<0.25); dim=valid&(ratio>=0.25)&(ratio<0.85)
        if rid in (9,18):
            pred=ing&(c==0); tp=(pred&dark).sum(); iou=tp/max(1,(pred|dark).sum()); rec=tp/max(1,dark.sum()); prec=tp/max(1,pred.sum())
            print(f' off {off:+.2f}  p1c0-vs-dark: iou={iou:.3f} recall={rec:.3f} prec={prec:.3f} | unionc0 iou={ (lambda p: ((p&dark).sum()/max(1,(p|dark).sum())))(ing&(uc_==0)):.3f}')
        else:
            pred=ing&(uc_==1); tp=(pred&dim).sum(); iou=tp/max(1,(pred|dim).sum()); rec=tp/max(1,dim.sum()); prec=tp/max(1,pred.sum())
            print(f' off {off:+.2f} unionc1-vs-dim: iou={iou:.3f} recall={rec:.3f} prec={prec:.3f}')
