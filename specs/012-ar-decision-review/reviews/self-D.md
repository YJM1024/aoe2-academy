# 16D 作者自查 · 012 r3 · T009～T011

[候选](../options.md)和[评价](../evaluation.md)联合核对。先用前缀复原约束和失效条件，封存，再开独立讲评域查原位，最后复算目标、负荷、支配、弃权和反转。以下为作者对设计及合成向量的核查，独立复审另记。

## 核前约定

|编号|正向与可判错输入|判定依据|
|---|---|---|
|D01|四行前缀和全图枚举。晚 1 ms、晚 1 秒、缺地形、缺人、错主、改解锁、单开预排或绑定|通行 58、可选址 54、按时 48、延迟后 42。不可将未来的 36、4 算成现在可承诺。撤必要依据不能报全表|
|D02|四个原点、C 上移、右移至作业点、2×2 越界和遮蔽格两包。改库存 80→79。证据撤回与旧版回复|核每格路线、时限、作用差集。临界过，短 1 拒，遮挡未知，不能试出占用。未动分支和原始输入不变|
|D03|删令、改令时刻与目标、改不可见过去和后来地点。撤任一讲评条件。封存前删原位或仅原令那一毫秒，揭晓后补回|同前缀不变，首题只用获准的五行讲评。揭晓补行仍漏。原令晚于该格期限按逐方法窗判，另记迟令|
|D03 补验|缺格、错型、错代、同刻误差、窗外旧行、异轨和异席。逐项恢复后重算|不凭坏命令判无令。先验可见域，窗外或无权读取的误差不影响候选和核卷。与 T003.choice 在同一题设下逐例核对|
|D03 时窗|显式、缺省和错误游标。另改开动、能否等时、截止、库存或预排许可，逐例恢复|等价游标不改判。按新条件重算每格时间，单独验证有据原令。改题不能沿用原题封存或分数，缺预排证据不推定原选择|
|D04|T2 切换 0、2、3 秒，改未来结果和全图占用。另测准备、撤回、换岗、排产和有效窗|时间余量 2、0、−1 秒，不宣布可执行。出口排尾、槽位重叠、替补延迟 1 ms 各有一对变形|
|D05|固定当时条件，另授生产位、取消、完成、异根、换代及排尾时刻|订单可落地与实际按期完成分开，原尝试资格不变|
|D06|同一可尝试表分别给局面与个人比较组。共用对手策略但各候选触发不同。无系列来源|B 后悔为 4 或 0。K 不触发、P 触发。无证系列数不填 0|
|D07|独立题键核验完整清单，删掉整道系统题或只删候选表。另测日志缺口、评估许可错用和事后补题|合格动作漏题或无表均 miss。日志缺口撤比率，练习回执不能打开评估。未生成题不强制填写程序键|
|D08|首题、空窗、锁定题、第二题逐行改为同席可读的另一轨，删必要行、时刻或字段，改类型和同刻组，跨界后恢复|程序承诺、原位核卷与时限均先核同域、同组、原轨。与 T003、16C 同输入复算，补齐前不得开题、报命中或给余量|
|V1～V3|固定四点换目标、能力上限和 1 基点。改格、改时、遮挡与第二问|B、C、D 都可在限定条件下成为首选。未评分候选未删，全范围不强排。改格撤旧分|
|V4～V6|两点负荷交点含平行、越界和舍入。独立情景核实际原量、对手延迟、区间、后悔、缺项与不投。另验个人样本和去重|先按可行集再比较，切换不可重复扣。参照频率与本人能力分离。独立小题禁止补给 TWR|

## 复跑命令

在项目根使用 Python 3 标准库，开启断言。先用 [T003](../proof/preflight.md) 复原公开合成输入、许可和辅助函数。候选只从 view 返回的行和同版轨道、时点、字段约定取证。D08 另在隔离的名字空间加载 [16C](self-C.md) 并比对，评价也在独立名字空间重算，末段可用[单项入口](../evaluation.md)复跑。

```sh
python3 -B - <<'PY'
from pathlib import Path
droot=Path('specs/012-ar-decision-review')
modules={}
for item in ('proof/preflight.md','reviews/self-C.md','reviews/self-D.md','evaluation.md'):
    code=(droot/item).read_text().split(chr(96)*3+'python\n',1)[1].split('\n'+chr(96)*3,1)[0]
    ctx={} if item in ('proof/preflight.md','evaluation.md') else dict(modules['proof/preflight.md'])
    modules[item]=ctx
    exec(compile(code,item,'exec'),ctx)
modules['reviews/self-D.md']['replayD08'](modules['reviews/self-C.md']['checkC'])
modules['reviews/self-D.md']['variantsD'](modules['reviews/self-C.md']['checkC'])
PY
```

