import json, numpy as np, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
DARK=np.array([19,17,8],dtype=np.float64)
def load(i):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    return ref,cand
def grid(pol,frame):
    raw=np.frombuffer(open(f'analysis/vis/{pol}-{frame}.bin','rb').read(),dtype=np.uint8)
    cl=np.zeros(14400,dtype=np.uint8)
    for k in range(14400): cl[k]=(int(raw[k>>2])>>((k&3)*2))&3
    return cl
def tileidx(sp):
    u,v,s=sp['u'],sp['v'],sp['s']
    Y,X=np.mgrid[100:940,340:1530]  # world ROI only
    U=u+(X-960)/(48*s); V=v+(Y-540)/(48*s)
    return np.floor((U-2*V)/2).astype(int), np.floor((U+2*V)/2).astype(int)
def build_candidate(i, sp, pol='team1', dark=DARK, dim_scale=None):
    ref,cand=load(i)
    out=cand.copy()
    cl=grid(pol,sp['frame'])
    tx,ty=tileidx(sp)
    inbox=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    cls=np.full(tx.shape,3,dtype=np.uint8); cls[inbox]=cl[ty[inbox]*120+tx[inbox]]
    sub=out[100:940,340:1530]
    sub[cls==0]=dark
    if dim_scale is not None:
        sub[cls==1]=np.clip(sub[cls==1]*dim_scale,0,255)
    return ref,cand,out,(cls,)
if __name__=='__main__':
    res={}
    for pol in ['union','p1','team1']:
        ss=[]
        for i,sp in enumerate(specs):
            ref,cand,out,_=build_candidate(i,sp,pol)
            # full frame SSIM is needed for 'world' mean? world = ROI; compute ROI mean exactly
            yr=MS.rgb_to_luma(ref); yo=MS.rgb_to_luma(out)
            m=MS.ssim_map_luma(yr,yo)
            ss.append(float(m[100:940,340:1530].mean()))
            if i==17: print(pol,'hd-18 roi',round(ss[-1],4))
        res[pol]=ss
        print(pol,'world mean',round(float(np.mean(ss)),6))
    # dim scale variants with team1
    for k in [0.8,0.9,1.0]:
        ss=[]
        for i,sp in enumerate(specs):
            ref,cand,out,_=build_candidate(i,sp,'team1',dim_scale=k)
            m=MS.ssim_map_luma(MS.rgb_to_luma(ref),MS.rgb_to_luma(out))
            ss.append(float(m[100:940,340:1530].mean()))
        res[f'team1-dimx{k}']=ss
        print('team1 dim x',k,'world mean',round(float(np.mean(ss)),6))
    json.dump(res,open('analysis/sim_fogp.json','w'),indent=1)
    print('per-frame team1:',[round(x,4) for x in res['team1']])
