import sys, json, numpy as np, cv2
from PIL import Image
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w1-r15-world-probe/scripts')
import type_overlay as T
ROOT=T.ROOT; specs=T.specs; CAM=T.CAM; SHOT=T.SHOT
x0,y0,x1,y1=340,100,1530,940
def luma(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32).mean(2) if False else (lambda a: 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])(np.asarray(Image.open(p).convert('RGB')).astype(np.float32))
out={}
for si in [0,3,8,10,17]:
    n=f'{si+1:02d}'
    R=luma(ROOT+'/playback/reference/'+CAM[si]['path'])[y0:y1,x0:x1]
    C=luma(f'{SHOT}/default-hd-{n}.png')[y0:y1,x0:x1]
    # highpass
    Rh=R-cv2.GaussianBlur(R,(0,0),4); Ch=C-cv2.GaussianBlur(C,(0,0),4)
    (dx,dy),resp=cv2.phaseCorrelate(Rh,Ch,cv2.createHanningWindow((x1-x0,y1-y0),cv2.CV_32F))
    # patchwise (exclude HUD area via world ROI); grid 6x4
    shifts=[]
    ph,pw=Rh.shape; gh,gw=4,6
    for gy in range(gh):
        for gx in range(gw):
            a=Rh[gy*ph//gh:(gy+1)*ph//gh, gx*pw//gw:(gx+1)*pw//gw]; b=Ch[gy*ph//gh:(gy+1)*ph//gh, gx*pw//gw:(gx+1)*pw//gw]
            if a.std()<6 or b.std()<6: continue
            (ddx,ddy),r=cv2.phaseCorrelate(a.copy(),b.copy())
            if r>0.05: shifts.append((ddx,ddy,r))
    sh=np.array(shifts) if shifts else np.zeros((0,3))
    # high-freq energy ratio
    hf_r=float(np.abs(Rh).mean()); hf_c=float(np.abs(Ch).mean())
    # also gradient magnitude ratio
    gr=cv2.magnitude(cv2.Sobel(R,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(R,cv2.CV_32F,0,1,ksize=3)).mean()
    gc=cv2.magnitude(cv2.Sobel(C,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(C,cv2.CV_32F,0,1,ksize=3)).mean()
    print(f'{n}: global shift dx={dx:+.3f} dy={dy:+.3f} resp={resp:.3f} | patches n={len(sh)} median dx={np.median(sh[:,0]) if len(sh) else 0:+.2f} dy={np.median(sh[:,1]) if len(sh) else 0:+.2f} | HF mean abs ref {hf_r:.2f} cand {hf_c:.2f} ratio {hf_c/hf_r:.3f} | grad ratio {gc/gr:.3f}')
    out[n]=dict(dx=float(dx),dy=float(dy),resp=float(resp),hf_ratio=hf_c/hf_r,grad_ratio=float(gc/gr),patch_dx=sh[:,0].tolist() if len(sh) else [],patch_dy=sh[:,1].tolist() if len(sh) else [])
json.dump(out,open(ROOT+'/playback/game-ui/work/w1-r15-world-probe/analysis/align_probe.json','w'),indent=1)
