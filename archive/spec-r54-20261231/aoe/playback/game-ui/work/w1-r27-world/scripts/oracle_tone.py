import json, numpy as np, sys, cv2
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
def load(i):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    return ref,cand
def score(img,ref):
    return float(np.mean(MS.ssim_map_luma(MS.rgb_to_luma(ref),MS.rgb_to_luma(img))[100:940,340:1530]))
def roi(a): return a[100:940,340:1530].reshape(-1,a.shape[-1])
res={'base':[],'oracle_affine_global':[],'oracle_gain_per_frame':[],'oracle_lowfreq_luma':[],'oracle_lowfreq_rgb':[],'oracle_local_affine_tile':[]}
for i,sp in enumerate(specs):
    ref,cand=load(i)
    res['base'].append(score(cand,ref))
    # 1) global affine per frame (3x4) least squares RGB
    X=np.concatenate([roi(cand),np.ones((roi(cand).shape[0],1))],axis=1)
    Y=roi(ref)
    A,_,_,_=np.linalg.lstsq(X,Y,rcond=None)
    out=np.clip(np.concatenate([cand.reshape(-1,3),np.ones((cand.shape[0]*cand.shape[1],1))],axis=1)@A,0,255).reshape(cand.shape)
    res['oracle_affine_global'].append(score(out,ref))
    # 2) per-channel gain only
    g=Y.sum(0)/np.maximum(X[:,:3].sum(0),1)
    out=np.clip(cand*g,0,255)
    res['oracle_gain_per_frame'].append(score(out,ref))
    # 3) low-frequency luma field: target = ref luma - cand luma blurred, add to all channels
    yr=MS.rgb_to_luma(ref); yc=MS.rgb_to_luma(cand)
    for sig,key in ((24,'oracle_lowfreq_luma'),(64,'oracle_lowfreq_luma')):
        d=cv2.GaussianBlur(yr-yc,(0,0),sig)
        out=np.clip(cand+d[...,None],0,255)
        if key not in res: res[key]=[]
        res[key].append(score(out,ref))
    # 4) low-freq rgb field
    acc=[]
    for c in range(3):
        d=cv2.GaussianBlur(ref[...,c]-cand[...,c],(0,0),24)
        acc.append(d)
    out=np.clip(cand+np.stack(acc,-1),0,255)
    res['oracle_lowfreq_rgb'].append(score(out,ref))
    # 5) local affine per 96px tile (oracle structure-free tone = upper bound for tile LUT)
    tile=96; out=cand.copy()
    for ty in range(100,940,tile):
        for tx in range(340,1530,tile):
            sl=(slice(ty,min(ty+tile,940)),slice(tx,min(tx+tile,1530)))
            Xt=np.concatenate([cand[sl].reshape(-1,3),np.ones((cand[sl].shape[0]*cand[sl].shape[1],1))],axis=1)
            At,_,_,_=np.linalg.lstsq(Xt,ref[sl].reshape(-1,3),rcond=None)
            out[sl]=np.clip(Xt@At,0,255).reshape(cand[sl].shape)
    res['oracle_local_affine_tile'].append(score(out,ref))
for k,v in res.items():
    print(f'{k:28s}', round(float(np.mean(v)),6), 'hd18', round(v[-1],4))
json.dump({k:[round(float(x),6) for x in v] for k,v in res.items()},open('analysis/oracle_tone.json','w'),indent=1)
