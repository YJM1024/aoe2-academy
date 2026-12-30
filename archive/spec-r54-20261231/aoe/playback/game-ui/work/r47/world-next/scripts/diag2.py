#!/usr/bin/env python3
# R47-world-next diag2: 颜色空间/纹理能量/分块 SSIM 定位（只读，结果写入 results/diag2.json，并出 shots/ 对照图）。
import json, os, sys
import numpy as np
from PIL import Image
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
REF = ROOT + '/playback/reference/game/'
CAND = ROOT + '/playback/game-ui/work/r45/ab/shots/cand/'
refs = ['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
sys.path.insert(0, ROOT + '/verification/pixel-baseline')
import measure_ssim as M
X0,Y0,X1,Y1 = 340,100,1530,940
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def hsv_sat(a):
    mx=a.max(-1); mn=a.min(-1)
    return np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
def grad(a):
    gy=np.abs(np.diff(a,axis=0)).mean(0); gx=np.abs(np.diff(a,axis=1)).mean(1)
    return float((gx.mean()+gy.mean())/2)
out={'roi':[X0,Y0,X1,Y1],'frames':[]}
for i in range(18):
    r=np.asarray(Image.open(REF+refs[i]).convert('RGB'),dtype=np.float64)
    c=np.asarray(Image.open(CAND+'cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    rr,cc=r[Y0:Y1,X0:X1],c[Y0:Y1,X0:X1]
    lr,lc=luma(rr),luma(cc)
    s=M.ssim_map_luma(lr,lc)
    # 8x8 blocks within ROI
    H,Wd=lr.shape; bh,bw=H//8,Wd//8
    blocks=[]
    for by in range(8):
        for bx in range(8):
            sl=(slice(by*bh,(by+1)*bh),slice(bx*bw,(bx+1)*bw))
            blocks.append({'by':by,'bx':bx,'ssim':float(s[sl].mean()),'dluma':float((lc[sl]-lr[sl]).mean())})
    blocks.sort(key=lambda b:b['ssim'])
    rec={'frame':i+1,'sat_ref':float(hsv_sat(rr).mean()),'sat_cand':float(hsv_sat(cc).mean()),
         'grad_ref':grad(lr),'grad_cand':grad(lc),
         'mean_ssim':float(s.mean()),
         'worst_blocks':blocks[:6], 'best_blocks':blocks[-3:]}
    out['frames'].append(rec)
json.dump(out,open(W+'/results/diag2.json','w'),indent=1)
a=out['frames']
print('sat ref %.3f cand %.3f'%(np.mean([f['sat_ref'] for f in a]),np.mean([f['sat_cand'] for f in a])))
print('grad ref %.2f cand %.2f'%(np.mean([f['grad_ref'] for f in a]),np.mean([f['grad_cand'] for f in a])))
print('worst blocks f1:',[(b['by'],b['bx'],round(b['ssim'],3),round(b['dluma'],1)) for b in a[0]['worst_blocks']])
print('worst blocks f18:',[(b['by'],b['bx'],round(b['ssim'],3),round(b['dluma'],1)) for b in a[17]['worst_blocks']])
print('best blocks f18:',[(b['by'],b['bx'],round(b['ssim'],3),round(b['dluma'],1)) for b in a[17]['best_blocks']])
