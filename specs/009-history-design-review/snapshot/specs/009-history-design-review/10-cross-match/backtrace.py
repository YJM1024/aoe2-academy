"""不依赖表中结论，反向核对三项受控研究的分母、原件、授权与分支。"""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from copy import deepcopy
import runpy,csv,json,re
p=Path(__file__).resolve().parent
src=p.parents[2]/'outputs/design-pilot/kpx-01/10/0001/out'
read=lambda n:json.loads((p/n).read_text())
service=runpy.run_path(str(p/'receipts.py'))
r=service['R']
d=read('research.json')
def origin(code):
    rec=d['cases'][code]
    return r['read'](rec['request'],d['grants'][rec['given']])['data']
def rate(rows,adoption):
    vals=[y for x,y in rows if x==adoption]
    return Q(sum(vals),len(vals)) if vals else None

def seen_rate(observations):
    """每条是 (原局, 资格, 已核实的采用)。从正证、候选否定和未决集合独立反推。"""
    seen=set()
    negative=set()
    pending=set()
    for game,eligible,use in observations:
        if eligible is False:continue
        if eligible is None or use is None:pending.add(game)
        elif use is True:seen.add(game)
        else:negative.add(game)
    decidable=seen|(negative-pending)
    return [len(seen),len(decidable)]

def verify_delivery(case,data):
    # 另向签发者重建，不把接收人或授权代次从待验 data 中读回当作真值。
    c=d['cases'][case]
    g=d['grants'][c['given']]
    q=c['request']
    # 先取本题首次成功时独立封存的服务端账，不能由当前来源再造“历史”。
    ledger=read('accepted.json')
    assert type(ledger) is dict and case in ledger
    scope,stored=ledger[case]
    assert r['exact'](scope,[g['tenant'],g['target'],g['use'],q['op'],q['key']])
    assert type(stored) is list and len(stored)==4 and r['exact'](stored[:2],[g['epoch'],q])
    book={tuple(scope):tuple(stored)}
    before=r['digest']([scope,stored])
    receipt=service['research'](q,g,book)
    assert receipt['status']==200 and len(book)==1 and r['digest']([scope,book[tuple(scope)]])==before
    assert receipt['code'] in ('OK','PARTIAL') and receipt['data'] is not None
    assert r['exact'](receipt,c['response']) and r['exact'](data,receipt['data'])
    assert data['content']==r['digest']({k:v for k,v in data.items() if k!='content'})
    if 'rows' in data:r['audit'](data['rows'],data['score'])

def check_receipts():
    env=r['read'].__globals__
    sample=env['sample']
    original=d['cases']['expansion']['response']['data']
    prefix=d['cases']['pay_early']['response']['data']
    def reject(case,old):
        try:verify_delivery(case,old)
        except AssertionError:return
        raise AssertionError(('stale handoff',case))
    try:
        for name,value in [('tech_done',129999),('building_done',126001),('delivered',140001),('net_delta_wood',[0])]:
            doc=sample()
            doc['rows'][0][name]=value
            env['sample']=lambda:doc
            assert r['exact'](origin('expansion'),original)==(name!='delivered')
            if name=='net_delta_wood':verify_delivery('expansion',original)
            else:reject('expansion',original)
            verify_delivery('pay_early',prefix)
        env['sample']=sample
        c=d['cases']['expansion']
        g=d['grants'][c['given']]
        key=c['request']['key']
        rights=g['rights']
        try:
            g['rights']=['prefix']
            reject('expansion',original)
            g['rights']=rights
            c['request']['key']='new'
            reject('expansion',original)
        finally:
            g['rights']=rights
            c['request']['key']=key
    finally:env['sample']=sample
    verify_delivery('expansion',original)
    print('accepted scope, source, request, recipient and unchanged prefix verified')

def verify_endpoint(x,raw,registration):
    """独立反查原局的结果是否能归给指定窗。原始异常值仅供有权审核。"""
    reason=None
    if raw is not None:
        assert type(raw) is int and raw>=0
        table=registration.get('task_windows')
        meta=table.get(x['source']) if type(table) is dict else None
        # 与本题锁定的 V1 窗口逐项核对。只有取得到场点才有取窗依据。
        source=x['source']
        opening=dict(a=1488,b=1499,c=1749,d=1499,e=1489,f=1508,g=1509)
        number=dict(a=1,b=2,c=2,d=3,e=4,f=5,g=6)
        window=['FG-0'+str(number[source]),'U',1,source,2 if source=='c' else 1]
        assert r['exact']([x[n] for n in ('match','actor','slot','source','window')],window)
        expected=dict(key=window,open_ms=1000*opening[source],next_ms=1749000 if source=='b' else None)
        if not r['exact'](meta,expected):
            reason='WINDOW_UNKNOWN'
        else:
            lower=max(v for v in [meta['open_ms'],x['receipt_ms'],x['free_ms'],x['goal_ms']] if v is not None)
            after=meta['next_ms']
            start=x['start_ms']
            if raw<lower:reason='BEFORE_WINDOW'
            elif after is not None and raw>=after:reason='AFTER_WINDOW'
            elif start is not None and (start<lower or after is not None and start>=after):reason='START_OUTSIDE'
            elif start is not None and start>raw:reason='BEFORE_START'
    assert 'raw_ms' not in json.dumps(x,ensure_ascii=False) and 'result_conflict' not in x['refs']
    if reason:
        assert x.get('result_conflict')==reason and x['arrival_ms'] is x['on_time'] is None
        return None
    assert 'result_conflict' not in x and r['exact'](x['arrival_ms'],raw)
    assert x['on_time'] is (None if raw is None or x['deadline_ms'] is None else raw<=x['deadline_ms'])
    return raw

