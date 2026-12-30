import json, numpy as np, sys
from collections import defaultdict
from PIL import Image
W=120;H=120
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
m=json.load(open(ROOT+'/playback/game-ui/data/map.json'))
init=m['initial']['terrainType']
specs=json.load(open(ROOT+'/playback/game-ui/work/w1-world-gpu/scripts/specs18.json'))
CAM=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
SHOT=ROOT+'/playback/game-ui/work/w5-r14-hudnext/shots/live18'
x0,y0,x1,y1=340,100,1530,940
def terrain_at(f):
    t=list(init)
    for ch in m['changes']:
        if ch['frame']>f: break
        for tt in ch['tiles']: t[tt[0]]=tt[4]
    return t
def typegrid(sp):
    t=terrain_at(sp['frame']); u,v,s=sp['u'],sp['v'],sp['s']
    ys,xs=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    A=(xs-960)/(48*s)+u; B=(ys-540)/(48*s)+v
    xx=(A-2*B)/2; yy=(A+2*B)/2
    xi=np.round(xx).astype(int); yi=np.round(yy).astype(int)
    ok=(xi>=0)&(xi<W)&(yi>=0)&(yi<H)
    g=np.zeros(xs.shape,np.int32); g[ok]=np.array(t)[yi[ok]*W+xi[ok]]
    # only keep pixel if inside tile center diamond (|dx|/1+|dy|? small): use distance to nearest tile center in screen coords
    cx=(xx-xi); cy=(yy-yi)
    # tile local coords: world offsets
    dx=xi+0.5-xx; dy=yi+0.5-yy
    # diamond test for tile shape: |dx+dy|<0.5 and |dy-dx|<0.5? in tile coords u=x+y, v=(y-x)/2 -> screen dx=96*(dx+dy), dy=48*(dy-dx)
    inside=(np.abs(dx+dy)<0.42)&(np.abs(dy-dx)<0.84)
    # also exclude castle/units? no
    return g,inside
if __name__=='__main__':
    for si in [8,10,0,17]:
        sp=specs[si]; n=f'{si+1:02d}'
        g,inside=typegrid(sp)
        R=np.asarray(Image.open(ROOT+'/playback/reference/'+CAM[si]['path']).convert('RGB')).astype(np.float32)[y0:y1,x0:x1]
        C=np.asarray(Image.open(f'{SHOT}/default-hd-{n}.png').convert('RGB')).astype(np.float32)[y0:y1,x0:x1]
        print('==',n,sp['frame'])
        for ty in np.unique(g):
            mk=(g==ty)
            if mk.sum()<200: continue
            mi=mk&inside
            print(f' type {ty}: px {int(mk.sum())} inside {int(mi.sum())} | ref mean {R[mi].mean(0).round(1)} cand mean {C[mi].mean(0).round(1)} | ref luma std {R[mi].mean(1).std():.1f} cand std {C[mi].mean(1).std():.1f}')
        # overlay image: ref|cand|typemap
        pal={6:(80,80,80),48:(255,0,255),89:(0,255,0),110:(0,128,255),7:(255,255,0),8:(0,255,255)}
        tm=np.zeros((y1-y0,x1-x0,3),np.uint8)
        for ty,col in pal.items(): tm[g==ty]=col
        out=np.concatenate([R,tm],axis=1).astype(np.uint8) if False else np.concatenate([R.astype(np.uint8),tm],axis=1)
        Image.fromarray(out).save(f'{ROOT}/playback/game-ui/work/w1-r15-world-probe/analysis/typemap-{n}.png')