```python
from itertools import product
from collections import Counter
import csv
root=Path('specs/012-ar-decision-review')
readD=lambda name: json.loads((root/'contracts'/(name+'.json')).read_text())
A,B,C,opt,ev=map(readD,('decisions','overlays','opportunities','options','evaluation'))
assert opt['uses']==dict(A=A['edition'],B=B['edition'],C=C['edition'],fixtures=pack['schema'])
assert ev['uses']['options']==opt['schema']
refs=list(csv.DictReader((root/'trace.csv').open()))
candidatesD={'16D','F39','F44','F45','A6','B1'}
evaluationD={'16D','F45','B4'}
for s,key,terms in [('任务','T009',candidatesD),('任务','T010',evaluationD),
                    ('任务','T011',(candidatesD|evaluationD)-{'A6'}),
                    ('专题','16D',candidatesD|evaluationD),('结论入口','reviews/self-D.md',candidatesD|evaluationD)]:
    assert {r['条目'] for r in refs if key in r[s].split('|')}==terms
for n,terms in [('options',candidatesD),('evaluation',evaluationD)]:
    for path in (n+'.md','contracts/'+n+'.json'):
        assert {r['条目'] for r in refs if path in r['设计交付'].split('|')}==terms
def readRows(a):
    r=view(a)
    assert r is not None
    return {k:v for _,k,v in r}
def digestD(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
b=opt['bench']['T1']
ctrl=opt['control']
allCases={**base,**cases,**controls}
for key in ('T1','T2'):
    hand=next(v for v in C['handoff'] if v['input']==key)
    assert opt['bench'][key]['read']==hand['signals']
    assert set(hand['signals'])==set(readRows(base[key]))
    assert hand['cut']==base[key]['input']['through']==opt['bench'][key]['cut']

# D01 重新铺图。按格保留所有等长路线的字符串，检查首路线、全时段和步数直方图。
src=base['T1']
rows=deepcopy(readRows(src))
sg,geo,crew,ledger=(rows[k] for k in ('t.signal','t.grid','t.crew','t.stock'))
o=tuple(crew['cell'])
w,h=geo['size']
cellsD=set(product(range(w),range(h)))
walkD=cellsD-set(map(tuple,geo['blocked']))
jobs=set(map(tuple,geo['jobs']))
sitesD=walkD-{o}-jobs
travel={o:['']}
front=[o]
while front:
    nxt=[]
    for x,y in front:
        for letter,(dx,dy) in zip('URDL',geo['moves']):
            target=(x+dx,y+dy)
            if target not in walkD: continue
            if target not in travel:
                travel[target]=[]
                nxt.append(target)
            if target in nxt: travel[target].extend(t+letter for t in travel[x,y])
    front=nxt
assert set(travel)==walkD
stepsD={p:len(travel[p][0]) for p in sitesD}
def codeD(p):
    if p==o: return 'S'
    if p in jobs: return 'J'
    return 'X' if p not in walkD else format(stepsD[p],'X')
mask=[''.join(codeD((x,y)) for x in range(w)) for y in range(h)]
assert mask==b['mask'] and '\n'.join(mask) in (root/'options.md').read_text()
assert b['bySteps']==[Counter(stepsD.values())[i] for i in range(1,11)]
t0=src['input']['terms']['start_ms']
due=sg['due_ms']
assert (t0,due,crew['object'])==(b['start_ms'],b['due_ms'],b['actor'])
assert sg['allow_equal'] and geo['footprint']==1 and crew['required']==1
budget=ledger['stock']-ledger['locked']
assert budget==b['free']
def duration(k):
    return geo['prepare_ms']+geo['step_ms']*k+geo['build_ms']
latest={p:due-duration(k) for p,k in stepsD.items()}
byGrid={p:(t0,end) for p,end in latest.items() if end>=t0}
def sealD(windows):
    return digestD([[*p,*times] for p,times in sorted(windows.items())])
frozenSeal=sealD(byGrid)
assert (len(cellsD),len(walkD),len(sitesD),len(byGrid))==(63,b['walk'],b['site'],b['onTime'])
assert sum(1+y-x for x,y in byGrid.values())==b['timedCellCount']
assert set(map(tuple,b['equal']))=={p for p,x in latest.items() if x==t0}
assert set(map(tuple,b['late']))==sitesD-byGrid.keys()
assert sum(x>=t0+1 for x in latest.values())==42
def natD(v):
    return type(v) is int and 0<=v<2**53
def contextD(a,key):
    # 只消费原冻结题。先执行宿主绑定和范围检查，再核题型、材料及原方案。
    if type(a) is not dict or a.get('key')!=key or a.get('frozen') is not True or a.get('issued'): return False
    if view(a) is None: return False
    given=a['input']
    ref=pack['inputs'][key]
    if not all(same(given.get(k),v) for k,v in ref.items() if k!='terms'): return False
    terms=given.get('terms')
    return (same(a['material'],pack['sources'][ref['source']]['material']) and type(terms) is dict
            and natD(terms.get('start_ms')) and all(same(terms.get(k),v) for k,v in ref['terms'].items() if k!='start_ms'))
def premisesD(a,key,keys):
    # exactInputs 只给获准、无误差、名义时点和轨道均匹配的行。另核局部组和消费字段。
    if not contextD(a,key): return None
    values=exactInputs(a,keys)
    if values is None: return None
    specRows=pack['sources']['TWR-01']['rows']
    points={k:at for at,k,_ in view(a)}
    facts={}
    for k,v in zip(keys,values):
        if not same(points.get(k),specRows[k]['at']): return None
        fields=specRows[k]['data']
        if k=='t.signal' and v.get('kind')=='verifiedNoTask': fields=('kind','scope','complete')
        if any(f not in v for f in fields): return None
        facts[k]={f:v[f] for f in fields}
    return facts
def locked(a):
    # 固定 grid-1 的图与题型。题面变体必须另签，不能改用上一版的图或人。
    bad=['unknown',None,None]
    if not contextD(a,'T1'): return ['denied',None,None]
    signal=premisesD(a,'T1',('t.signal',))
    if signal is None: return bad
    q=signal['t.signal']
    if q.get('kind')=='verifiedNoTask' and q.get('scope')=='front-site' and q.get('complete') is True:
        return ['empty',None,None]
    v=premisesD(a,'T1',siteFields)
    if v is None: return bad
    g,c,m=[v.get('t.'+k) for k in ('grid','crew','stock')]
    if not all(type(row) is dict for row in (g,c,m)) or not same(g,geo): return bad
    if any(not same(q.get(k),sg[k]) for k in ('kind','owner','task','objective','allowSubstitute')): return bad
    if q['owner']!=a['input'].get('seat') or type(q.get('required')) is not bool: return bad
    if any(type(q.get(k)) is not bool for k in ('allow_equal','allowQueue','allowCommit')): return bad
    if m.get('unit')!='教学单位': return bad
    start=a['input'].get('terms',{}).get('start_ms')
    count,need,release=(c.get(k) for k in ('count','required','free_ms'))
    amount,lockedUnits,cost=(m.get(k) for k in ('stock','locked','cost'))
    if not all(map(natD,(start,count,need,release,q.get('due_ms'),amount,lockedUnits,cost))): return bad
    if need!=1 or count>1 or not same(c.get('cell'),crew['cell']): return bad
    actor=c.get('object')
    if type(actor) is not list or len(actor)!=2 or type(actor[0]) is not int or abs(actor[0])>=2**53: return bad
    if not natD(actor[1]) or not actor[1] or type(c.get('owner')) is not str or not c['owner']: return bad
    if c['owner']!=q['owner'] or actor!=crew['object']: return ['unknown',0,None]
    ready=max(a['input']['through'][0],release,start)
    if not natD(ready+duration(max(stepsD.values()))): return bad
    limit=q['due_ms']-int(not q['allow_equal'])
    n=sum(ready+duration(k)<=limit for k in stepsD.values())
    if count<need or amount-lockedUnits<cost: n=0
    if not n: return ['none' if q['required'] else 'unknown',0,0]
    if release>a['input']['through'][0] and not (q['allowQueue'] or q['allowCommit']):
        return ['wait' if q['required'] else 'unknown',0,n]
    return ['open' if n>1 or not q['required'] else 'sole',n,n]
for key,*want in ctrl['T1']:
    assert locked(allCases[key])==want,(key,locked(allCases[key]))
for name,n in [('T.wait',36),('T.exact',4),('T.noPlan',0)]:
    for optional,Q,K in product((False,True),repeat=3):
        a=deepcopy(cases[name])
        data(a,'t.signal').update(required=not optional,allowQueue=Q,allowCommit=K)
        status='open' if (Q or K) and n else 'unknown' if optional else 'wait' if n else 'none'
        assert locked(a)==[status,n if Q or K else 0,n]
a=deepcopy(cases['T.wait'])
del data(a,'t.signal')['allowCommit']
# 单独复核释放时的纯几何上限，缺许可字段时不得作为正式候选数返回。
assert sum(x>=data(a,'t.crew')['free_ms'] for x in latest.values())==36
assert locked(a)==['unknown',None,None] and classifyLock(a)==['unknown',None]
for k,v in [('owner','blue'),('count',0),('object',[-7,2])]:
    a=deepcopy(src)
    data(a,'t.crew')[k]=v
    assert locked(a)[:2]==['unknown',0]
badInputs=[]
for k in ('t.grid','t.crew','t.stock','t.signal'):
    a=deepcopy(src)
    del a['rows'][k]
    badInputs.append(a)
for k,fields in [('t.crew',['count','required','free_ms']),('t.stock',['stock','locked','cost']),('t.signal',['due_ms'])]:
    for key,val in product(fields,(True,False,1.0,'1',-1,None,2**53)):
        a=deepcopy(src)
        data(a,k)[key]=val
        badInputs.append(a)
for k,key,val in [('t.stock','unit','木'),('t.crew','object',[-7,True]),('t.signal','required','false'),
                  ('t.signal','allowSubstitute',0),('t.signal','allow_equal',1)]:
    a=deepcopy(src)
    data(a,k)[key]=val
    badInputs.append(a)
for key,val in product(('allowQueue','allowCommit'),('false',0,1,None)):
    a=deepcopy(cases['T.wait'])
    data(a,'t.signal')[key]=val
    badInputs.append(a)
for a in badInputs:
    assert locked(a)[0]=='unknown' and locked(a)[1] is None
strictT1=deepcopy(src)
data(strictT1,'t.signal')['allow_equal']=False
assert locked(strictT1)==['open',42,42]
print('D01 bad inputs',len(badInputs))
print('D01',len(cellsD),len(walkD),len(sitesD),len(byGrid),b['timedCellCount'],frozenSeal[:12])

# D02 先核全部可试格，再在讲评域查表。脚本中的命令和评价仅使用允许的题目。
def reviewD(a,name):
    return view(issue(a,name,dict(confirmed=True,revealAllowed=True,contentAllowed=True)))
assert len(reviewD(src,'siteReview'))==5
def areaD(v):
    return {p for p in cellsD if sum(abs(x-y) for x,y in zip(p,v))<=geo['radius_L1']}
B7=B['cases']['B07']
mapped={tuple(v['cell']):k for k,v in pack['lesson']['sites']['table'].items()}
assert mapped.keys()<=byGrid.keys()
def siteD(p):
    k=stepsD[p]
    finish=t0+duration(k)
    area=areaD(p)
    return dict(cell=list(p),steps=k,path=travel[p][0],shortestPaths=len(travel[p]),
                arrival_ms=finish-geo['build_ms'],finish_ms=finish,slack_ms=due-finish,latest_ms=latest[p],
                remaining=budget-ledger['cost'],area=len(area),jobs=[list(a) for a in sorted(area&jobs)],
                attempt='pass' if p in byGrid else 'fail',land='unknown',achieved='unknown',tableKey=mapped.get(p))
for p,k in mapped.items():
    assert siteD(p)==b['sites'][k],(k,siteD(p))
old,new=map(tuple,B7['move'])
assert siteD(new)==b['moved']
for key,field in [('steps','steps'),('finish_ms','finish_ms'),('count','area')]:
    assert [siteD(p)[field] for p in (old,new)]==B7[key]
for x,y,k in [(old,new,'loss'),(new,old,'gain')]:
    assert areaD(x)-areaD(y)==set(map(tuple,B7[k]))
assert areaD(old)&jobs==areaD(new)&jobs==set(map(tuple,B7['reviewBoundary']['coveredBeforeAndAfter']))
def gateD(tests):
    return 'fail' if 'fail' in tests else 'unknown' if 'unknown' in tests else 'pass'
for test in b['negative']:
    p=tuple(test['cell'])
    check=[]
    if p in jobs: check.append(('job','fail'))
    if 'at_ms' in test:
        assert test['slack_ms']==latest[p]-test['at_ms']==-1
        check.append(('time','pass' if test['at_ms']<=latest[p] else 'fail'))
    if 'size' in test:
        a,z=test['size']
        out={(p[0]+i,p[1]+j) for i,j in product(range(a),range(z))}-cellsD
        assert out==set(map(tuple,test['out']))
        check.append(('edge','fail' if out else 'pass'))
    if 'actor' in test: check.append(('generation','fail' if test['actor']!=crew['object'] else 'pass'))
    if 'stock' in test:
        bal=test['stock']-ledger['locked']-ledger['cost']
        assert bal==test.get('remaining',-test.get('deficit',0))
        check.append(('budget','fail' if bal<0 else 'pass'))
    if 'hiddenOccupants' in test:
        def occupied(vis,count):
            return ('occupation','unknown' if vis=='occluded' else 'fail' if count else 'pass')
        assert test['hiddenOccupants']==B7['occluded']['worldOccupants']
        x,y=[occupied(test['visibility'],n) for n in test['hiddenOccupants']]
        assert x==y and occupied('seen',0)!=occupied('seen',1)
        check.append(x)
    assert check and gateD([v for _,v in check])==test['attempt']
    if 'cause' in test: assert test['cause'] in dict(check)
for key in opt['gateKeys']:
    checks={k:'pass' for k in opt['gateKeys']}
    assert gateD(checks.values())=='pass'
    checks[key]='unknown'
    assert gateD(checks.values())=='unknown'
    checks[next(k for k in checks if k!=key)]='fail'
    assert gateD(checks.values())=='fail'
assert b['other']['hold']['reviewBy_ms']==max(latest.values())
assert all(b['other'][k]['remaining']==budget and not b['other'][k]['extra'] for k in ('hold','skip'))
assert all(b['other'][k]['attempt']=='unknown' and b['other'][k]['missing'] for k in ('probe','redirect'))
def tryEdit(edit,live,branch,requested,authorized):
    return edit==live and branch==requested and authorized
before=digestD([rows,siteD((4,2))])
trial=deepcopy(old)
for e,cell in enumerate((new,old),1):
    assert tryEdit(e,e,'C','C',True)
    trial=cell
    assert not tryEdit(e-1,e,'C','C',True) and not tryEdit(e,e,'C','B',True) and not tryEdit(e,e,'C','C',False)
assert trial==old and digestD([readRows(src),siteD((4,2))])==before
print('D02',len(b['sites']),siteD(new)['finish_ms'],len(b['negative']),len(opt['gateKeys']))

# D03 后验逐格匹配。参考资格与被测封存件分开算。仅适用本题单任务、至多一个动作根。
for key in ('T.noOrder','T.gap','T.late','T.other','T.keep','T.past'):
    assert view(cases[key])==view(src) and locked(cases[key])==locked(src)
movedCase=deepcopy(src)
data(movedCase,'t.leave')['cell']=B7['reviewBoundary']['changeOutside']['cell']
assert reviewD(movedCase,'siteReview')==reviewD(src,'siteReview')
for grant,key in [('siteReview','T1'),('checkReview','T2')]:
    receipt={k:True for k in pack['additionalGrants'][grant]['requires']}
    for k in receipt: assert issue(base[key],grant,{**receipt,k:False}) is None
lateA=deepcopy(src)
lateA['rows']['t.order']['at']=[730001,1]
def gradeD(name,detail=None):
    a=src if name in ('dropA','dropTime') else lateA if name=='lateA' else allCases[name]
    if detail is not None: detail.clear()
    unknown=['undetermined','undetermined',None,'unknown']
    status=locked(a)[0]
    if status=='denied': return None
    if status in ('empty','wait','none','sole'): return ['notApplicable','notApplicable',None,'notApplicable']
    if status!='open': return unknown
    v=premisesD(a,'T1',siteFields)
    q,c=v['t.signal'],v['t.crew']
    # 本卷不能穷尽预排和提前承诺。可列候选数不等于可核原令。
    cut=a['input']['through']
    if q['required'] or q['allowQueue'] or q['allowCommit'] or c['free_ms']>cut[0]: return unknown
    lo=max(cut,[a['input']['terms']['start_ms'],0],[c['free_ms'],0])
    limit=q['due_ms']-int(not q['allow_equal'])
    last={p:limit-duration(k) for p,k in stepsD.items()}
    hi=max(last.values())
    # view 已验证冻结游标须等于 through，bound 只去掉这个可选写法。原封存仅适用同一题设。
    original=same(a['bound'],pack['inputs']['T1']) and same(v,rows)
    frozen={p:[x] for p,x in byGrid.items()} if original else None
    if name=='dropA': del frozen[3,3]
    if name=='dropTime': frozen[3,3]=[(t0,724999),(725001,latest[3,3])]
    seal=sealD(frozen) if original else None
    if name in ('dropA','dropTime'): assert seal!=sealD({p:[x] for p,x in byGrid.items()})
    grant=issue(a,'siteReview',dict(confirmed=True,revealAllowed=True,contentAllowed=True))
    rev=view(grant)
    if rev is None: return None
    # 只核本次讲评有权读取的误差。越域旧行、异席、异轨均不可改变后验。
    if scopedErrors(grant): return unknown
    # 读获准 order 轨，不用行名猜动作。例中同任务最多一根，新增歧义不得覆盖。
    commands=[(at,t) for at,k,t in rev if grant['rows'][k]['track']=='order']
    if any(not validPoint(at) or type(t) is not dict for at,t in commands): return unknown
    if detail is not None:
        # 已获教学内容许可。只列默认开动时刻仍适用的手给分键，不给实际命令打分。
        keys=[r['tableKey'] for r in b['sites'].values() if original and
              any(x<=t0<=y for x,y in frozen.get(tuple(r['cell']),[]))]
        detail.update(lo=lo,hi=hi,last=last,seal=seal,keys=sorted(keys),orders=[])
    occ=a['coverage'].get('orders') if type(a.get('coverage')) is dict else None
    proved=(type(occ) is dict and occ.get('complete') is True and validPoint(occ.get('from'))
            and validPoint(occ.get('through')) and occ['from']<=lo and occ['through'][0]>hi
            and grant['input']['through'][0]>hi and occ.get('actor')==q['owner']
            and occ.get('scope')=='首问建造命令')
    hold=seen=False
    late=[]
    inside=[]
    for at,t in commands:
        belongs=t.get('owner')==q['owner'] and t.get('task')==q['task']
        actorOk=same(t.get('actor'),c['object'])
        build=t.get('kind')=='buildOrder' and actorOk and validPoint(t.get('cell')) and tuple(t['cell']) in cellsD
        if detail is not None and belongs and build:
            detail['orders'].append((at,tuple(t['cell'])))
        if at<lo or at[0]>hi:
            if belongs and build: late.append((at,tuple(t['cell'])))
            continue
        if not belongs: return unknown
        if t.get('kind')=='recordedHold':
            if 'actor' in t and not actorOk: return unknown
            hold=True
            continue
        if not build: return unknown
        p=tuple(t['cell'])
        seen=True
        if p not in last or at[0]>last[p]:
            late.append((at,p))
            continue
        inside.append((at,p))
    if inside:
        if len(inside)!=1 or hold: return unknown
        at,p=inside[0]
        if frozen is None: return ['observed','inWindow',seen,'unknown']
        hit=any(x<=at[0]<=y for x,y in frozen.get(p,[]))
        display={**frozen,p:[byGrid[p]]}
        assert p in display and sealD(frozen)==seal
        return ['observed','inWindow',seen,'hit' if hit else 'miss']
    if name in ('lateA','lateOrder'): assert late and late[0][1]==(3,3)
    if not proved: return ['explicitHold' if hold else 'undetermined','undetermined',True if seen else None,'unknown']
    return ['explicitHold' if hold else 'noOrder','noOrder',seen,'notApplicable']
tally=Counter()
for name,*expected in ctrl['recall']:
    got=gradeD(name)
    assert got==expected,(name,got,expected)
    case=src if name.startswith('drop') else lateA if name=='lateA' else allCases[name]
    assert got[0]==choice(case)
    tally[got[-1]]+=1
assert sealD(byGrid)==frozenSeal
badPost=[]
for key,val in [('kind','cancelOrder'),('kind','accepted'),('kind',None),('actor',[-7,2]),
                ('actor',[-7,True]),('task','other'),('owner','blue'),('cell',[3.0,3]),('cell',None)]:
    a=deepcopy(src)
    data(a,'t.order')[key]=val
    badPost.append(a)
for key,val in [('kind','cancelOrder'),('owner','blue'),('task','else'),('actor',[-7,2])]:
    a=deepcopy(cases['T.keep'])
    data(a,'t.keep')[key]=val
    badPost.append(a)
for key,val in [('complete','false'),('complete',1),('actor','blue'),('scope','other'),
                ('through',[731000,1]),('from',[724000,True]),('through',[740000])]:
    a=deepcopy(cases['T.noOrder'])
    a['coverage']['orders'][key]=val
    badPost.append(a)
for a in badPost:
    allCases['postTrial']=a
    assert gradeD('postTrial')==['undetermined','undetermined',None,'unknown']
    assert choice(a)=='undetermined'
a=deepcopy(cases['T.keep'])
allCases['postTrial']=a
a['rows']['t.keep']['at']=[731001,1]
assert gradeD('postTrial')==['noOrder','noOrder',False,'notApplicable']
a['rows']['t.keep']['at']=[731000,1]
assert gradeD('postTrial')==['explicitHold','noOrder',False,'notApplicable']
a['coverage']['orders']['complete']=False
assert gradeD('postTrial')==['explicitHold','undetermined',None,'unknown']
del allCases['postTrial']
print('D03 bad evidence',len(badPost),'hold boundaries',3)
print('D03',dict(tally),gradeD('lateA'))

# D03 补验。两套算法各从同一输入推导，再与先定的结果比对。
observedD=['observed','inWindow',True,'hit']
undeterminedD=['undetermined','undetermined',None,'unknown']
lateD=['noOrder','noOrder',True,'notApplicable']
crossCount=Counter()
def crossD(a,expected,tag,prefix=True):
    if prefix:
        assert same(view(a),view(src)) and locked(a)==locked(src),tag
    allCases['crossD']=a
    try:
        actualD=gradeD('crossD')
        upstreamD=choice(a)
        assert actualD==expected and upstreamD==expected[0],(tag,actualD,upstreamD,expected)
    finally:
        del allCases['crossD']
    crossCount[tag]+=1
for prop in ('cell','actor','owner','task','kind'):
    a=deepcopy(src)
    missing=data(a,'t.order').pop(prop)
    crossD(a,undeterminedD,'missing')
    data(a,'t.order')[prop]=missing
    crossD(a,observedD,'restored')
for malformed in ([True,3],[3.0,3],['3',3],[3],[3,3,0],[9,0],[-1,3],[2**53,3],None,'33'):
    a=deepcopy(src)
    data(a,'t.order')['cell']=malformed
    crossD(a,undeterminedD,'cell')
for at,expected in [([730000,1],observedD),([730001,1],lateD),
                    ([731001,1],['noOrder','noOrder',False,'notApplicable']),
                    ([725000,True],undeterminedD)]:
    a=deepcopy(src)
    a['rows']['t.order']['at']=at
    crossD(a,expected,'time')
for at in (None,[725000,0],[725000],[],[725000.0,1],[725000,1,2],['725000',1]):
    a=deepcopy(src)
    if at is None: del a['rows']['t.order']['at']
    else: a['rows']['t.order']['at']=at
    crossD(a,undeterminedD,'brokenTimes')
    grant=issue(a,'siteReview',dict(confirmed=True,revealAllowed=True,contentAllowed=True))
    assert same(view(grant),view(src)) and scopedErrors(grant)=={'t.order':None}
for cell in ([1,3],[6,3],[2,2]):
    a=deepcopy(src)
    data(a,'t.order')['cell']=cell
    crossD(a,['noOrder','noOrder',True,'notApplicable'],'nonSite')
for row,left,right in [('t.old',719999,720001),('t.leave',755999,756001),('t.hidden',767999,768001),
                       ('t.order',725000,725000),('t.crew',724000,724000)]:
    a=deepcopy(cases['T.past'] if row=='t.old' else src)
    a['error'][row]=[left,right]
    crossD(a,observedD,'outsideOrExact')
    assert same(reviewD(a,'siteReview'),reviewD(src,'siteReview'))
for track,audience in [('world',['red']),('order',['blue'])]:
    a=deepcopy(src)
    a['rows']['other']=dict(at=[725000,1],track=track,audience=audience,data={'kind':'cancelOrder'})
    a['error']['other']=[724999,725001]
    crossD(a,observedD,'otherDomain')
    assert same(reviewD(a,'siteReview'),reviewD(src,'siteReview'))
for row,interval in [('t.order',[724999,725001]),('t.order',[725001,724999]),
                     ('t.crew',[723999,724001]),('t.signal',[724000,724001]),
                     ('t.grid',[723999,724001]),('t.stock',[723999,724001])]:
    a=deepcopy(src)
    a['error'][row]=interval
    if row!='t.order': assert view(a)==[]
    crossD(a,undeterminedD,'scoped',prefix=row=='t.order')
    del a['error'][row]
    crossD(a,observedD,'restored')
assert sealD(byGrid)==frozenSeal
print('D03 cross',dict(crossCount))

# D03 时窗。题面、授权令和封存资格分别定预期，最后与 T003 和 C 交叉复验。
def variantsD(checker=None):
    counts=Counter()
    canProve=['observed','inWindow',True,'unknown']
    absent=['noOrder','noOrder',False,'notApplicable']
    open48=('open','choice',48)
    expectedSeal=sealD({p:[x] for p,x in byGrid.items()})
    def test(a,label,screen,expected,original=False):
        rec={}
        allCases['windowD']=a
        try: answer=gradeD('windowD',rec)
        finally: del allCases['windowD']
        assert answer==expected,(label,answer,expected)
        assert locked(a)[:2]==[screen[0],screen[2]],label
        if checker: assert checker(a)==screen,(label,checker(a),screen)
        if expected is None:
            assert view(a) is None and not rec
        else:
            assert choice(a)==expected[0],(label,choice(a),expected)
            assert rec.get('seal')==(expectedSeal if original else None)
            assert rec.get('keys',[])==(list('ABCD') if original else [])
        counts[label]+=1
        return rec
    def restore(a,key='T1'):
        a.clear()
        a.update(deepcopy(allCases[key]))
        return test(a,'restored',open48,expected[key],True)
    expected={key:ans for key,*ans in ctrl['recall']}
    for key in ('T1','T.noOrder','T.keep','T.gap'):
        for at in ([724000,1],[724000,0],[724001,1],[724000,True],None):
            a=deepcopy(allCases[key])
            a['input']['at']=at
            if same(at,[724000,1]):
                rec=test(a,'explicit',open48,expected[key],True)
                assert rec==restore(a,key)
            else:
                test(a,'denied',('denied',None,None),None)
                restore(a,key)
    # 每行依次为来源、条件改动、令时、格数、最早、A 最晚、总窗最晚和四栏判定。
    for key,change,ms,n,lo,end,hi,ans in (
        ('T.delay',None,725000,42,[725000,0],730000,731000,canProve),
        ('T.delay',None,724999,42,[725000,0],730000,731000,absent),
        ('strictT1',None,725000,42,[724000,1],729999,730999,canProve),
        ('strictT1',None,730000,42,[724000,1],729999,730999,lateD),
        ('strictT1',None,731000,42,[724000,1],729999,730999,absent),
        ('T1',('t.stock','stock',80),725000,48,[724000,1],730000,731000,canProve),
        ('T1',('t.signal','due_ms',735000),725000,18,[724000,1],725000,726000,canProve),
        ('T1',('t.signal','due_ms',734999),725000,10,[724000,1],724999,725999,lateD)):
        a=deepcopy(strictT1 if key=='strictT1' else allCases[key])
        if change: data(a,change[0])[change[1]]=change[2]
        a['rows']['t.order']['at']=[ms,1]
        rec=test(a,'changed',('open','choice',n),ans)
        assert (rec['lo'],rec['last'][3,3],rec['hi'])==(lo,end,hi)
        assert sum(t>=lo[0] for t in rec['last'].values())==n
        assert rec['orders']==[([ms,1],(3,3))]
        a['input']['at']=[724000,1]
        assert test(a,'changedExplicit',('open','choice',n),ans)==rec
        assert restore(a)['orders']==[([725000,1],(3,3))]
    for key,prop,n in (('T1','allowQueue',48),('T1','allowCommit',48),('T1','required',48),
                       ('unlockQueue',None,36),('exactQueue',None,4)):
        a=deepcopy(allCases[key])
        if prop: data(a,'t.signal')[prop]=True
        assert not test(a,'unproved',('open','choice',n),undeterminedD)
        restore(a)
    a=deepcopy(src)
    data(a,'t.stock')['stock']=79
    assert not test(a,'short',('unknown',None,0),undeterminedD)
    restore(a)
    print('D03 windows','with C' if checker else 'T003',dict(counts))
variantsD()

# D04 第二问只核时机。下列三项小题从独立输入算，不借 TWR 的证据。
t2=opt['bench']['T2']
def checkTime(a):
    if not contextD(a,'T2'): return None
    facts=premisesD(a,'T2',('t.leave','t.check'))
    missing=dict(time='unknown',attempt='unknown')
    if facts is None: return missing
    lesson=pack['sources']['TWR-01']['rows']
    if not same(facts['t.leave'],lesson['t.leave']['data']): return missing
    q=facts['t.check']
    fixed=('kind','objective','candidate','other','observerAvailable','newBudget')
    if any(not same(q[k],lesson['t.check']['data'][k]) for k in fixed): return missing
    if type(q['allow_equal']) is not bool: return missing
    start=a['input'].get('terms',{}).get('start_ms')
    vals=[q.get(k) for k in ('check_ms','issue_ms','switch_ms','due_ms')]
    if not all(map(natD,vals+[start])): return missing
    delay=sum(vals[:3])
    start=max(start,a['input']['through'][0])
    end=start+delay
    if not natD(end): return missing
    limit=q['due_ms']-int(not q['allow_equal'])
    ok='pass' if end<=limit else 'fail'
    return dict(switch_ms=q['switch_ms'],finish_ms=end,latest_ms=limit-delay,
                slack_ms=limit-end,time=ok,attempt=gateD([ok,'unknown']))
strictT2=deepcopy(cases['T.switchExact'])
data(strictT2,'t.check')['allow_equal']=False
assert checkTime(strictT2)==dict(switch_ms=2000,finish_ms=776000,latest_ms=759999,slack_ms=-1,time='fail',attempt='fail')
for key,val in [('allow_equal','false'),('allow_equal',1),('issue_ms',True),('check_ms',None),('switch_ms',-1)]:
    a=deepcopy(strictT2)
    data(a,'t.check')[key]=val
    assert checkTime(a)==dict(time='unknown',attempt='unknown')
print('D04 strict',checkTime(strictT2))
assert [checkTime(allCases[k]) for k in ('T2','T.switchExact','T.switch')]==t2['probe']
for k,n in [('T2',0),('T.hidden',0),('T.result',3)]:
    a=allCases[k]
    assert view(a)==view(base['T2']) and checkTime(a)==t2['probe'][0]
    review=reviewD(a,'checkReview')
    assert [k for _,k,_ in review]==['t.leave','t.check','t.seen']
    assert review[-1][0]==[772000,1]
    assert review[-1][2]['cell']==t2['target'] and review[-1][2]['people']==n
assert 776000-760000-2000-3000==11000
edge=B['cases']['B06']
def edgePass(t,limit):
    a=t+edge['edge']['duration_ms']
    return edge['edge']['from_ms']<=t<=a<limit and a<=edge['inclusiveDue_ms']
assert edgePass(100,1101) and not edgePass(100,1100) and not edgePass(101,1101)
assert [edge['edge']['from_ms']<=i<edge['edge']['before_ms'] for i in edge['observe_ms']]==edge['edgeOpen']
ind=opt['independent']
x,y,z=[ind[k] for k in ('exit','queue','relay')]
arrive=[x['now']+k*t+r for _,k,t,r in x['actors']]
assert arrive==x['arrivals'] and x['due_ms']-max(arrive)==x['latest_ms']==0
assert max(arrive)<x['before_ms'] and max(arrive)>=x['shortenedBefore_ms']
assert arrive[0]<x['shortenedBefore_ms'] and x['shortened']=='fail' and x['lostEdge']=='unknown'
def permit(trainStart,item,pop,stock):
    end=trainStart+y['train_ms']
    return (end<=y['readyDue_ms'] and trainStart>=y['release_ms'] and
        end<=item and pop>=y['unitNeed'] and stock>=y['cost'])
v=[y['release_ms'],y['otherOrder'][0],y['popFree'],y['stock']]
assert permit(*v) and v[0]==y['latest_ms'] and v[0]+y['train_ms']==y['finish_ms']
for i,delta in enumerate((1,-y['lossIfOverlap_ms'],-1,-1)):
    q=v.copy()
    q[i]+=delta
    assert not permit(*q)
assert z['mustKeepPost'] and z['alarmReceived']
for k,s in [('reliefAt_ms','slack_ms'),('lateReplacement_ms','lateSlack_ms')]:
    assert z['due_ms']-z['travel_ms']-z[k]==z[s]
print('D04',[v['slack_ms'] for v in t2['probe']],arrive,y['finish_ms'],z['lateSlack_ms'])

# D05 后验小题中只有明确的同一订单终止、逾期或按时完成才能判结果。
def phaseD(slot,stock,pop,stage,at,order,actor):
    land=gateD(['unknown' if v is None else 'pass' if v else 'fail' for v in (slot,stock,pop)])
    done='unknown'
    if order=='r' and actor=='s#1':
        if stage=='terminal': done='fail'
        if stage=='complete': done='pass' if at<=7000 else 'fail'
    return ['pass',land,done]
for key,*v in ind['phases']['cases']:
    assert phaseD(*v[:-3])==v[-3:],key
print('D05',len(ind['phases']['cases']),'same prefix')

# D06 三处退回点须在同一版评价契约内同时可表达，不能让三个样例各用一版。
rD=ev['records']
assert ev['schema']=='012-r3/evaluation/2'
assert rD['result']['regrets']=='regret[]' and 'regret' not in rD['row']
assert rD['regret']['population']==rD['result']['population']=='value|personal'
assert rD['row']['reaction']=='reaction' and 'response' not in rD['world']
assert {'job','option','world','response','signal','received'}<=rD['reaction'].keys()
assert rD['reference']['series']=='Field' and 'series' not in ev['bench']['V6']['reference']['labels']
pointsD=pack['lesson']['sites']['table']
meansD={k:sum(v['values'])/5 for k,v in pointsD.items()}
activeD=[k for k,v in pointsD.items() if v['load'] in ('中','低')]
regretB=[max(meansD[p] for p in members)-meansD['B'] for members in (pointsD,activeD)]
triggersD={k:v['trigger'] for k,v in ev['bench']['V5']['methods'].items()}
assert regretB==[4,0] and triggersD=={'K':'none','P':'approach'}
print('D06',regretB,triggersD,rD['reference']['series'])

# D07 独立合成评估库。先封独立题和命中范围，再封全量输出。核卷时才给动作。
# 只查本例的同一受评单元，权限为单独设定的测试回执，不调用 G 或 siteReview。
audit=opt['audit']
assert opt['revision']==2 and audit['schema']=='012-r3/options/audit/1'
assert {'question','window','run','seal','receipt','systemRun'}.isdisjoint(audit['seal'])
assert audit['seal']['systemSeal']=='Key?' and audit['seal']['absentQuery']=='A.query.id?'
assert set(['independentLabel','evaluationGrant','originRecall','result'])<=C['records']['after'].keys()
unitD={'sample':'trial-S','unit':'unit-1','stage':'discover','version':'test-1','source':'synthetic',
       'actor':'staff-1','task':'task-1','cut':[0,1]}
labelD=dict(unitD,independentLabel='label-1',referenceQuestion='blind-q',target='p',start=[0,5])
referenceFreeze=digestD(labelD)
grantD=dict(unitD,evaluationGrant='audit-1',purpose='独立评估',valid=True)
def packageD(program,complete):
    # 以整份清单证明零命中。没有清单覆盖时不得把空列表解作漏题。
    seal={'unit':deepcopy(unitD),'manifest':deepcopy(program),'complete':complete,'ref':referenceFreeze}
    assert type(complete) is bool
    if not complete: seal['output']='uncovered'
    elif not program or 'options' not in program[0]:
        seal['output']='noQuestion' if not program else 'noOptions'
        seal['absentQuery']={'query':seal['output'],'covered':True,'hits':0,'scope':deepcopy(unitD)}
    else:
        seal['output']='catalog'
        seal['systemSeal']=digestD(program[0]['options'])
    return seal,digestD(seal)
def auditD(packet,permission,action):
    if not same(permission,grantD): return None
    seal,committed=packet
    if digestD(seal)!=committed or digestD(labelD)!=referenceFreeze: return None
    if not same(seal['unit'],unitD) or type(seal['complete']) is not bool: return None
    if not same(packet,packageD(seal['manifest'],seal['complete'])): return None
    if action is None: return 'unknown'
    if action['actor']!=labelD['actor'] or action['task']!=labelD['task']: return 'unknown'
    if action['target']!=labelD['target'] or not labelD['start'][0]<=action['at']<=labelD['start'][1]:
        return 'notApplicable'
    if seal['output']=='uncovered': return 'unknown'
    if seal['output'] in ('noQuestion','noOptions'): return 'miss'
    entries=seal['manifest'][0]['options']
    return 'hit' if any(same(row,action) for row in entries) else 'miss'
for output,eligible,matched,want in audit['control']['cases']:
    program=[]
    if output in ('catalog','noOptions'): program=[{'question':'sys-q'}]
    if output=='catalog':
        program[0]['options']=[dict(actor='staff-1',task='task-1',target='p' if matched else 'q',at=4)]
    packet=packageD(program,output!='uncovered')
    assert packet[0]['output']==output
    action=None if eligible=='unknown' else dict(actor='staff-1',task='task-1',target='p',
                                                at=4 if eligible=='pass' else 6)
    assert auditD(packet,grantD,action)==want
    if output=='noQuestion' and eligible=='pass':
        assert not packet[0]['manifest'] and 'systemSeal' not in packet[0]
        for wrong in (None,{'confirmed':True,'revealAllowed':True,'contentAllowed':True},
                      {**grantD,'valid':False},{**grantD,'unit':'else'},{**grantD,'version':'test-2'}):
            assert auditD(packet,wrong,action) is None
        changed=deepcopy(packet)
        changed[0]['manifest'].append({'question':'patched','options':[action]})
        assert auditD(changed,grantD,action) is None and auditD(packet,grantD,action)=='miss'
print('D07',len(audit['control']['cases']),'noQuestion + noOptions → miss, uncovered → unknown')

# D08 不从 C 取判定计算 D。先验 D 和 T003，再用同一份副本核 C 的投影结果。
def replayD08(checker=None):
    counts=Counter()
    def compare(label,a,restored):
        denied=view(a) is None
        cExpected=('denied' if denied else 'unknown',None,None)
        if label=='T2':
            outcome=checkTime(a)
            if restored:
                assert outcome==t2['probe'][0] and checkSlack(a)==2000
                cExpected=('unknown','timing',2000)
            else:
                assert outcome==(None if denied else dict(time='unknown',attempt='unknown'))
                assert checkSlack(a) is None
        else:
            allCases['replicaD']=a
            try:
                outcome,post=locked(a),gradeD('replicaD')
            finally:
                del allCases['replicaD']
            if restored:
                status,kind,now,later={'T1':('open','choice',48,48),'T.empty':('empty',None,0,0),
                                       'T.wait':('wait',None,0,36)}[label]
                assert outcome==locked(allCases[label]) and classifyLock(a)==[status,later]
                assert post[0]==choice(a)==('observed' if label=='T1' else 'notApplicable')
                if label=='T1': assert post==observedD
                cExpected=(status,kind,now)
            elif denied:
                assert outcome==['denied',None,None] and post is None
            else:
                assert outcome==['unknown',None,None] and classifyLock(a)==['unknown',None]
                assert post==undeterminedD and choice(a)=='undetermined'
        if checker: assert checker(a)==cExpected,(label,checker(a),cExpected)
    for label,required in [('T1',siteFields),('T.empty',('t.signal',)),
                           ('T.wait',('t.signal',)),('T2',('t.leave','t.check'))]:
        original=allCases[label]
        for k in required:
            row=original['rows'][k]
            at,body=row['at'],row['data']
            mutations=[('row',None,None),('badRecord','data',[]),('missingAt','at',None),
                       ('nextGroup','at',[at[0],at[1]+1]),('late','at',[at[0]+1,at[1]]),
                       ('wrongSeat','audience',['blue']),('cross','error',[at[0]-1,at[0]+1])]
            mutations+=[('track','track',t) for t in original['input']['tracks'] if t!=row['track']]
            mutations+=[(op,field,None) for field in body for op in ('missing','null')]
            for op,field,val in mutations:
                a=deepcopy(original)
                if op=='row': del a['rows'][k]
                elif op=='missingAt': del a['rows'][k]['at']
                elif op=='cross': a['error'][k]=val
                elif op=='missing': del data(a,k)[field]
                elif op=='null': data(a,k)[field]=None
                else: a['rows'][k][field]=val
                compare(label,a,False)
                counts[op]+=1
                a['rows'][k]=deepcopy(row)
                a['error'].pop(k,None)
                assert same(a,original)
                compare(label,a,True)
                counts['restored']+=1
        for field,val in (('grant',False),('observer','other'),('epoch',0),('through',[0,0])):
            a=deepcopy(original)
            a['input'][field]=val
            compare(label,a,False)
            counts['binding']+=1
            a['input'][field]=deepcopy(original['input'][field])
            compare(label,a,True)
            counts['restored']+=1
    assert counts['restored']==sum(counts.values())-counts['restored']
    print('D08','with C' if checker else 'T003',dict(counts))
replayD08()

```

