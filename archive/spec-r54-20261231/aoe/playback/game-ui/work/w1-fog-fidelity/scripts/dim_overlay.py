import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def overlay(rid):
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0; c1=ue&~uv
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    out=np.zeros((840,1190,3),np.float32)
    # heat: dim ratio <1 -> green tint intensity, bright-> red? 
    t=np.clip((1.0-np.clip(ratio,0,1.2))/0.6,0,1)
    out[...,1]=t*180; out[...,0]=100+t*100; out[...,2]=40
    for off,col in [(0.0,(255,0,0)),(1.0,(0,160,255))]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        m=ing&c1[ty2,tx2]
        # outline: m & ~eroded m
        e=np.zeros_like(m); e[1:-1,1:-1]=m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:]&m[1:-1,1:-1]
        edge=m&~e
        out[edge]=col
    Image.fromarray(out.astype(np.uint8)).resize((595,420)).save(ROOT/f'playback/game-ui/work/w1-fog-fidelity/analysis/dimoverlay-{rid:02d}.png')
    # also ref image downscaled
    Image.fromarray(ref.astype(np.uint8)).resize((595,420)).save(ROOT/f'playback/game-ui/work/w1-fog-fidelity/analysis/refroi-{rid:02d}.png')
for rid in [1,11,14]: overlay(rid)
