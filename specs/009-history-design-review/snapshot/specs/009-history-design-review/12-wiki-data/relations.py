"""核原树、历史 P3 与本段双向追溯。验法语义由读者执行，程序只检查关联、覆盖及不一致。"""
import csv
import re
from collections import Counter
from pathlib import Path
K=Path(__file__).resolve().parent
ROOT=K.parents[2]
T=ROOT/'docs/capabilities'
W=ROOT/'outputs/design-pilot/kpx-01/12/0002/out'

def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def index(rows,key):
    d={r[key]:r for r in rows}
    assert len(d)==len(rows)
    return d

def anchors(doc):
    return {id_:line for line in (T/doc).read_text().splitlines() for id_ in re.findall('<a id="([^"]+)">',line)}

def count(rows,field):
    return Counter(r[field] for r in rows)

def inspect(trace, edges, complete=True):
    orig=read(W/'scope.csv')
    cat=read(T/'entity-map.csv')
    data=index(cat,'点编号')
    n={r['点编号']:str(i) for i,r in enumerate(cat,2)}
    src=index(orig,'点编号')
    tri=index(trace,'点编号')
    keys={k for k,r in data.items() if r['首次需要或历史阶段']=='P3'}
    assert set(tri)==set(src)==keys and len(keys)==108
    assert count(trace,'树')=={'功能':60,'技术':48} and len(count(trace,'主对象ID'))==37
    assert count(trace,'范围')=={'规则设计':25,'供给边界':83}
    assert len(count(trace,'补充理由与验法'))==len(keys)
    m=anchors('mapping.md')
    tree={'功能':anchors('product-tree.md'),'技术':anchors('capability-tree.md')}
    raw={j:(T/p).read_text().splitlines() for j,p in [('功能','product-tree.md'),('技术','capability-tree.md')]}
    f,t=set(),set()
    for i,s in enumerate(orig,2):
        k=s['点编号']; r=tri[k]; a=data[k]
        assert all(r[j]==s[j] for j in s),k
        assert all(r[j]==a[j] for j in ('树','末项','主对象ID','主对象名称','对端编号','本端定位')),k
        assert (r['原表行'],r['三树行'])==(str(i),n[k]),k
        assert (W/s['专题入口']).is_file() and r['验收检查'] and r['用例']
        leaf=tree[r['树']][r['本端定位'].split('#')[1]]
        line=int(r['原树正文行'])
        assert line>0 and raw[r['树']][line-1]==leaf,k
        assert '　' in leaf and r['原树逐项要求']==leaf.split('　')[-1].split(' · ')[0],k
        assert r['范围']==('规则设计' if s['责任']=='12主责' else '供给边界')
        assert r['处置'].startswith('保留') and len(r['补充理由与验法'])>=15
        files=r['设计'].split()
        assert files and len(files)==len(set(files))
        assert all(re.fullmatch(r'12[A-F]\.md',v) for v in files)
        ts=[39+2*'ABCDEF'.index(v[2]) for v in files]
        for j,col in enumerate(['修订任务','自查任务']):
            assert r[col].split()==['T%03d'%(i+j) for i in ts]
        assert r['复算入口'].split()==[p[:-2]+'py' for p in files]
        if complete:
            assert all((K/v).is_file() for v in files+r['复算入口'].split())
        others=a['对端编号'].split()
        assert others and len(others)==len(set(others))
        assert r['对端与对象'].split()==[y+'@'+data[y]['主对象ID'] for y in others]
        for y in others:
            if r['树']=='功能':f.add((k,y))
            else:t.add((y,k))
    pairs=f|t
    assert (len(f),len(t),len(f&t),len(pairs))==(129,113,95,147)
    assert set((v['功能'],v['技术']) for v in edges)==pairs and len(edges)==len(pairs)
    extra={}
    adj={u for e in pairs for u in e}
    assert count([data[u] for u in adj-keys],'树')=={'技术':19,'功能':14}
    for k in adj:
        d=data[k]
        anchor=d['本端定位'].split('#')[1]
        text=k+' '+d['末项']
        assert text in m[anchor] and text in tree[d['树']][anchor],k
        assert d['本端定位'] in tree[d['树']][anchor],k
        listing=re.findall(r'\[([A-Z]\d+\.\d+(?:\.[a-z])?) [^\]]+\]\(#',m[anchor])
        assert sorted(listing)==sorted(d['对端编号'].split()),(k,listing,d['对端编号'])
    for row in edges:
        a,b=row['功能'],row['技术']
        label='双端' if (a,b) in f&t else '外部技术' if (a,b) in f else '外部功能'
        assert row['位置']==label
        for side,k,y in [('功能',a,b),('技术',b,a)]:
            p=data[k]
            assert p['树']==side and y in p['对端编号'].split()
            assert (row[side+'名'],row[side+'对象'],row[side+'行'])==(p['末项'],p['主对象ID'],n[k])
            check=row[side+'侧验法']
            assert check and check==(tri[k]['补充理由与验法'] if k in tri else extra.setdefault(k,check))
    assert len(set(extra.values()))==33
    return count(edges,'位置'),count(trace,'范围'),len(adj)

def test(complete=True):
    rows=read(K/'trace.csv')
    edges=read(K/'edges.csv')
    print('三树原件互查、147 对两端、108 项、含外部点数',inspect(rows,edges,complete))
    bad=([dict(rows[0],主对象ID='06')]+rows[1:],rows[:-1],rows[:1]+rows[:1]+rows[2:])
    wrong=([dict(edges[0],技术侧验法=edges[-1]['技术侧验法'])]+edges[1:],edges[:-1])
    for a,b in [(x,edges) for x in bad+([dict(rows[0],原树逐项要求=rows[-1]['原树逐项要求'])]+rows[1:],)]+[(rows,x) for x in wrong]:
        try:inspect(a,b,complete)
        except AssertionError:continue
        raise ValueError('未检出错接')
    print('检出对象互换、末项缺失、重复、错验法、漏关系、错接原树要求')
if __name__=='__main__':test()
