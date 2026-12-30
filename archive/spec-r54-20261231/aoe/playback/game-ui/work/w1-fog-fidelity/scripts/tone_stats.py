import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def core(m):
    # shrink by 6 px to stay off edges
    e=m.copy()
    for _ in range(6):
        p=np.pad(e,1); e=p[1:-1,1:-1]&p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]
    return e
for rid in [1,4,9,10,11,14,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    valid=(base@W)>25
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0
    if rid==18: c0=((hi&2)==0); c1=((hi&2)!=0)&((lo&2)==0)
    else: c0=~(ue|uv); c1=ue&~uv; c0=c0&ing if False else c0
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    for nm,cls in [('c0',c0),('c1',c1)]:
        m=core(ing&cls[ty2,tx2]&valid)
        n=int(m.sum())
        if n<500: print(f'ref{rid:02d} {nm}: n={n} (too few)'); continue
        rat=(ref[m]/np.maximum(base[m],1)); med=np.median(rat,axis=0); mean=ref[m].mean(0)/np.maximum(base[m].mean(0),1)
        Lr=(ref[m]@W); Lb=(base[m]@W); lm=np.median(Lr/np.maximum(Lb,1))
        print(f'ref{rid:02d} {nm}: n={n} median ratio RGB=({med[0]:.3f},{med[1]:.3f},{med[2]:.3f}) luma={lm:.3f} | mean ref=({ref[m,0].mean():.1f},{ref[m,1].mean():.1f},{ref[m,2].mean():.1f}) base=({base[m,0].mean():.1f},{base[m,1].mean():.1f},{base[m,2].mean():.1f})')
