#!/usr/bin/env python3
"""R50: per-bit test — which bit of unifiedVisibleMap (lo=vis, hi=explored) best predicts reference-dark pixels?"""
import sys, numpy as np, json, os
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
sys.path.insert(0,G+'playback/scene/scripts')
from scene_reader import SceneLight
rc=json.loads(open(G+'playback/game-ui/data/reference-cameras.json').read())['references'][:18]
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=sorted([r for r in os.listdir(G+'playback/reference/game') if r[0].isdigit()])[:18]
scene=SceneLight(G+'playback/scene/samples/short-extra-fast')
out={}
chosen=sys.argv[1:] or [str(i) for i in range(1,19)]
for ci in chosen:
    i=int(ci)-1; r=rc[i]
    v=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120)
    lo=(v&0x7fff); hi=(v>>16)&0x7fff
    sp=specs[i]; u,vv_,s=sp['u'],sp['v'],sp['s']
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    H,W=R.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    uu=u+(xx-960)/(48*s); vvv=vv_+(yy-540)/(48*s)
    ty=(uu+2*vvv)/2; tx=(uu-2*vvv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2]); lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])
    dark=(lr/np.maximum(lc,1)<0.8)&valid
    roi=(slice(100,940),slice(340,1530))
    dk=dark[roi]
    row={}
    for b in range(15):
        bit=(v>>(b))&1  # lo bit b
        hb=(v>>(16+b))&1
        cls=np.full((H,W),-1,dtype=np.int8); cls[valid]=bit[iy[valid],ix[valid]]
        cc=cls[roi]
        c1=cc==1
        row[b]={'c1_frac':round(float(c1.mean()),3),'dark_in_c1':round(float(dk[c1].mean()),3) if c1.sum()>500 else None,
                'c1_share_of_dark':round(float((dk&c1).sum()/max(int(dk.sum()),1)),3)}
    # also 'minus any bit': explored-not-visible for the union
    out[ci]=row
    best=sorted(row.items(), key=lambda kv: -(kv[1]['dark_in_c1'] or 0))[:4]
    print(ci, r['frame'], 'best bits:', [(b,d['c1_frac'],d['dark_in_c1'],d['c1_share_of_dark']) for b,d in best])
json.dump(out,open(G+'playback/game-ui/work/r50/world-fogpause/results/bit_scan.json','w'),indent=1)
