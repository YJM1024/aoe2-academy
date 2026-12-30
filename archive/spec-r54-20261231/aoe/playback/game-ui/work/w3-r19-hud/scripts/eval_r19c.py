import numpy as np, sys
from PIL import Image
R='/Users/yangjunmin/dsh-workspaces/aoe'
tag=sys.argv[1] if len(sys.argv)>1 else 'r19c'; fr=sys.argv[2] if len(sys.argv)>2 else '01'
ref=np.asarray(Image.open(R+'/playback/reference/game/01-opening-hud-world072s.png').convert('RGB'),dtype=np.float32)
def L(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
def ssim(a,b):
    # global-window SSIM on luma
    from numpy.lib.stride_tricks import sliding_window_view
    k=7; c1=(0.01*255)**2; c2=(0.03*255)**2
    wa=sliding_window_view(a,(k,k)); wb=sliding_window_view(b,(k,k))
    ma=wa.mean((-2,-1)); mb=wb.mean((-2,-1)); va=wa.var((-2,-1)); vb=wb.var((-2,-1)); cov=((wa-ma[...,None,None])*(wb-mb[...,None,None])).mean((-2,-1))
    return (((2*ma*mb+c1)*(2*cov+c2))/((ma**2+mb**2+c1)*(va+vb+c2))).mean()
def load(t,f):
    if t=='ref': return ref
    return np.asarray(Image.open(f'shots/{t}/{t}-hd-{f}.png').convert('RGB'),dtype=np.float32)
for t in ['base','r19b',tag]:
    im=load(t,fr); print('==',t)
    for nm,(x0,x1,y0,y1) in {'emblem':(279,304,930,950),'colbox':(303,322,930,1048),'drop':(322,334,930,1048),'age':(273,292,930,1048),'rt_row1_left':(274,334,931,948),'bc_leftcol':(258,362,925,1040)}.items():
        a=ref[y0:y1,x0:x1]; b=im[y0:y1,x0:x1]
        print(f'  {nm:13s} maeRGB {np.abs(a-b).mean():6.2f}  ssimL {ssim(L(a),L(b)):.4f}')
    # idle digit region
    x0,x1,y0,y1=538,556,26,46; a=ref[y0:y1,x0:x1]; b=im[y0:y1,x0:x1]; print(f'  {"idle_digit":13s} maeRGB {np.abs(a-b).mean():6.2f}  ssimL {ssim(L(a),L(b)):.4f}')
# digit bbox for r19c idle
im=load(tag,fr)
for nm,x0 in [('ref',None)]:
    pass
def mask_digit(im,isref):
    out=[]
    for y in range(28,44):
        out.append(''.join('#' if (min(im[y,x])>215 if isref else (im[y,x].mean()>180)) else '.' for x in range(540,556)))
    return '\n'.join(out)
print('ref digit:\n'+mask_digit(ref,True)); print(tag+' digit:\n'+mask_digit(im,False))
