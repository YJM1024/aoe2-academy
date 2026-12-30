#!/usr/bin/env python3
"""R27: decomposition for R26 css candidate (base vs css) prep."""
import json, sys, os
import numpy as np
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as M
WORK=ROOT+'/playback/game-ui/work/w1-r27-world'
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
X0,Y0,X1,Y1=340,100,1530,940
def load(p): return np.array(Image.open(p).convert('RGB'), dtype=np.float64)[Y0:Y1,X0:X1]
def tm(yr,yc):
    mx=M.gaussian_filter(yr); my=M.gaussian_filter(yc)
    sx=np.maximum(M.gaussian_filter(yr*yr)-mx*mx,0); sy=np.maximum(M.gaussian_filter(yc*yc)-my*my,0); sxy=M.gaussian_filter(yr*yc)-mx*my
    C1,C2=M.SSIM_C1,M.SSIM_C2
    L=(2*mx*my+C1)/(mx*mx+my*my+C1); CS=(2*sxy+C2)/(sx+sy+C2)
    return L, CS, L*CS
out={}
for label,pat in [('base',ROOT+'/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-%02d.png'),('css',ROOT+'/playback/game-ui/work/w1-r26-world-tone/shots/css/css-hd-%02d.png')]:
    rows=[]
    for i,c in enumerate(cams,1):
        R=load(ROOT+'/playback/reference/'+c['path']); C=load(pat%i)
        L,CS,S=tm(M.rgb_to_luma(R),M.rgb_to_luma(C))
        rows.append(dict(i=i, ss=float(S.mean()), L=float(L.mean()), CS=float(CS.mean()),
                         loss_luma=float((1-L).mean()), loss_cs=float((L*(1-CS)).mean()),
                         mae=float(np.abs(R-C).mean())))
    out[label]=rows
    print(label, 'ss %.6f L %.4f CS %.4f  loss_luma %.4f loss_cs %.4f mae %.3f'%(np.mean([r['ss'] for r in rows]),np.mean([r['L'] for r in rows]),np.mean([r['CS'] for r in rows]),np.mean([r['loss_luma'] for r in rows]),np.mean([r['loss_cs'] for r in rows]),np.mean([r['mae'] for r in rows])))
    for g,idx in [('early',range(0,8)),('mid',range(8,17)),('late',[17])]:
        print('  ',g,'ss %.4f L %.4f CS %.4f'%(np.mean([rows[i]['ss'] for i in idx]),np.mean([rows[i]['L'] for i in idx]),np.mean([rows[i]['CS'] for i in idx])))
json.dump(out, open(WORK+'/analysis/decomp_css.json','w'), indent=1)