## 实际结果、首差和复验边界

**首差。** T009 初稿 options.md 为 `56034a15d233`，contracts/options.json 为 `0712f784e77b`。将 A 的 t.order 从 725000/1 改成 730001/1，初稿 control.recall 最后一行把总时间内看见命令误记为 choice=observed。与 [16C 的 lateCell](self-C.md) 及 T003.choice 实际比对首先在该字段失败，后者为 noOrder。A 的最晚起点是 730000，其他格仍来得及不能延长 A 的窗口。已把原始命令、方法窗内的命令、选择与原位资格拆开。复验同一行得到 `[noOrder,noOrder,true,notApplicable]`，依次为 choice、orderState、rawIssueObserved、originRecall。迟令仍在。改为 731001 时前三项变为 noOrder、noOrder、false，总窗外迟令另留。未改上游口径。

**主审退回的三个结构问题。** T010 初稿 evaluation.md 为 `16ee6b4bdc56`，contracts/evaluation.json 为 `991e3cd56b48`。旧行只存一个后悔值，无法同时表达均衡下 B 对所有四点差 4、对中负荷可行组差 0。共用 world 的单一响应不能同时记录 K 没有触发接近信号和 P 触发了接近信号。V6 没有系列键，原本必填的系列整数会迫使填无据数值。修订为 evaluation/2 后，按结果和评价对象分开存后悔，按候选与情景记录反应，系列数改用 A.Field。D06 与 V1、V5、V6 联验，不复用旧版记录。

