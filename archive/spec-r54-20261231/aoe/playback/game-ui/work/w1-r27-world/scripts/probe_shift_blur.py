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
out={'shift':{}, 'blur':{}, 'sharpen':{}}
frames=[0,4,8,17]
for i in frames:
    ref,cand=load(i)
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(0.5,0),(0,0.5),(-0.5,0),(0,-0.5)]:
        if dx or dy:
            M=np.float32([[1,0,dx],[0,1,dy]])
            c=cv2.warpAffine(cand.astype(np.float32),M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float64)
        else: c=cand
        out['shift'].setdefault(f'{dx},{dy}',[]).append(score(c,ref))
    for sig in (0.4,0.7,1.0,1.5,2.0):
        out['blur'].setdefault(str(sig),[]).append(score(cv2.GaussianBlur(cand,(0,0),sig),ref))
    for amt in (0.2,0.5,1.0):
        bl=cv2.GaussianBlur(cand,(0,0),1.0)
        out['sharpen'].setdefault(str(amt),[]).append(score(np.clip(cand+amt*(cand-bl),0,255),ref))
for k,v in out['shift'].items(): print('shift',k, [round(x,4) for x in v])
for k,v in out['blur'].items(): print('blur',k, [round(x,4) for x in v])
for k,v in out['sharpen'].items(): print('sharpen',k, [round(x,4) for x in v])
json.dump(out,open('analysis/probe_shift_blur.json','w'),indent=1)
