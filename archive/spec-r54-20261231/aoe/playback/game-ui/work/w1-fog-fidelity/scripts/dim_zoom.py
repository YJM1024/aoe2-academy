import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
W=np.array([0.299,0.587,0.114],dtype=np.float32)
def zoom(rid,x0,x1,y0,y1,name,scale=2):
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    L=ref[y0:y1,x0:x1]@W; B=base[y0:y1,x0:x1]@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0; c1=ue&~uv
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    heat=np.zeros((y1-y0,x1-x0,3),np.float32); t=np.clip((0.95-np.clip(ratio,0,1.2))/0.35,0,1); heat[...,1]=t*200; heat[...,0]=t*120+20; heat[...,2]=30
    for off,col in [(0.0,(255,40,40)),(1.0,(40,160,255))]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        m=ing&c1[ty2,tx2]
        e=np.zeros_like(m); e[1:-1,1:-1]=m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:]&m[1:-1,1:-1]
        heat[m&~e]=col
    a=ref[y0:y1,x0:x1]; b=heat
    strip=np.concatenate([a,b],axis=1).astype(np.uint8)
    im=Image.fromarray(strip); im=im.resize((im.width*scale//2, im.height*scale//2))
    im.save(ROOT/f'playback/game-ui/work/w1-fog-fidelity/analysis/{name}.png')
zoom(11,640,1260,170,470,'zoom11-dimcmp')
zoom(1,340,1530,100,940,'zoom01-dimcmp',1)
