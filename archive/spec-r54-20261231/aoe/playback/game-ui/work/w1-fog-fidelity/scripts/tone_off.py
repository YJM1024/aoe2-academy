import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def core(m,k=6):
    e=m.copy()
    for _ in range(k):
        p=np.pad(e,1); e=p[1:-1,1:-1]&p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]
    return e
for rid in [1,4,6,8]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    valid=(base@W)>25
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0
    if rid==18: c0=((hi&2)==0); c1=((hi&2)!=0)&((lo&2)==0)
    else: c0=~(ue|uv); c1=ue&~uv
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    for off in [0.0,0.5,0.75,1.0,1.5]:
        tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+off).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
        out=[]
        for nm,cls in [('c0',c0),('c1',c1)]:
            m=core(ing&cls[ty2,tx2]&valid); n=int(m.sum())
            if n<500: out.append(f'{nm}: n={n}'); continue
            Lr=(ref[m]@W); Lb=(base[m]@W); lm=np.median(Lr/np.maximum(Lb,1)); 
            out.append(f'{nm}: n={n} luma_med={lm:.3f} meanref=({ref[m,0].mean():.0f},{ref[m,1].mean():.0f},{ref[m,2].mean():.0f}) meanbase=({base[m,0].mean():.0f},{base[m,1].mean():.0f},{base[m,2].mean():.0f})')
        print(f'ref{rid:02d} off={off:+.2f} '+' | '.join(out))
