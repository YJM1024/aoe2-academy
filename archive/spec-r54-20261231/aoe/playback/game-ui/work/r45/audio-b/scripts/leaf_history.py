import json, glob, os, sys
BASE='/Users/yangjunmin/dsh-workspaces/aoe/playback/engine-spec/metrics'
def find(o, ids):
    out=[]
    if isinstance(o,dict):
        if o.get('id') in ids and ('threshold' in o or 'name' in o):
            out.append(o)
        for v in o.values(): out+=find(v,ids)
    elif isinstance(o,list):
        for v in o: out+=find(v,ids)
    return out
ids=set(sys.argv[1].split(',')) if len(sys.argv)>1 else {'B1','B2','B3a','B3b','B4a','B4b','B5a','B5b','B6','E2','E3'}
vers=sys.argv[2].split(',') if len(sys.argv)>2 else ['v2.1','v2.7','v2.9','v2.12','v2.13']
for ver in vers:
    p=os.path.join(BASE,f'replica-metrics-{ver}.json')
    if not os.path.exists(p):
        print('missing',p); continue
    m=json.load(open(p))
    ls=find(m,ids)
    print('==',ver,len(ls))
    for l in ls:
        print(' ',l['id'],'| state:',l.get('state'),'| ratio:',l.get('ratio'),'| name:',l.get('name'))
        print('     thr:',l.get('threshold'))
        print('     rule:',str(l.get('ratio_rule'))[:300])
        print('     measured:',str(l.get('measured'))[:500])
        b=str(l.get('boundary',''))
        print('     boundary:',b[:700].replace('\n',' '))