def check_intake(records,registry,old,prior,case):
    """从有权原件反查首窗。不能用按编号取最后一份的字典掩掉重号。"""
    eligible={key:pair for key,pair in registry['schedule'].items()
              if not (case=='omit5' and pair[0]=='FG-05')}
    visible=[row for row in records if row['source_key'] in eligible]
    ids=[row['item'] for row in visible]
    assert all(k.strip() for k in ids) and len(ids)==len(set(ids))
    raw_ids={}
    for row in visible:
        assert raw_ids.setdefault(row['bytes_tag'],row['source_key'])==row['source_key']
    intake=dict(zip(ids,visible))
    for key,(game,context) in eligible.items():
        copies=[v for v in visible if v['source_key']==key and v['view']=='p1']
        label=registry['intake_basis'][game]['item']
        assert label=='V'+game[-2:]
        assert label in intake and intake[label] in copies
        master=intake[label]
        assert all(row['build']==master['build'] and row['context']==context
                   for row in visible if row['source_key']==key)
        assert all(row['goal'] in ('unknown','yes','no','') for row in copies)
        assert len({row['goal'] for row in copies if row['goal'] in ('yes','no')})<=1
        for field in ('ready_offset_s','travel_s'):
            assert len({int(row[field]) for row in copies if row[field]!=''})<=1
        if game>'FG-06':continue
        if game=='FG-01':
            limit,travel=prior['deadline_ms'],prior['travel_ms']
            # 晚可调是独立试算。撤证则不得以总表摘要补回真实送达。
            times=[prior['release_ms'],None if case=='withdraw' else prior['delivered_ms']]
            assert all(row['goal'] in ('yes','unknown','') for row in copies)
        else:
            first,=[v for v in old.values() if v['match']==game and v['window']=='1']
            assert registry['window_goals'][first['source']]['item']==label
            limit=int(first['deadline'])*1000 if first['deadline'] else None
            travel=int(first['travel'])*1000 if first['travel'] else None
            times=[int(first[f])*1000 if first[f] else None for f in ('receipt','free')]
        for row in copies:
            if row['travel_s'] and travel is not None:assert int(row['travel_s'])*1000==travel
            if row['ready_offset_s'] and limit is not None:
                ready=limit+1000*int(row['ready_offset_s'])
                assert all(t is None or t<=ready for t in times)
                if None not in times:assert ready==max(times)
    return intake

def start_here(x):
    # 本题行动许可内的静态时界不使用到场表，也不拿首次可动时间当作任务起点。
    source=x['source']
    starts=dict(a=1488,b=1499,c=1749,d=1499,e=1489,f=1508,g=1509)
    t=x['start_ms']
    if t is not None:
        assert type(t) is int and t>=0
        if t<1000*starts[source] or source=='b' and t>=1749000:
            assert x.get('start_conflict')=='OUTSIDE_TASK'
            return None
    assert 'start_conflict' not in x
    return t

def selection(route,start,ready,latest,complete):
    """从原窗独算采用。看清有人启动，未必看清他走的路。"""
    assert route in ('unknown','short','outer')
    if start is not None and ready<=start<=latest:
        if route=='unknown':return None
        if route=='outer':return True
    return False if complete else None

def action_roots(rows,old,registry):
    """对照服务的六份登记题，用受托父令关系核实整批归属。"""
    roots={}
    for x in rows:
        name=x['source']
        raw=registry['route_binding']['order'] if name=='a' else old[name]['orders']
        labels=raw.split('+') if raw else []
        assert len(labels)==len(set(labels))
        def root(order):
            seen=set()
            parents=registry['order_parent']
            while True:
                assert type(order) is str and re.fullmatch('[A-Za-z][A-Za-z0-9_-]*',order) and order not in seen
                if order=='m2r':assert parents.get(order)=='m2'
                if order=='m2':assert order not in parents
                seen.add(order)
                if order not in parents:return order
                order=parents[order]
        expected={root(order) for order in labels} if labels else {None}
        assert expected=={x['root']}
        if x['root'] is None:continue
        key=(x['match'],x['actor'],x['slot'],x['root'])
        assert key not in roots
        roots[key]=(name,x['window'])
    return roots

def verify_bounds(rows,score,unavailable):
    """按已核原行找允许的选择和终点，穷举条件差。独立于 D 和出站两臂极值。"""
    grid=[]
    blocked=False
    for x in rows:
        if x['eligible'] is not True:continue
        k=x['source']
        opens=1000*dict(a=1488,b=1499,c=1749,d=1499,e=1489,f=1508,g=1509)[k]
        ready=max(opens,x['receipt_ms'],x['free_ms'],x['goal_ms'])
        first=start_here(x)
        if (x.get('result_conflict') in ('START_OUTSIDE','WINDOW_UNKNOWN')
                or k=='b' and ready>=1749000
                or x['start_ms']!=first or first is not None and first<ready):
            blocked=True
            continue
        # 只在同一决定窗假设补证。已证近路占据其时刻，不能同时走外路。
        cutoff=x['deadline_ms']
        final=min(cutoff,1748999) if k=='b' else cutoff
        latest=min(final,cutoff-x['travel_ms'])
        if x['arrival_ms'] is not None:latest=min(latest,x['arrival_ms'])
        earliest=ready+int(first==ready and x['route']=='short')
        scenarios=[]
        for choice,hit in product((False,True),repeat=2):
            if x['adopt']!='unknown' and choice!=(x['adopt']=='yes'):continue
            if x['on_time'] is not None and hit is not x['on_time']:continue
            if hit and (ready>final or first is not None and first>final):continue
            if choice and earliest>latest:continue
            if choice and x['scan']=='full' and (first is None or not ready<=first<=latest or x['route']=='short'):continue
            scenarios.append((choice,hit))
        assert scenarios
        grid.append(scenarios)
    vals=[]
    if not blocked:
        for test in product(*grid):
            a,b=rate(test,True),rate(test,False)
            if a is not None and b is not None:vals.append(a-b)
    if vals:
        expected=[[v.numerator,v.denominator] for v in (min(vals),max(vals))]
        assert 'bounds' not in unavailable and r['exact'](score['bounds'],expected)
    else:
        reason=('unresolved_task_binding' if blocked else
                'no_defined_completion' if grid else 'no_eligible_window')
        assert score['bounds'] is None and unavailable['bounds']==reason

