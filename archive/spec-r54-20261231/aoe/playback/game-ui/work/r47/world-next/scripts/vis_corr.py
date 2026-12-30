#!/usr/bin/env python3
# R47-world-next: 检查参考图「更暗」区域是否与可见度网格类别相关（世界坐标→屏幕投影取点）。
import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
res={}
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
for i,sp in enumerate(specs):
    if i not in (0,8,17): continue
    u,v,s=sp['u'],sp['v'],sp['s']
    key='%02d'%(i+1)
    raw=zlib.decompress(base64.b64decode(g['policies']['union'][key]))
    pk=np.frombuffer(raw,dtype=np.uint8); grid=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): grid[j]=(int(pk[j>>2])>>((j&3)*2))&3
    grid=grid.reshape(120,120)
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    Lr,Lc=luma(R),luma(C)
    rows=[]
    for ty in range(0,120):
        for tx in range(0,120):
            # world -> screen: u=x+y, v=(y-x)/2 ; screen x = 960 + (uu-u)*48*s ; y = 540 + (vv-v)*48*s
            uu=tx+ty; vv=(ty-tx)/2
            sx=int(round(960+(uu-u)*48*s)); sy=int(round(540+(vv-v)*48*s))
            if not (350<=sx<1520 and 110<=sy<930): continue
            rows.append((grid[ty,tx], Lr[sy,sx], Lc[sy,sx]))
    a=np.array(rows)
    out={}
    for cls in (0,1,2):
        m=a[:,0]==cls
        if m.sum()<50: continue
        out[str(cls)]={'n':int(m.sum()),'ref_mean':float(a[m,1].mean()),'cand_mean':float(a[m,2].mean()),'diff_ref_minus_cand':float((a[m,1]-a[m,2]).mean())}
    res[key]=out
    print(key, out)
json.dump(res, open(G+'playback/game-ui/work/r47/world-next/results/vis_corr.json','w'), indent=1)
