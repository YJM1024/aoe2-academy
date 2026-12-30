import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
W=np.array([0.299,0.587,0.114],dtype=np.float32)
def dil(m,k):
    out=m.copy()
    for _ in range(k):
        p=np.pad(out,1); out=p[1:-1,1:-1]|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:]|p[:-2,:-2]|p[:-2,2:]|p[2:,:-2]|p[2:,2:]
    return out
def run(rid,x0,x1,y0,y1,name):
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    L=ref[y0:y1,x0:x1]@W; B=base[y0:y1,x0:x1]@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),1.0)
    # smooth ratio to suppress sprite noise
    r_=np.clip(ratio,0,1.3).astype(np.float32); k_=np.array([1,4,6,4,1],dtype=np.float32)/16
    for ax in (0,1):
        pad=[(0,0)]*r_.ndim; pad[ax]=(2,2); rp=np.pad(r_,pad,mode='edge')
        if ax==0: r_=sum(k_[i]*rp[i:i+r_.shape[0]] for i in range(5))
        else: r_=sum(k_[i]*rp[:,i:i+r_.shape[1]] for i in range(5))
    ratio_s=r_
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0; c1=ue&~uv
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    heat=np.zeros((y1-y0,x1-x0,3),np.float32); t=np.clip((0.93-ratio_s)/0.28,0,1); heat[...,0]=40+t*200; heat[...,1]=t*220; heat[...,2]=40
    for off,col in [(0.0,(255,255,255)),(1.0,(0,120,255))]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int)
        ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        m=ing&c1[ty2,tx2]
        e=np.zeros_like(m); e[1:-1,1:-1]=m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:]&m[1:-1,1:-1]
        heat[m&~e]=col
    im=Image.fromarray(np.concatenate([ref[y0:y1,x0:x1],heat],axis=0).astype(np.uint8))
    im.save(ROOT/f'playback/game-ui/work/w1-fog-fidelity/analysis/{name}.png')
run(11,600,1320,120,520,'diag11-dim')
run(18,150,1250,60,560,'diag18-dark')
