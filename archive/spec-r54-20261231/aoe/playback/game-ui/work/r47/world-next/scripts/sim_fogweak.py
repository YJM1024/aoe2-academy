#!/usr/bin/env python3
# R47-world-next 离线估算：按 CombineTerrainSpriteSMP_ps 145-149 对应的 else 分支
#   color = terrain * x * (w + y*(1-w))   (x=属性R, y=属性G；w=g_FogWeakness 取配置 fog_seen_land_mult=0.5 的待证假设)
# 用 w1-visibility 的 18 帧网格（policy p1 / union）逐像素把候选图乘该权重（仅地形，不用精灵掩码 → 上界估计），
# 用官方 measure_ssim 算 world ROI / 整屏 luma SSIM，与默认 c377afee 0.608427 / 0.563877 对照。
import json, zlib, base64, sys, os
import numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
W=G+'playback/game-ui/work/r47/world-next/'
sys.path.insert(0,G+'verification/pixel-baseline')
import measure_ssim as M
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def grid(pol,i):
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    return a.reshape(120,120)
def factor_map(i,pol):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']; gr=grid(pol,i)
    yy,xx=np.mgrid[0:1080,0:1920]
    uu=u+(xx+0.5-960)/(48*s); vv=v+(yy+0.5-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    cls=np.full((1080,1920),0,dtype=np.uint8); cls[valid]=gr[iy[valid],ix[valid]]
    # 网格类别 -> 属性权重：可见(2)->x=1,y=1 ; 已探索(1)->x=1,y=0 ; 未探索(0)->x=0,y=0
    return cls
X0,Y0,X1,Y1=340,100,1530,940
def ss(z): return float(((z-Y0)/ (Y1-Y0)).clip(0,1).mean()) if False else z
for w in (0.5,1.0):
    res={}
    for pol in ('p1','union'):
        ww=[];ff=[]
        for i in range(18):
            R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
            C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
            cls=factor_map(i,pol)
            x=np.where(cls>=1,1.0,0.0); y=np.where(cls==2,1.0,0.0)
            f=x*(w+y*(1-w))
            Cs=C*f[...,None]
            lr=luma(R); lc=luma(Cs)
            ws=M.mean_ssim_luma(lr[Y0:Y1,X0:X1],lc[Y0:Y1,X0:X1]); fs=M.mean_ssim_luma(lr,lc)
            ww.append(ws); ff.append(fs)
        res[pol]={'world_mean':round(float(np.mean(ww)),6),'full_mean':round(float(np.mean(ff)),6),'perframe_world':[round(v,6) for v in ww],'perframe_full':[round(v,6) for v in ff]}
        print('w=%.1f pol=%s world %.6f full %.6f'%(w,pol,res[pol]['world_mean'],res[pol]['full_mean']))
    json.dump(res,open(W+'results/sim_fogweak_w%.1f.json'%w,'w'),indent=1)