def review(case,data):
    # 先以请求、授权、输入和原始行独立复算，再比照完整、仍有权的签发结果。
    c=d['cases'][case]
    g=d['grants'][c['given']]
    assert data['study']==g['study']==c['request']['study']=='R-FERRY'
    assert data['n20']==data['snapshot']==c['request']['snapshot']==g['active']
    assert data['rev']==c['request']['rev']=='V1' and data['method']=='ferry-effect/1'
    assert r['exact']({k:data[k] for k in ['tenant','target','epoch','use']},
                      {k:g[k] for k in ['tenant','target','epoch','use']})
    assert {x['match'] for x in data['rows']}==set(g['matches'])
    # 在所有示例中 R-FERRY 的候选清单固定。去掉一局和缺行动证据分别求值。
    assert data['branch']==('test' if case=='late' else 'observed')
    assert data['content']==r['digest']({k:v for k,v in data.items() if k!='content'})
    rows=[a for a in csv.DictReader((src/'signals.csv').open()) if case!='omit5' or a['match']!='FG-05']
    old={a['source']:a for a in rows}
    assert len(rows)==len(old)
    raw=read('../09-ai-review/outbound.json')
    registry=read('10A-data.json')
    intake=check_intake(csv.DictReader((src/'intake.csv').open()),registry,old,raw['response']['row']['prior'],case)
    expected=set('abcdeg' if case=='omit5' else 'abcdefg')
    got={x['source']:x for x in data['rows']}
    assert len(got)==len(data['rows']) and set(got)==expected
    action_roots(data['rows'],old,registry)
    games=[]
    partial=[]
    for k,x in got.items():
        row=old[k]
        attributable=start_here(x)
        assert [x['match'],x['actor'],x['slot'],x['window']]==[row['match'],'U',1,int(row['window'])]
        if k!='a':
            bound=registry['window_goals'][k]
            assert bound['key']==[x[f] for f in ('match','actor','slot','source','window')]
            assert bound['formed_ms']==x['goal_ms']<=x['ready_ms'] and bound['deadline_ms']==x['deadline_ms']
            assert bound['item']==('V02-c' if k=='c' else x['refs']['item'])
        if k=='c':
            witness=registry['window_goals']['c']
            assert x['refs']['goal']==['10A-data.json','window_goals','c','goal']
            assert witness['deadline_ms']==x['deadline_ms'] and witness['goal']=='yes'
        elif k!='a':
            tag=x['refs']['item']
            assert intake[tag]['goal']=='yes' and int(row['window'])==1
            assert x['refs']['goal']==['intake.csv',tag,'goal']
        if k=='a':
            assert x['refs']['goal']==['q1','E06.a']
            prior=raw['response']['row']['prior']
            assert prior['goal_ms']==x['goal_ms']==1488000
            free=1522000 if case=='late' else prior['release_ms']
            receipt=None if case=='withdraw' else prior['delivered_ms']
            limit,travel=prior['deadline_ms'],prior['travel_ms']
            t=raw['action']['row']['after']['started_ms']
            end=verify_endpoint(x,raw['result']['row']['after']['arrived_ms'],registry)
            assert [x['receipt_ms'],x['free_ms'],x['start_ms'],x['arrival_ms']]==[receipt,free,t,end]
            assert x['fact']==('F1-withdraw' if case=='withdraw' else 'F1')
            assert ('E06.d' in x['refs']['prefix'])==(case!='withdraw')
            assert ('E06.c' in x['refs']['prefix'])==(case!='late')
            assert x['refs']['result']==['q8','E08.arrive']
            assert x['refs']['action']==['q2',*raw['action']['row']['after']['evidence'],'E08/start']
            assert x['refs']['item']=='V01' and x['build']=='G1'
            assert registry['route_binding']['order']=='m1' and registry['route_binding']['task_root']=='FG-01/A/1'
            assert [x['deadline_ms'],x['travel_ms'],x['latest_ms']]==[limit,travel,limit-travel]
            assert x['on_time'] is (end<=limit)
            if case=='withdraw':
                assert x['eligible'] is None and x['ready_ms'] is None and x['on_time'] is False and x['adopt']=='na'
                games.append((row['match'],None,None))
                continue
            if case=='late':
                assert x['eligible'] is False and x['slack_ms']==-4000 and x['adopt']=='na'
                games.append((row['match'],False,None))
                continue
        else:
            receipt,free,limit,travel,t,end=[int(row[name])*1000 if row[name] else None for name in 'receipt free deadline travel start arrival'.split()]
            end=verify_endpoint(x,end,registry)
            original=[receipt,free,limit,travel,t,end]
            assert r['exact']([x[z+'_ms'] for z in ['receipt','free','deadline','travel','start','arrival']],original)
            assert x['refs']['result']==['signals.csv',x['match'],k,'arrival']
            assert x['refs']['prefix']==['signals.csv',x['match'],k,'receipt/free/deadline/travel/path']
            assert x['refs']['action']==['signals.csv',x['match'],k,'orders/route/start']
            assert x['refs']['scan']=='signals.csv/'+k+'/order_covered'
            assert x['route']==row['route']
            assert x['scan']==row['order_covered'] and x['fact']=='fv1' and x['build']=='G1'
        ready=max(free,receipt)
        assert x['eligible'] is True and ready<=limit-travel and x['ready_ms']==ready
        if k=='a':
            assert x['refs'].get('scan')=='C5@'+data['snapshot']
            query=read('../09-ai-review/09C-vectors.json')['search']
            query.pop('expected',None)
            if case=='gap':query['complete']=False
            assert query['closed_ms']==[ready,limit-travel] and query['fact']==x['fact']
            act=raw['action']['row']['after']
            point=query['proofs']['E08/start']
            assert point['at_ms']==t and point['route']=='S' and x['route']=='outer' and point['whole_start'] is True
            assert point['task_root']==raw['action']['row']['task_root'] and point['units']==raw['action']['row']['members']
            coverage=act['coverage_closed_ms']
            scan=runpy.run_path(str(p.parent/'09-ai-review/09C-replay.py'))['scan'](query)
            valid=(scan['cell']=='KNOWN' and scan['reason']=='EMPTY_COMPLETE' and not scan['hits']
                   and coverage[0]<=ready<=limit-travel<=coverage[1])
            assert valid==(case!='gap') and x['scan']==('full' if valid else 'gap')
        else:
            valid=row['order_covered']=='full'
        choice=selection(x['route'],attributable,ready,limit-travel,valid)
        y=None if end is None else end<=limit
        assert x['adopt']=={True:'yes',False:'no',None:'unknown'}[choice] and x['on_time'] is y
        partial.append((choice,y))
        games.append((row['match'],True,choice))
        assert [x['latest_ms'],x['slack_ms']]==[limit-travel,limit-travel-ready]
    full=[(a,b) for a,b in partial if a is not None and b is not None]
    def gap(rows):
        a,b=rate(rows,True),rate(rows,False)
        return a-b if a is not None and b is not None else None
    scores=data['score']
    def counts(vals):
        n=sum(u is not None for u in vals)
        return [sum(u is True for u in vals),n] if n else None
    check={'adoption':counts([a for a,y in partial]),
           'appearance':seen_rate(games),
           'arrival':counts([y for a,y in partial]),
           'use_arrival':counts([y for a,y in full if a]),
           'other_arrival':counts([y for a,y in full if not a])}
    if not check['appearance'][1]:check['appearance']=None
    assert all(r['exact'](scores[k],v) for k,v in check.items())
    assert gap(full)==(Q(*scores['delta']) if scores['delta'] is not None else None)
    verify_bounds(data['rows'],scores,data.get('unavailable',{}))
    verify_delivery(case,data)
    return gap(full)

