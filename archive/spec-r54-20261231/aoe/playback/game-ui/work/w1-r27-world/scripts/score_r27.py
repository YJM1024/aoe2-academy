import json, sys, numpy as np, datetime
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/verification/pixel-baseline')
import measure_ssim as M
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
refs = [ROOT+'/playback/reference/'+r['path'] for r in json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]]
SL=(slice(100,940),slice(340,1530))
def rgb(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.float64)
# args: label=pattern (with {i}) pairs
out={}
for a in sys.argv[1:]:
    label,pattern=a.split('=',1)
    rows=[]
    for i in range(1,19):
        p=pattern.format(i=i)
        r=rgb(refs[i-1]); c=rgb(p)
        rl=M.rgb_to_luma(r); cl=M.rgb_to_luma(c)
        sm=M.ssim_map_luma(rl,cl)
        world=float(M.mean_ssim_luma(rl[SL],cl[SL])); full=float(M.mean_ssim_luma(rl,cl))
        rows.append({'i':i,'file':p,'world':world,'full':full,'mae':float(np.abs(r[SL]-c[SL]).mean()),'mal':float(np.abs(rl[SL]-cl[SL]).mean())})
    out[label]=rows
    w=np.array([x['world'] for x in rows]); f=np.array([x['full'] for x in rows])
    print(f"{label:12s} n={len(rows)} world {w.mean():.6f} full {f.mean():.6f} min {w.min():.5f} max {w.max():.5f} mae {np.mean([x['mae'] for x in rows]):.3f}")
    print('  per-frame', ' '.join(f"{x['world']:.4f}" for x in rows))
out['_at']=datetime.datetime.now().isoformat()
json.dump(out,open('analysis/r27_scores_'+('_'.join(x.split('=')[0] for x in sys.argv[1:]))+'.json','w'),indent=1)
