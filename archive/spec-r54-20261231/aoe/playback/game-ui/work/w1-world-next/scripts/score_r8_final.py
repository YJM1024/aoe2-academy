import json,sys,numpy as np
from pathlib import Path
from PIL import Image
W=Path('.').resolve(); ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
def ld(p): return ms.load_rgb_1920x1080(str(p))
R={};B={}
for i in range(1,19):
    n=f'{i:02d}'; R[n]=ms.rgb_to_luma(ld(ROOT/'playback/reference'/CAM[i-1]['path'])); B[n]=ms.rgb_to_luma(ld(W/'shots'/f'r8base-hd-{n}.png'))
bw={n:ms.mean_ssim_luma(R[n][y0:y1,x0:x1],B[n][y0:y1,x0:x1]) for n in R}; bf={n:ms.mean_ssim_luma(R[n],B[n]) for n in R}
print('BASE 419 world %.6f full %.6f'%(np.mean(list(bw.values())),np.mean(list(bf.values()))))
final={}
for lab in sys.argv[1:]:
    dw=[];df=[];ws=[];fs=[]
    for i in range(1,19):
        n=f'{i:02d}'; p=W/'shots'/f'{lab}-hd-{n}.png'
        if i==1 and (W/'shots01'/f'{lab}-hd-01.png').exists(): p=W/'shots01'/f'{lab}-hd-01.png'
        yc=ms.rgb_to_luma(ld(p)); w=ms.mean_ssim_luma(R[n][y0:y1,x0:x1],yc[y0:y1,x0:x1]); f=ms.mean_ssim_luma(R[n],yc)
        ws.append(w); fs.append(f); dw.append(w-bw[n]); df.append(f-bf[n])
    print('%-9s world %.6f (%+.6f, min %+.6f) full %.6f (%+.6f, min %+.6f)'%(lab,np.mean(ws),np.mean(dw),np.min(dw),np.mean(fs),np.mean(df),np.min(df)))
    final[lab]=dict(world=[round(x,6) for x in ws],full=[round(x,6) for x in fs],dw=[round(x,6) for x in dw],df=[round(x,6) for x in df])
json.dump(dict(base_world=[round(bw[n],6) for n in R],base_full=[round(bf[n],6) for n in R],variants=final),open(W/'results/r8_final_scores.json','w'),indent=1)
