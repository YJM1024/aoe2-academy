#!/usr/bin/env python3
"""Offline geometry fit for original Minimap* assets over the R12 default shot (hint only; live verified later)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe')
MAT=ROOT/'playback/ui/extracted/materials'
refs={r['id']:r['path'] for r in json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]}
fid='09'
ref=np.asarray(Image.open(ROOT/'playback/reference'/refs[fid]).convert('RGB')).astype(np.float32)
base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w5-r12-hud-regression/shots/live18/default-hd-{fid}.png').convert('RGB')).astype(np.float32)

def fit(asset, region, sizes, opacities=(1.0,), starts=None):
    x0,y0,x1,y1=region
    asset_img=Image.open(MAT/asset).convert('RGBA')
    best=None
    for s in sizes:
        t=np.asarray(asset_img.resize((s,s),Image.LANCZOS)).astype(np.float32)
        rgb=t[...,:3]; a=(t[...,3:4]/255.0)
        for op in opacities:
            aa=a*op
            for y in range(y0,y1-s+1):
                for x in range(x0,x1-s+1):
                    bg=base[y:y+s,x:x+s]
                    comp=bg*(1-aa)+rgb*aa
                    d=np.abs(comp-ref[y:y+s,x:x+s]).mean()
                    if best is None or d<best[0]: best=(float(d),s,x,y,op)
    return best

for nm,asset,reg in [
    ('TL','MinimapFlareDisabled.png',(1558,912,1610,964)),
    ('TR','MinimapPlayerStatsNormal.png',(1852,912,1904,964)),
    ('BR','MinimapFilterAllNormal.png',(1852,1006,1904,1058)),
]:
    b=fit(asset,reg,range(30,41),(0.92,1.0))
    print(nm,asset,'mae=%.3f size=%d at=(%d,%d) opacity=%.2f'%b)