**16D 独审退回。** 复现于 options.md `c646fdf91d88`、contracts/options.json `0edc8a0c8559`、本页 `d0017d4cb72c`。候选接口仍为 options/1，修订号 2，核卷另用 audit/1。与 evaluation/2 联合重跑。

|首差|改动与实测|
|---|---|
|人数 true、库存异单位仍报 48。预排文本 false 报 36，缺工人行抛 KeyError|D01 先验结构、精确类型、单位、同代、规则与资料齐备性。66 个缺漏或非法输入全部撤回可承诺数，锁定例只保留有证的未来上限。严格截止只余 42 格|
|cancelOrder 被记命中。错主、错任务、过窗均记 explicitHold。覆盖文本 false 被当作完整|D03 改按轨、种类、时段、同代、所属人和严格覆盖核验，20 个误用例全部未定。保留在 731000 成立，晚 1 ms 不成立。保留有效但覆盖不全，是否发建造令未定|
|T.switchExact 单改等时许可为 false，仍报通过|D04 改按有效末毫秒比较。严格截止最晚 759999，余量 −1 ms，时间与尝试均 fail。另测 5 个时限标志或时长错型，均未定|
|依赖系统窗口、题和 G 回执，无法核验没有系统题的漏召回|D07 单用独立裁决题、完整清单与评估许可。没有任何系统记录时也能判 miss。缺清单覆盖为 unknown。练习许可、过期或换版等 5 种非法授权均拒，事后补题不能篡改封存|