def check_action_evidence():
    # 从接收者可得的实际原件反推。独立组合本题中的时刻、路线和覆盖状态。
    data=origin('baseline')
    records={v['source']:v for v in csv.DictReader((src/'signals.csv').open())}
    registry=read('10A-data.json')
    by={v['source']:v for v in data['rows']}
    checked=rejected=0
    for route,scan,t in product(['unknown','outer','short'],['unscanned','gap','full'],
                                [None,1509999,1510000,1517999,1518000,1518001]):
        x=dict(by['d'],route=route,scan=scan,start_ms=t)
        known=selection(route,t,1510000,1518000,scan=='full')
        for claim in ['yes','no','unknown']:
            x['adopt']=claim
            try:r['check_actions']([x])
            except ValueError:
                assert claim!={True:'yes',False:'no',None:'unknown'}[known]
                rejected+=1
            else:
                assert claim=={True:'yes',False:'no',None:'unknown'}[known]
                checked+=1
    assert (checked,rejected)==(54,108)
    for source,t,valid in [('b',1748999,True),('b',1749000,False),('c',1748999,False),
                           ('c',1749000,True),('c',1513000,False),('e',1000,False)]:
        row=dict(by[source],start_ms=t)
        tagged=dict(row,start_conflict='OUTSIDE_TASK')
        assert start_here(row if valid else tagged)==(t if valid else None)
        try:start_here(tagged if valid else row)
        except AssertionError:continue
        raise AssertionError('incorrect task attribution')
    for name in ['m2','m2r','m2+m2r','m2r+m2']:
        for source in ['b','c','d']:
            old=deepcopy(records)
            old[source]['orders']=name
            rows=[dict(x,root='m2') if x['source']==source else x for x in data['rows']]
            for seq in [rows,list(reversed(rows))]:
                for fn,error in [(lambda:action_roots(seq,old,registry),AssertionError),
                                 (lambda:r['check_actions'](seq),ValueError)]:
                    try:fn()
                    except error:assert source=='c'
                    else:assert source!='c'
    for bad in ['+m2','m2+','m2r++m2','m2r+m3','m2+m2',' m2','m2 ','m2#']:
        try:action_roots(data['rows'],dict(records,b=dict(records['b'],orders=bad)),registry)
        except AssertionError:continue
        raise AssertionError('malformed chain')
    extension=dict(records,b=dict(records['b'],orders='change2'))
    chain=dict(change2='change1',change1='m2r',m2r='m2')
    action_roots(data['rows'],extension,dict(registry,order_parent=chain))
    for bad in [dict(change1='change2'),dict(change2=''),dict(change2=3),dict(m2r='other'),dict(m2='parent')]:
        try:action_roots(data['rows'],extension,dict(registry,order_parent=chain|bad))
        except AssertionError:continue
        raise AssertionError('bad parent relation')
    # 真正出站，核压线启动对应的证据缺口和分母。始终不签入原始账。
    reader=csv.DictReader
    class Edit(reader):
        def __next__(self):
            x=super().__next__()
            if x.get('source')==target and 'route' in x:x['route']='unknown'
            return x
    try:
        csv.DictReader=Edit
        for target,appearance,gap in [('d',[2,4],[0,1]),('c',[3,5],[1,2])]:
            c=d['cases']['baseline']
            received=service['research'](c['request'],d['grants'][c['given']],{})
            assert received['code']=='PARTIAL'
            body=received['data']
            y,=[x for x in body['rows'] if x['source']==target]
            assert y['adopt']=='unknown' and y['scan']=='full' and y['start_ms']==y['latest_ms']
            assert y['on_time'] is by[target]['on_time']
            score=body['score']
            assert [score[k] for k in ['adoption','appearance','arrival','delta']]==[[3,5],appearance,[3,6],gap]
            assert 'selection_or_outcome_missing' in body['limits']
    finally:csv.DictReader=reader
    assert origin('baseline')==data
    print('54 action states, 108 false claims refused, 24 root assignments, 13 broken chains, 2 actual handoffs')

