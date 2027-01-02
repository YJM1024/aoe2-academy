"""13C 历次专业退回逐项查证。只核对索引与真实观察，不判定业务语义。"""
from pathlib import Path
import json,csv,hashlib
N=Path(__file__).resolve().parent
def read(f):
    with f.open(encoding='utf8',newline='') as s:return list(csv.DictReader(s))
def sets(items):
    for p in items.split():
        a,*b=map(int,p.split('..'))
        assert a>=1 and len(b)<2 and (not b or a<b[0])
        yield from range(a,b[0]+1 if b else a+1)
if __name__=='__main__':
    rows=read(N/'13C1-retest.csv')
    cache={};index={};h=hashlib.sha256((N/'index.html').read_bytes()).hexdigest()
    for t in rows:
        ref=(t['历史版次'],t['岗位'],int(t['原意见序号']))
        width=int(t['宽度'])
        f=t['日志']
        if f not in cache:cache[f]=json.loads((N/f).read_bytes())
        log=cache[f]
        assert log['version']==h and log['width']==width and log['status']==0
        assert f=="visits/"+log['role']+'-'+str(width)+'.json'
        ns=list(sets(t['比较序号']))
        assert ns==sorted(set(ns)) and ns
        tests=[log['results'][i-1] for i in ns]
        assert all(r['kind']=='check' and json.dumps(r['expected'],sort_keys=True,allow_nan=False)==json.dumps(r['actual'],sort_keys=True,allow_nan=False) for r in tests)
        assert sorted({r['id'] for r in tests})==t['验例'].split()
        assert tests[0]['label']==t['首个观察点']
        assert t['应保留和应拒绝'] and t['复核组']
        k=index.setdefault(ref,set())
        k.add(width)
    assert index and all(w=={390,1440} for w in index.values())
    first=[r for r in index if r[0]=='aed3209c76b5c06f']
    assert len(first)==24 and len({k for _,k,_ in first})==12
    print('复核独立意见，含非阻断项',len(index),'条。宽窄观察索引',len(rows),'条。原始裁决和人工复判另存。')
