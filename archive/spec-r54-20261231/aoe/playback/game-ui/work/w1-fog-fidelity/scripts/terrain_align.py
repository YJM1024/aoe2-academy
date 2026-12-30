import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe')
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]
W=np.array([0.299,0.587,0.114],dtype=np.float32)
def hp(im):
    # local contrast: luma minus 5x5 box blur
    a=np.asarray(im.convert('L'),dtype=np.float32)
    b=np.asarray(im.convert('L').filter(ImageFilter.BoxBlur(3)),dtype=np.float32)
    return a-b
for rid in [1,4,6,9,11,14,17,18]:
    i=rid-1; r=rc[i]
    ref=hp(Image.open(ROOT/'playback/reference'/r['path']).crop((360,120,1500,920)))
    base=hp(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').crop((360,120,1500,920)))
    H,Wd=ref.shape; best=[]
    for dy in range(-40,41,4):
        for dx in range(-40,41,4):
            a=ref[40:H-40,40:Wd-40]; b=base[40+dy:H-40+dy,40+dx:Wd-40+dx]
            c=float(np.corrcoef(a.ravel(),b.ravel())[0,1]); best.append((c,dx,dy))
    best.sort(reverse=True)
    print(f'ref{rid:02d} top5 (corr,dx,dy):', ' '.join(f'{c:.3f}@({dx},{dy})' for c,dx,dy in best[:5]))
