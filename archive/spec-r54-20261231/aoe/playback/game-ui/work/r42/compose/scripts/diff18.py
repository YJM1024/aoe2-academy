#!/usr/bin/env python3
import sys, json
from PIL import Image
import numpy as np
out={'schema':'r41-color-terrain/pixdiff/1','frames':[]}
for i in range(1,19):
    a=Image.open(f'shots/base/base-hd-{i:02d}.png').convert('RGB'); b=Image.open(f'shots/cand/cand-hd-{i:02d}.png').convert('RGB')
    A=np.asarray(a).astype(np.int16); B=np.asarray(b).astype(np.int16)
    d=np.abs(A-B).max(axis=2)
    ys,xs=np.nonzero(d)
    rec={'id':f'hd-{i:02d}','size':list(a.size),'diffPixels':int(len(xs)),'diffPct':round(100*len(xs)/d.size,4),'maxAbs':int(d.max()),
         'meanAbsDiff':round(float(np.abs(A-B).mean()),4)}
    if len(xs):
        rec['bbox']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
        # rows split: count above 700 (HUD bottom band), columns
        rec['above700']=int((ys<700).sum()); rec['rows700_plus']=int((ys>=700).sum())
        # coarse 4x3 grid counts
        rec['grid']=[int(((ys>=r*270)&(ys<(r+1)*270)).sum()) for r in range(4)]
    out['frames'].append(rec)
    # save amplified diff image for first 3 changed frames
print(json.dumps(out,indent=1))
json.dump(out,open('results/pixdiff18.json','w'),indent=1)
