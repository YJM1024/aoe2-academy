import json, sys
from pathlib import Path
import numpy as np
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
rc=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
out={}
for r in rc:
    f=r['frame']; g=np.asarray(scene.visibility_at(f),dtype=np.uint32).reshape(120,120)
    v=g
    lo=v&0x7fff; hi=(v>>16)&0x7fff
    # activity per bit 0..14
    bits=[]
    for k in range(15):
        lv=int(((lo>>k)&1).sum()); hv=int(((hi>>k)&1).sum())
        bits.append((lv,hv))
    rec={'frame':f,'camera':r['camera'],'bits':bits,
         'players':{}}
    for k in range(1,9):
        m=1<<k
        vv=((lo&m)!=0); ee=((hi&m)!=0)
        rec['players'][str(k)]={'vis':int(vv.sum()),'exp':int(ee.sum())}
    # union over players 1..8
    vis_u=((lo&0x1fe)!=0); exp_u=((hi&0x1fe)!=0)
    rec['union']={'vis':int(vis_u.sum()),'exp':int(exp_u.sum())}
    out[str(r['id'])]=rec
    print(r['id'],f,'union vis/exp',int(vis_u.sum()),int(exp_u.sum()),'P1',rec['players']['1'],'bits[0]',bits[0],'bits15..',bits[13:])
json.dump(out,open(ROOT/'playback/game-ui/work/w1-fog-fidelity/analysis/perplayer_stats.json','w'),indent=1)
