import json, numpy as np, sys
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
specs=json.load(open('scripts/specs18.json'))
visdir='analysis/vis'
def ssim_map(a,b,C1=6.5025,C2=58.5225,win=11,sigma=1.5):
    # gaussian window ssim map (same as measure_ssim uses uniform? approximate with gaussian)
    import cv2
    a=a.astype(np.float64); b=b.astype(np.float64)
    k=cv2.getGaussianKernel(win,sigma); W=k@k.T
    mu1=cv2.filter2D(a,-1,W, borderType=cv2.BORDER_REFLECT); mu2=cv2.filter2D(b,-1,W, borderType=cv2.BORDER_REFLECT)
    s1=cv2.filter2D(a*a,-1,W, borderType=cv2.BORDER_REFLECT)-mu1*mu1
    s2=cv2.filter2D(b*b,-1,W, borderType=cv2.BORDER_REFLECT)-mu2*mu2
    s12=cv2.filter2D(a*b,-1,W, borderType=cv2.BORDER_REFLECT)-mu1*mu2
    return ((2*mu1*mu2+C1)*(2*s12+C2))/((mu1*mu1+mu2*mu2+C1)*(s1+s2+C2)), mu1, mu2
C1=6.5025; C2=58.5225
# official-ish: use measure_ssim module if importable
try:
    sys.path.insert(0, ROOT+'/verification/pixel-baseline')
    import measure_ssim as MS
    print('measure_ssim attrs:', [x for x in dir(MS) if not x.startswith('_')][:30])
except Exception as e:
    print('no measure_ssim import', e)
specs=json.load(open('scripts/specs18.json'))
res={}
for pol in ['union','p1','team1']:
    agg={c:{'n':0.0,'loss':0.0,'ref':0.0,'cand':0.0} for c in (0,1,2)}
    per=[]
    for sp in specs:
        name=sp['name']; u,v,s=sp['u'],sp['v'],sp['s']
        ref=np.asarray(Image.open(ROOT+'/playback/reference/'+json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][int(name[3:])-1]['path']).convert('L'))
        cand=np.asarray(Image.open('../w5-r26-promotion-gate/shots/new/new-'+name+'.png').convert('L'))
        refc=np.asarray(Image.open(ROOT+'/playback/reference/'+json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][int(name[3:])-1]['path']).convert('RGB'))
        candc=np.asarray(Image.open('../w5-r26-promotion-gate/shots/new/new-'+name+'.png').convert('RGB'))
        yr=MS.rgb_to_luma(refc); yc=MS.rgb_to_luma(candc)
        sm=MS.ssim_map_luma(yr,yc); ref=yr; cand=yc
        Y,X=np.mgrid[100:940,340:1530]
        U=u+(X-960)/(48*s); V=v+(Y-540)/(48*s)
        tx=np.floor((U-2*V)/2).astype(int); ty=np.floor((U+2*V)/2).astype(int)
        raw=np.frombuffer(open(f'{visdir}/{pol}-{sp["frame"]}.bin','rb').read(),dtype=np.uint8)
        cl=np.zeros(14400,dtype=np.uint8)
        for i in range(14400): cl[i]=(int(raw[i>>2])>>((i&3)*2))&3
        inbox=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
        cls=np.full(tx.shape,3,dtype=np.uint8)
        cls[inbox]=cl[ty[inbox]*120+tx[inbox]]
        r=ref[100:940,340:1530]; c=cand[100:940,340:1530]; ss=sm[100:940,340:1530]
        d={'name':name}
        for k in (0,1,2,3):
            m=cls==k
            n=int(m.sum()); loss=float((1-ss[m]).sum())
            d[str(k)]=[n, round(loss,1), round(float(r[m].mean()),2) if n else None, round(float(c[m].mean()),2) if n else None, round(float(ss[m].mean()),4) if n else None]
            if k<3 and n:
                a=agg[k]; a['n']+=n; a['loss']+=loss; a['ref']+=float(r[m].sum()); a['cand']+=float(c[m].sum())
        per.append(d)
    tot=sum(a['n'] for a in agg.values())
    summary={str(k):{'share_px':round(a['n']/tot,4),'loss_share':round(a['loss']/sum(x['loss'] for x in agg.values()),4),'ssim':round(1-a['loss']/a['n'],4),'ref_mean':round(a['ref']/a['n'],2),'cand_mean':round(a['cand']/a['n'],2)} for k,a in agg.items()}
    res[pol]={'summary':summary,'per_frame':per}
    print(pol, json.dumps(summary))
    for d in per: print(' ',d['name'],{k:d[k] for k in ('0','1','2','3') if d[k][0]})
json.dump(res,open('analysis/fogclass.json','w'),indent=1)
