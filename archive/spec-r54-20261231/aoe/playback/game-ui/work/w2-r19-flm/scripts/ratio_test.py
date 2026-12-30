"""Numeric test of SLD damage formula against off screenshot vs ref supplementary frames 10-13.
dx,dy aligned by brute-force masked NCC (crops/align2.png)."""
import numpy as np, cv2, json, glob, os
from PIL import Image
W='/Users/yangjunmin/dsh-workspaces/aoe/playback/'
OUT=W+'game-ui/work/w2-r19-flm/'
s=1.1824565147198172; dw,dh=393,322; DX,DY=741,7
main=np.array(Image.open(W+'assetpack/sprites/8706/atlas-main.png').convert('RGBA')).astype(np.float32)/255
dmg=np.array(Image.open(W+'assetpack/sprites/8706/atlas-damage.png').convert('RGBA')).astype(np.float32)
mask=np.array(Image.open(W+'assetpack/sprites/8706/atlas-mask.png').convert('L')).astype(np.float32)
# warp sprite-space layers to screen quad
dmg_s=cv2.resize(dmg[...,:3],(dw,dh),interpolation=cv2.INTER_LINEAR)   # damage rgb at screen res
a_s=cv2.resize(dmg[...,3],(dw,dh),interpolation=cv2.INTER_LINEAR)/255
mk_s=cv2.resize(mask,(dw,dh),interpolation=cv2.INTER_LINEAR)/255
LO=lambda im: im[...,0]*0.2126+im[...,1]*0.7152+im[...,2]*0.0722
# frames mapping: read sift verify
sv=json.load(open(W+'game-ui/work/flm-trial/sift-verify-shots5.json'))
print('sift-verify keys', list(sv)[:4])
print(json.dumps(sv,ensure_ascii=False)[:600])

FR={'10':(6789,85.539),'11':(6773,84.956),'12':(6806,86.094),'13':(6846,87.15)}
files={k:glob.glob(W+f'reference/supplement/game/{k}-*.png')[0] for k in FR}
def formula(d, x):
    wR=np.clip(2*x,0,1); wG=np.clip(2*(x-0.25),0,1); wB=np.clip(2*(x-0.5),0,1)
    f=np.clip((d[...,0]/255*wR + d[...,1]/255*wG + d[...,2]/255*wB),0,0.65)
    return 1-f
res={}
for k,(f,x) in FR.items():
    ref=np.array(Image.open(files[k]).convert('RGB')).astype(np.float32)/255
    off=np.array(Image.open(W+'game-ui/work/flm-trial/shots5/off/off-f%d.png'%f).convert('RGB')).astype(np.float32)/255
    R=ref[DY:DY+dh,DX:DX+dw]; O=off[DY:DY+dh,DX:DX+dw]
    loR=LO(R); loO=LO(O); ratio=(loR+0.02)/(loO+0.02)
    m=formula(dmg_s,x/100)
    inside=(a_s>0.9)
    stone=inside&(mk_s<0.1)
    # exclusion: reference fire/smoke pixel = highly saturated/bright; use HSV-ish: max-min>0.35 or luma>0.62
    sat=(R.max(-1)-R.min(-1)); 
    clean=stone&(sat<0.30)&(loR<0.55)&(ratio<1.35)
    m_in=m[clean]; r_in=ratio[clean]
    # outside sprite but on nearby ground: ratio baseline
    out=(a_s<0.05); 
    # specular/bright pixels excluded
    clean_out=out&(loR<0.75)&(sat<0.25)
    r_out=ratio[clean_out]
    print(f'ref{k} frame{f} x={x:.3f}% | inside stone clean n={clean.sum()} median ratio={np.median(r_in):.3f} mean={r_in.mean():.3f} | predicted m mean={m_in.mean():.3f} median={np.median(m_in):.3f} | outside median ratio={np.median(r_out):.3f} | corr(pred, ratio)={np.corrcoef(m_in,r_in)[0,1]:.3f}')
    # binned: predicted m deciles → observed ratio mean
    qs=np.quantile(m_in,[0,.1,.25,.5,.75,.9,1.0])
    print('   pred-m bins', np.round(qs,3), '→ mean ratio', [round(float(r_in[(m_in>=qs[i])&(m_in<=qs[i+1])].mean()),3) for i in range(6)], 'n', [int(((m_in>=qs[i])&(m_in<=qs[i+1])).sum()) for i in range(6)])
    # overall luma means inside vs outside
    print(f'   mean luma in inside-stone: ref={loR[stone].mean():.3f} off={loO[stone].mean():.3f} ratio={loR[stone].mean()/loO[stone].mean():.3f}; outside ratio={loR[clean_out].mean()/loO[clean_out].mean():.3f}')
    res[k]={'frame':f,'dmgPct':x,'median_ratio_inside':float(np.median(r_in)),'pred_m_mean':float(m_in.mean()),'outside_median_ratio':float(np.median(r_out)),'corr':float(np.corrcoef(m_in,r_in)[0,1]),'n':int(clean.sum())}
json.dump(res,open(OUT+'analysis/ratio_test_ref10-13.json','w'),indent=1)
