"""Scenario calculator in USD. Adjust --points, --hard, --audit, --knowledge.
Example: python3 research/analysis_budget.py --minutes 40 --points 4 --hard 1
"""
import argparse
from pathlib import Path
import json

# Per million text tokens, short context, standard. See SYSTEM.md.
RATES = {'luna':(0.10,0.50), 'sol':(2,10), 'astra':(8,40)}
E = json.loads(Path(__file__).with_name('analysis_probe_result.json').read_text())['medians']


def estimate(minutes, points, hard, audit=0.1, knowledge=0.1, matches=10000, extra=2208):
    if not 0<=hard<=points or min(matches,audit,knowledge,extra)<0:
        raise ValueError("Invalid volume")
    rows = [
        ('scan','luna',1,E[str(minutes)]['indexed']+extra,2400,600),
        ('strategy','sol',1,5500,1200,600),
        ('point','sol',points-hard,2300,450,300),
        ('complex','astra',hard,3500,800,600),
        ('blind_audit','sol',audit,4000,600,400),
        ('knowledge','astra',knowledge,8000,1200,800)]
    tin=visible=reason=calls=usd=0
    costs={}
    for name,model,n,x,y,r in rows:
        a,b=RATES[model]
        price=n*(x*a+(y+r)*b)/1e6
        calls+=n
        tin+=x*n
        visible+=y*n
        reason+=r*n
        usd+=price
        costs[name]=round(price,7)
    all_astra = (tin*RATES['astra'][0]+(visible+reason)*RATES['astra'][1])/1e6
    return dict(mean_calls=round(calls,4),input=tin,visible=visible,reasoning=reason,
                tokens=tin+visible+reason,usd_by_step=costs,standard_each=round(usd,7),
                matches=matches, total_tokens=round(matches*(tin+visible+reason)),
                standard_usd=round(usd*matches,2), batch_usd=round(usd*matches/2,2),
                all_astra_batch_usd=round(all_astra*matches/2,2))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k,t,d in [('minutes',int,40),('points',int,4),('hard',int,1),('audit',float,.1),
                  ('knowledge',float,.1),('matches',int,10000),('extra',int,2208)]:
        p.add_argument('--'+k,type=t,default=d,choices=[30,40,60] if k=='minutes' else None)
    print(json.dumps(estimate(**vars(p.parse_args())),indent=2))
