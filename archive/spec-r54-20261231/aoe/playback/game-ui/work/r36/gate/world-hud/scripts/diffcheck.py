from PIL import Image
import numpy as np, os
os.chdir('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r36/gate/world-hud')
for hid in ['hd-01','hd-04','hd-09','hd-14','hd-18']:
    b=np.asarray(Image.open(f'shots/base/base-{hid}.png').convert('RGB')).astype(int)
    c=np.asarray(Image.open(f'shots/cand/cand-{hid}.png').convert('RGB')).astype(int)
    d=np.abs(b-c).sum(2)
    ys,xs=np.nonzero(d)
    print(hid,'changed px',len(ys),'bbox',(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(ys) else None)
p='../../../r34/verify/shots'
print(p, os.path.isdir(p))
if os.path.isdir(p):
    for hid in ['hd-01','hd-14']:
        f=sorted(x for x in os.listdir(p) if hid in x)
        print(hid, f[:8])
