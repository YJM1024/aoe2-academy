import json, numpy as np, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as MS
specs=json.load(open('scripts/specs18.json'))
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references']
def load(i):
    ref=np.asarray(Image.open(ROOT+'/playback/reference/'+cams[i]['path']).convert('RGB')).astype(np.float64)
    cand=np.asarray(Image.open(f'../w5-r26-promotion-gate/shots/new/new-hd-{i+1:02d}.png').convert('RGB')).astype(np.float64)
    return ref[100:940,340:1530],cand[100:940,340:1530]
cats=['fog_dark','sand','green','stone_or_built','blue_outline','other']
tot={c:[0,0.0] for c in cats}
per=[]
for i,sp in enumerate(specs):
    r,c=load(i)
    yr=MS.rgb_to_luma(r); yc=MS.rgb_to_luma(c); ss=MS.ssim_map_luma(yr,yc)
    R,G,B=r[...,0],r[...,1],r[...,2]
    blue=(B>110)&(B-R>50)&(B-G>30)
    dark=yr<35
    green=(G>=R*0.92)&(G>B+10)&(yr>=35)
    sand=(R>G+18)&(G>B)&(yr>=35)&(~blue)
    built=~blue&~green&~sand&~dark
    masks={'fog_dark':dark,'sand':sand,'green':green,'stone_or_built':built,'blue_outline':blue}
    any_=np.zeros_like(blue)
    d={'name':sp['name']}
    for k,m in masks.items():
        m2=m&~any_; any_=any_|m
        n=int(m2.sum()); l=float((1-ss[m2]).sum())
        tot[k][0]+=n; tot[k][1]+=l
        d[k]=[n, round(l,0), round(float(ss[m2].mean()),4) if n else None]
    m2=~any_; n=int(m2.sum()); l=float((1-ss[m2]).sum()); tot['other'][0]+=n; tot['other'][1]+=l
    per.append(d)
allL=sum(v[1] for v in tot.values()); allN=sum(v[0] for v in tot.values())
print('category px_share loss_share ssim ref_mean')
for k,(n,l) in tot.items():
    print(f'{k:16s} {n/allN:.4f} {l/allL:.4f} ss~{1-l/max(n,1):.4f}')
json.dump({'tot':{k:[int(n),round(l,1)] for k,(n,l) in tot.items()},'per':per},open('analysis/seg_attr.json','w'),indent=1)
# blue per frame
for d in per[:4]+per[8:10]+per[16:18]: print(d['name'], {k:d.get(k) for k in ('blue_outline','sand','fog_dark')})
