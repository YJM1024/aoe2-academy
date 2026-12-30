#!/usr/bin/env python3
# R47-world-next：参考/候选亮度比随到视心距离的剖面（判断 f1-8 的变暗是径向渐变还是按可见度形状）。
import numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
yy,xx=np.mgrid[0:1080,0:1920]
rr=np.sqrt(((xx-960)/960)**2+((yy-540)/540)**2)   # 0 center .. 1 at edges
bins=np.linspace(0,1.45,16)
print('frame  ratio by radial bin (0=center .. up to edge):')
for i in (0,3,7,8,10,13,16,17):
    R=luma(np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64))
    C=luma(np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64))
    vals=[]
    for b0,b1 in zip(bins[:-1],bins[1:]):
        m=(rr>=b0)&(rr<b1)&(yy>=110)&(yy<930)&(xx>=350)&(xx<1520)
        vals.append('%.2f'%(R[m].mean()/C[m].mean()) if m.sum()>100 else '  - ')
    print('%2d'%(i+1), ' '.join(vals))