def check_games():
    # 真采用、未采用、选项未判、资格未判、不合格。逐一核资格和采用不同的五态组合。
    a,d,f=[runpy.run_path(str(p/('10'+s+'.py'))) for s in 'ADF']
    states=[(True,True),(True,False),(True,None),(None,None),(False,None)]
    def wire(rows):
        return [dict(x,adopt='na' if x['eligible'] is not True else {True:'yes',False:'no',None:'unknown'}[x['adopt']])
                for x in rows]
    for n in (1,2,3):
        for cells in product(states,repeat=n):
            rows=[dict(match='test',key=i,eligible=eligible,adopt=use,survey=True,on_time=False)
                  for i,(eligible,use) in enumerate(cells)]
            result=d['summarize_match']('test',rows)['appeared']
            expected=[int(result is True),int(result is not None)]
            assert seen_rate([('test',*x) for x in cells])==r['appearance'](wire(rows))==expected
    # 仅内存改题，不给未登记材料签发新快照。由 F 首算取得 A 的逐窗输入和 D 汇总。
    raw=a['raw']
    for free,route in product([1518,1519],['outer','short']):
        def changed(name,*args,**opts):
            rows=raw(name,*args,**opts)
            for v in rows:
                if name=='intake.csv' and v['item']=='V02':v.update(ready_offset_s='')
                if name=='10A-prefix.csv' and v['source']=='b':v.update(receipt='',free=str(free))
                if name=='10A-action.csv' and v['source']=='c':v.update(route=route)
            return rows
        a['get_rows'].__globals__['raw']=changed
        try:probe=f['incremental'](a,d,'base',None)
        finally:a['get_rows'].__globals__['raw']=raw
        rows=probe['rows']
        expected=[3,5] if route=='outer' else [2,4 if free==1518 else 5]
        assert seen_rate([(x['match'],x['eligible'],x['adopt']) for x in rows])==probe['d']['appearance']==expected
        rows=wire(rows)
        r['audit'](rows,probe['d'])
        for bad in [[2,4],[2,5],[3,5]]:
            if bad==expected:continue
            try:r['audit'](rows,dict(probe['d'],appearance=bad))
            except ValueError as err:assert str(err)=='appearance'
            else:raise AssertionError((free,route,bad))
    print('155 game combinations; 4 changes to FG-02 and 8 false denominators or counts rejected')

def test_endpoints():
    # 两份同源记录同时错置。同一末端值在前一任务可用，在新任务不可用。
    original=csv.DictReader
    registry=read('10A-data.json')
    items=origin('baseline')['rows']
    # 逐窗错放、撤掉、缺时间和关系错位。无到场时不能凭撤窗推导冲突。
    for row in items:
        signal=row['source']
        entry=registry['task_windows'][signal]
        raw=row['arrival_ms']
        wrong_key=list(entry['key'])
        wrong_key[2]=True
        for value in [None,{},dict(entry,open_ms=None),dict(entry,key=wrong_key),
                      dict(entry,open_ms=entry['open_ms']+1)]:
            edited=deepcopy(registry)
            edited['task_windows'][signal]=value
            item=dict(row,arrival_ms=None,on_time=None)
            if raw is not None:item['result_conflict']='WINDOW_UNKNOWN'
            assert verify_endpoint(item,raw,edited) is None
            if raw is not None:
                try:verify_endpoint(row,raw,edited)
                except AssertionError:continue
                raise AssertionError('uncertain task cannot accept raw value')
    print('35 window mutations, 30 exposed endpoints refused, 5 unobserved remain missing')
    tests=[('c',1555,'BEFORE_WINDOW'),('c',1753,'BEFORE_WINDOW'),
           ('c',1754,'BEFORE_START'),('c',1757,'BEFORE_START'),('c',1758,None),
           ('c',1800,None),('c',1801,None),('b',1748,None),('b',1749,'AFTER_WINDOW')]
    for signal,second,bad in tests:
        def changed(fp,*args,**kwargs):
            rows=original(fp,*args,**kwargs)
            if Path(fp.name).name not in ('signals.csv','10A-result.csv'):return rows
            class Edit:
                fieldnames=rows.fieldnames
                def __iter__(self):
                    for record in rows:
                        if record['source'] in signal:record['arrival']=str(second)
                        yield record
            return Edit()
        csv.DictReader=changed
        try:
            bundle=r['observations']('R-FERRY','base')
        finally:
            csv.DictReader=original
        x,=[row for row in bundle['rows'] if row['source']==signal]
        assert x['adopt']=='yes' and x.get('result_conflict')==bad
        assert bundle['score']['adoption']==[4,6] and bundle['score']['appearance']==[3,5]
        end=verify_endpoint(x,second*1000,registry)
        if bad:
            assert end is None and bundle['score']['arrival']==([3,5] if signal=='c' else [2,5])
            for item in (dict(x,raw_ms=second*1000),dict(x,arrival_ms=second*1000,on_time=True)):
                try:verify_endpoint(item,second*1000,registry)
                except AssertionError:continue
                raise AssertionError('conflicting time released')
        else:
            assert end==second*1000
    # a 资格未决，其余终点全部冲突，已核选择仍成立。缺失补全界仍能单独计算。
    signal,second='bcdefg',1
    csv.DictReader=changed
    try:bundle=r['observations']('R-FERRY','withdraw')
    finally:csv.DictReader=original
    assert set(bundle['unavailable'])=={'arrival','use_arrival','other_arrival','delta'}
    assert all(bundle['score'][key] is None for key in bundle['unavailable'])
    assert bundle['score']['adoption']==[4,5] and bundle['score']['appearance']==[3,4]
    assert bundle['score']['bounds']==[[-1,1],[1,1]]
    assert r['observations']('R-FERRY','base')['score']['arrival']==[3,6]
    print('9 time and assignment cases, invalid value and release refused, no known endpoint, original restored')

