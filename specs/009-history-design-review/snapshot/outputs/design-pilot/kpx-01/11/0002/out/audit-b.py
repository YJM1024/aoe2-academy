"""只检本设计包表间不变量及合成反例，不调用产品。"""
from pathlib import Path
from collections import Counter,defaultdict
from graphlib import TopologicalSorter,CycleError
import csv,json
base=Path(__file__).resolve().parent
def rows(name):return list(csv.reader((base/(name+'.csv')).open()))[1:]
src=json.loads((base/'../../../source/docs/domain/knowledge_atlas.json').read_text())
orig=rows('../../../work/atlas-inputs')
a=rows('professions')+rows('questions')
assert [r[:10] for r in a]==orig and len({r[0] for r in a})==182
terms=[];old=[]
for r in a:
 k=r[0];v=src['nodes'][k];assert len(r)==(18 if k[0]=="P" else 17) and all(r[10:])
 assert (v['name'],v['output'],v['check'],v['extra'] or '')==(r[2],r[3],r[6],r[5])
 assert v['dimensions']==r[4].split('、') and v['inputs']==r[7].split() and src['used_by'][k]==r[9].split()
 assert k in src['towers'][k[:3]]['nodes']
 for i,(w,s) in enumerate(zip(v['dimensions'],r[16].split('/'),strict=True),1):
  assert s[0] in '问值域法证出限' and s[1:]
  terms.append([k,str(i),w,s[0],s[1:]])
 if k.startswith('X'):
  for j,(p,t) in enumerate(zip(v['inputs'],r[11].split('/'),strict=True),1):
   old.append([k,str(j),p,t[0],t[1:],'原'])
assert terms==rows('terms') and len(terms)==938
bind=rows('dependencies')
edges=[r[:6] for r in bind]
result={r[0]:r[17 if r[0][0]=="P" else 13] for r in a}
assert all(e[6]=='supply.'+e[0]+'.'+e[1] and e[7]==result[e[2]] for e in bind)
assert len(set(r[6] for r in bind))==len(edges)
assert [e for e in edges if e[-1]=='原']==old and len(old)==230
assert len({(e[0],e[2]) for e in edges})==len(edges)
def graph(E):
 g={k:set() for k in src['nodes']}
 for k,i,p,t,q,r in E:
  assert p in g and t in '必否选条' and q
  g[k].add(p)
 return g
def inverse(g):
 rev=defaultdict(set)
 for k in g:
  for p in g[k]:rev[p].add(k)
 return rev
g=graph(edges);ig=inverse(g);before=inverse(graph(old))
for k,users in src['used_by'].items():assert set(users)==before[k]
assert ig['P06.1']=={'X06.b','X18.a'} and ig['P06.5']=={'X06.b'}
assert all(sorted(int(e[1]) for e in edges if e[0]==k)==list(range(1,len(g[k])+1)) for k in g)
def reach(g,start):
 seen=set();stack=[start]
 while stack:
  k=stack.pop()
  for p in g[k]-seen:seen.add(p);stack.append(p)
 return seen
assert len(tuple(TopologicalSorter(g).static_order()))==182
try:list(TopologicalSorter(dict(g,**{'X04.a':g['X04.a']|{'X04.c'}})).static_order())
except CycleError as ex:print('拒绝同次求值环',ex.args[1])
else:raise AssertionError()
for c,i,p,t,q,r in edges:
 assert c in reach(ig,p)
 if r!='原':print(r,p,'→',c)
print('原根、位置、列举、声明',*[dict(sorted(Counter(r[0][0] for r in a).items())) for a in (src['towers'],a,terms)],Counter(e[2][0] for e in old))
print('全部端口',len(edges),Counter(e[3] for e in edges))
print('原无直接使用者',sorted(k for k in g if k[0]=='P' and not before[k]))
print('修订后无直接使用者',sorted(k for k in g if k[0]=='P' and not ig[k]))
def branches(state,team,personal,pressure):
 d={k:set(v) for k,v in g.items()}
 if state!='领先' and state!='相持':d['X23.c'].discard('X11.c')
 if state!='落后' and state!='相持':d['X23.c'].discard('X12.c')
 if not team:d['X23.d'].discard('X14.d')
 if not personal:d['X06.b']-={'P06.1','P06.5'}
 if not pressure:d['X11.b'].discard('X10.d')
 return d
