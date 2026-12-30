import json, sys, hashlib, numpy as np
sys.path.insert(0,'verification/pixel-baseline')
import measure_ssim as M
from PIL import Image
W='playback/game-ui/work/w1-r25-world'
refs=['playback/reference/'+r['path'] for r in json.load(open('playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
def rgb(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.float64)
def luma(p): return M.rgb_to_luma(rgb(p))
SL=(slice(100,940),slice(340,1530))
label=sys.argv[1]; d=sys.argv[2] if len(sys.argv)>2 else W+'/shots'
base=json.load(open(W+'/analysis/r24_ref_scores.json'))
rows=[]
for i in range(1,19):
    r=luma(refs[i-1]); c=luma(f'{d}/{label}-hd-{i:02d}.png')
    world=M.mean_ssim_luma(r[SL],c[SL]); full=M.mean_ssim_luma(r,c)
    # MAE world in 8-bit (mean abs luma + RGB MAE)
    R=rgb(refs[i-1])[SL]; C=rgb(f'{d}/{label}-hd-{i:02d}.png')[SL]
    mae=float(np.abs(R-C).mean()); mal=float(np.abs(r[SL]-c[SL]).mean())
    rows.append(dict(i=i,world=world,full=full,mae=mae,mal=mal,dworld=world-base['world'][i-1],dfull=full-base['full'][i-1]))
for x in rows: print(f"hd-{x['i']:02d} world {x['world']:.5f} ({x['dworld']:+.5f}) full {x['full']:.5f} ({x['dfull']:+.5f}) mae {x['mae']:.2f} mal {x['mal']:.2f}")
w=np.array([x['world'] for x in rows]); f=np.array([x['full'] for x in rows])
print(f"MEAN world {w.mean():.6f} (R24 {np.mean(base['world']):.6f}, d {w.mean()-np.mean(base['world']):+.6f})  full {f.mean():.6f} (R24 {np.mean(base['full']):.6f}, d {f.mean()-np.mean(base['full']):+.6f})")
print('world wins',sum(x['dworld']>0 for x in rows),'/18, min',min(x['dworld'] for x in rows), 'full wins',sum(x['dfull']>0 for x in rows))
json.dump({'label':label,'at':__import__('datetime').datetime.now().isoformat(),'rows':rows,'mean_world':float(w.mean()),'mean_full':float(f.mean())},open(f'{W}/analysis/score-{label}.json','w'),indent=1)
