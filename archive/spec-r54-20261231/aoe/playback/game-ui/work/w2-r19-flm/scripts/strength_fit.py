"""Fit effective damage strength x_eff / affine model for SLD damage formula from ref11/off-f6773 ratios."""
import numpy as np, cv2, json
from PIL import Image
W='/Users/yangjunmin/dsh-workspaces/aoe/playback/'
s=1.1824565147198172; dw,dh=393,322; DX,DY=741,7
dmg=np.array(Image.open(W+'assetpack/sprites/8706/atlas-damage.png').convert('RGBA')).astype(np.float32)
mask=np.array(Image.open(W+'assetpack/sprites/8706/atlas-mask.png').convert('L')).astype(np.float32)
dmg_s=cv2.resize(dmg[...,:3],(dw,dh),interpolation=cv2.INTER_LINEAR)/255
a_s=cv2.resize(dmg[...,3],(dw,dh),interpolation=cv2.INTER_LINEAR)/255
mk_s=cv2.resize(mask,(dw,dh),interpolation=cv2.INTER_LINEAR)/255
LO=lambda im: im[...,0]*0.2126+im[...,1]*0.7152+im[...,2]*0.0722
ref=np.array(Image.open(W+'reference/supplement/game/11-battle-destruction-world420s.png').convert('RGB')).astype(np.float32)/255
off=np.array(Image.open(W+'game-ui/work/flm-trial/shots5/off/off-f6773.png').convert('RGB')).astype(np.float32)/255
R=ref[DY:DY+dh,DX:DX+dw]; O=off[DY:DY+dh,DX:DX+dw]
loR=LO(R); loO=LO(O); ratio=(loR+0.02)/(loO+0.02)
sat=R.max(-1)-R.min(-1)
stone=(a_s>0.9)&(mk_s<0.1)
clean=stone&(sat<0.30)&(loR<0.55)&(ratio<1.35)
dR=dmg_s[...,0][clean]; dG=dmg_s[...,1][clean]; dB=dmg_s[...,2][clean]; rr=ratio[clean]
print('clean n',clean.sum(),'mean d',dR.mean(),dG.mean(),dB.mean(),'ratio mean',rr.mean(),'median',np.median(rr))
def f_of(x):
    wR=np.clip(2*x,0,1); wG=np.clip(2*(x-0.25),0,1); wB=np.clip(2*(x-0.5),0,1)
    return np.clip(dR*wR+dG*wG+dB*wB,0,0.65)
print('--- affine fit ratio = a + b*f(x): want a~1,b~-1')
best=None
for x in [0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,1.0]:
    f=f_of(x); A=np.stack([np.ones_like(f),f],1); coef,res,_,_=np.linalg.lstsq(A,rr,rcond=None)
    pred=A@coef; rmse=np.sqrt(((pred-rr)**2).mean())
    print(f'x={x:.2f} fmean={f.mean():.3f} a={coef[0]:.3f} b={coef[1]:.3f} rmse={rmse:.4f} corr={np.corrcoef(f,rr)[0,1]:.3f}')
print('--- raw single-channel fits ratio = a + b*dc (no clip)')
for nm,dd in [('R',dR),('G',dG),('B',dB),('R+G',dR+dG),('R+G/2',dR+dG/2),('mean',(dR+dG+dB)/3)]:
    A=np.stack([np.ones_like(dd),dd],1); coef,_,_,_=np.linalg.lstsq(A,rr,rcond=None); pred=A@coef
    print(f'{nm:7s} a={coef[0]:.3f} b={coef[1]:.3f} rmse={np.sqrt(((pred-rr)**2).mean()):.4f} corr={np.corrcoef(dd,rr)[0,1]:.3f}')
print('--- gamma test: ratio ~= c * m^g, m=1-f(formula x)')
from math import log
for x in [0.5,0.6,0.7,0.8,0.85,0.9,1.0]:
    f=f_of(x); m=1-f
    y=np.log(rr); X=np.stack([np.ones_like(m),np.log(m)],1); coef,_,_,_=np.linalg.lstsq(X,y,rcond=None)
    pred=np.exp(X@coef); print(f'x={x:.2f} c={np.exp(coef[0]):.3f} g={coef[1]:.3f} rmse={np.sqrt(((pred-rr)**2).mean()):.4f}')
print('--- gamma test for mean(d) variant: m=1-mean(d), fit gamma')
for name,f in [('mean(d)*1.0',(dR+dG+dB)/3),('mean(d) clip.65',np.clip((dR+dG+dB)/3,0,.65)),('formula x=.85',f_of(.85)),('f*.5',0.5*f_of(.85)),('dR',dR),('dR+dG',dR+dG)]:
    m=np.clip(1-f,1e-3,1)
    y=np.log(rr); X=np.stack([np.ones_like(m),np.log(m)],1); coef,_,_,_=np.linalg.lstsq(X,y,rcond=None); pred=np.exp(X@coef)
    print(f'{name:18s} c={np.exp(coef[0]):.3f} g={coef[1]:.3f} rmse={np.sqrt(((pred-rr)**2).mean()):.4f}')
# non-parametric: bin by f formula x=.85
print('--- bins vs f(.85) [predicted darkening f, obs ratio mean/median, m^1/2.2]')
f=f_of(.85); m=1-f; qs=np.quantile(m,[0,.1,.25,.5,.75,.9,1.0])
for i in range(6):
    sel=(m>=qs[i])&(m<=qs[i+1]); print(f'm [{qs[i]:.3f},{qs[i+1]:.3f}] n={sel.sum():5d} ratio mean={rr[sel].mean():.3f} med={np.median(rr[sel]):.3f} m_mean={m[sel].mean():.3f} m^1/2.2={m[sel].mean()**(1/2.2):.3f}')
