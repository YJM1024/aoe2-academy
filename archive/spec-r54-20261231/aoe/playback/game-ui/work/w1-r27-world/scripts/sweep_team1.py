import json, numpy as np, sys
sys.path.insert(0,'scripts')
from sim_fogp2 import load, cls_of, hasoog, score, specs, DIM, DARK
import itertools
res={}
for dk in (0.5,0.75,1.0,1.25,1.5):
    for dm in (0.9,1.0,1.1):
        if dm!=1.0 and dk not in (0.75,1.0,1.25): continue
        ss=[]
        for i,sp in enumerate(specs):
            ref,cand=load(i)
            sh=48*sp['s'] if hasoog(sp) else 0
            cl=cls_of(sp,'team1',sh)
            out=cand.copy(); out[cl==0]*=np.clip(DARK*dk,0,1); out[cl==1]*=np.clip(DIM*dm,0,1)
            ss.append(score(out,ref))
        res[f'dk{dk}_dm{dm}']=ss
        print(f'dk{dk}_dm{dm}', round(float(np.mean(ss)),6), 'hd18', round(ss[-1],4), 'hd01', round(ss[0],4), flush=True)
json.dump(res,open('analysis/sweep_team1.json','w'),indent=1)
