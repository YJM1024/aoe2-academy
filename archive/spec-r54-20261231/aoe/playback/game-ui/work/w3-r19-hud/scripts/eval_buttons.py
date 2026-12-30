#!/usr/bin/env python3
"""Per-slot luma SSIM / MAE: reference vs a capture tag (default base vs r19a), averaged over frames."""
import sys, json, numpy as np
from PIL import Image
R='/Users/yangjunmin/dsh-workspaces/aoe'; W=R+'/playback/game-ui/work/w3-r19-hud/'
sys.path.insert(0,(R+'/verification/pixel-baseline'))
import measure_ssim as ms
facts=json.load(open(R+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
tags=sys.argv[1].split(',') if len(sys.argv)>1 else ['base','r19a']
slots=[('top-prev',172,979),('top-next',210,979),('b1',20,1017),('b2',58,1017),('b3',96,1017),('b4',134,1017),('b5',172,1017),('b6',210,1017)]
S=42
acc={t:{n:[] for n,_,_ in slots} for t in tags}
for ref in facts:
    i=ref['id']; A=np.asarray(Image.open(R+'/playback/reference/'+ref['path']).convert('RGB'),dtype=np.float32)
    for t in tags:
        B=np.asarray(Image.open(W+f'shots/{t}/{t}-hd-{i}.png').convert('RGB'),dtype=np.float32)
        for n,x,y in slots:
            a=ms.rgb_to_luma(A[y:y+S,x:x+S]); b=ms.rgb_to_luma(B[y:y+S,x:x+S])
            acc[t][n].append((float(ms.mean_ssim_luma(a,b)),float(np.abs(a-b).mean())))
print('slot       '+'   '.join(f'{t:>16s}' for t in tags))
for n,_,_ in slots:
    print(f'{n:9s}', '   '.join(f'{np.mean([v[0] for v in acc[t][n]]):.4f}/{np.mean([v[1] for v in acc[t][n]]):5.1f}' for t in tags))
for t in tags:
    print(t,'mean SSIM over slots', round(float(np.mean([np.mean([v[0] for v in acc[t][n]]) for n,_,_ in slots])),4),'mean MAE', round(float(np.mean([np.mean([v[1] for v in acc[t][n]]) for n,_,_ in slots])),2))
