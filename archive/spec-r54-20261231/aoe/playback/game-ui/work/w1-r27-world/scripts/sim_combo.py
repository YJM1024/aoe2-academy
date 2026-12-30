import json, numpy as np, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
lut=json.load(open('analysis/wtone_lut.json'))
LUT=np.stack([np.array(lut[k],dtype=np.uint8) for k in 'RGB'],axis=1)  # 256x3
DARK=np.array([19,17,8])
def apply_lut(rgb):
    # guard: pixels whose max channel <= 10 are unchanged
    out=np.empty_like(rgb)
    m=rgb.astype(np.int32)
    idx=m  # per channel index
    for c in range(3):
        out[...,c]=LUT[idx[...,c],c]
    guard=(rgb.max(axis=2)<=10)
    out[guard]=rgb[guard]
    return out
def load(i):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.uint8)
    return ref,cand
def grid(pol,frame):
    raw=np.frombuffer(open(f'analysis/vis/{pol}-{frame}.bin','rb').read(),dtype=np.uint8)
    return ((raw[:,None]>> (np.arange(4)[None,:]*2))&3).reshape(-1)
def cls_of(sp,pol):
    u,v,s=sp['u'],sp['v'],sp['s']
    Y,X=np.mgrid[100:940,340:1530]
    U=u+(X-960)/(48*s); V=v+(Y-540)/(48*s)
    tx=np.floor((U-2*V)/2).astype(int); ty=np.floor((U+2*V)/2).astype(int)
    cl=grid(pol,sp['frame'])
    c=np.full(tx.shape,3,dtype=np.uint8)
    inbox=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    c[inbox]=cl[ty[inbox]*120+tx[inbox]]
    return c
def score(out,ref):
    return float(MS.ssim_map_luma(MS.rgb_to_luma(ref),MS.rgb_to_luma(out))[100:940,340:1530].mean())
res={k:0.0 for k in ['wtone_only','wtone_after_team1','wtone_then_team1_dark','base','wtone_then_p1_dark']}
for i,sp in enumerate(specs):
    ref,cand=load(i)
    wt=apply_lut(cand)
    c1=cls_of(sp,'team1'); cu=cls_of(sp,'union'); cp=cls_of(sp,'p1')
    # A wtone only
    res['wtone_only']+=score(wt,ref)
    res['base']+=score(cand,ref)
    # B wtone then team1 fog dark drawn ON TOP (unfiltered): LUT(base) with class0=team1 dark
    o=wt.copy(); sub=o[100:940,340:1530]; sub[c1==0]=DARK
    res['wtone_then_team1_dark']+=score(o,ref)
    o2=wt.copy(); sub=o2[100:940,340:1530]; sub[cp==0]=DARK
    res['wtone_then_p1_dark']+=score(o2,ref)
    # C fog first (team1) then LUT
    f=cand.copy(); sub=f[100:940,340:1530]; sub[c1==0]=DARK
    res['wtone_after_team1']+=score(apply_lut(f),ref)
n=len(specs)
for k,v in res.items(): print(k, round(v/n,6))