def test_bounds():
    """同一份结果分别向接收人、签发处核验，再故意替换为原错误答案。"""
    base=origin('baseline')
    original=csv.DictReader
    class Switch(original):
        def __next__(self):
            row=super().__next__()
            if row.get('source')=='e':
                for key in ('start','arrival','order_covered','route'):
                    if key in row:row[key]=edit[key]
            return row
    cases=0
    try:
        csv.DictReader=Switch
        for second,end in product((1559,1560,1561),('','1559','1560','1561')):
            edit=dict(start=str(second),arrival=end,order_covered='full',route='outer')
            data=origin('baseline')
            scores=data['score']
            item,=[x for x in data['rows'] if x['source']=='e']
            unresolved=not end or int(end)<second
            assert item['on_time'] is (None if unresolved else int(end)<=1560)
            assert item['adopt']=='no'
            if unresolved:
                assert scores['delta']==[1,6] and scores['arrival']==[3,6]
                assert scores['bounds']==([[1,6],[5,12]] if second>1560 else [[-1,6],[5,12]])
            verify_bounds(data['rows'],scores,data.get('unavailable',{}))
            bad=dict(scores,bounds=[[-1,6],[5,12]] if second>1560 else [[-1,1],[1,1]])
            try:r['audit'](data['rows'],bad)
            except ValueError as ex:assert str(ex)=='bounds'
            else:raise AssertionError('false range transmitted')
            try:verify_bounds(data['rows'],bad,{})
            except AssertionError:pass
            else:raise AssertionError('false range accepted')
            cases+=1
        for start,end in product(('1','1499'),('','1560')):
            edit=dict(start=start,arrival=end,order_covered='full',route='outer')
            data=origin('baseline')
            assert data['score']['bounds'] is None and data['unavailable']['bounds']=='unresolved_task_binding'
            assert data['score']['delta']==[1,6] and data['score']['arrival']==[3,6]
            verify_bounds(data['rows'],data['score'],data['unavailable'])
        # 同刻近路已证，最早一毫秒已到，没有轮转到外路的其他时点。再给一秒则有。
        for finish in ('1500','1501'):
            edit=dict(start='1500',arrival=finish,order_covered='gap',route='short')
            data=origin('baseline')
            item,=[x for x in data['rows'] if x['source']=='e']
            assert item['adopt']=='unknown' and item['on_time'] is True
            assert data['score']['bounds']==([[-1,6],[1,6]] if finish=='1500' else [[-1,6],[5,12]])
            verify_bounds(data['rows'],data['score'],data.get('unavailable',{}))
    finally:csv.DictReader=original
    assert origin('baseline')==base
    for rows,reason in (([],'no_eligible_window'),([base['rows'][0]],'no_defined_completion')):
        assert r['completion_limits'](rows)==(None,reason)
        verify_bounds(rows,{'bounds':None},{'bounds':reason})
    print(cases,'clock pairs, two independent denials each, four unresolved tasks, two choice spans, two empty cases')

def time_evidence(x,source_row,registration,raw):
    """仅供时值变体反算，不授予签发资格。原题交付仍逐份核对登记回包。"""
    source=x['source']
    assert x['match']==source_row['match'] and source==source_row['source']
    assert x['window']==int(source_row['window'])
    def ms(k):
        s=source_row[k]
        return int(s)*1000 if s else None
    receipt,free,end,travel,start,arrival=map(ms,['receipt','free','deadline','travel','start','arrival'])
    for duration in (end,travel):assert duration is None or duration>0
    assert all(v is None or v>=0 for v in (receipt,free,start,arrival))
    spec=registration['window_goals'][source]
    assert spec['key']==[x[k] for k in ('match','actor','slot','source','window')]
    if end is not None and spec['deadline_ms'] is not None:assert end==spec['deadline_ms']
    goal=spec['goal'] if source=='c' else raw[spec['item']]['goal']
    formed=spec['formed_ms']
    if (goal!='yes' or None in (formed,receipt,end,spec['deadline_ms']) or formed>min(receipt,end)):
        formed=None
    known=[z for z in [receipt,free] if z is not None]
    ready=max(known) if len(known)==2 else None
    latest=None if end is None or travel is None else end-travel
    margin=None if ready is None or latest is None else latest-ready
    seq=('receipt_ms','free_ms','ready_ms','goal_ms','travel_ms','deadline_ms','latest_ms','slack_ms','start_ms')
    assert r['exact']([x[k] for k in seq],[receipt,free,ready,formed,travel,end,latest,margin,start])
    assert x['refs']['item']=='V'+x['match'][-2:]
    assert x['refs']['goal']==(['10A-data.json','window_goals','c','goal'] if source=='c' else
                              ['intake.csv',x['refs']['item'],'goal'])
    assert x['refs']['prefix']==['signals.csv',x['match'],source,'receipt/free/deadline/travel/path']
    # 先问在最有利条件下能否到达。本题未知路程也至少一个游戏毫秒。
    impossible=end is not None and max(known+[0])+(travel if travel is not None else 1)>end
    if goal=='no' or source_row['path']=='blocked':state=(False,'BLOCKED')
    elif impossible:state=(False,'TOO_LATE')
    elif formed is None or margin is None or source_row['path']!='open':state=(None,'PREFIX_GAP')
    else:state=(True,'ELIGIBLE')
    assert x['eligible'] is state[0] and x['reason']==state[1]
    attributable=start_here(x)
    verify_endpoint(x,arrival,registration)
    assert x['refs']['result']==['signals.csv',x['match'],source,'arrival']
    assert x['refs']['action']==['signals.csv',x['match'],source,'orders/route/start']
    assert x['route']==source_row['route']
    if not state[0]:
        assert x['adopt']=='na' and x['scan']=='na'
    else:
        assert source_row['order_covered']==x['scan']
        use=selection(x['route'],attributable,ready,latest,x['scan']=='full')
        assert x['adopt']=={True:'yes',False:'no',None:'unknown'}[use]

