#!/usr/bin/env python3
"""R50: baseline (r45/ab default c377afee) per-frame world/full luma SSIM for comparison with offline bounds."""
import json, sys, os, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
sys.path.insert(0,G+'verification/pixel-baseline')
import measure_ssim as M
refs=sorted([r for r in os.listdir(G+'playback/reference/game') if r[0].isdigit()])[:18]
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
ww=[]; ff=[]
for i in range(18):
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    lr=luma(R); lc=luma(C)
    ws=float(M.mean_ssim_luma(lr[100:940,340:1530],lc[100:940,340:1530])); fs=float(M.mean_ssim_luma(lr,lc))
    ww.append(round(ws,6)); ff.append(round(fs,6))
out={'world_mean':round(float(np.mean(ww)),6),'full_mean':round(float(np.mean(ff)),6),'perframe_world':ww,'perframe_full':ff}
print(out['world_mean'],out['full_mean']); print(ww)
json.dump(out,open(G+'playback/game-ui/work/r50/world-fogpause/results/baseline_perframe.json','w'),indent=1)
