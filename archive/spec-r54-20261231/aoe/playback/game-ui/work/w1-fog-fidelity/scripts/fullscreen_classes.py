import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[0:1080,0:1920]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
HUD=((yy<48)|(yy>930)|(xx<330)|((xx>1545)&(yy>680))|((xx>1550)&(yy>0))|((xx<330)&(yy<120)))
for rid in [9,11,14,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    L=ref@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    print('=== ref',rid)
    for off in [0,1.0]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
        tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        for name,mask in [('union',0x1fe),('p1',2),('p2',4),('p3',8)]:
            exp=(hi[ty2,tx2]&mask)!=0; vis=(lo[ty2,tx2]&mask)!=0
            cls=np.where(~ing,-1,np.where(vis,2,np.where(exp,1,0)))
            for cl in [0,1,2,-1]:
                m=(cls==cl)&~HUD
                if m.sum()<500: continue
                vals=L[m]; print(f"  off{off} {name} c{cl}: n={int(m.sum())} med={float(np.median(vals)):.1f} dark20={float((vals<20).mean()):.2f}")
