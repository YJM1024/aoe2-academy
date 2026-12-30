import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
MAT=ROOT/'playback/ui/extracted/materials'
refs={r['id']:r['path'] for r in json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]}
ICONS=[('MinimapFlareDisabled.png',34,1565,920,0.92),('MinimapPlayerStatsNormal.png',35,1860,920,1.0),('MinimapFilterAllNormal.png',34,1861,1015,1.0)]
def score(A,B,box):
    x0,y0,x1,y1=box; a=A[y0:y1,x0:x1]; b=B[y0:y1,x0:x1]
    ya=ms.rgb_to_luma(a); yb=ms.rgb_to_luma(b)
    return float(ms.mean_ssim_luma(ya,yb))
res={'minimap':[],'tl':[],'tr':[],'br':[]}
CB=[('minimap',(1500,894,1920,1080)),('tl',(1556,910,1610,964)),('tr',(1850,910,1904,964)),('br',(1850,1004,1904,1058))]
for i in refs:
    ref=np.asarray(Image.open(ROOT/'playback/reference'/refs[i]).convert('RGB')).astype(np.uint8)
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w5-r12-hud-regression/shots/live18/default-hd-{i}.png').convert('RGB')).astype(np.float32)
    comp=base.copy()
    for asset,s,x,y,op in ICONS:
        t=np.asarray(Image.open(MAT/asset).convert('RGBA').resize((s,s),Image.LANCZOS)).astype(np.float32)
        aa=(t[...,3:4]/255.0)*op
        comp[y:y+s,x:x+s]=comp[y:y+s,x:x+s]*(1-aa)+t[...,:3]*aa
    comp=np.clip(np.round(comp),0,255).astype(np.uint8); b0=np.clip(base,0,255).astype(np.uint8)
    for nm,box in CB:
        res[nm].append((i,score(ref,b0,box),score(ref,comp,box)))
for nm in res:
    b=np.mean([x[1] for x in res[nm]]); c=np.mean([x[2] for x in res[nm]])
    print(f'{nm:8s} offline base={b:.4f} +icons={c:.4f} d={c-b:+.4f}')
json.dump({k:[(a,b,c) for a,b,c in v] for k,v in res.items()},open(ROOT/'playback/game-ui/work/w3-hud-next/tmp/offline-estimate.json','w'),indent=1)
