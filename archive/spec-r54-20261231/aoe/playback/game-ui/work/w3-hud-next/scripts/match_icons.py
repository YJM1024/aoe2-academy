#!/usr/bin/env python3
"""Locate the original Minimap* assets in the reference frames (scale + position fit, read-only)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe')
MAT=ROOT/'playback/ui/extracted/materials'
refs={r['id']:r['path'] for r in json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]}

def match(ref, asset, region, scales):
    x0,y0,x1,y1=region
    best=None
    reg=np.asarray(ref.crop(region)).astype(np.float32)
    for sc in scales:
        im=Image.open(asset).convert('RGBA')
        w=max(4,round(im.width*sc)); h=max(4,round(im.height*sc))
        t=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)
        a=t[...,3]/255.0
        mask=a>0.8
        if mask.sum()<50: continue
        t=t[...,:3]
        for y in range(0, reg.shape[0]-h+1):
            for x in range(0, reg.shape[1]-w+1):
                patch=reg[y:y+h,x:x+w]
                d=np.abs(patch[mask]-t[mask]).mean()
                if best is None or d<best[0]: best=(float(d),sc,x0+x,y0+y,w,h)
    return best

for fid in ['01','09','18']:
    ref=Image.open(ROOT/'playback/reference'/refs[fid]).convert('RGB')
    for nm,asset,reg in [
        ('TL_FlareDisabled','MinimapFlareDisabled.png',(1540,888,1640,980)),
        ('TL_FlareNormal','MinimapFlareNormal.png',(1540,888,1640,980)),
        ('TR_PlayerStats','MinimapPlayerStatsNormal.png',(1830,888,1920,980)),
        ('BR_FilterAll','MinimapFilterAllNormal.png',(1820,1008,1920,1080)),
        ('BL_FilterAll','MinimapFilterAllNormal.png',(1520,1000,1640,1080)),
        ('BL_Economy','MinimapFilterEconomyNormal.png',(1520,1000,1640,1080)),
    ]:
        b=match(ref,MAT/asset,reg,[0.42,0.44,0.46,0.48,0.5,0.52,0.54,0.56])
        print(fid,nm,'mse=%.2f scale=%.2f box=(%d,%d,%dx%d)'%(b[0],b[1],b[2],b[3],b[4],b[5]))
