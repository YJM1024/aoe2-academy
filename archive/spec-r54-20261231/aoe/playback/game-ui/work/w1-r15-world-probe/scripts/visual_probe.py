import json, sys, numpy as np, cv2
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
SHOT=ROOT/'playback/game-ui/work/w5-r14-hudnext/shots/live18'
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
def ld(p): return ms.load_rgb_1920x1080(str(p)).astype(np.float32)
def refp(i): return ROOT/'playback/reference'/CAM[i-1]['path']
stats={}
for i in range(1,19):
    n=f'{i:02d}'
    R=ld(refp(i)); C=ld(SHOT/f'default-hd-{n}.png')
    yr=ms.rgb_to_luma(R); yc=ms.rgb_to_luma(C)
    sm=ms.ssim_map_luma(yr[ y0:y1,x0:x1], yc[y0:y1,x0:x1])
    d=np.abs(yr-yc)
    stats[n]=dict(ssim=float(sm.mean()), smin=float(sm.min()), mae=float(d[y0:y1,x0:x1].mean()),
                  bias_rgb=((C-R)[y0:y1,x0:x1].mean(axis=(0,1))).round(2).tolist(),
                  ref_mean=(R[y0:y1,x0:x1].mean(axis=(0,1))).round(2).tolist(),
                  cand_mean=(C[y0:y1,x0:x1].mean(axis=(0,1))).round(2).tolist())
    if i in (1,4,9,11,16,18):
        # composite: ref | cand | absdiff x3 | ssimmap
        h,w=yr.shape
        a=R.astype(np.uint8); b=C.astype(np.uint8)
        diff=np.clip(d*3,0,255).astype(np.uint8)
        dm=cv2.applyColorMap(diff,cv2.COLORMAP_INFERNO); dm=cv2.cvtColor(dm,cv2.COLOR_BGR2RGB)
        # ssim map to heat
        full=np.ones((h,w),np.float32); full[y0:y1,x0:x1]=sm
        smh=cv2.applyColorMap(np.clip((full-0.2)/0.8*255,0,255).astype(np.uint8),cv2.COLORMAP_VIRIDIS); smh=cv2.cvtColor(smh,cv2.COLOR_BGR2RGB)
        top=np.concatenate([a,b],axis=1); bot=np.concatenate([dm,smh],axis=1)
        comp=np.concatenate([top,bot],axis=0)
        Image.fromarray(comp).save(W/'analysis'/f'comp-{n}.png')
        Image.fromarray(np.concatenate([a[y0:y1,x0:x1],b[y0:y1,x0:x1],dm[y0:y1,x0:x1]],axis=1)).save(W/'analysis'/f'roi-{n}.png')
json.dump(stats,open(W/'analysis'/'frame_stats.json','w'),indent=1)
for n,s in stats.items(): print(n, 'ssim %.4f mae %.2f bias %s'%(s['ssim'],s['mae'],s['bias_rgb']))
print('mean mae', np.mean([s['mae'] for s in stats.values()]))
