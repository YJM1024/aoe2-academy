from PIL import Image
import numpy as np, json
base=np.array(Image.open("shots/base-f8700.png").convert("RGB")).astype(float)
p1=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p001.png").convert("RGBA")
p0=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p000.png").convert("RGBA")
v=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/viewer/sprite-1575.json"))
cam=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/camera.json"))["frames"][8700]

def bilinear(cell, dx, dy, W, H):
    """Canvas-like bilinear sampling of an RGBA cell drawn at fractional (dx,dy), 1:1 scale, over transparent."""
    h,w=cell.shape[:2]
    x0=int(np.floor(dx)); y0=int(np.floor(dy))
    x1=int(np.ceil(dx+w))+1; y1=int(np.ceil(dy+h))+1
    xs=np.arange(max(0,x0), min(W,x1)); ys=np.arange(max(0,y0), min(H,y1))
    X,Y=np.meshgrid(xs,ys)
    # source index position relative to cell pixel centers: dest center (px+0.5) maps to cell coord (px+0.5-dx); pixel centers at i+0.5
    sigu=X+0.5-dx-0.5  # index space where integer = center of pixel
    sigv=Y+0.5-dy-0.5
    i0=np.floor(sigu).astype(int); j0=np.floor(sigv).astype(int)
    tu=(sigu-i0)[...,None]; tv=(sigv-j0)[...,None]
    c=cell.astype(float)/255.0
    c=c[:,:,:3]*c[:,:,3:4]  # premultiply RGB; alpha channel separate
    al=cell[:,:,3].astype(float)/255.0
    def g(i,j,arr):
        out=np.zeros(i.shape+(arr.shape[2],))
        ok=(i>=0)&(i<w)&(j>=0)&(j<h)
        out[ok]=arr[j[ok],i[ok]]
        return out
    col=(g(i0,j0,c)*(1-tu)*(1-tv)+g(i0+1,j0,c)*tu*(1-tv)+g(i0,j0+1,c)*(1-tu)*tv+g(i0+1,j0+1,c)*tu*tv)
    a=(g(i0,j0,al[...,None])*(1-tu)*(1-tv)+g(i0+1,j0,al[...,None])*tu*(1-tv)+g(i0,j0+1,al[...,None])*(1-tu)*tv+g(i0+1,j0+1,al[...,None])*tu*tv)
    return xs,ys,col,a[...,0]

for cid,x,y,f in [(12,118.5,13.5,19),(14,118.5,10.5,2)]:
    sx=960+((x+y)-cam[0])*48; sy=540+(((y-x)/2)-cam[1])*48
    dx=sx-152.0; dy=sy-128.0
    row=v["frames"][f]; page,gx,gy,gw,gh,ax,ay=row[:7]
    cell=np.array((p0 if page==0 else p1).crop((gx,gy,gx+gw,gy+gh)))
    xs,ys,col,a=bilinear(cell,dx,dy,1920,1080)
    obs=base[np.ix_(ys,xs)]
    full=a>=0.999
    pred=col[full]*255
    d=np.abs(pred-obs[full]).sum(axis=1)
    print("id",cid,"facet",f,"dx",round(dx,3),"dy",round(dy,3),"interior px",int(full.sum()),"bilinear-predicted vs shot: mad",round(float(d.mean()),3),"exact",round(float((d==0).mean()),3))
    # compare with integer-dropped rendering
    for ndx,ndy,tag in [(np.floor(dx),np.floor(dy),"floor"),(np.round(dx),np.round(dy),"round")]:
        xs2,ys2,col2,a2=bilinear(cell,float(ndx),float(ndy),1920,1080)
        obs2=base[np.ix_(ys2,xs2)]
        full2=a2>=0.999
        d2=np.abs(col2[full2]*255-obs2[full2]).sum(axis=1)
        print("   ",tag,int(ndx),int(ndy),"mad",round(float(d2.mean()),3),"exact",round(float((d2==0).mean()),3))
