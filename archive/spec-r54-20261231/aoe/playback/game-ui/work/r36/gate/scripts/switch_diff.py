from PIL import Image
import numpy as np, os, json
G='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r36/gate/shots/'
def L(p): return np.asarray(Image.open(G+p).convert('RGB')).astype(int)
pairs=[('switch-default-gpu.png','switch-colorlight0.png','world topleft 340,100 1530x940',(340,100,1870,1040)),
       ('switch-default-gpu.png','switch-hudfix0.png','topbar 0,0,1920x48',(0,0,1920,48)),
       ('switch-default-gpu.png','switch-hudfix0.png','bottombar 0,1012,1920,68',(0,1012,1920,1080)),
       ('switch-default-gpu.png','switch-hudfix0.png','world',(340,100,1530,940)),
       ('switch-default-gpu.png','switch-default-gpu-force2d.png','whole',(0,0,1920,1080)),
       ('switch-default.png','switch-default-gpu.png','whole(noGPU-vs-GPU)',(0,0,1920,1080))]
for a,b,name,roi in pairs:
    A=L(a); B=L(b)
    if A.shape!=B.shape: print(name,'shape mismatch',A.shape,B.shape); continue
    x0,y0,w,h=roi
    d=np.abs(A[y0:y0+h,x0:x0+w]-B[y0:y0+h,x0:x0+w]).astype(int)
    mae=d.mean(); mx=int(d.max()); px=int((d.sum(2)>0).sum())
    print(f'{name}: MAE {mae:.3f} maxdiff {mx} changedpx {px}')
# gamemusic0 vs default: pixel identical?
A=L('switch-gamemusic0.png'); B=L('switch-default-gpu.png')
d=np.abs(A-B); print('gamemusic0 vs default: MAE %.4f maxdiff %d'%(d.mean(),d.max()))
A=L('switch-force2d.png'); B=L('switch-default-gpu.png')
d=np.abs(A-B); print('force2d-after vs default: MAE %.4f maxdiff %d'%(d.mean(),d.max()))
