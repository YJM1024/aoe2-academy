#!/usr/bin/env python3
"""Offline simulation of a minimap 'explored' mask applied over R24 base screenshots (no browser).
Reads team1 (p1..p4) explored state from vislib (scene.bin visibility blocks) and blacks out other tiles
in the minimap hole. Measures luma SSIM / MAE rgb vs reference on the minimap ROI."""
import numpy as np, json, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe/playback'
sys.path.insert(0, ROOT+'/game-ui/work/w3-r25-minimap')
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/verification/pixel-baseline')
import vislib, measure_ssim as ms
specs=json.load(open(ROOT+'/game-ui/work/w3-r24-hud-repair/scripts/specs18.json'))
refs=json.load(open(ROOT+'/engine-spec/camera/reference-cameras.json'))['references'][:18]
SX=170.5/120; SY=0.75
PX,PY=np.meshgrid(np.arange(1555,1904),np.arange(889,1079))
s=120+(PX-1729.5)/SX; d=(PY-978)/SY
TX=np.floor((s-d)/2).astype(int); TY=np.floor((s+d)/2).astype(int)
VALID=(TX>=0)&(TX<120)&(TY>=0)&(TY<120)
def mask_for(f,dx=0,dy=0,kind='exp'):
    g=vislib.raw(f); m=np.zeros((120,120),bool)
    for p in range(1,5):
        m|= (((g>>16)&(1<<p))>0) if kind=='exp' else ((g&(1<<p))>0)
    if dx or dy: m=np.roll(np.roll(m,dy,0),dx,1)
    return m
def luma(img): return ms.rgb_to_luma(img.astype(np.float32))
def score(A,im):
    return float(ms.mean_ssim_luma(luma(A),luma(im))), float(np.abs(A.astype(float)-im.astype(float)).mean())
if __name__=='__main__':
    for idx in [0,4,8,13,17]:
        f=specs[idx]['frame']
        ref=np.asarray(Image.open(ROOT+'/reference/'+refs[idx]['path']).convert('RGB'))
        base=np.asarray(Image.open(ROOT+'/game-ui/work/w3-r24-hud-repair/shots/base/base-hd-%02d.png'%(idx+1)).convert('RGB'))
        A=ref[889:1079,1555:1904]; B=base[889:1079,1555:1904]
        b=score(A,B)
        res=[]
        for dx,dy in [(0,0),(-4,5),(-2,2),(-3,3)]:
            m=mask_for(f,dx,dy)
            keep=np.ones((190,349),bool); keep[VALID]=m[TY[VALID],TX[VALID]]
            cand=B.copy(); cand[~keep]=(1,0,0)
            sc=score(A,cand); res.append(((dx,dy),round(sc[0],4),round(sc[1],2)))
        print(specs[idx]['name'],'base',[round(v,4) for v in b],'fog',res)
