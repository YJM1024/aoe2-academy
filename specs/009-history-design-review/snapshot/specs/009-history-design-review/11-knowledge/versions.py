"""11A 给目录修订分域，检查能否把历史的展示计数移到新声明上。"""
from pathlib import Path
from collections import defaultdict,Counter
import csv
P=Path(__file__).resolve().parents[3]/'outputs/design-pilot/kpx-01'
old=defaultdict(list)
new=defaultdict(list)
with (P/'work/atlas-inputs.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        if row['原地址'].startswith('X'):
            old[row['原地址']]=row['声明输入'].split()
with (P/'11/0002/out/dependencies.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):new[row['消费节点']].append(row['输入'])
def reach(adj,root,drop=None):
    done=set();edges=[];active=set()
    def visit(k):
        if k in active:raise ValueError('loop')
        if k in done:return
        active.add(k)
        if k.startswith('X'):assert k in adj
        for source in adj.get(k,()):
            if (k,source)==drop:continue
            edges.append((k,source))
            visit(source)
        done.add(k);active.remove(k)
    visit(root)
    return done,edges
for a in (old,new):
    assert len(a)==83 and sum(map(len,a.values()))==(230 if a is old else 252)
    print('候选声明',sum(map(len,a.values())))
    for first in ['X04.d','X14.d','X23.d','X24.c']:
        full,edges=reach(a,first)
        pruned,remaining=reach(a,first,('X23.d','X14.d'))
        mult=Counter(b for _,b in edges)
        print(first,Counter(k[0] for k in full),len(edges),len(full),len(pruned),sorted(k for k,c in mult.items() if c>1) if first=='X04.d' else '')
        if first=='X04.d':
            assert 'P07.3' not in full and 'P03.2' in full
            assert mult['P02.3']==mult['P09.3']==2 and full==pruned and len(full)==len(edges)-1
            assert sum(n.startswith('X') for n in full)==8
            if a is old:assert len(full)==21 and len(edges)==22
        if first=='X14.d':assert len(full)==13 and full==pruned
        if a==old and first in ('X23.d','X24.c'):
            assert (len(full),len(pruned))=={'X23.d':(83,73),'X24.c':(109,99)}[first]
        if first in ('X23.d','X24.c'):
            assert (reach(a,'X14.d')[0]&pruned)=={'P03.2','P06.0','P09.3'}
    assert sum(b=='P07.3' for s in a.values() for b in s)>=1
A,ae=reach(old,'X04.d');B,be=reach(new,'X04.d')
print('X04.d 新增位置与路径',sorted(B-A),sorted(set(be)-set(ae)))
assert not A-B and not (set(ae)-set(be))
for i,k in [('X23.d',(90,80)),('X24.c',(117,107))]:
    assert (len(reach(new,i)[0]),len(reach(new,i,('X23.d','X14.d'))[0]))==k
assert B-A=={'P04.4','P06.4'} and len(B)==23 and len(be)==24
assert set(be)-set(ae)=={('X03.b','P06.4'),('X04.c','P04.4')}
