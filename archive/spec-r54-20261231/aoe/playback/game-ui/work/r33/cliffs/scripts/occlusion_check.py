from PIL import Image
import numpy as np, json
base=np.array(Image.open("shots/base-f8700.png").convert("RGB")).astype(float)
p1=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p001.png").convert("RGBA")
p0=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p000.png").convert("RGBA")
v=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/viewer/sprite-1575.json"))
cam=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/camera.json"))["frames"][8700]
import importlib.util,sys
spec=importlib.util.spec_from_file_location("bp","scripts/bilinear_probe.py")
# reimplement compactly
def bilinear(cell, dx, dy, W, H):
    h,w=cell.shape[:2]
    x0=int(np.floor(dx)); y0=int(np.floor(dy)); x1=int(np.ceil(dx+w))+1; y1=int(np.ceil(dy+h))+1
    xs=np.arange(max(0,x0), min(W,x1)); ys=np.arange(max(0,y0), min(H,y1))
    X,Y=np.meshgrid(xs,ys)
    sigu=X-dx; sigv=Y-dy
    i0=np.floor(sigu).astype(int); j0=np.floor(sigv).astype(int)
    tu=(sigu-i0)[...,None]; tv=(sigv-j0)[...,None]
    c=cell.astype(float)/255.0; c=c[:,:,:3]*c[:,:,3:4]; al=cell[:,:,3].astype(float)/255.0
    def g(i,j,arr):
        out=np.zeros(i.shape+(arr.shape[2],)); ok=(i>=0)&(i<w)&(j>=0)&(j<h); out[ok]=arr[j[ok],i[ok]]; return out
    a=(g(i0,j0,al[...,None])*(1-tu)*(1-tv)+g(i0+1,j0,al[...,None])*tu*(1-tv)+g(i0,j0+1,al[...,None])*(1-tu)*tv+g(i0+1,j0+1,al[...,None])*tu*tv)
    return xs,ys,a[...,0]
C=[(19,118.5,1.5,18),(18,118.5,4.5,2),(16,118.5,7.5,1),(14,118.5,10.5,2),(12,118.5,13.5,19)]
pred=np.zeros((1080,1920,3)); alpha=np.zeros((1080,1920))
for cid,x,y,f in C:
    sx=960+((x+y)-cam[0])*48; sy=540+(((y-x)/2)-cam[1])*48
    dx=sx-152.0; dy=sy-128.0
    row=v["frames"][f]; page,gx,gy,gw,gh,ax,ay=row[:7]
    cell=np.array((p0 if page==0 else p1).crop((gx,gy,gx+gw,gy+gh)))
    xs,ys,a=bilinear(cell,dx,dy,1920,1080)
    full=a>=0.999
    # compute bilinear color too (simplified recompute) -- skip color; report coverage
    alpha[np.ix_(ys,xs)]+=a
print("union alpha>=0.999 px:", int((alpha>=0.999).sum()))
# where alpha>=0.999, fraction of shot pixels "good": compute by re-running color pred per object in order
# do a full composite prediction
def render_all():
    out=np.zeros((1080,1920,3)); al=np.zeros((1080,1920))
    # draw order: 19,18,16,14,12 (depth asc)
    for cid,x,y,f in C:
        sx=960+((x+y)-cam[0])*48; sy=540+(((y-x)/2)-cam[1])*48
        dx=sx-152.0; dy=sy-128.0
        row=v["frames"][f]; page,gx,gy,gw,gh,ax,ay=row[:7]
        cell=np.array((p0 if page==0 else p1).crop((gx,gy,gx+gw,gy+gh)))
        h,w=cell.shape[:2]
        x0=int(np.floor(dx)); y0=int(np.floor(dy)); x1=int(np.ceil(dx+w))+1; y1=int(np.ceil(dy+h))+1
        xs=np.arange(max(0,x0), min(1920,x1)); ys=np.arange(max(0,y0), min(1080,y1))
        X,Y=np.meshgrid(xs,ys); sigu=X-dx; sigv=Y-dy
        i0=np.floor(sigu).astype(int); j0=np.floor(sigv).astype(int); tu=(sigu-i0)[...,None]; tv=(sigv-j0)[...,None]
        c=cell.astype(float)/255.0; c=c[:,:,:3]*c[:,:,3:4]; a0=cell[:,:,3].astype(float)/255.0
        def g(i,j,arr):
            o=np.zeros(i.shape+arr.shape[2:]); ok=(i>=0)&(i<w)&(j>=0)&(j<h); o[ok]=arr[j[ok],i[ok]]; return o
        col=(g(i0,j0,c)*(1-tu)*(1-tv)+g(i0+1,j0,c)*tu*(1-tv)+g(i0,j0+1,c)*(1-tu)*tv+g(i0+1,j0+1,c)*tu*tv)
        a=(g(i0,j0,a0[...,None])*(1-tu)*(1-tv)+g(i0+1,j0,a0[...,None])*tu*(1-tv)+g(i0,j0+1,a0[...,None])*(1-tu)*tv+g(i0+1,j0+1,a0[...,None])*tu*tv)[...,0]
        sub_out=out[np.ix_(ys,xs)]; sub_al=al[np.ix_(ys,xs)]
        out[np.ix_(ys,xs)]=sub_out*(1-a[...,None])+col*255  # premultiplied: col already premult
        al[np.ix_(ys,xs)]=sub_al*(1-a)+a
    return out,al
out,al=render_all()
mask=al>=0.999
d=np.abs(out-base).sum(axis=2)
good=(d<25)&mask
print("masked union px", int(mask.sum()), "good(<25)", round(float(good.sum()/mask.sum()),3))
# visualize good mask and save
vis=np.zeros((1080,1920,3),dtype=np.uint8); vis[mask]= (40,40,40); vis[good]=(0,255,0); vis[mask&~good]=(255,0,0)
Image.fromarray(vis).crop((320,0,1120,320)).save("shots/pred-vs-obs-goodmask-f8700.png")
# where bad: list bounding boxes clusters roughly (rows)
bad=mask&~good
ys,xs=np.where(bad); print("bad px",int(bad.sum()),"bbox",(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None)
# per region: bad fraction by columns blocks
for bx in range(320,1120,80):
    cnt=int(bad[:,bx:bx+80].sum()); tot=int(mask[:,bx:bx+80].sum())
    print(bx,cnt,tot, round(cnt/max(1,tot),2))