for state,target in zip(['领先','落后','相持','未知'],[{'X11.c'},{'X12.c'},{'X11.c','X12.c'},set()]):
 d=branches(state,False,False,False)
 assert d['X23.c']&{'X11.c','X12.c'}==target and 'X14.d' not in d['X23.d']
 assert not d['X06.b']&{'P06.1','P06.5'} and 'X10.d' not in d['X11.b']
 print('单挑',state,sorted(target))
full=branches('相持',True,True,True)
assert full==g
print('本人轨迹分支影响上界',sorted(reach(ig,'P06.1')))
print('仅关X06轨迹，仍可能经训练使用',sorted(reach(inverse(d),'P06.1')))
def status(kind,present,trigger=True):
 if kind=='条' and trigger is False:return '不适用'
 if kind=='条' and trigger is None:return '分支'
 if present=='冲突':return '争议'
 if present=='不满足' and kind=='否':return '排除'
 if present is None:return '撤附项' if kind=='选' else '待补'
 return '已取值'
cases=Counter()
for c,i,p,t,*_ in edges:
 cases[status(t,None)]+=1
 assert status(t,'冲突')=='争议'
 if t=='条':assert status(t,None,None)=='分支' and status(t,None,False)=='不适用'
 if t=='否':assert status(t,'不满足')=='排除'
print('逐边打开后删输入',cases,'冲突拦截',len(edges))
def same(*confirmed):
 values=set(x for x in confirmed if x is not None)
 return '未知' if not values else '冲突' if len(values)>1 else values.pop()
assert [same(5,None),same(None,5),same(None,None),same(5,6)]==[5,5,'未知','冲突']
roots=[('FG-01','A','援1')]*2
assert len(set(roots))==1
print('同端口替代、全缺、矛盾、共享去重通过。关闭分支的条件依据仍须监听。')
assert {'X02.a','X03.b','X15.b'}<=ig['P06.4']
assert {'X02.d','X03.d'}<=reach(ig,'P06.4')
assert {'X18.a','X18.b'}<=g['X18.d']
assert [max(1,max(0,8-d)*3//2) for d in range(3,10)]==[7,6,4,3,1,1,1]
assert [[c-100*v for c,v in zip([90,10],vv)] for vv in [(1,0),(0,1)]]==[[-10,10],[90,-90]]
assert [16-t-2 for t in (12,15)]==[2,-1] and (56-52)==4
losses=[[10,6],[15,1]]
best=list(map(min,zip(*losses)))
regrets=[[v-m for v,m in zip(loss,best)] for loss in losses]
assert regrets==[[0,5],[5,0]] and list(map(max,regrets))==[5,5]
assert [max(loss)<=12 for loss in losses]==[True,False]
print('逐景损失、后悔、最大损失',losses,regrets,list(map(max,losses)))
print('复算递减与平台、逐答信心差、跨时点更新、绝对损失与选课入口通过')
assert len({result[k] for k in result if k.startswith('P')})==99
for k,p in [('X01.b','P02.0'),('X01.c','P03.0'),('X04.c','P08.2')]:
 assert p in g[k]
assert max(400,405)<=407<min(410,460) and [t-9 for t in (11,7)]==[2,-2]
for cases,expect in [('YNEX',(1,2,1,1)),('YNEN',(1,3,1,0))]:
 assert (cases.count('Y'),sum(c in 'YN' for c in cases),cases.count('E'),cases.count('X'))==expect
print('通用取证、地基可见、退路风险、真终局和截断分账通过')
