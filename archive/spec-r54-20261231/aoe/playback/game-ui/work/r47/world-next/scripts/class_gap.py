#!/usr/bin/env python3
# R47-world-next: 按可见度类别分层看世界区 SSIM，并估算「class1 变暗」能拿回多少分（上界，不做任何拟合）。
import json, zlib, base64, sys
import numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
W=G+'playback/game-ui/work/r47/world-next/'
sys.path.insert(0,G+'verification/pixel-baseline')
import measure_ssim as M
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def clsmap(i):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies']['p1']['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    gr=a.reshape(120,120)
    yy,xx=np.mgrid[0:1080,0:1920]
    uu=u+(xx+0.5-960)/(48*s); vv=v+(yy+0.5-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    cls=np.full((1080,1920),0,dtype=np.uint8); cls[valid]=gr[iy[valid],ix[valid]]
    return cls
X0,Y0,X1,Y1=340,100,1530,940
out={'roi':[X0,Y0,X1,Y1],'frames':[]}
for i in range(18):
    R=luma(np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64))
    C=luma(np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64))
    s=M.ssim_map_luma(R,C)[Y0:Y1,X0:X1]
    cls=clsmap(i)[Y0:Y1,X0:X1]
    rec={'frame':i+1,'ssim_world':round(float(s.mean()),6)}
    for k in (0,1,2):
        m=cls==k
        if m.sum()>1000:
            rec['class%d'%k]={'share':round(float(m.mean()),4),'ssim':round(float(s[m].mean()),5),
                'ref_mean':round(float(R[Y0:Y1,X0:X1][m].mean()),1),'cand_mean':round(float(C[Y0:Y1,X0:X1][m].mean()),1)}
    # 上界：假设 class1 区（其余不动）SSIM 达到 1，world 均值上限
    m1=cls==1
    rec['upper_if_class1_perfect']=round(float((s[~m1].sum()+m1.sum()*1.0)/s.size),6)
    out['frames'].append(rec)
a=out['frames']
print('frame  ssim  c0(ssim,share) c1(ssim,share) c2(ssim,share) upper')
for r in a:
    print(r['frame'], r['ssim_world'], *[ (r.get('class%d'%k,{}).get('ssim'), r.get('class%d'%k,{}).get('share')) for k in (0,1,2)], r['upper_if_class1_perfect'])
print('mean world %.6f ; mean upper(class1 perfect) %.6f'%(np.mean([r['ssim_world'] for r in a]),np.mean([r['upper_if_class1_perfect'] for r in a])))
out['summary']={'world_mean':round(float(np.mean([r['ssim_world'] for r in a])),6),'upper_mean':round(float(np.mean([r['upper_if_class1_perfect'] for r in a])),6),
  'upper_mean_f1_8':round(float(np.mean([r['upper_if_class1_perfect'] for r in a[:8]])),6),'world_mean_f1_8':round(float(np.mean([r['ssim_world'] for r in a[:8]])),6)}
json.dump(out,open(W+'results/class_gap.json','w'),indent=1)
