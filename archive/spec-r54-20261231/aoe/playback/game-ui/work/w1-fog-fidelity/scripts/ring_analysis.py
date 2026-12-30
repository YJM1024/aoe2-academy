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
for rid,which in [(18,'p1c0'),(1,'uc1'),(11,'uc1'),(9,'uc0'),(9,'uc1')]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25; ratio=np.where(valid,L/np.maximum(B,1),np.nan)
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+1.0).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    if which=='p1c0': core=pc==0
    elif which=='uc1': core=uc==1
    elif which=='uc0': core=uc==0
    print('=== ref',rid,which,'core tiles',int(core.sum()))
    prev=np.zeros_like(core); rings=[]
    cur=core
    for k in range(0,7):
        if k==0: ring=core
        else: ring=cur&~prev
        m=ing&valid&ring[ty2,tx2]
        v_=ratio[m]; l_=L[m]
        if len(v_)>500:
            print(f"  ring{k} n={len(v_)} ratio med={np.nanmedian(v_):.2f} p25={np.nanpercentile(v_,25):.2f} p75={np.nanpercentile(v_,75):.2f} dim<.85={np.nanmean(v_<.85):.2f} | luma med={np.median(l_):.0f}")
        prev=cur; cur=dil(core,k+1); cur_=None
        if k==6: break
