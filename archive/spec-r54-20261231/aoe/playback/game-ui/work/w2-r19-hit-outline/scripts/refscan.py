#!/usr/bin/env python3
"""Exact-color overlay scan across all 20 reference images (numpy/PIL only).
Outputs per-ref counts and bboxes for candidate flat highlight colors."""
import sys, glob, os, json
from PIL import Image
import numpy as np
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
REFDIR=os.path.join(ROOT,'playback/reference/game')
COLORS={'red':(224,4,0),'blue':(17,11,217),'orange_a':(224,146,0),'orange_b':(224,134,0),'warmwhite':(224,221,217),'green_a':(0,224,0),'green_b':(8,158,10),'pink':(224,0,224)}
def bbox(m):
    ys,xs=np.where(m)
    if len(xs)==0: return None
    return (int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
if __name__=='__main__':
    out={}
    for p in sorted(glob.glob(os.path.join(REFDIR,'*.png'))):
        name=os.path.basename(p)[:2]
        a=np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
        rec={}
        for k,c in COLORS.items():
            m=(a[...,0]==c[0])&(a[...,1]==c[1])&(a[...,2]==c[2])
            n=int(m.sum())
            if n: rec[k]={'n':n,'bbox':bbox(m)}
        out[name]=rec
        print(name, {k:(v['n'],v['bbox']) for k,v in rec.items()})
    json.dump(out,open(os.path.join(ROOT,'playback/game-ui/work/w2-r19-hit-outline/analysis/refscan_colors.json'),'w'),indent=1)
