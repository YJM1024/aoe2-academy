"""公布分母的独立抽取方式。计数证明交接关系存在，专业判断另行复核。"""
import csv,re,json
from pathlib import Path
from collections import defaultdict
H=Path(__file__).resolve().parent
R=H.parents[2]
def rows(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def doc(n):return (H/n).read_text()
def check():
    old=R/'outputs/design-pilot/kpx-01/source/specs/003-design-pyramids'
    trace=rows(H/'trace.csv')
    assert [r['原始003'] for r in trace]==[f'FR-{i:03d}' for i in range(59,69)]
    for r in trace:
        assert r['原始003'] in (old/'spec.md').read_text()
        assert all(r.values()) and (H/r['当前裁决']).is_file()
        assert (R/'docs/architecture/ai-review'/r['旧目录 docs/architecture/ai-review']).is_file()
    tasks=re.findall('T[0-9]{3}',','.join(r['原任务'] for r in trace))
    assert tasks.count("T065")==4
    tasks=sorted(set(tasks))
    assert tasks==[f'T{i:03d}' for i in range(61,73)] and all(t in (old/'tasks.md').read_text() for t in tasks)
    A,B=doc('09A.md'),doc('09B.md')
    for typ in 'op':
        assert re.findall('id="'+typ+r'(\d{2})"',A)==[f'{i:02d}' for i in range(1,13)]
    print('rows',len(trace),'source tasks',len(tasks),'obligations and professional checks',12,12)
    index={r['点编号']:r for r in rows(R/'docs/capabilities/entity-map.csv')}
    old_leaves=set(re.findall(r'F\d+\.\d+\.[a-z]',(R/'specs/003-design-pyramids/ai-review-delivery.md').read_text()))
    expected=old_leaves|{key for key in index if key.startswith('F23.')}
    tech=set();functions=set();edges=set()
    for line in A.splitlines():
        if not line.startswith('|<a id="f') or '</a>F' not in line:continue
        k,refs,case=line.split('|')[1:4]
        f=k.split('</a>')[1].split(' ')[0]
        assert f not in functions and case.strip() and k.endswith('· '+index[f]['主对象ID']),(f,k,index[f]['主对象ID'])
        assert set(refs.split())==set(index[f]['对端编号'].split()),f
        for g in refs.split():
            assert f in index[g]['对端编号'].split(),(f,g)
            edges.add((f,g));tech.add(g)
        functions.add(f)
    assert expected==functions and (len(old_leaves),len(tech),len(edges))==(22,41,64)
    print('functions',len(functions),'capabilities',len(tech),'bidirectional edges',len(edges))
    U=set(re.findall('id="u(\\d{2}[a-z])"',B))
    assert U==set(re.findall('id="u(\\d{2}[a-z])"',(R/'docs/architecture/ai-review/chapters.md').read_text()))
    reads=rows(H/'09C-map.csv')
    names=[v.split('@')[0] for r in reads for v in r['consumers_at_chapters_line'].split()]
    sentences=rows(H/'09F-sentences.csv')
    assert set(names)==U=={r['unit'] for r in sentences} and len(U)==33
    print('units, keys, uses, sentences',len(U),len(reads),len(names),len(sentences))
    ops=defaultdict(set)
    for k,v in json.loads(doc('09E-v1.json'))['vectors'].items():
        ops[v['request']['op']].add('positive' if 200<=v['response']['status']<300 else 'negative')
    assert set(ops)==set('ask trace simulate exercise submit reveal dispute apply export_link open cancel issue_status'.split())
    assert all(x=={'positive','negative'} for x in ops.values()),ops
    print('ops with both outcomes',len(ops))
if __name__=='__main__':check()
