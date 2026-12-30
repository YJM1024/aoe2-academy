import json, numpy as np, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
DIM=np.array([191,171,148])/255.0
DARK=np.array([19,17,8])/255.0
def grid(pol,frame):
    raw=np.frombuffer(open(f'analysis/vis/{pol}-{frame}.bin','rb').read(),dtype=np.uint8)
    return ((raw[:,None]>>(np.arange(4)[None,:]*2))&3).reshape(-1)
def cls_of(sp,pol,shift):
    u,v,s=sp['u'],sp['v'],sp['s']; kk=48*s
    Y,X=np.mgrid[0:1080,0:1920]
    U=u+(X-960)/kk; V=v+(Y-540+shift)/kk
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    cl=grid(pol,sp['frame'])
    c=np.empty(tx.shape,dtype=np.uint8); c[:]=3
    inbox=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    c[inbox]=cl[ty[inbox]*120+tx[inbox]]
    return c
def hasoog(sp):
    kk=48*sp['s']; txc=sp['u']*0.5-sp['v']; tyc=sp['u']*0.5+sp['v']; e=21.25/sp['s']
    return (txc-e<0) or (txc+e>=120) or (tyc-e<0) or (tyc+e>=120)
def applyfog(img,cls):
    out=img.astype(np.float64).copy()
    out[cls==0]*=DARK; out[cls==1]*=DIM
    return np.clip(out+0,0,255)
def score(out,ref):
    return float(MS.ssim_map_luma(MS.rgb_to_luma(ref),MS.rgb_to_luma(out))[100:940,340:1530].mean())
def load(i):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    return ref,cand
if __name__=='__main__':
    print('oog frames:', [sp['name'] for sp in specs if hasoog(sp)])
    for pol in ['union','p1','team1']:
        ss=[]
        for i,sp in enumerate(specs):
            ref,cand=load(i)
            cls=cls_of(sp,pol,48*sp['s'] if hasoog(sp) else 0)
            out=applyfog(cand,cls)
            ss.append(score(out,ref))
        print(pol,'world mean',round(float(np.mean(ss)),6)); print('  ', [round(x,4) for x in ss])
        if pol=='union':
            print('base actual mean .600006; sim union diff', round(float(np.mean(ss))-0.600006,6))
