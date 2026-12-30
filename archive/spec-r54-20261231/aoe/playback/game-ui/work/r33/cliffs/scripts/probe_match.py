from PIL import Image
import numpy as np, json
base=Image.open("shots/base-f8700.png").convert("RGB")
p0=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p000.png").convert("RGBA")
p1=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/pages/1575/p001.png").convert("RGBA")
v=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack-lite/viewer/sprite-1575.json"))
cam=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/camera.json"))["frames"][8700]
# candidate objects
for cid,x,y,f in [(12,118.5,13.5,19),(14,118.5,10.5,2),(16,118.5,7.5,1),(18,118.5,4.5,2)]:
    sx=960+((x+y)-cam[0])*48; sy=540+(((y-x)/2)-cam[1])*48
    row=v["frames"][f]; page,gx,gy,gw,gh,ax,ay=row[:7]
    src=(p0 if page==0 else p1).crop((gx,gy,gx+gw,gy+gh))
    a=np.array(src); alpha=a[:,:,3]>=128
    best=None
    for dx in range(int(sx-152)-20, int(sx-152)+21, 3):
        for dy in range(int(sy-128)-20, int(sy-128)+21, 3):
            # clip
            x0,y0=max(0,dx),max(0,dy); x1,y1=min(1920,dx+304),min(1080,dy+228)
            if x1<=x0 or y1<=y0: continue
            b=np.array(base.crop((x0,y0,x1,y1))).astype(int)
            aa=a[y0-dy:y1-dy, x0-dx:x1-dx, :3].astype(int); al=alpha[y0-dy:y1-dy, x0-dx:x1-dx]
            if al.sum()<50: continue
            d=np.abs(aa-b).sum(axis=2)[al]
            sc=float((d<30).mean())
            if best is None or sc>best[0]: best=(sc,dx,dy,float(d.mean()))
    print(cid,f,"anchor",round(sx,1),round(sy,1),"int predicted",int(sx-152),int(sy-128),"best match frac(<30)",round(best[0],3),"at",best[1],best[2],"mean",round(best[3],1))
