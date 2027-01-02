"""仅复验设计清单、同层计划样例、跨层闭包和合成向量，非产品实现。"""
from pathlib import Path
import re,csv,graphlib,collections,itertools
p=Path(__file__).parent
def table(t):return list(csv.reader((p/(t+'.csv')).open()))[1:]
dim=table('dimensions');features=table('features');hist=table('history')
a=table('activation'); d={r[0]:r for r in features}
assert len(d)==len(features)==len(dim)==len({r[0] for r in dim})
assert {r[0] for r in a}=={r[0] for t in ['professions','questions'] for r in table(t)}
for k,t,keys in a:
    assert keys and set(keys.split())=={r[12] for r in dim if k in r[5].split()},k
raw=table('../../../work/historical-dimensions')
assert {tuple(r[:4]) for r in hist}==set(map(tuple,raw)) and all(r[4] in d and r[5] for r in hist)
old=(p/'../../../source/docs/architecture/knowledge-analysis/README.md').read_text().splitlines()
assert len({r[17] for r in dim if r[17]})==32
for r in dim:
    k=r[12]; v=d[k]
    assert all(r[:17]) and r[0]=='q.'+k and r[6]=='s.'+k and r[7]=='m.'+k
    assert r[1]==k[:2].upper() and v[1]==r[0] and v[8]==r[7]
    assert (v[7],v[6],v[9],v[10])==(r[10],r[11],r[8],r[9]) and v[11:14]==r[13:16]
    if r[17]:
        orig=old[int(r[17])-1]
        assert r[18] in orig and r[19] in orig and k in r[19]
g={k:(set() if r[7]=='-' else set(r[7].split())) for k,r in d.items()}
order=list(graphlib.TopologicalSorter(g).static_order())
assert set(order)==set(g)
assert {(x,y) for x,y,*_ in table('graph')}=={(x,y) for y in g for x in g[y]}
for x,y,rel,i,j in table('graph'):
    assert int(i)<int(j) and (i,j)==(d[x][-1],d[y][-1])
    assert x in g[y] and y in d[x][14].split() and (x[:2]==y[:2])==(rel=='同层')
for key,k,folder,meaning,anchor in table('sources'):
    file=(p/'../../../source/docs/architecture'/folder)
    assert key in d[k][6] and '`'+key+'`' in (file/'features.md').read_text()
    assert (file/anchor.split('#')[0]).is_file()
print('八层维度',sorted(collections.Counter(k[:2] for k in d).items()),len(d))
print('直接边',collections.Counter(r[2] for r in table('graph')),'原键',len({r[0] for r in table('sources')}),'入口',len(a),'旧项32与H',len(raw))
try:list(graphlib.TopologicalSorter({**g,'k0.scale':{'k1.completion'}}).static_order())
except graphlib.CycleError:print('反接完成率到尺度已拦截')
else:raise AssertionError
# 只检验这些场景的授权开关。图其余未裁剪部分是可能集合，不计为实读。
for team,press,probe,invest,personal in itertools.product([True,False],repeat=5):
    chosen={'k3.visible','k3.admissible','k3.margin'}
    if team:chosen.add('k3.support')
    if press:chosen.update(['k3.window','k3.risk'])
    if probe:chosen.add('k3.branch')
    if invest or press:chosen.add('k3.replies')
    if personal:chosen.add('k2.capacity')
    assert chosen<=set(d)
    assert (('k3.support' in chosen)==team and ('k3.branch' in chosen)==probe)
    assert all(x.startswith('k3.') for x in chosen if x!='k2.capacity')
print('32组场景入口选择，团队、施压、补侦、投资、个人负荷')
# 从不同原始向量复验，避免把表中示例的期望直接作为算法。
def margin(deadline,ready,duration):
    return deadline[0]-ready[1]-duration[1],deadline[1]-ready[0]-duration[0]
assert margin((1560,1560),(1512,1512),(42,42))==(6,6)
assert margin((1560,1560),(1518,1518),(41,43))==(-1,1)
assert margin((1560,1560),(1518,1518),(42,42))==(0,0)
assert [max(0,min(15,b)-max(5,a)) for a,b in [(11,21),(15,21)]]==[4,0]
assert [(s-b)*100//10 for s,b in [(9,7),(6,7)]]==[20,-10]
assert [max(0,max(0,8-d)*3//2,1) for d in [3,4,8]]==[7,6,1]
assert [sum(q for q,a,b in [(4,0,5),(4,4,9)] if a<=t<b) for t in [3,4,5]]==[4,8,4]
assert [margin(rr,(1222,1226),(0,0)) for rr in [(1228,1235),(1218,1225)]]==[(2,13),(-8,3)]
print('余量、交接、按线退化、护甲、联合占用与恢复时差通过')
def timely(lo,hi):
    segments=((0,4),(8,10))
    if any(a<=lo<=hi<b for a,b in segments):return '是'
    if all(hi<a or lo>=b for a,b in segments):return '否'
    return '待核'
assert [timely(*arg) for arg in [(6,6),(3,4),(8,9),(10,10)]]==['否','待核','是','否']
assert {'k1.trend','k1.novel'}<=g['k3.lesson'] and 'k0.mapframe' in g['k6.corridor']
assert [min((cost,t) for t,cost in [(100,3),(200,1)] if t<=cap)[0] for cap in [250,150]]==[1,3]
assert [(1560-start-42) for start in (1512,1540,1522)]==[6,-22,-4]
assert (120-110,120-118)==(10,2)
print('分段资格、跨期、曝光、跨图直连、先时限后最低费用、真实启动与推演、时龄通过')
def hill(source,target):
    if None in (source,target):return '未知'
    return source-target
assert [hill(*pair) for pair in [(2,1),(1,2),(None,2)]]==[1,-1,'未知']
assert all(x in d['k0.mapframe'][6] for x in ('N15.coordinates','map.frame','map.valid_cells','map.cell_gaps','elevationLevel','资源与占地'))
print('镜像按角色对齐高程差 +1、−1、未知，独立通路输入未改')
