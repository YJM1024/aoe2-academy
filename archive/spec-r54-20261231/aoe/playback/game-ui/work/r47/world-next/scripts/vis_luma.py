import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
for pol in ('union','p1'):
    print('== policy',pol)
    for i in (0,7,16,17):
        sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']; key='%02d'%(i+1)
        pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol][key])),dtype=np.uint8)
        grid=np.zeros(14400,dtype=np.uint8)
        for j in range(14400): grid[j]=(int(pk[j>>2])>>((j&3)*2))&3
        grid=grid.reshape(120,120)
        R=luma(np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64))
        C=luma(np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64))
        vals={0:[],1:[],2:[]}
        cnt={0:grid.size,1:0,2:0}
        for ty in range(120):
            for tx in range(120):
                if 0<=ty<120 and 0<=tx<120:
                    cnt[int(grid[ty,tx])]+=1 if False else 0
        flat=grid.ravel(); import collections; print(' frame',key,'counts',collections.Counter(flat.tolist()))
        # sample grid pixel centers projected to screen (approx)
        for ty in range(120):
            for tx in range(120):
                uu=tx+0.5+ty+0.5; vv=(ty-tx)/2
                sx=int(round(960+(uu-u-0.5)*48*s)); sy=int(round(540+(vv-v)*48*s))
                if 350<=sx<1520 and 110<=sy<930:
                    vals[int(grid[ty,tx])].append((R[sy,sx],C[sy,sx]))
        for cls in (0,1,2):
            if len(vals[cls])<20: continue
            a=np.array(vals[cls]); print('  class',cls,'n',len(a),'ref %.1f cand %.1f ratio %.3f'%(a[:,0].mean(),a[:,1].mean(),a[:,0].mean()/max(a[:,1].mean(),1e-6)))