**框架复审 R1、R2 退回后的补验。** 旧版 preflight.md `2b7b5c5828af` 与本页 `29342367d51b` 同跑。R1 删去 t.order.cell，gradeD 原为未定，choice 原为 noOrder。坐标改成 null 时后者抛 TypeError，浮点坐标和布尔代次又都误判 observed。R2 给 T.past 的 t.old 增加 [719999,720001] 误差，答前四行变零行。旧 gradeD 还直接查询整包误差表，加入无权读取的 t.hidden 误差或有效的零宽误差也让原位命中变为未定。

新版先验 view，再只看本次授权中的 scopedErrors。冻结与讲评分开核对，缺时标的建造令只在获准讲评后触发缺证。D03 保留原有判据，将原 20 个误用例与 T003.choice 逐项核对，再做 53 次交叉检查，含 11 次恢复，均一致。缺格、坏坐标、代次不符、错主、错任务或取消均未定。原始令明确投在禁建格时仍记录该令，不能据此报合格原位。片外旧行、未来行、异席、异轨和零宽误差都不改变四行题面与原位命中。同刻必要行误差跨界则撤整组，修复后恢复。命令在讲评窗内的非零误差单独撤精确归属，不改变此前题面。

**R3 退回后的补验。** 本页旧版 `d312a121adde` 只比较可见行的数据，丢失了证据轨道。逐一把 T1 的 t.crew、t.grid、t.stock、t.signal 改到同席可读的另一条轨，locked 都给 48，gradeD 都记 hit。缺 allowQueue 或 allowCommit 时也给 48。T.empty 错轨仍给 empty。T2 换轨、删目标或把 t.leave 改到 756001 仍给 2000 ms 余量。这些输入在 T003 和 16C 已撤回。

