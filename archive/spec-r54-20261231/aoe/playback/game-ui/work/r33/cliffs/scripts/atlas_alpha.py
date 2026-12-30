from PIL import Image
import numpy as np, json
meta=json.load(open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack/sprites/1575/meta.json"))
img=Image.open("/Users/yangjunmin/dsh-workspaces/aoe/playback/assetpack/sprites/1575/atlas-main.png").convert("RGBA")
a=np.array(img)
print("atlas size", img.size)
for i in range(24):
    x=i*304
    cell=a[:, x:x+304]
    op=(cell[:,:,3]>0).sum()
    print(i, "opaque px", int(op), "coverage", round(float(op)/(304*228),3))
