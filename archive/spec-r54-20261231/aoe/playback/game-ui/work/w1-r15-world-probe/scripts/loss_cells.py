import sys, json, numpy as np
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0,ROOT+'/verification/pixel-baseline'); import measure_ssim as ms
CAM=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
SHOT=ROOT+'/playback/game-ui/work/w5-r14-hudnext/shots/live18'
x0,y0,x1,y1=340,100,1530,940
def L(p): return ms.rgb_to_luma(ms.load_rgb_1920x1080(p))
for i in [1,4,9,11,16,18]:
    n=f'{i:02d}'
    R=L(ROOT+'/playback/reference/'+CAM[i-1]['path']); C=L(f'{SHOT}/default-hd-{n}.png')
    sm=ms.ssim_map_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1])
    h,w=sm.shape; gh,gw=6,6
    print(f'== frame {n} world ssim {sm.mean():.4f} loss {1-sm.mean():.4f}')
    print('   per-cell loss (1-ssim) rows top->bottom:')
    for gy in range(gh):
        row=[]
        for gx in range(gw):
            c=sm[gy*h//gh:(gy+1)*h//gh, gx*w//gw:(gx+1)*w//gw]
            row.append(f'{1-c.mean():.3f}')
        print('  '+' '.join(row))
    # abs diff per cell
    d=np.abs(R[y0:y1,x0:x1]-C[y0:y1,x0:x1])
    print('   per-cell MAE:')
    for gy in range(gh):
        print('  '+' '.join(f'{d[gy*h//gh:(gy+1)*h//gh, gx*w//gw:(gx+1)*w//gw].mean():5.1f}' for gx in range(gw)))
