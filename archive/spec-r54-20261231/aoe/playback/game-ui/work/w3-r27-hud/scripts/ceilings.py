import json, sys
from pathlib import Path
import numpy as np
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); WORK=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'verification/pixel-baseline'))
import measure_ssim as ms
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
SHOTS=ROOT/'playback/game-ui/work/w5-r26-promotion-gate/shots/new'; REFS=ROOT/'playback/reference'
HUD=[('topbar',0,0,1920,48),('topleft_idleicons',0,48,360,122),('topleft_log',0,150,336,560),('bottomleft_controls',0,884,256,1080),('bottomcenter_panel',256,884,900,1080),('bottom_bar',900,1034,1500,1080),('playerlist_right',1560,684,1916,892),('minimap',1500,894,1920,1080)]
def lssim(a,b): return float(ms.mean_ssim_luma(ms.rgb_to_luma(a),ms.rgb_to_luma(b)))
def score(img,ref,box):
    x0,y0,x1,y1=box; return lssim(ref[y0:y1,x0:x1],img[y0:y1,x0:x1])
def hudunion(img,ref):
    tot=sum((b[3]-b[1])*(b[4]-b[2]) for b in HUD)
    return sum(score(img,ref,(b[1],b[2],b[3],b[4]))*(b[3]-b[1])*(b[4]-b[2]) for b in HUD)/tot
def full(img,ref): return lssim(ref,img)

OUT={'watch_row':(20,920,196,945),'watch_only':(22,922,194,943)}
res={}
for name,box in OUT.items():
    base_bl=[];ceil_bl=[];base_h=[];ceil_h=[];base_f=[];ceil_f=[]
    for i in range(18):
        A=ms.load_rgb_1920x1080(str(REFS/refs[i]['path'])); B=ms.load_rgb_1920x1080(str(SHOTS/f'new-hd-{i+1:02d}.png'))
        B2=B.copy(); x0,y0,x1,y1=box; B2[y0:y1,x0:x1]=A[y0:y1,x0:x1]
        base_bl.append(score(B,A,(0,884,256,1080))); ceil_bl.append(score(B2,A,(0,884,256,1080)))
        base_h.append(hudunion(B,A)); ceil_h.append(hudunion(B2,A))
        base_f.append(full(B,A)); ceil_f.append(full(B2,A))
    res[name]=dict(base_bl=np.mean(base_bl),ceil_bl=np.mean(ceil_bl),dbl=np.mean(ceil_bl)-np.mean(base_bl),
                   dh=np.mean(ceil_h)-np.mean(base_h),df=np.mean(ceil_f)-np.mean(base_f), per=[round(c-b,5) for b,c in zip(base_h,ceil_h)])
    print(name, {k:(round(v,5) if not isinstance(v,list) else v[:5]) for k,v in res[name].items()})
# per-panel bg sample
print('sample bg/pixel colors (ref vs our):')
for i in [0,10,17]:
    A=ms.load_rgb_1920x1080(str(REFS/refs[i]['path'])); B=ms.load_rgb_1920x1080(str(SHOTS/f'new-hd-{i+1:02d}.png'))
    for x,y in [(300,160),(300,270),(300,300),(300,470),(310,550),(300,350)]:
        print(i+1,(x,y),'ref',A[y,x].tolist(),'our',B[y,x].tolist())
