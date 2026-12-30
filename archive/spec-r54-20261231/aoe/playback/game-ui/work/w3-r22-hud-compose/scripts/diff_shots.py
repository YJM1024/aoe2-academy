#!/usr/bin/env python3
import sys, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
W19 = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w3-r19-hud')
def load(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
def diff(a,b):
    d = np.abs(a-b).max(axis=2)
    ys,xs = np.nonzero(d>0)
    if len(xs)==0: return dict(changed=0, bbox=None, maxd=0)
    return dict(changed=int(len(xs)), bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1], maxd=int(d.max()))
if __name__=='__main__':
    a_tag, b_tag = sys.argv[1], sys.argv[2]
    for i in range(1,19):
        pa = W19/f'shots/{a_tag}/{a_tag}-hd-{i:02d}.png'
        pb = W19/f'shots/{b_tag}/{b_tag}-hd-{i:02d}.png'
        A,B = load(pa), load(pb)
        d = diff(A,B)
        print(f'hd-{i:02d} changed={d["changed"]:7d} bbox={d["bbox"]} maxd={d["maxd"]}')