def test_time_gaps():
    # 两张前缀表同步撤证。原件只读，本地副本不得替代 research.json 中的签发记录。
    fixture=read('10A-data.json')
    raw={v['item']:v for v in csv.DictReader((src/'intake.csv').open())}
    original=csv.DictReader
    class Test(original):
        def __next__(self):
            row=super().__next__()
            if 'travel' in row and row['source'] in keys:row.update(patch)
            return row
    before=origin('baseline')
    count=rejected=0
    csv.DictReader=Test
    try:
        for keys in ('b','c','d','e','f','g','bcdefg'):
            for patch in (dict(travel=''),dict(deadline=''),dict(travel='',deadline='',path='blocked'),
                          dict(free='',receipt=''),dict(path='unknown'),dict(travel='',free='')):
                rows={v['source']:v for v in csv.DictReader((src/'signals.csv').open())}
                data=origin('baseline')
                assert data and data['content']!=before['content']
                assert r['exact'](data['rows'][0],before['rows'][0])
                r['audit'](data['rows'],data['score'])
                for x in data['rows']:
                    k=x['source']
                    if k!='a':time_evidence(x,rows[k],fixture,raw)
                    if k in keys:
                        for field,wrong in [('eligible',True),('latest_ms',-3000),('on_time',not x['on_time'])]:
                            try:time_evidence(dict(x,**{field:wrong}),rows[k],fixture,raw)
                            except AssertionError:rejected+=1
                            else:raise AssertionError((k,field))
                if keys=='f':
                    assert data['score']['delta']==[2,3] and data['score']['arrival']==[2,5]
                    assert data['score']['adoption']==[4,5] and data['score']['appearance']==[3,4]
                if len(keys)>1:
                    assert data['score']['delta'] is None and data['unavailable']['delta']=='empty_arm'
                try:verify_delivery('baseline',data)
                except AssertionError:pass
                else:raise AssertionError('variant cannot reuse baseline receipt')
                count+=1
    finally:csv.DictReader=original
    assert count==42 and rejected==216 and origin('baseline')==before
    print('42 prefix variations, 216 incorrect fields and 42 substitutions refused, original restored')

def test_intake():
    registry=read('10A-data.json')
    prior=read('../09-ai-review/outbound.json')['response']['row']['prior']
    old={a['source']:a for a in csv.DictReader((src/'signals.csv').open())}
    baseline=list(csv.DictReader((src/'intake.csv').open()))
    for key in ('V01','V02','V03','V04','V05','V06'):
        root,=[r for r in baseline if r['item']==key]
        copy=dict(root,item=key+'z',bytes_tag=key+'X')
        for before in (True,False):
            for patch,bad in [({},False),({'view':'p2','goal':'no'},False),
                              ({'goal':'unknown','ready_offset_s':''},False),
                              ({'item':key},True),({'goal':'no'},True),
                              ({'travel_s':'41'},True),({'ready_offset_s':'-1'},True)]:
                extra=[dict(copy,**patch)]
                records=extra+baseline if before else baseline+extra
                try:checked=check_intake(records,registry,old,prior,'baseline')
                except AssertionError:
                    if bad:continue
                    raise
                assert not bad and checked[key]==root
    for key in ('ready_offset_s','travel_s'):
        # 撤去文字层的异议也不能消除和本窗明细相矛盾的事实。
        records=[dict(v,**{key:'0'}) if v['item']=='V05' else v for v in baseline]
        try:check_intake(records,registry,old,prior,'baseline')
        except AssertionError:continue
        raise AssertionError('conflict with independent detail')
    # A 缺少文字目标时，判别依据仍是独立的 q1。逐件查是否明确否认。
    for goal in ('unknown',''):
        primary=[dict(r,goal=goal) if r['item']=='V01' else r for r in baseline]
        for view in ('p1','p2'):
            for extra_goal in ('no','yes','unknown',''):
                extra=[dict(primary[0],item='V01x',bytes_tag='r1x',view=view,goal=extra_goal)]
                bad=view=='p1' and extra_goal=='no'
                for records in (extra+primary,primary+extra):
                    try:checked=check_intake(records,registry,old,prior,'baseline')
                    except AssertionError:
                        if bad:continue
                        raise
                    assert not bad and checked['V01']['goal']==goal
    print('32 q1 checks on missing labels, 4 same-seat contradictions rejected')
    print('84 same-seat and other-view permutations, two independent summary conflicts')

