import json, numpy as np, sys, cv2
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
rows=[]
for i,sp in enumerate(specs):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    yr=MS.rgb_to_luma(ref); yc=MS.rgb_to_luma(cand)
    d={}
    for sig in (8,24,48):
        br=cv2.GaussianBlur(yr,(0,0),sig)[100:940,340:1530]; bc=cv2.GaussianBlur(yc,(0,0),sig)[100:940,340:1530]
        d[str(sig)]={'ref_std':round(float(br.std()),2),'cand_std':round(float(bc.std()),2),
                     'ref_mean':round(float(br.mean()),2),'cand_mean':round(float(bc.mean()),2),
                     'corr':round(float(np.corrcoef(br.ravel(),bc.ravel())[0,1]),4)}
    # high-frequency residual energy
    hr=yr-cv2.GaussianBlur(yr,(0,0),2.0); hc=yc-cv2.GaussianBlur(yc,(0,0),2.0)
    d['hf_std']={'ref':round(float(hr[100:940,340:1530].std()),3),'cand':round(float(hc[100:940,340:1530].std()),3),
                 'corr':round(float(np.corrcoef(hr[100:940,340:1530].ravel(),hc[100:940,340:1530].ravel())[0,1]),4)}
    rows.append({'name':sp['name'],**d})
for k in ('8','24','48'):
    print('sigma',k,'ref_std',round(float(np.mean([r[k]['ref_std'] for r in rows])),2),'cand_std',round(float(np.mean([r[k]['cand_std'] for r in rows])),2),
          'corr',round(float(np.mean([r[k]['corr'] for r in rows])),4))
print('hf_std ref',round(float(np.mean([r['hf_std']['ref'] for r in rows])),2),'cand',round(float(np.mean([r['hf_std']['cand'] for r in rows])),2),'corr',round(float(np.mean([r['hf_std']['corr'] for r in rows])),4))
for r in rows[:3]+rows[-2:]: print(r['name'], r['24'], r['hf_std'])
json.dump(rows,open('analysis/lowfreq.json','w'),indent=1)