本次先验冻结上下文，再经 T003.exactInputs 核授权、源时点和轨道，最后核局部组、必填字段及类型。空窗只按已证无任务的信号判，讲评必须先通过同一题的资格检查。两项预排许可各须有布尔值，缺一就撤候选数。T.wait 缺许可时原有的 36 格仅作给定释放时间下的几何复算，已从正式返回值移出。D08 逐项修复输入，每次重新核承诺、命令归属或第二问时限。受损资料给未定，拒绝访问不给内容。交叉复跑使用 T003 `2c05b1db43f7`，另将同一批变体送给 16C 的 checkC 对照。核验只覆盖约定的 TWR 教学题。

**原令与原题封存分开核验。** 本页旧版 `d568ab0a2dd8` 逐字比较 input 和四行条件，差一项就停止核令。仅显式填写 at=[724000,1]，T1、T.noOrder、T.keep 的 observed、noOrder、explicitHold 都退成未定。T.delay、禁等时和库存 80 也未保留获准的 725000/1 原令。现先由 view 核游标，再用不含该可选字段的绑定与实际四行条件判断原封存和默认时机的手给分能否复用。已授权令、总窗内是否看见该令、逐格有效性另算。

延迟后下界是 725000/0，原令仍在 A 窗内。禁等时将 A 与总窗上限分别提前至 729999、730999，改令到 730000 算格外，731000 算总窗外。库存 80 恰够投入，仍有 48 格。三项变体保留有效原令时均为 `[observed,inWindow,true,unknown]`。它们仅用于规则对照，未登记各自的独立召回样本和程序封存，不套原题命中、手给分或名次。独立评估已登记却漏题的判法见 D07。预排、提前承诺和必建对照缺对应命令轨的穷尽证明，不能从格数推定已选。

