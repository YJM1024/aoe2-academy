import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
yy,xx=np.mgrid[100:940,340:1530]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
for rid in [1,4,9,11,14,17,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[100:940,340:1530]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[100:940,340:1530]
    L=ref@W; B=base@W; valid=B>25
    ratio=np.where(valid,L/np.maximum(B,1),np.nan)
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
            m=ing&valid&(U_==a)&(P_==b); v_=ratio[m]
            if len(v_)<500: row.append(f"u{a}p{b}:-"); continue
            row.append(f"u{a}p{b}: n={len(v_)//1000}k ratio med={float(np.nanmedian(v_)):.2f} p25={float(np.nanpercentile(v_,25)):.2f} p75={float(np.nanpercentile(v_,75)):.2f} dim<.85={float((v_<.85).mean()):.2f}")
        print('  '+' | '.join(row))
