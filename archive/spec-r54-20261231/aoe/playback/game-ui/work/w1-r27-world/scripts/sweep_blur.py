import json, numpy as np, sys, cv2
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
lut=json.load(open('analysis/wtone_lut.json'))
LUT=np.stack([np.array(lut[k],dtype=np.uint8) for k in 'RGB'],axis=1)
def apply_lut(rgb):
    idx=rgb.astype(np.uint8); out=np.empty(rgb.shape,np.uint8)
    for c in range(3): out[...,c]=LUT[idx[...,c],c]
    g=(idx.max(axis=2)<=10); out[g]=idx[g]
    return out.astype(np.float64)
def score(img,ref):
    return float(np.mean(MS.ssim_map_luma(MS.rgb_to_luma(ref),MS.rgb_to_luma(img))[100:940,340:1530]))
sigmas=[0,0.3,0.4,0.5,0.6,0.7]
res={f'base_blur{s}':[] for s in sigmas}
res.update({f'wtone_blur{s}':[] for s in sigmas})
for i,sp in enumerate(specs):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    wt=apply_lut(cand)
    for s in sigmas:
        b=cand if s==0 else cv2.GaussianBlur(cand,(0,0),s)
        res[f'base_blur{s}'].append(score(b,ref))
        bw=wt if s==0 else cv2.GaussianBlur(wt,(0,0),s)
        res[f'wtone_blur{s}'].append(score(bw,ref))
for k,v in res.items(): print(f'{k:16s}', round(float(np.mean(v)),6), 'min', round(min(v),4), 'max', round(max(v),4))
json.dump(res,open('analysis/sweep_blur.json','w'),indent=1)
