"""核对已有功能、所需能力、原始例证、修订与验收入口的双向连接。"""
from pathlib import Path
import csv
K=Path(__file__).resolve().parent
R=K.parents[2]
old=R/'outputs/design-pilot/kpx-01/10/0001/out'
tree=R/'docs/capabilities/entity-map.csv'
def rows():
    src=list(csv.DictReader(tree.open()))
    by={r['点编号']:r for r in src}
    assert len(by)==len(src)
    base={k for k,r in by.items() if r['首次需要或历史阶段']=='P2'}
    features={k for k in base if by[k]['树']=='功能'}
    tech=base-features
    primary={(k,t) for k in features for t in by[k]['对端编号'].split()}
    inverse={(f,k) for k in tech for f in by[k]['对端编号'].split()}
    all_edges=primary|inverse
    assert (len(features),len(tech),len(primary),len(inverse),len(all_edges))==(32,24,65,67,82)
    assert len(set(t for _,t in primary))==38 and len(set(f for f,_ in inverse))==46
    assert all(f in by[t]['对端编号'].split() and t in by[f]['对端编号'].split() for f,t in all_edges)
    extra=(K/'connections.md').read_text()
    for f,t in primary-inverse:
        assert any(line.startswith('|'+t+' · '+by[t]['主对象ID']+'|') and f in line.split('|')[2] for line in extra.splitlines()),(f,t)
    hist={}
    for n,line in enumerate((old/'scope.md').read_text().splitlines(),1):
        if not line.startswith('| ['): continue
        link,section,example,negative=[x.strip() for x in line.split('|')[1:5]]
        key,label=link[1:].split(']')[0].split(' ',1)
        assert key not in hist and label==by[key]['末项']
        hist[key]=[str(n),section,example,negative]
    assert set(hist)==base
    yield ['P2末项','名称','对象','基线表行','旧节','原验法','原拒收边界','009专题','修订任务','设计与当版复验','处置理由','直接对端及主对象']
    for k,(line,section,example,negative) in hist.items():
        r=by[k]
        domains=set()
        for s in section.split('、'):
            domains.update(dict(A='A',B='AD',C='BD',D='B',E='C',F='C',G='C',H='C',I='EF',J='E',K='F',L='F')[s])
        if k.startswith('F17.02.a'):domains.update('AD')
        if k.startswith('F26.03'):domains.add('D')
        if k.startswith(('F79','G9.03','F86.03')):domains.add('F')
        if k.startswith(('F86.04','G9.04')):domains.add('E')
        topics=sorted(domains)
        reasons=dict(A='补证同席、来源、可见及冻结条件',B='补验权重、组与替代解释',C='补足前缀、缺边及反证',D='明确分母与缺失翻转',E='冻结同版准入和回退',F='重验变更、许可和成本')
        yield [k,r['末项'],r['主对象ID'],line,section,example,negative,' '.join('10'+t for t in topics),
               ' '.join(f'T{22+2*"ABCDEF".index(t):03d}' for t in topics),
               ' '.join(f'10{t}.md' for t in topics),'保留原义。'+'，'.join(reasons[t] for t in topics),
               ' '.join(t+'@'+by[t]['主对象ID'] for t in r['对端编号'].split())]
def check():
    target=list(rows())
    assert list(csv.reader((K/'trace.csv').open()))==target
    for row in target[1:]:
        for md in row[9].split():assert (K/md).is_file()
    print('P2',len(target)-1,'两向关系 65 / 67，去重 82，P2 功能直接使用技术 38')
if __name__=='__main__':check()
