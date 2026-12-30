#!/usr/bin/env python3
"""ref18 SSIM breakdown by visibility class (P1 vs union fields, native off0 mapping)."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
sys.path.insert(0,str(ROOT/'playback/scene/scripts')); from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
cam=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))
rc=cam['references']; g=cam['groups'][rc[17]['camera']]; u,v,s=g['u'],g['v'],g['s']; frame=rc[17]['frame']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]
U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
vv=np.asarray(scene.visibility_at(frame),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
ue=(hi&0x1fe)!=0; uv=(lo&0x1fe)!=0; p1e=(hi&2)!=0; p1v=(lo&2)!=0
cls_union=np.where(ing, np.where(uv[ty2,tx2],2,np.where(ue[ty2,tx2],1,0)), -1)
cls_p1=np.where(ing, np.where(p1v[ty2,tx2],2,np.where(p1e[ty2,tx2],1,0)), -1)
R=ms.rgb_to_luma(ms.load_rgb_1920x1080(str(ROOT/'playback/reference'/rc[17]['path'])))
print('ref18 frame',frame,'ROI', (x0,y0,x1,y1))
for path in sys.argv[1:]:
    C=ms.rgb_to_luma(ms.load_rgb_1920x1080(path)); m=ms.ssim_map_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1]); full=ms.mean_ssim_luma(R,C)
    print(f'\n== {Path(path).name}: world ROI mean {float(m.mean()):.6f}  full {full:.6f}')
    for nm,cls in [('union',cls_union),('p1',cls_p1)]:
        parts=[]
        for c in [-1,0,1,2]:
            k=cls==c; n=int(k.sum()); parts.append('%s n=%d (%.1f%%) ssim=%.3f' % (["OOG","c0","c1","c2"][c+1], n, 100.0*n/cls.size, (float(m[k].mean()) if n else float("nan"))))
        print(' ',nm,' | '.join(parts))
