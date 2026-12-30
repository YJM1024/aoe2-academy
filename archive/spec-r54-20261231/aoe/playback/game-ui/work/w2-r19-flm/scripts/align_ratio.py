"""Align the viewer off screenshot (flm-trial shots5) to ref11 and test the recovered SLD damage-mask formula."""
import numpy as np, cv2, sys, json
from PIL import Image
W='/Users/yangjunmin/dsh-workspaces/aoe/playback/'
main=np.array(Image.open(W+'assetpack/sprites/8706/atlas-main.png').convert('RGBA')).astype(np.float32)
dmg=np.array(Image.open(W+'assetpack/sprites/8706/atlas-damage.png').convert('RGBA')).astype(np.float32)
mask=np.array(Image.open(W+'assetpack/sprites/8706/atlas-mask.png').convert('L')).astype(np.float32)
print('main',main.shape,'alpha>127',int((main[...,3]>127).sum()),'dmg alpha>0',int((dmg[...,3]>0).sum()),'mask>0',int((mask>0).sum()))
s=1.1824565147198172
gh,gw=main.shape[:2]
dw,dh=round(gw*s),round(gh*s)
print('dw,dh',dw,dh)
# scale sprite RGBA (premultiplied not needed; straight alpha)
main_s=cv2.resize(main[...,:3],(dw,dh),interpolation=cv2.INTER_LINEAR)
a_s=cv2.resize(main[...,3],(dw,dh),interpolation=cv2.INTER_LINEAR)/255.0
off=np.array(Image.open(W+'game-ui/work/flm-trial/shots5/off/off-f6773.png').convert('RGB')).astype(np.float32)
ref=np.array(Image.open(W+'reference/supplement/game/11-battle-destruction-world420s.png').convert('RGB')).astype(np.float32)
print('off',off.shape,'ref',ref.shape)
LO=lambda im: im[...,0]*0.2126+im[...,1]*0.7152+im[...,2]*0.0722
# template match main within a window around the expected area
x0,x1,y0,y1=600,1350,20,560
win=off[y0:y1,x0:x1]
tmpl=main_s.copy()
tma=a_s.copy()
res=cv2.matchTemplate(win,tmpl,cv2.TM_CCORR_NORMED,mask=cv2.merge([a_s,a_s,a_s]) if False else None)
# alpha-aware: use masked CCORR_NORMED
res_m=cv2.matchTemplate(win,tmpl,cv2.TM_CCORR_NORMED,mask=np.repeat(a_s[...,None],3,axis=2))
_,mx,_,loc=cv2.minMaxLoc(res_m)
print('masked ccocr best',loc,'score',mx)
dx,dy=loc[0]+x0,loc[1]+y0
print('dx,dy',dx,dy)
# anchor: cell anchor (180,204) per sprite json: sx=dx+180*s, sy=dy+204*s
print('anchor sx,sy',dx+180*s,dy+204*s)
res['x']=dx;res['y']=dy
np.save('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r19-flm/tmp/align_dxdy.npy',np.array([dx,dy]))
json.dump({'dx':dx,'dy':dy,'dw':dw,'dh':dh,'s':s,'masked_ccorr':mx},open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w2-r19-flm/analysis/align_off_ref11.json','w'),indent=1)
