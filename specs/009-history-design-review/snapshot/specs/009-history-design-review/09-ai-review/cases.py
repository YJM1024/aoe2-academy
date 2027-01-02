"""Independent handoff examples, not a production evaluator."""
from pathlib import Path
from copy import deepcopy
import json,csv,runpy
here=Path(__file__).resolve().parent
scan=runpy.run_path(str(here/'09C-replay.py'))['scan']
def load(f):
    return json.loads((here/f).read_text())
def confirms_empty(query,r,latest,start):
    # 复用 09C 的完整身份、版本、扫描与点证规则，不采用样本 expected。
    if query.get('fact')!='F1' or query.get('id')!='C5':raise ValueError('fresh revision needs new roots')
    try:
        result=scan(query)
        actual=query['proofs']['E08/start']['at_ms']
    except (KeyError,TypeError,IndexError) as exc:
        raise ValueError('invalid scan record') from exc
    if actual!=start or result['hits']:raise ValueError('rebuild from actual observed roots')
    return (query['closed_ms']==[r,latest] and result['cell']=='KNOWN' and result['reason']=='EMPTY_COMPLETE')
def project_ferry(f,search=None):
    p,a=f['prior'],f['after']
    if (f['match'],f['build'],f['actor'],f['branch'],f['members'])!=('FG-01','G1','A','observed',['a9','a10','a11','a12']):raise ValueError('identity or branch')
    if (f['task_root'],f['question'],f['revisions'])!=('FG-01/A/1','FG-01/A/1/S',['F1','T1','V1','R1']):raise ValueError('wrong revision or task')
    if p['inclusive'] is not True or p['route']!='S' or f['clock']!='game-ms':raise ValueError('different rule')
    if type(f['research_alias'].get('slot')) is not int or type(f['research_alias'].get('window')) is not int:raise ValueError('alias type')
    if f['research_alias']!=dict(protocol='R-FERRY',item='V01',actor='U',slot=1,source='a',window=1,orders='m1',route='outer'):raise ValueError('different alias')
    if f.get('scope')!='synthetic-only':raise ValueError('wrong scope')
    if p.get('guaranteed') is not True:raise ValueError('pending eligibility')
    def ms(x):return type(x) is int and x>=0
    if not all(ms(p.get(field)) for field in ('goal_ms','seen_ms','delivered_ms','release_ms','deadline_ms','travel_ms')):
        raise ValueError('pending eligibility')
    if p['seen_ms']>p['delivered_ms'] or p['goal_ms']>p['delivered_ms']:raise ValueError('prefix conflict')
    if not all(ms(a.get(field)) for field in ('ordered_ms','accepted_ms','started_ms','arrived_ms')):
        raise ValueError('keep precise ms or missing')
    if not a['ordered_ms']<=a['accepted_ms']<=a['started_ms']<=a['arrived_ms']:raise ValueError('track conflict')
    points=a.get('coverage_closed_ms')
    if points is not None and (type(points) is not list or len(points)!=2 or not all(ms(t) for t in points) or points[0]>points[1]):
        raise ValueError('unknown coverage')
    # 审计程序仅接受已登记的教学前缀。模拟变更要另开分支。
    if p['delivered_ms']<1512000:raise ValueError('not yet known')
    r=max(p['goal_ms'],p['delivered_ms'],p['release_ms'],1512000)
    latest=p['deadline_ms']-p['travel_ms']
    if r>latest:raise ValueError('ineligible')
    secs=[p['delivered_ms'],p['release_ms'],p['deadline_ms'],p['travel_ms'],a['started_ms'],a['arrived_ms']]
    if any(type(x)!=int or x%1000 for x in secs):raise ValueError('keep precise ms or missing')
    obj=dict(f['research_alias'])
    del obj['item'],obj['protocol']
    if search is None:search=load('09C-vectors.json')['search']
    complete=confirms_empty(search,r,latest,a['started_ms']) and points is not None and points[0]<=r<=latest<=points[1]
    obj.update(match=f['match'],path='open',order_covered='full' if complete else 'gap')
    obj.update(zip(('receipt','free','deadline','travel','start','arrival'),[v//1000 for v in secs]))
    return {k:str(v) for k,v in obj.items()}
def economic(p,v):
    t=p['decision']
    deposit=v['deposit_ms']
    cash=p['wood']-p['held']
    after=None if deposit in (None,t) else cash+p['deposit']*(deposit<t)-p['price']
    work=p['research_ms']
    tech=max(work) if v['slots']==2 else sum(work)
    finish=t+max(tech,p['build_ms'])+p['train_ms']
    ok=False if finish>p['deadline'] else None if after is None else after>=0
    start=v['start']
    used='na'
    if ok:
        stop=p['deadline']-p['build_ms']-p['train_ms']
        if start is not None and t<=start<=stop:used='yes'
        else:used='no' if v['work_closed'] else 'unknown'
    return (after,finish,ok,used,None if v['delivered'] is None else v['delivered']<=p['deadline'])
def main():
    f=load('bridge.json')
    path=here.parents[2]/'outputs/design-pilot/kpx-01/10/0001/out/signals.csv'
    row=next(csv.DictReader(path.open()))
    assert project_ferry(f)==row
    print('FG-01 field match',len(row),'fields')
    for section,field,val in [('prior','delivered_ms',None),('after','started_ms',1540001),('prior','release_ms',1522000),('after','started_ms',None)]:
        g=deepcopy(f)
        g[section][field]=val
        try:project_ferry(g)
        except ValueError as ex:print(field,val,ex)
        else:raise AssertionError('bad mapping')
    for field,value in [('revisions',['F0','T1','V1','R1']),('question','FG-01/A/2/S'),('task_root','other'),('clock','seconds'),('branch','simulation'),('actor','B'),('prior',dict(f['prior'],inclusive=False)),('prior',dict(f['prior'],route='F')),('research_alias',dict(f['research_alias'],slot=2))]:
        try:project_ferry(dict(f,**{field:value}))
        except ValueError:pass
        else:raise AssertionError(field)
    print('9 identity and semantic mismatches rejected')
    C=load('09C-vectors.json')
    for trial in C['search_changes'][:4]:
        got=project_ferry(f,dict(C['search'],**trial['change']))
        assert got['order_covered']=='gap' and got['start']=='1540' and got['arrival']=='1582'
    assert project_ferry(f,dict(C['search'],coverage_closed_ms=None))['order_covered']=='gap'
    assert project_ferry(dict(f,after=dict(f['after'],coverage_closed_ms=None)))['order_covered']=='gap'
    for change in [dict(fact='F_other'),dict(proofs={}),dict(records=[]),dict(indexRev='w2')]:
        try:project_ferry(f,dict(C['search'],**change))
        except ValueError:pass
        else:raise AssertionError('unbound search results')
    print('2 null coverage gaps, 4 incompatible search responses rejected')
    for trial in C['search_changes'][4:6]:
        try:project_ferry(f,dict(C['search'],**trial['change']))
        except ValueError:pass
        else:raise AssertionError('stale action')
    print('4 incomplete scans with independent observations and 2 stale roots refused')
    for field in ('delivered_ms','release_ms','travel_ms','deadline_ms'):
        for value in (None,False,-1000):
            g=deepcopy(f);g['prior'][field]=value
            try:project_ferry(g)
            except ValueError:pass
            else:raise AssertionError(field)
    print('12 missing, wrongly typed or negative readings refused')
    d=load('economy.json')
    p=d['plan']; rows=d['rows']
    assert p['latest_start']==p['deadline']-p['train_ms']-p['build_ms']
    exp=[(10,140000,True,'yes',True),(-20,140000,False,'na',None),(10,160000,False,'na',None),(None,140000,None,'na',None),(10,140000,True,'unknown',True),(10,140000,True,'no',False)]
    assert len(rows)==len(exp)
    for v,e in zip(rows,exp):
        a=economic(p,v); print(v['game'],a);assert a==e
    v=rows[0]
    assert v['building_done']==v['start']+p['build_ms']
    assert v['tech_done']==p['decision']+max(p['research_ms'])
    assert max(v['building_done'],v['tech_done'])==v['first_work']==v['delivered']-p['train_ms']
    net=v['net_delta_wood']
    first=next(i*10 for i,a in enumerate(net) if a>=0)
    steady=next(i*10 for i in range(len(net)) if min(net[i:])>=0)
    assert (first,steady)==(10,30)
    print('comparison only, first and sustained s',first,steady)
    assert economic(p,dict(v,start=110000))[3]=='yes'
    assert economic(p,dict(v,start=110001))[3]=='no'
    assert economic(p,dict(v,deposit_ms=100000,slots=1))[2] is False
    assert economic(dict(p,research_ms=[20000,36000]),v)[1:3]==(146000,False)
    print('boundary, separate veto and ER2 OK')
if __name__=='__main__':main()
