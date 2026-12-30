#!/usr/bin/env python3
"""Template-match the unexplained red drop glyph in the reference score-table row against original materials."""
import numpy as np, json
from PIL import Image
from pathlib import Path
R=Path('/Users/yangjunmin/dsh-workspaces/aoe'); W=R/'playback/game-ui/work/w3-r19-hud'
ref=np.asarray(Image.open(R/'playback/reference/game/01-opening-hud-world072s.png').convert('RGB'),dtype=np.float32)
# candidate drop in ref row1: approx (319,929)-(336,950)
T=ref[929:951,319:337]; print('template',T.shape,'mean colour',T.reshape(-1,3).mean(0),'min',T.reshape(-1,3).min(0),'max',T.reshape(-1,3).max(0))
tg=T.mean(2); tg=(tg-tg.mean())/(tg.std()+1e-6); tn=tg.size
def search(path):
    im=Image.open(path).convert('RGBA'); best=(-9,None,None)
    for size in range(12,30):
        s=size/ max(im.size)
        w=max(4,int(round(im.width*s))); h=max(4,int(round(im.height*s)))
        a=np.asarray(im.resize((w,h),Image.LANCZOS),dtype=np.float32)
        if w>40 or h>40: continue
        g=(a[...,:3]*a[...,3:4]+200*(1-a[...,3:4])).mean(2)
        g=(g-g.mean())/(g.std()+1e-6)
        if g.shape[0]>tg.shape[0] or g.shape[1]>tg.shape[1]: continue
        # slide over template
        for dy in range(tg.shape[0]-g.shape[0]+1):
            for dx in range(tg.shape[1]-g.shape[1]+1):
                c=(tg[dy:dy+h,dx:dx+w]*g).mean()
                if c>best[0]: best=(float(c),size,(dx,dy,w,h))
    return best
res=[]
mats=R/'playback/ui/extracted/materials'
for p in sorted(mats.glob('*.png')):
    b=search(p); res.append((b[0],p.name,b[1],b[2]))
res.sort(reverse=True); print('best materials:'); [print(f'{c:.3f} {n} scaleSize={s} offset={o}') for c,n,s,o in res[:8]]
res2=[]
for sub in ['', 'civ', 'stats', 'uniticons', 'objects']:
    for p in sorted((R/'playback/game-ui/data/ui-afri'/sub).glob('*.png')):
        b=search(p); res2.append((b[0],p.name,b[1],b[2]))
res2.sort(reverse=True); print('best ui-afri:'); [print(f'{c:.3f} {n} scaleSize={s} offset={o}') for c,n,s,o in res2[:8]]
