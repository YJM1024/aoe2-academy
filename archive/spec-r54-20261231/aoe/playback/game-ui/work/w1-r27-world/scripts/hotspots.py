#!/usr/bin/env python3
"""R27: where is the world SSIM loss (beyond a global tone LUT)?"""
import json, sys, os
import numpy as np
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as M
WORK=ROOT+'/playback/game-ui/work/w1-r27-world'
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
X0,Y0,X1,Y1=340,100,1530,940
def load(p): return np.array(Image.open(p).convert('RGB'), dtype=np.float64)
loss_sum=np.zeros((Y1-Y0, X1-X0)); cnt=0
gsum=[]; rows=[]
for i,c in enumerate(cams,1):
    R=load(ROOT+'/playback/reference/'+c['path'])[Y0:Y1,X0:X1]
    C=load(ROOT+'/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-%02d.png'%i)[Y0:Y1,X0:X1]
    yr=M.rgb_to_luma(R); yc=M.rgb_to_luma(C)
    m=M.ssim_map_luma(yr,yc)
    L=1-m
    loss_sum+=L; cnt+=1
    # edge density of ref (gradient magnitude) bands
    gx=np.abs(np.diff(yr,axis=1,append=yr[:,-1:])); gy=np.abs(np.diff(yr,axis=0,append=yr[-1:,:]))
    g=np.maximum(gx,gy)
    row=dict(i=i, ss=float(m.mean()))
    for name,sel in [('edge>32',g>32),('edge8-32',(g>8)&(g<=32)),('flat<=8',g<=8)]:
        row[name]=dict(n=int(sel.sum()), loss_share=float(L[sel].sum()/L.sum()), ss=float(m[sel].mean()), share_px=float(sel.mean()))
    # brightness bands of ref
    for name,sel in [('dark<30',yr<30),('30-80',(yr>=30)&(yr<80)),('80-140',(yr>=80)&(yr<140)),('140-200',(yr>=140)&(yr<200)),('>=200',yr>=200)]:
        row[name]=dict(n=int(sel.sum()), loss_share=float(L[sel].sum()/L.sum()), ss=float(m[sel].mean()), share_px=float(sel.mean()))
    rows.append(row)
loss_mean=loss_sum/cnt
np.save(WORK+'/analysis/loss_mean_map.npy', loss_mean)
tot=loss_mean.sum()
srt=np.sort(loss_mean.ravel())[::-1]
c=np.cumsum(srt)/tot
for frac in (0.02,0.05,0.10,0.20,0.30,0.50):
    k=int(len(srt)*frac)
    print(f'top {frac*100:.0f}% loss pixels contribute {c[k-1]*100:.1f}% of total loss')
# distribution stats
print('loss pixel p50/p90/p99/max', np.percentile(loss_mean,[50,90,99,100]))
print('frames:')
for r in rows[:18]:
    print('hd-%02d ss %.4f | edge>32 sharepx %.3f lossshare %.3f | flat<=8 sharepx %.3f lossshare %.3f | dark<30 px%.3f loss%.3f'%(r['i'],r['ss'],r['edge>32']['share_px'],r['edge>32']['loss_share'],r['flat<=8']['share_px'],r['flat<=8']['loss_share'],r['dark<30']['share_px'],r['dark<30']['loss_share']))
agg={}
for k in ['edge>32','edge8-32','flat<=8','dark<30','30-80','80-140','140-200','>=200']:
    agg[k]=dict(share_px=float(np.mean([r[k]['share_px'] for r in rows])), loss_share=float(np.mean([r[k]['loss_share'] for r in rows])), ss=float(np.mean([r[k]['ss'] for r in rows])))
print(json.dumps(agg,indent=1))
json.dump(dict(per_frame=rows, agg=agg), open(WORK+'/analysis/hotspots_bands.json','w'), indent=1)
# top connected clusters of loss (threshold at 0.5)
import cv2
mask=(loss_mean>0.5).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
order=np.argsort(-stats[1:,cv2.CC_STAT_AREA])+1
print('clusters(total)',n-1)
cl=[]
for j in order[:25]:
    x,y,w,h,area=stats[j]
    jj=(lab==j)
    cl.append(dict(x=int(x+X0),y=int(y+Y0),w=int(w),h=int(h),area=int(area),loss_sum=float(loss_mean[jj].sum()), mean_loss=float(loss_mean[jj].mean()), cx=int(cent[j][0]+X0), cy=int(cent[j][1]+Y0)))
for c_ in cl: print(c_)
json.dump(cl, open(WORK+'/analysis/hotspots_clusters.json','w'), indent=1)