def test_affordability():
    """按已授权的库存和两种交存顺序独立列举，验证整组分母和前缀边界。"""
    env=r['read'].__globals__
    sample=env['sample']
    def send(case,book):
        item=d['cases'][case]
        return service['research'](item['request'],d['grants'][item['given']],book)
    try:
        for stock,when in product((69,70,80,99,100,101),(100000,None)):
            doc=sample()
            doc['plan']['wood']=stock
            doc['rows'][3]['deposit_ms']=when
            env['sample']=lambda:doc
            book={}; learner={}
            full=send('expansion',book)
            early=send('pay_tie',learner)
            assert full['code']==early['code']=='PARTIAL' and early['data']['credit']=='pending'
            assert 'deposit' not in early['data']['plan']
            row=full['data']['rows'][3]
            affordable=[stock+added-20>=80 for added in (0,30)]
            assert row['eligible'] is (affordable[0] if affordable[0]==affordable[1] else None)
            assert row['free_wood_less_price'] is None and 'deposit_unordered' in row['reasons']
            s=full['data']['score']
            expected=([0,6,0,[0,0],[0,0]] if stock<70 else
                      [3,2,1,[1,2],[2,3]] if stock<100 else [5,1,0,[1,3],[2,3]])
            assert [s[n] for n in ('eligible','ineligible','pending','adoption','arrival')]==expected
            if stock>=100:
                assert s['unknown_use']==['EC-04','EC-05']
                assert row['adopt']=='unknown' and row['on_time'] is None
            saved=deepcopy(book)
            doc['plan']['deposit']=0
            assert send('expansion',book)['status']==410 and book==saved
            assert send('pay_tie',learner)==early
            fresh=send('expansion',{})
            same=fresh['data']['rows'][3]
            assert fresh['code']=='PARTIAL' and same['free_wood_less_price']==stock-100
            assert same['eligible'] is (stock>=100)
    finally:env['sample']=sample
    print('12 EC budget cases, old observation retired, pupil prefix retained, zero deposits rebuilt')

def main():
    test_affordability()
    check_receipts()
    check_action_evidence()
    test_intake()
    test_time_gaps()
    test_endpoints()
    test_bounds()
    check_games()
    results={name:review(name,origin(name)) for name in ['baseline','late','gap','withdraw','omit5','regrant']}
    assert results['baseline']==results['regrant']==Q(1,6) and results['omit5']==Q(2,3)
    assert results['gap']==results['withdraw']==results['late']==-Q(1,3)
    zero=origin('baseline')
    # 不依赖指纹即可识破证据旧版、重复成员、分组冒用和有相同总数的错配。
    for i in range(14):
        x=deepcopy(zero)
        if i==0:x['rows'][0]['refs']['prefix'].remove('E06.d')
        elif i==1:x['rows'].append(x['rows'][0])
        elif i==2:x['score']['bounds']=[[1,6],[1,6]]
        elif i==3:x['rows'][1]['on_time'],x['rows'][2]['on_time']=False,True
        elif i==4:x['rows'][3]['source']='b'
        elif i==5:del x['rows'][0]['refs']['scan']
        elif i==6:x['rows'][2]['arrival_ms']=1799000
        elif i==7:x['score']['adoption']=[0,0]
        elif i==8:x['rows'][0]['refs']['result'][0]='q9'
        elif i==9:x['use']='lesson'
        elif i==10:x['rows'][3]['refs']['action'][2]='c'
        elif i==11:x['epoch']=True
        elif i==12:x['rows'][1]['refs']['prefix']=['different']
        elif i==13:x['rows'][2]['refs']['goal']=x['rows'][1]['refs']['goal']
        del x['content']
        x['content']=r['digest'](x)
        try:review('baseline',x)
        except AssertionError:continue
        raise AssertionError(i)
    b=runpy.run_path(str(p/'10B.py'))['answer']
    summary,member=read('10B-vectors.json')['requests'][:2]
    s=b(summary)['data']
    z=b(member)['data']['rows']
    cross=list(csv.DictReader((src/'cross.csv').open()))
    assert len(cross)==len(set(v['match'] for v in cross))==200
    assert len(z)==1 and z[0]==next(v for v in cross if v['match']==member['body']['id'])
    assert z[0]['match'] in s['counter'] and z[0]['on_time']=='0'
    assert b(member,rights=False)['data'] is None and b(member,live=False)['status']==410
    for cell,counts in s['cells'].items():
        group=[v for v in cross if v['terrain']+'.'+v['arm']==cell]
        assert sorted(v['match'] for v in group)==sorted(s['members'][cell])
        assert [sum(int(v['on_time']) for v in group),len(group),len(group)]==counts
    assert s['raw']==[-11,50] and s['standard']==[1,10]
    x=origin('expansion')
    verify_delivery('expansion',x)
    for i in range(4):
        copy=deepcopy(x)
        if i==0:copy['score']['unknown_use']=[]
        if i==1:copy['rows'][0]['refs'][1]='EC-05'
        if i==2:copy['rows'][5]['arrival_ms']=145000
        if i==3:copy['score']['arrival']=[2,2]
        del copy['content']
        copy['content']=r['digest'](copy)
        try:verify_delivery('expansion',copy)
        except AssertionError:continue
        raise AssertionError(i)
    items={v['match']:v for v in x['rows']}
    assert items['EC-04']['eligible'] is None and items['EC-05']['adopt']=='unknown' and items['EC-05']['on_time']
    assert items['EC-06']['adopt']=='no' and not items['EC-06']['on_time']
    assert x['score']['unknown_use']==['EC-05']
    for tag in ['pay_early','pay_late','pay_tie']:
        prefix=origin(tag)
        verify_delivery(tag,prefix)
        fresh=read('../09-ai-review/economy.json')
        for row in fresh['rows']:
            row.update(order=123111,start=133111,delivered=None,net_delta_wood=[1000])
            if row['game']=='EC-02':row.update(deposit_ms=144444)
        assert r['qualify_prefix'](fresh,prefix['match'])=={k:v for k,v in prefix.items() if k not in ('content','target','epoch','use','study','snapshot','rev','tenant')}
    print('R-FERRY six snapshots and 14 deliberate corruptions; R-CROSS four cells and C009; R-EC four corruptions and three sealed inputs')
if __name__=='__main__':main()
