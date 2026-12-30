import sys, numpy as np
from collections import defaultdict
from PIL import Image
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w1-r15-world-probe/scripts')
import type_overlay as T
ROOT=T.ROOT; specs=T.specs; CAM=T.CAM; SHOT=T.SHOT
def tile_stats(si):
    sp=specs[si]; n=f'{si+1:02d}'
    R=np.asarray(Image.open(ROOT+'/playback/reference/'+CAM[si]['path']).convert('RGB')).astype(np.float32)
    C=np.asarray(Image.open(f'{SHOT}/default-hd-{n}.png').convert('RGB')).astype(np.float32)
    t=T.terrain_at(sp['frame']); u,v,s=sp['u'],sp['v'],sp['s']
    # for each tile, screen bbox center: sx=960+(x+y-u)*96s, sy=540+((y-x)/2-v)*48s
    rows=[]
    for y in range(120):
        for x in range(120):
            sx=960+(x+y-u)*96*s; sy=540+((y-x)/2-v)*48*s
            if not (340-60<sx<1530+60 and 100-40<sy<940+40): continue
            # sample interior diamond radius 25%
            pts=[]
            for dx in np.linspace(-0.3,0.3,7):
                for dy in np.linspace(-0.3,0.3,7):
                    if abs(dx)+abs(dy)<=0.45:
                        px=int(round(sx+dx*96*s)); py=int(round(sy+dy*48*s))
                        if 0<=px<1920 and 0<=py<1080: pts.append((px,py))
            if len(pts)<10: continue
            p=np.array(pts); rv=R[p[:,1],p[:,0]].mean(0); cv=C[p[:,1],p[:,0]].mean(0)
            rows.append((x,y,int(t[y*120+x]),rv,cv))
    return rows
for si in [8,10,0,17]:
    rows=tile_stats(si); sp=specs[si]
    print('== frame',sp['frame'])
    # per-type mean of tile means
    for ty in sorted(set(r[2] for r in rows)):
        sub=[r for r in rows if r[2]==ty]
        rv=np.array([r[3] for r in sub]); cv=np.array([r[4] for r in sub])
        print(f' type {ty}: tiles {len(sub)} ref {rv.mean(0).round(1)} cand {cv.mean(0).round(1)} | tile-luma std ref {rv.mean(1).std():.1f} cand {cv.mean(1).std():.1f} | per-tile luma diff mean {np.mean(cv.mean(1)-rv.mean(1)):+.1f} abs {np.mean(np.abs(cv.mean(1)-rv.mean(1))):.1f}')
    # correlation of tile luma C/R within type 6 and 48
    for ty in (6,48):
        sub=[r for r in rows if r[2]==ty]
        if len(sub)>5:
            rl=np.array([r[3].mean() for r in sub]); cl=np.array([r[4].mean() for r in sub])
            print(f'  type {ty} corr(refL,candL)={np.corrcoef(rl,cl)[0,1]:.3f} slope={np.polyfit(rl,cl,1)[0]:.3f}')
