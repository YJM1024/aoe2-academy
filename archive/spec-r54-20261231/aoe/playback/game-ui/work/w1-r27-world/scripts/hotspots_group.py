#!/usr/bin/env python3
"""R27: per-camera-group loss hotspots + 1:1 crops at the worst regions."""
import json, sys, os
import numpy as np, cv2
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as M
WORK=ROOT+'/playback/game-ui/work/w1-r27-world'
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
X0,Y0,X1,Y1=340,100,1530,940
def load(p): return np.array(Image.open(p).convert('RGB'), dtype=np.float64)[Y0:Y1,X0:X1]
groups={'early':range(1,9),'mid':range(9,18),'late':[18]}
out={}
for gname,idx in groups.items():
    Ls=[]; Ss=[]
    for i in idx:
        R=load(ROOT+'/playback/reference/'+cams[i-1]['path']); C=load(f'{ROOT}/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-{i:02d}.png')
        m=M.ssim_map_luma(M.rgb_to_luma(R),M.rgb_to_luma(C)); Ls.append(1-m); Ss.append(m)
    Lm=np.mean(Ls,0)
    mask=(Lm>0.45).astype(np.uint8)
    n,lab,stats,cent=cv2.connectedComponentsWithStats(mask,8)
    order=np.argsort(-stats[1:,cv2.CC_STAT_AREA])+1
    cl=[]
    for j in order[:12]:
        x,y,w,h,area=stats[j]; jj=(lab==j)
        cl.append(dict(x=int(x+X0),y=int(y+Y0),w=int(w),h=int(h),area=int(area),mean_loss=float(Lm[jj].mean()),loss_sum=float(Lm[jj].sum())))
    out[gname]=dict(clusters=cl, loss_total=float(Lm.sum()), mean_ss=float(np.mean(Ss)))
    print(gname, 'mean ss', round(float(np.mean(Ss)),4), 'top clusters:')
    for c in cl: print('  ', c)
json.dump(out, open(WORK+'/analysis/hotspots_group.json','w'), indent=1)
# crops of top-3 clusters per group (ref | cand 1:1)
for gname,idx in groups.items():
    idx=list(idx)
    for k,c in enumerate(out[gname]['clusters'][:3]):
        pad=20
        x0=max(X0,c['x']-pad); y0=max(Y0,c['y']-pad); x1=min(X1,c['x']+c['w']+pad); y1=min(Y1,c['y']+c['h']+pad)
        # pick the frame with the worst loss in this cluster
        best=None
        for i in idx:
            R=load(ROOT+'/playback/reference/'+cams[i-1]['path']); C=load(f'{ROOT}/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-{i:02d}.png')
            mm=M.ssim_map_luma(M.rgb_to_luma(R),M.rgb_to_luma(C))
            v=mm[y0-Y0:y1-Y0, x0-X0:x1-X0].mean()
            if best is None or v<best[0]: best=(v,i)
        i=best[1]
        R=Image.open(ROOT+'/playback/reference/'+cams[i-1]['path']).convert('RGB').crop((x0,y0,x1,y1))
        C=Image.open(f'{ROOT}/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-{i:02d}.png').convert('RGB').crop((x0,y0,x1,y1))
        w,h=R.size
        s=Image.new('RGB',(w*2+4,h),(255,0,255)); s.paste(C,(0,0)); s.paste(R,(w+4,0))
        fn=f'{WORK}/analysis/views/hot-{gname}-{k+1}-hd{i:02d}.png'
        s.save(fn); print('saved', fn, 'ss', round(best[0],3), 'box', x0,y0,x1,y1)
