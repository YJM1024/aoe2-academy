"""撤证后从 09F 独算支撑缺失集合，再核两屏实际显示的完整句。只核列出的合成开关。"""
from pathlib import Path
import csv,itertools,json,re
N=Path(__file__).resolve().parent
Q=N.parent/'09-ai-review'
def read(path):
    with path.open(encoding='utf-8',newline='') as src:return list(csv.DictReader(src))
def view(w):
    shots={}
    for i,t in enumerate(json.loads((N/f'visits/report-{w}.json').read_bytes())['results'],1):
        if t['kind']!='mark' or t['label']!='R02 逐句快照':continue
        a=t['actual']
        key=(a['control'],a['breach'],a['end'])
        assert key not in shots and type(key[0])==type(key[1])==bool
        shots[key]=i,a['lines']
    return shots
def rows():
    whole={r['id']:r['text'] for r in read(Q/'09F-sentences.csv')}
    claims=read(Q/'09F-claims.csv')
    assert len(whole)==109 and len(claims)==349
    sources={n:[(q['claim'],set(q['support'].split())) for q in claims if q['sentence']==n] for n in whole}
    states=list(itertools.product((True,False),(True,False),('ok','gap','none')))
    wide,thin=view(1440),view(390)
    assert set(wide)==set(thin)==set(states)
    impacted=set();variants=set()
    for key in states:
        control,breach,end=key
        a,w=wide[key];b,h=thin[key]
        assert set(w)==set(h)==set(whole) and w==h,key
        lost=set()
        if not control:lost.update(['E07.block','E07.obstruction'])
        if not breach:lost.add('E09.breach')
        if end!='ok':lost.update(['E11.end','E11.sequence'])
        if end=='none':lost.update(['E11.last','E11.resign','E11.event'])
        for n,original in whole.items():
            blocked=tuple(j for j,z in sources[n] if lost&z)
            survivors=tuple(j for j,z in sources[n] if not lost&z)
            actual=w[n]
            assert actual and isinstance(actual,str)
            if blocked:
                impacted.add(n);variants.add((n,survivors))
            related=(n=='F102' and end!='ok') or (n=='F106' and not control) or (n=='F312' and not breach)
            different=actual!=original
            assert different==bool(blocked or related),(key,n,actual,original)
            if not different:continue
            if not breach and n=='F706':
                assert '22' in actual and '交接' in actual and '前者' not in actual and '后者' not in actual,actual
            if not control and n=='F311' and breach:
                assert re.search('玩家二|B 方|B方',actual),actual
            if n=='F310' and '25:58' in actual:
                assert '近路' in actual and re.search('假设|假定|若|设想|假如',actual),actual
            if end!='ok' and n in ('F103','F215','F313'):
                assert '玩家二获胜' not in actual and '28:00' not in actual,actual
            yield {'控制轨':'有' if control else '缺','破口':'有' if breach else '缺',
                   '结算':{'ok':'完整','gap':'撤结束及顺序','none':'撤整组'}[end],'句':n,
                   '缺支撑子句':' '.join(blocked) or '-','仍有直接支撑':' '.join(survivors) or '-',
                   '改读原因':'缺支撑' if blocked else '上下文防误读',
                   '宽屏记录号':str(a),'窄屏记录号':str(b),'两屏实读':actual}
    assert (len(impacted),len(variants),sum(bool(t) for n,t in variants))==(33,45,36)
if __name__=='__main__':
    result=list(rows())
    assert result==read(N/'13C1-withdraw.csv')
    print('撤证 12 组合 × 109 句 × 2 屏。33 句的 45 种直接支撑变化，含上下文改写的对照行',len(result))