**评价入口。** T010 单独复算的算术未发现首差。扩测时曾从功能子目录按项目根路径取 fixtures.json，前缀重复使检查未启动。按上方项目根入口重新执行，确认 V1～V6 连同新增的弃权、无解、零值及回收量边界均运行。下列结果来自同版联合复跑，SHA-256 前缀为 options.md `c4a7ddf84d7f`、contracts/options.json `e1903c97e20f`、evaluation.md `023ff59fd82b`、contracts/evaluation.json `5d1fcd264373`。

|组|作者复算的实际值|
|---|---|
|D01|63 → 58 → 54 → 48，166048 个格与毫秒组合。按坐标排序的有效起止表摘要 `ebfd85d5045b`，只对应本段代码的格与时段列表。9 个题况向量和另 24 组锁定、预排、绑定、可选与必做组合通过|
|D02|4 点及 C 上移复算通过，737000 完工，仍覆盖两处，增减各 5 格。7 条边界用例和 22 个检查名的三态优先级通过。授权、修订与分支条件不符时拒收的纯函数对照通过|
|D03|12 例中 hit 3、故障副本 miss 2、未决 3、不适用 4。故意删点和删毫秒均被识别。含合成故障与变体，不能当召回率样本。6 种未来或过去变化未改首题输入与题况，改第二题地点也未改变首题讲评|
|D03 时窗|4 次显式游标等价、16 次错误游标拒绝、8 个时窗变体各跑缺省与显式游标、5 次命令证据不足、1 次库存不足及 34 次恢复，题况与 16C 一致。可读取时逐项核 T003.choice。截止从 735000 改为 734999，A 的原令从恰好合格变为迟 1 ms，原令记录仍在|
|D04、D05|时间余量 2000、0、−1000 ms。撤人 3000、6000，排产 7000，换岗迟 1 ms。有效窗起止与排尾反例通过。7 组有无后验证据、取消、迟早、异代及异根未改尝试判定|
|D06|B 的后悔分别为 4 和 0。同一规避策略中，K 无触发仍维持，P 于 8000 收报、11000 规避。系列数为 unknown，原因为 noSeriesKey，无值。反写后悔、错用竞争组、漏行、冒用收报、错配情景、未知补零及强报均检出|
|D07|7 组独立核验。完整证据下无题和无表均 miss。未核覆盖、参考未定均 unknown。不合资格为 notApplicable。只模拟单个独立单元与至多一个系统输出|
|D08|224 次撤回与对应的 224 次恢复均与 T003、16C 一致。含 32 次同席错轨，60 次缺字段，60 次字段置空，16 次绑定错误。另 7 类各 8 次，依次为缺行、正文错型、无时点、错组、晚 1 ms、错席及误差跨界。修复后原题恢复 48 格和原位 hit，空窗恢复 empty，必建锁定题恢复 wait，第二问恢复 2000 ms|
|V1～V3|均衡 80、91、95、84，发展 77.70、87.50、90.15、93.25。高、中负荷反转参数分别为 110/141、28/51。微调 1 基点 C、D 互换，给并列。另 44 格未评分，移格、改起点撤旧分。第二问依次 unknown、unknown、fail|
|V4|权重 0、1/2、1 取后者、相等、前者，49999/100000 仍是后者。平行、重合、交点 −1、2、边界 1 和缺项均识别|
|V5、V6|独立小题均衡 K=58、P=87/65/39，最大后悔 29、19，P 的区间 [55,65] 与 K 重叠。发展优先 K。个人延迟 250、恢复 1200、余 50 ms。已知频率 1/2，等玩家权重 1/3，有效量 3，资料不足|

**范围。** 运行覆盖 T003 的输入与投影、格图全表、指定约束、三态合取、原位归属和评价向量。遮挡对照只核状态与指定字段，编辑对照仅核纯函数及输入摘要。没有测服务端身份、全通道不可辨性、实际占用与退路、浏览器拖动、迟到网络、存储、真实引擎、实局分项、模型、用户训练或教练复走。真实验收条件见[候选 §5](../options.md)和[评价 §6](../evaluation.md)。此记录不代替独审。
