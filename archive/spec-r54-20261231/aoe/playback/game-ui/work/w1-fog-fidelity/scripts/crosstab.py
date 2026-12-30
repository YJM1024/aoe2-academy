import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
names='012'
for rid in [1,4,9,11,14,17,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V+1.0).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    U_=uc[ty2,tx2]; P_=pc[ty2,tx2]
    print('=== ref',rid,'(off +1.0)')
    for a in [0,1,2]:
        row=[]
        for b in [0,1,2]:
            m=ing&(U_==a)&(P_==b)
            if m.sum()<300: row.append(f"u{a}p{b}: -"); continue
            row.append(f"u{a}p{b}: n={int(m.sum())//1000}k med={float(np.median(L[m])):.0f} p25={float(np.percentile(L[m],25)):.0f} p75={float(np.percentile(L[m],75)):.0f} dark={float((L[m]<35).mean()):.2f}")
        print('  '+' | '.join(row))
