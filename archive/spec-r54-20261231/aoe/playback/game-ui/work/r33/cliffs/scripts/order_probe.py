from PIL import Image
import numpy as np, json
base=np.array(Image.open("shots/base-f8700.png").convert("RGB")).astype(float)
p1=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p001.png").convert("RGBA")
p0=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p000.png").convert("RGBA")
v=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/viewer/sprite-1575.json"))
cam=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/camera.json"))["frames"][8700]
C=[(19,118.5,1.5,18),(18,118.5,4.5,2),(16,118.5,7.5,1),(14,118.5,10.5,2),(12,118.5,13.5,19)]

def bilinear(cell, dx, dy, W, H):
    h,w=cell.shape[:2]
    x0=int(np.floor(dx)); y0=int(np.floor(dy)); x1=int(np.ceil(dx+w))+1; y1=int(np.ceil(dy+h))+1
    xs=np.arange(max(0,x0), min(W,x1)); ys=np.arange(max(0,y0), min(H,y1))
    X,Y=np.meshgrid(xs,ys); sx=X-dx; sy=Y-dy
    i0=np.floor(sx).astype(int); j0=np.floor(sy).astype(int); tu=(sx-i0)[...,None]; tv=(sy-j0)[...,None]
    c=cell.astype(float); al=c[:,:,3:4]/255.0; cpre=c[:,:,:3]*al
    def g(i,j,arr):
        o=np.zeros(i.shape+arr.shape[2:]); ok=(i>=0)&(i<w)&(j>=0)&(j<h); o[ok]=arr[j[ok],i[ok]]; return o
    col=g(i0,j0,cpre)*(1-tu)*(1-tv)+g(i0+1,j0,cpre)*tu*(1-tv)+g(i0,j0+1,cpre)*(1-tu)*tv+g(i0+1,j0+1,cpre)*tu*tv
    a=(g(i0,j0,al)*(1-tu)*(1-tv)+g(i0+1,j0,al)*tu*(1-tv)+g(i0,j0+1,al)*(1-tu)*tv+g(i0+1,j0+1,al)*tu*tv)[...,0]
    return {int(y):{int(x):(col[yi,xi],a[yi,xi]) for xi,x in enumerate(xs)} for yi,y in enumerate(ys)}

covers={}
for cid,x,y,f in C:
    sx=960+((x+y)-cam[0])*48; sy=540+(((y-x)/2)-cam[1])*48
    row=v["frames"][f]; page,gx,gy,gw,gh,ax,ay=row[:7]
    cell=np.array((p0 if page==0 else p1).crop((gx,gy,gx+gw,gy+gh)))
    d=bilinear(cell,sx-152.0,sy-128.0,1920,1080)
    covers[cid]={(xx,yy):val for yy,r in d.items() for xx,val in r.items()}

def both(a,b):
    pts=[p for p in covers[a] if p in covers[b] and covers[a][p][1]>=0.999 and covers[b][p][1]>=0.999]
    return pts

pairs=[(19,18),(18,16),(16,14),(14,12),(19,16),(12,16)]
for a,b in pairs:
    pts=both(a,b)
    if not pts: print(a,b,"no overlap"); continue
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    c=lambda p:(covers[p[0]][p][0]+covers[p[1]][p][0])/2
    da=[]; db=[]
    for p in pts:
        obs=base[p[1],p[0]]
        da.append(np.abs(covers[a][p][0]-obs).sum()); db.append(np.abs(covers[b][p][0]-obs).sum())
    da=np.array(da); db=np.array(db)
    print(f"{a} vs {b}: overlap px={len(pts)} bbox=({min(xs)},{min(ys)},{max(xs)},{max(ys)}) madA={da.mean():.1f} madB={db.mean():.1f} closerA={(da<db).mean():.2f} closerB={(db<da).mean():.2f}")
