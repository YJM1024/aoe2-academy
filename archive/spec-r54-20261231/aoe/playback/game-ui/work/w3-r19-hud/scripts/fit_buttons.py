#!/usr/bin/env python3
"""Fit original RecordedGame button art (40x40 opaque) into reference transport slots: search asset variant x scale x offset."""
import numpy as np, glob, sys
from PIL import Image
from pathlib import Path
R=Path('/Users/yangjunmin/dsh-workspaces/aoe'); MAT=R/'playback/ui/extracted/materials'
frame=sys.argv[1] if len(sys.argv)>1 else '01'
ref=np.asarray(Image.open(R/f'playback/reference/game/{frame}-opening-hud-world072s.png').convert('RGB'),dtype=np.float32) if False else None
REFMAP={'01':'01-opening-hud-world072s.png','09':'09-opening-hud-world072s.png','18':'18-selected-barracks.png'}
ref=np.asarray(Image.open(R/'playback/reference/game'/REFMAP[frame]).convert('RGB'),dtype=np.float32)
files=sorted(glob.glob(str(MAT/'RecordedGame*.png')))
names=[Path(f).stem for f in files]
arts={}
for f in files: arts[Path(f).stem]=np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)
def scaled(name,s):
    a=arts[name]
    if abs(s-1)<1e-6: return a
    im=Image.fromarray(a.astype(np.uint8)).resize((int(round(40*s)),int(round(40*s))),Image.BICUBIC)
    return np.asarray(im,dtype=np.float32)
slots=[('top',174.5,981),('top',212.5,981)]+[('bot',22.5+38*i,1019) for i in range(6)]
for row,x0,y0 in slots:
    x0=round(x0); res=[]
    for nm in names:
        for s in [0.8,0.825,0.85,0.875,0.9,0.925,0.95,0.975,1.0]:
            a=scaled(nm,s); h,w=a.shape[:2]
            for dy in range(-10,11):
                for dx in range(-10,11):
                    x=x0+dx; y=y0+dy
                    if x<0 or y<0 or x+w>1920 or y+h>1080: continue
                    r=ref[y:y+h,x:x+w]
                    mae=float(np.abs(r-a).mean())
                    res.append((mae,nm,s,x,y))
    res.sort()
    print(f'== {row} slot nominal ({x0},{y0}) best 5:')
    seen=set(); k=0
    for mae,nm,s,x,y in res:
        if (nm,x,y) in seen: continue
        seen.add((nm,x,y)); print(f'  MAE {mae:6.2f}  {nm:46s} s={s:.3f} at ({x},{y})'); k+=1
        if k>=5: break
