import json, numpy as np
from PIL import Image
from pathlib import Path
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); SHOTS=Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/merge2/shots/cand')
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
bands=[(100,200),(200,300),(300,400),(400,500),(500,600),(600,700),(700,800),(800,940)]
acc={b:[] for b in bands}; accL={b:[] for b in bands}
for i,r in enumerate(refs):
    hid=f'hd-{i+1:02d}'
    A=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float64)
    B=np.asarray(Image.open(SHOTS/f'cand-{hid}.png').convert('RGB'),dtype=np.float64)
    for (y0,y1) in bands:
        d=(A[y0:y1,340:1530]-B[y0:y1,340:1530])
        acc[(y0,y1)].append(d.mean(axis=(0,1)))
        accL[(y0,y1)].append((0.2126*d[...,0]+0.7152*d[...,1]+0.0722*d[...,2]).mean())
print('y band   ref-ours RGB(luma)')
for b in bands:
    m=np.mean(acc[b],axis=0); print(b, np.round(m,1), round(float(np.mean(accL[b])),1))
