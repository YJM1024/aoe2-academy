"""009 r1 · T023. In-memory probes. Rebuild each registered case from current inputs."""
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import runpy

K = Path(__file__).resolve().parent
A = runpy.run_path(str(K / '10A.py'))
I = runpy.run_path(str(K / '10A-index.py'))
build, get_row, sha = A['build'], A['get_row'], A['sha']
env = get_row.__globals__


def refuses(fn, *args):
    try:
        fn(*args)
    except ValueError as e:
        return str(e)
    raise AssertionError(fn.__name__ + ' accepted an invalid input')


def check_catalog():
    schedule, rows = A['data']['schedule'], A['raw']('intake.csv')
    index = A['catalog']
    groups, missing, collisions = index(rows,schedule)
    assert (len(rows),len(groups),missing,collisions) == (10,9,[],[])
    assert index(rows + [dict(rows[0],item='V01c',bytes_tag='r1c')],schedule)[0].keys() == groups.keys()
    assert index(rows[2:],schedule)[1] == ['ladder/01']
    assert index(rows + [dict(rows[0],context='foreign')],schedule)[2] == ['ladder/01']
    assert index(rows + [dict(rows[0],bytes_tag='r2')],schedule)[2] == ['ladder/01','ladder/02']
    assert A['screen']([rows[1]]) == 'VIEW_UNKNOWN'
    assert A['screen']([dict(rows[2],build='')]) == 'BUILD_UNKNOWN'
    # New consistent teaching facts: FG-02's first window fails, second remains eligible.
    def change(name,*args):
        table = A['raw'](name,*args)
        for row in table:
            if row.get('item') == 'V02':
                row['ready_offset_s']='-41'
            if row.get('source') == 'b' and 'free' in row:
                row['free']='1519'
        return table
    with patch.dict(env,raw=change):
        changed = build()
    assert 'FG-02' in changed['matches'] and [r['eligible'] for r in changed['rows'][1:3]] == [False,True]
    assert [k[3] for k in changed['opportunities']] == list('acdefg')
    print('A4 copies=10/9, missing, same-key/digest conflicts, wrong view, unknown build, b− c+ retained')


def check_timing():
    interval, judge = A['interval'], A['judge']
    assert [interval([10,10],[7,7],[3,3],i) for i in [True,False,None]] == [True,False,None]
    assert interval([10,10],[6,8],[3,3],True) is None
    assert judge(None,8,10,3,None,'unknown')['eligible'] is False
    assert judge(7,7,10,3,None,'blocked')['eligible'] is False
    assert judge(None,7,10,3,True,'open')['eligible'] is None
    assert judge(7,7,10,3,True,'open',None)['eligible'] is None
    assert refuses(judge,True,7,10,3,True,'open') == 'INVALID'
    for variation in [dict(goal_ms=1522000),dict(goal_ms=1512001),dict(delivered_ms=1511000)]:
        def altered(auth,fact,part,seen):
            prior = A['ask'](auth,fact,part,seen)
            return dict(prior,**variation) if part == 'prefix' else prior
        with patch.dict(env,ask=altered):
            refuses(get_row,'a')
    print('A5 equality, straddling, veto, wrong goal and pre-route evidence checked')


def check_evidence():
    auth = A['authority']('base')
    grant = A['data']['c5_grant']
    action = A['ask'](auth,'F1','action',{})
    q = A['read'](A['N']/'09C-vectors.json')['search']
    verify = A['empty_receipt']
    row = get_row('a')
    for role,certificate,match in [
            (dict(auth,subject='demo-coach'), grant,row), (dict(auth,purpose='review'), grant,row),
            (dict(auth,scope=['observed-action']), grant,row),
            (auth,dict(grant,epoch=True),row), (auth,dict(grant,watermark=True),row),
            (auth,grant,dict(row,slot=True)), (auth,grant,dict(row,window=1.0)),
            (auth,grant,dict(row,build='G2')), (auth,grant,dict(row,fact='F1-withdraw'))]:
        refuses(verify,role,certificate,match,action,q)
    for span in (None,[1512000,1517999],[1512001,1540000]):
        assert verify(auth,grant,row,dict(action,coverage_closed_ms=span),q)[0] == 'gap'
    for span in ([],[True,1540000],[1518000,1512000]):
        assert refuses(verify,auth,grant,row,dict(action,coverage_closed_ms=span),q) == 'INVALID'
    point = q['proofs']['E08/start']
    for role,proof in [(dict(auth,epoch=i),point) for i in (True,2,5)] + [
            (auth,dict(point,whole_start=1)),(auth,dict(point,side='B')),
            (auth,dict(point,units=['a9'])),(auth,dict(point,route='F'))]:
        refuses(A['check_binding'],role,proof,action,'F1')
    for part in ('prefix','action','result'):
        assert refuses(A['ask'],A['wire']['sessions']['s2'],'F0',part,{}) == 'DENIED'
    assert refuses(A['ask'],A['wire']['sessions']['s3'],'F1','action',{}) == 'DENIED'
    assert refuses(A['ask'],A['wire']['sessions']['s4'],'F1-withdraw','prefix',{}) == 'DENIED'
    # Fail on even opening old C5. E08 independent reissuance still works.
    original = Path.open
    def guard(path,*args,**kwargs):
        if path.name == '09C-vectors.json':
            raise AssertionError('read withdrawn C5')
        return original(path,*args,**kwargs)
    with patch.object(Path,'open',guard):
        one = runpy.run_path(str(K/'10A.py'))['build']('withdraw')['rows'][0]
    assert one['scan'] == 'na' and 'E06.d' not in one['refs']['prefix']
    assert [one[k] for k in ('receipt_ms','ready_ms','eligible','adopt','start_ms','arrival_ms')] == [
        None,None,None,None,1540000,1582000]
    print('A6 role, grant, point, coverage checked. Old C5 physically unreadable in withdrawal probe')


def check_ferry():
    base = build()
    reverse = A['data']['decisions'][::-1]
    with patch.dict(A['data'], decisions=reverse):
        # Input order only. C5 always binds to source a through its full five-part key.
        assert sha(build()) == sha(base)
    assert [i['status'] for i in base['intake']] == ['IN']*6+['BUILD','GOAL_UNKNOWN','NO_TIME_SUMMARY']
    assert [r['slack_ms'] for r in base['rows']] == [6000,13000,4000,8000,18000,7000,5000]
    assert [r['root'] for r in base['rows']] == ['m1','m2','m3','m4','m5','m6',None]
    assert [r['adopt'] for r in base['rows']] == [False,True,True,True,True,False,None]
    assert [r['on_time'] for r in base['rows']] == [False,True,False,True,None,True,False]
    assert get_row('a','late')['refs']['superseded'] == ['E06.c']
    assert get_row('a','lateReceipt')['refs']['superseded'] == ['E06.d']
    assert get_row('a','gap')['scan'] == 'gap' and get_row('a','unscanned')['scan'] == 'unscanned'
    assert get_row('g','silent')['adopt'] is False and get_row('d','positive')['adopt'] is True
    assert get_row('c','outcomeGap')['adopt'] and get_row('c','outcomeGap')['on_time'] is None
    assert get_row('g','bothGap')['adopt'] is get_row('g','bothGap')['on_time'] is None
    assert build('late')['fingerprint'] != build('omit5')['fingerprint']
    assert build('whatif')['observed_digest'] == base['observed_digest']
    assert build('whatif')['simulation']['slack_ms'] == -4000
    assert get_row('f','omit5') is get_row('no_such_source') is None
    assert build('recover')['freeze'] != base['freeze'] and build('extra')['fingerprint'] == base['fingerprint']
    attempts = 0
    for case in sorted(A['CHANGES']):
        full = build(case)
        rows = [get_row(k[3],case) for k in A['roster'](case)['expected']]
        assert sha(A['compose'](case,rows)) == sha(full)
        attempts += len(rows)
    refuses(A['compose'],'base',base['rows'][:-1])
    # Action and result unavailable: prefix stays independent.
    changed = deepcopy(base['rows'])
    changed[2].update(on_time=None,arrival_ms=None)
    hypothetical = A['compose']('base',changed)
    assert hypothetical['freeze'] == base['freeze'] and hypothetical['digest'] != base['digest']
    print('A7',len(A['CHANGES']),'variants including baseline,',attempts,'point rebuilds matched full documents')
    print('A8 observation',base['observed_digest'],'rebuilt once more',sha(build()) == sha(base))


def verify_views(origin, views):
    # Verification is a separate, authorized source audit. No result-dependent sampling.
    identity = ['match','actor','slot','source','window']
    columns = {'prefix':['receipt','free','deadline','travel','path'],
               'action':['orders','order_covered','route','start'], 'result':['arrival']}
    wanted = identity + sum(columns.values(), [])
    if len(origin)!=7 or any(list(x)!=wanted for x in origin):
        raise ValueError('schema')
    keys = [[r[k] for k in identity] for r in origin]
    if keys != [[str(v) for v in k] for k in A['data']['decisions']]:
        raise ValueError('origin identity')
    for stage,names in columns.items():
        fields = identity + names
        rows = views[stage]
        if any(list(x)!=fields for x in rows) or rows != [{k:x[k] for k in fields} for x in origin[1:]]:
            raise ValueError('projection drift')


def check_views():
    raw = A['raw']
    origin = raw('signals.csv')
    views = {stage:raw('10A-'+stage+'.csv') for stage in ('prefix','action','result')}
    verify_views(origin, views)
    for stage,column,wrong in [('prefix','source','other'),('action','start','1514'),
                               ('result','arrival','0'), ('prefix','arrival','injected')]:
        altered = deepcopy(views)
        altered[stage][3][column] = wrong
        refuses(verify_views,origin,altered)
    # A changed provider must invalidate the old views even if they agree with each other.
    altered = deepcopy(origin)
    altered[2]['arrival']='1799'
    refuses(verify_views,altered,views)
    print('A9 original vs 3 column projections, 6 rows x 15 columns, 5 drifts detected')


def check_goals():
    outcomes = dict(Y=True,N=False,U=None)
    for b in 'YNU':
        for c in 'YNU':
            case = 'goal'+b+c
            book = build(case)
            assert book['branch']=='test'
            assert book['intake'][1]['status']==('IN' if 'Y' in (b,c) else 'PENDING' if 'U' in (b,c) else 'OUT')
            for val,row,deadline,arrival in zip((b,c),book['rows'][1:3],(1560000,1800000),(1555000,1803000)):
                assert row['goal'] is row['eligible'] is outcomes[val]
                assert row['deadline_ms']==deadline and row['arrival_ms']==arrival
                assert row['on_time'] is (arrival<=deadline)
                assert row['adopt'] is (True if val=='Y' else None)
                assert row['scan']==('full' if val=='Y' else 'na')
                assert row['reason']==dict(Y='ELIGIBLE',N='BLOCKED',U='PREFIX_GAP')[val]
                assert (row['goal_ms'] is None) == (val != 'Y')
            assert len(book['opportunities'])==5+(b=='Y')+(c=='Y')
            assert A['qualify'](case)['freeze']==book['freeze']
    # Original feedback: change only V02.goal. No special scenario alias in this test.
    for value in ('unknown','no',None):
        def target(*args):
            rows = A['raw'](*args)
            for r in rows:
                if r.get('item')=='V02':
                    r['goal']=value
            return rows
        with patch.dict(env,raw=target):
            p = build()
            assert [k[3] for k in p['opportunities']]==list('acdefg')
            assert p['rows'][1]['eligible'] is (False if value=='no' else None)
            assert p['rows'][2]['adopt'] is True
    goals = A['data']['window_goals']
    for change in (None, {'goal':'unknown'}, {'formed_ms':None}, {'formed_ms':1754001}):
        replacement = deepcopy(goals)
        if change is None:
            del replacement['c']
        else:
            replacement['c'].update(change)
        with patch.dict(A['data'],window_goals=replacement):
            p = build()
            assert [k[3] for k in p['opportunities']]==list('abdefg')
            assert p['rows'][2]['goal'] is p['rows'][2]['eligible'] is None
    for delta in (dict(key=goals['b']['key']), dict(item='V02'), dict(deadline_ms=1560000),dict(formed_ms=True)):
        with patch.dict(goals,c=dict(goals['c'],**delta)):
            refuses(build)
    assert get_row('f','fGap')['adopt'] is None and get_row('f','fGap')['on_time'] is True
    print('A10 b,c 9 joint cases. V02 unknown/no/null, c missing/late/wrong identity, fGap checked')


def check_blind():
    # The wire operation must remain available when the action and outcome stores are inaccessible.
    original = Path.open
    def no_later_files(path,*args,**kwargs):
        if path.name in ('10A-action.csv','10A-result.csv','signals.csv','09C-vectors.json'):
            raise PermissionError(path.name)
        return original(path,*args,**kwargs)
    def prefix_only(auth,fact,part,seen):
        assert part=='prefix'
        return A['ask'](auth,fact,part,seen)
    with patch.object(Path,'open', no_later_files), patch.dict(I['A']['qualify'].__globals__,ask=prefix_only):
        q,answer = I['wire_exercise']()[-1]
        assert q['op']=='freeze' and len(answer['data']['opportunities'])==7
    # Refuse a forged choice seal before either result source can be read.
    def no_results(path,*args,**kwargs):
        if path.name in ('10A-result.csv','signals.csv'):
            raise PermissionError(path.name)
        return original(path,*args,**kwargs)
    def deny_q8(auth,fact,part,seen):
        assert part!='result'
        return A['ask'](auth,fact,part,seen)
    with patch.object(Path,'open',no_results), patch.dict(env,ask=deny_q8,seal_choices=lambda b,r:'bogus'):
        assert refuses(build)=='CHOICE_SEAL'
    assert refuses(A['ask'],A['authority']('base'),'F1','result',{})=='BLIND_ORDER'
    assert refuses(A['signals'],'result',A['data']['decisions'])=='BLIND_ORDER'
    # Enforce a real barrier at both authorization boundaries in full and partial replays.
    base = build()
    completed = []
    def wrap(label):
        def call(*args, **kwargs):
            part = args[2] if label=='ask' else args[0] if label=='signals' else label
            if part=='action':
                assert 'freeze' in completed
            if part=='result':
                assert 'seal_choices' in completed
            if part=='seal_choices':
                assert [r['adopt'] for r in args[1]]==[False,True,True,True,True,False,None]
                assert all(not {'arrival_ms','on_time'}.intersection(r) for r in args[1])
            value = A[label](*args, **kwargs)
            completed.append(part)
            return value
        return call
    with patch.dict(env,{label:wrap(label) for label in ('ask','signals','freeze','seal_choices','observation')}):
        assert build()==base and completed.count('observation')==7
        completed.clear()
        reused = {r['source']:r for r in base['rows'] if r['source'] not in ('a','b')}
        assert A['get_rows'](['a','b'],'base',reused)==base and completed.count('observation')==2
    # Only after the choice seal may an outcome be read. Changing it preserves both earlier seals.
    def alternate(*args):
        rows = A['raw'](*args)
        if args[0]=='10A-result.csv':
            for row in rows:
                if row['source']=='c':
                    row['arrival']='1799'
        return rows
    with patch.dict(env,raw=alternate):
        changed=build()
    assert all(changed[k]==base[k] for k in ('freeze','fingerprint','choice_digest'))
    assert changed['rows'][2]['on_time'] is True and changed['digest']!=base['digest']
    print('A11 denied future reads, invalid seal blocked, 7+2 decisions before results, changed result isolated')


def check_missing_times():
    """Additional nonregistered source probes. No fixture or public examples are rewritten."""
    base = build()
    def altered(src, detail, summary):
        def changed(name,*args):
            rows=A['raw'](name,*args)
            for r in rows:
                if name=='10A-prefix.csv' and r['source']==src:
                    r.update(detail)
                if name=='intake.csv' and r['item']==original['refs']['item']:
                    r.update(summary)
            return rows
        with patch.dict(env,raw=changed):
            return get_row(src)

    for original in base['rows'][1:]:
        src=original['source']
        no_summary={'ready_offset_s':'','travel_s':''}
        assert altered(src,{},no_summary)==original
        for missing in ({'receipt':''}, {'free':''}, {'receipt':'','free':''}):
            for summary in ({},no_summary):
                r=altered(src,missing,summary)
                assert r['eligible'] is r['ready_ms'] is r['slack_ms'] is r['adopt'] is None
                assert r['reason']=='PREFIX_GAP' and r['scan']=='na'
                for key in ('receipt','free'):
                    assert r[key+'_ms']==(None if key in missing else original[key+'_ms'])
                for key in ('latest_ms','start_ms','arrival_ms','on_time'):
                    assert r[key]==original[key]
        for field,other in (('free','receipt'),('receipt','free')):
            late={field:str(original['latest_ms']//1000+1),other:''}
            r=altered(src,late,no_summary)
            assert r['eligible'] is False and r['reason']=='TOO_LATE' and r['ready_ms'] is None
            assert r['start_ms']==original['start_ms'] and r['refs']['result']==original['refs']['result']
            if src in 'bcd':
                assert r['arrival_ms'] is r['on_time'] is None
                assert r['refs']['result_conflict']==dict(reason='START_OUTSIDE',raw_ms=original['arrival_ms'])
            else:
                assert r['arrival_ms']==original['arrival_ms'] and 'result_conflict' not in r['refs']
            assert altered(src,{field:'',other:'', 'path':'blocked'},no_summary)['reason']=='BLOCKED'
            if src!='c':
                assert refuses(altered,src,late,{})=='CONFLICT'
            else:
                assert altered(src,late,{})['reason']=='TOO_LATE'
        if src!='c':
            assert refuses(altered,src,{},dict(ready_offset_s='-1'))=='CONFLICT'
            assert refuses(altered,src,{'receipt':''},dict(travel_s='43'))=='CONFLICT'
            assert refuses(altered,src,{},dict(ready_offset_s='-40.2'))=='INVALID'
        assert refuses(altered,src,{'free':'late'},no_summary)=='INVALID'
    print('A12 b-g: 36 timestamp gaps, 6 missing summaries, hard vetoes, conflicts, invalid cells')


def check_prior_grant():
    respond, issue = I['response'], I['issue']
    pairs = I['read'](K/'10A-wire.json')['base']
    log = {}
    for req,answer in pairs:
        received = respond(req,issue(),log)
        assert received == answer
        received['data'].clear()  # The returned copy has no authority over a retry.
        assert respond(req,issue(),log)==answer
    original = deepcopy(log)
    denied = 0
    for req,_ in pairs:
        for change in ('recover','withdraw','omit5','gap'):
            ctx = issue(change)
            new = dict(req,snapshot=ctx['snapshot'])
            for probe in (req,new,dict(new,rev='V0'),dict(new,body=True),dict(new,replay=req)):
                for active in (False,True):
                    answer = respond(probe,dict(ctx,active=active),log)
                    assert answer['code']=='DENIED' and answer['status']==403
                    assert answer['data'] is answer['snapshot'] is None
                    denied += 1
        assert respond(req,dict(issue(),active=False),log)['status']==410
        assert respond(dict(req,rev='V0'),issue(),log)['status']==409
        assert respond(req,issue(),None)['status']==403
    assert original==log
    key = next(iter(log))
    req,record = pairs[0][0],log[key]
    assert all(type(x[0]) is int and type(x[1]) is str and len(x)==6 and
               all(type(d) is str and len(d)==64 for d in x[2:]) for x in log.values())
    for damaged in (None,record[:-1],(2,*record[1:]),(True,*record[1:]),
                    (*record[:-1],'0'*64),log[list(log)[1]]):
        bad = {key:damaged}
        assert respond(req,dict(issue(),active=False),bad)['status']==403
    issuer = I['A']
    roster = issuer['roster']
    def drift(case,**options):
        meta = roster(case,**options)
        meta['intake'][0]['items'].pop()
        return meta
    with patch.dict(issuer,roster=drift):
        assert respond(req,issue(),log)['status']==410 and log==original
    ctx=issue()
    def revoke(case,**options):
        ctx['send']=False
        return roster(case,**options)
    with patch.dict(issuer,roster=revoke):
        assert respond(req,ctx,log)['status']==403 and log==original
    fresh = dict(I['first'],key='restored')
    restored = issue('recover')
    assert respond(fresh,dict(restored,active=False),log)['status']==410 and log==original
    receipt = respond(fresh,restored,log)
    assert receipt['status']==200 and receipt['snapshot']==restored['snapshot']
    freeze = dict(pairs[-1][0],key='restored',snapshot=restored['snapshot'],
                  body=dict(selection=receipt['data']['selection'],purpose='discovery'))
    assert respond(freeze,restored,log)['status']==200 and len(log)==len(original)+2
    print('A13',denied,'cross-scope attempts denied before format/retirement, new authorized keys accepted')


def check_arrivals():
    def edited(src, arrival, case='base', start=None):
        def raw(name,*args):
            rows = A['raw'](name,*args)
            for row in rows:
                if row.get('source')==src:
                    if name=='10A-result.csv':
                        row['arrival']=arrival
                    if name=='10A-action.csv' and start is not None:
                        row['start']=start
            return rows
        def ask(auth,fact,part,seen):
            item=A['ask'](auth,fact,part,seen)
            return dict(item,arrived_ms=arrival) if part=='result' and src=='a' else item
        with patch.dict(env,raw=raw,ask=ask):
            actual = build(case)
            row = get_row(src,case)
            assert row==next(x for x in actual['rows'] if x['source']==src)
            assert A['compose'](case,actual['rows'])==actual
        return actual,row

    baseline = build()
    swapped,c = edited('c','1555')
    assert all(swapped[k]==baseline[k] for k in ('freeze','choice_digest','fingerprint'))
    assert all(x==y for x,y in zip(swapped['rows'],baseline['rows']) if x['source']!='c')
    assert swapped['digest']!=baseline['digest'] and c['adopt'] is True
    assert c['refs']['result']==baseline['rows'][2]['refs']['result']
    assert c['refs']['result_conflict']==dict(reason='BEFORE_WINDOW',raw_ms=1555000)
    assert c['arrival_ms'] is c['on_time'] is None
    old = {r['source']:r for r in swapped['rows'] if r['source']!='c'}
    assert A['get_rows'](['c'],'base',old)==baseline
    # This boundary is an integer game millisecond, finer than the input CSV.
    edge = deepcopy(baseline['rows'])
    edge[1].update(arrival_ms=1748999,on_time=False)
    assert A['compose']('base',edge)['rows'][1]['arrival_ms']==1748999
    edge[1].update(arrival_ms=1749000)
    assert refuses(A['compose'],'base',edge)=='RESULT_DRIFT'
    forged = deepcopy(swapped['rows'])
    forged[2]['refs']['result_conflict']['reason']='AFTER_WINDOW'
    assert refuses(A['compose'],'base',forged)=='RESULT_DRIFT'
    cases=[
        ('b','1748','goalYU',None,False), ('b','1749','goalUN',None,'AFTER_WINDOW'),
        ('b','1803','base',None,'AFTER_WINDOW'), ('b','1555','base','1749','START_OUTSIDE'),
        ('c','1753','partial',None,'BEFORE_WINDOW'), ('c','1754','partial',None,True),
        ('c','1757','base',None,'BEFORE_START'), ('c','1758','base',None,True),
        ('c','1799','base',None,True), ('c','1800','base',None,True),
        ('c','1801','base',None,False), ('c','1803','base','1753','START_OUTSIDE'),
        ('g','1512','base',None,'BEFORE_WINDOW'), ('g','1513','base',None,True),
        ('f','1541','fGap',None,True), ('a',1539999,'withdraw',None,'BEFORE_START'),
        ('a',1540000,'withdraw',None,True), ('a',1511999,'lateReceipt',None,'BEFORE_WINDOW'),
        ('a',None,'base',None,None), ('e','','base',None,None)
    ]
    for src,value,case,start,expected in cases:
        _,row=edited(src,value,case,start)
        ms=value if src=='a' else int(value)*1000 if value else None
        if type(expected) is str:
            assert row['arrival_ms'] is row['on_time'] is None
            assert row['refs']['result_conflict']==dict(reason=expected,raw_ms=ms)
        else:
            assert row['arrival_ms']==ms and row['on_time'] is expected
            assert 'result_conflict' not in row['refs']
    windows = A['data']['task_windows']
    for bad in (None,windows['c'],dict(windows['b'],open_ms=True),dict(windows['b'],next_ms=1749001),
                dict(windows['b'],next_ms=1498999),dict(windows['b'],next_ms=None)):
        with patch.dict(windows,b=bad):
            b = get_row('b')
            assert b['refs']['result_conflict']==dict(reason='WINDOW_UNKNOWN',raw_ms=1555000)
            assert get_row('c')==baseline['rows'][2]
            assert refuses(A['compose'],'base',baseline['rows'])=='RESULT_DRIFT'
    with patch.dict(A['data'],task_windows={}):
        assert 'result_conflict' not in get_row('e')['refs']
        assert get_row('g')['refs']['result_conflict']['reason']=='WINDOW_UNKNOWN'
        assert A['qualify']()['freeze']==baseline['freeze']
    with patch.dict(A['data']['window_goals'],c=None):
        assert edited('b','1749')[1]['refs']['result_conflict']['reason']=='AFTER_WINDOW'
    with patch.object(Path,'read_text',return_value='{"b":1,"b":2}'):
        assert refuses(A['read'],K/'10A-data.json')=='INVALID'
    for value in ('1.5','-1','False'):
        assert refuses(edited,'c',value)=='INVALID'
    assert refuses(edited,'a',True)=='INVALID'
    print('A14 swapped windows,',len(cases),'time cases, missing/changed registry, typed values, incremental recovery')


def check_upstream():
    """The provider template, live issued role, earlier client context and actual reads can disagree."""
    a, issue, respond = I['A'], I['issue'], I['response']
    ok, sessions = a['upstream_ok'], a['wire']['sessions']
    grants = a['data']['issued_grants']
    assert ok() and not any(ok(*pair) for pair in [('base','result'),('unknown','full'),(None,[]),([],None)])
    bad_count = replays = 0

    def denied(reply):
        assert (reply['status'],reply['code'],reply['snapshot'],reply['data']) == (403,'DENIED',None,None)

    for case in ('base','withdraw','recover','omit5','extra'):
        tag = 's5' if case=='withdraw' else 's1'
        ctx, log = issue(case),{}
        first = I['first']
        answer = respond(first,ctx,log)
        freeze = dict(first,key='freeze',op='freeze',snapshot=ctx['snapshot'],
                      body=dict(selection=answer['data']['selection'],purpose='discovery'))
        result = respond(freeze,ctx,log)
        assert result['status']==answer['status']==200
        original = deepcopy(log)
        full = a['build'](case)
        old = {x['source']:x for x in full['rows']}
        for registry,slot in ((sessions,tag),(grants,case)):
            granted = registry[slot]
            for bad in (None,{},[],dict(granted,epoch=True),dict(granted,epoch=6),
                        dict(granted,tenant='foreign'),dict(granted,purpose='review'),dict(granted,subject='coach'),
                        dict(granted,scope=[]),dict(granted,scope='observed-prefix'),
                        dict(granted,scope=['observed-prefix',[]]),dict(granted,scope=['observed-prefix']*2),
                        dict(granted,scope=['observed-prefix','unlisted']),dict(granted,scope=['observed-action']),
                        dict(granted,extra=True),sessions['s2'],sessions['s3'],sessions['s4'],sessions['s6']):
                with patch.dict(registry):
                    if bad is None:
                        registry.pop(slot)
                    else:
                        registry[slot]=bad
                    assert all(ok(case,d) is False for d in ('search','prefix','full'))
                    for q in (first,freeze):
                        denied(respond(q,issue(case),{}))
                        denied(respond(q,ctx,log))
                        denied(respond(dict(q,rev='old'),dict(ctx,active=False),log))
                    for fn,args in (('roster',(case,)),('qualify',(case,)),('build',(case,)),
                                    ('get_rows',([],case,old)),('compose',(case,[]))):
                        assert refuses(a[fn],*args)=='DENIED'
                    assert log==original
                    bad_count+=1
            for subset in (['observed-prefix'],['observed-prefix','observed-action'],
                           ['observed-result','observed-prefix'],sorted(a['OBSERVED'])):
                with patch.dict(registry,{slot:dict(granted,scope=subset)}):
                    assert ok(case,'search') and ok(case,'prefix') and ok(case)==(len(subset)==3)
                    for q,saved in ((first,answer),(freeze,result)):
                        for role in (ctx,issue(case)):
                            assert respond(q,role,log)==saved and log==original
                            replays+=1
                    if len(subset)<3:
                        assert refuses(a['get_rows'],[],case,old)=='DENIED'
                        assert refuses(a['compose'],case,full['rows'])=='DENIED'
                    else:
                        assert a['build'](case)==full
        assert a['build'](case)==full
    with patch.dict(sessions,s1=sessions['s2']):
        assert ok('withdraw') and not ok('recover') and not ok('whatif')
    with patch.dict(grants,recover=None):
        assert not ok('recover') and ok('base') and ok('withdraw')
    print('A15',bad_count,'invalid grants refused;',replays,'prefix-only and sufficient replays unchanged')

    provider = a['ask'].__globals__
    for case in ('base','withdraw','recover'):
        log,ctx={},issue(case)
        answer=respond(first,ctx,log)
        freeze=dict(first,key='seal',op='freeze',snapshot=ctx['snapshot'],
                    body=dict(selection=answer['data']['selection'],purpose='discovery'))
        saved=respond(freeze,ctx,log)
        original=deepcopy(log)
        for blocked in ('q1','q2','q8'):
            def deny(auth,req,*args):
                assert auth['scope']==['observed-'+req['part']]
                return a['transfer'](sessions['s2'] if req['key']==blocked else auth,req,*args)
            with patch.dict(provider,transfer=deny):
                assert refuses(a['build'],case)=='DENIED'
                assert respond(first,ctx,log)==answer
                if blocked=='q1':
                    denied(respond(freeze,ctx,log))
                    denied(respond(dict(freeze,key='fresh'),ctx,log))
                else:
                    assert respond(freeze,ctx,log)==saved
                assert log==original and a['phase'].get() is None

    # Revocation after the last local read also prevents acceptance, even with no q8 to issue.
    log,ctx={},issue()
    roster=a['roster']
    def revoke_search(change,**options):
        meta=roster(change,**options)
        sessions.pop('s1')
        return meta
    with patch.dict(sessions),patch.dict(a,roster=revoke_search):
        denied(respond(first,ctx,log))
        assert not log
    def revoke_finish(*args):
        complete=a['finish'](*args)
        grants.pop('base')
        return complete
    base=a['build']()
    reuse={r['source']:r for r in base['rows']}
    with patch.dict(grants),patch.dict(provider,finish=revoke_finish):
        assert refuses(a['get_rows'],[],'whatif',reuse)=='DENIED'
    print('A16 q1/q2/q8 denied in 3 editions, no search receipt at send revocation, all-reused whatif blocked')


def check_supplement():
    ok, data = A['upstream_ok'], A['data']
    baseline = build()
    full = {r['source']:r for r in baseline['rows']}
    authorized = {'late','lateReceipt','withdraw'}
    for key in ('c5_grant','withdrawn_point'):
        original=data[key]
        for bad in (None,{},dict(original,epoch=True),dict(original,epoch=7),
                    dict(original,tenant='other'),dict(original,purpose='review'),
                    dict(original,rev='V2'),dict(original,scope=['unlisted'])):
            with patch.dict(data):
                if bad is None:
                    data.pop(key)
                else:
                    data[key]=bad
                for case in sorted(A['CHANGES']|A['GOAL_CASES']):
                    assert ok(case,'search') and ok(case,'prefix')
                    safe=case in authorized if key=='c5_grant' else case!='withdraw'
                    assert ok(case) is safe
                need_case='recover' if key=='c5_grant' else 'withdraw'
                assert refuses(build,need_case)=='DENIED'
                assert get_row('b',need_case)==full['b']
                assert A['qualify'](need_case)['snapshot']=='Ferry-1-'+need_case
                if key=='c5_grant':
                    assert refuses(A['get_rows'],[],'base',full)=='DENIED'
                    for case in authorized:
                        assert get_row('a',case)['refs']['scan'] is None
                else:
                    assert get_row('a')==full['a']
    # Capability metadata can be checked before freezing. Do not open the point itself.
    class NoPoint:
        def __getitem__(self,key):
            raise AssertionError('early proof read')
    with patch.dict(data,withdrawn_point=dict(data['withdrawn_point'],proof=NoPoint())):
        assert ok('withdraw') and A['qualify']('withdraw')['epoch']==5
    for mode in ('lost','wrong_type'):
        def denied(auth,req,*args):
            if mode=='lost':
                raise PermissionError('provider')
            return dict(A['transfer'](auth,req,*args),epoch=True)
        with patch.dict(env,transfer=denied):
            assert refuses(A['qualify'])=='DENIED'
    print('A17 supplemental ticket scope in 28 cases, fresh and reused reads, provider denied or wrong epoch')


def check_copies():
    clean=build()
    old={r['source']:r for r in clean['rows']}
    for row in A['raw']('intake.csv'):
        if row['view']=='p1':
            game=A['data']['schedule'][row['source_key']][0]
            assert A['basis'](game)==dict(item=row['item'],digest=sha([row]))
    scope=A['data']['intake_basis']
    for bad in (None,{},dict(scope['FG-05'],digest=True),dict(scope['FG-05'],item='V02')):
        with patch.dict(scope,{'FG-05':bad}):
            assert refuses(build)=='CONFLICT'
            assert len(build('omit5')['matches'])==5

    def replace(name,*args):
        rows=A['raw'](name,*args)
        if name=='intake.csv':
            source=next((r for r in rows if r['item']==item),None)
            if source is not None:
                source.update(change)
                if copy is not None:
                    rows.append(dict(source,**copy))
                if reverse:
                    rows.reverse()
        return rows

    with patch.dict(env,raw=replace):
        item,change,copy,reverse='V05',{},dict(item='A5',bytes_tag='r5c'),False
        duplicate=build()
        assert duplicate['rows']==clean['rows'] and duplicate['fingerprint']==clean['fingerprint']
        assert duplicate['freeze']!=clean['freeze'] and 'evidence_digest' in duplicate['intake'][4]
        assert duplicate['rows'][5]['refs']['item']=='V05'
        assert A['compose']('base',duplicate['rows'])==duplicate
        reverse=True
        assert build()==duplicate
        copy=dict(copy,ready_offset_s='',travel_s='',goal='unknown')
        assert build()['rows']==clean['rows']
        for reverse in (False,True):
            for delta in ({'item':'V05'},{'item':'V02'},{'goal':'no'},
                          {'ready_offset_s':'-48'},{'travel_s':'41'}):
                copy=dict(dict(item='A5',bytes_tag='r5c'),**delta)
                for fn,args in [(build,()),(get_row,('f',)),(A['roster'],()),(A['qualify'],()),
                                (A['get_rows'],([],'base',old)),(A['compose'],('base',clean['rows']))]:
                    assert refuses(fn,*args)=='CONFLICT'
                assert len(build('omit5')['matches'])==5
        copy=dict(item='A5',bytes_tag='r5c')
        for change in (dict(ready_offset_s='-48'),dict(travel_s='41')):
            assert A['roster']()['intake'][4]['items']==['A5','V05']
            for fn,args in [(build,()),(A['qualify'],()),(A['compose'],('base',clean['rows']))]:
                assert refuses(fn,*args)=='CONFLICT'
        change=dict(ready_offset_s='',travel_s='')
        for copy in (dict(item='A5',bytes_tag='r5c',ready_offset_s='-48'),
                     dict(item='A5',bytes_tag='r5c',travel_s='41')):
            assert refuses(A['qualify'])=='CONFLICT'
        change,copy=dict(goal='no'),dict(item='A5',bytes_tag='r5c')
        assert build()['rows'][5]['eligible'] is False
        assert refuses(A['get_rows'],[],'base',old)=='CONFLICT'
        item,copy='V01',None
        assert refuses(A['qualify'])=='CONFLICT'
        item,change='V01b',dict(goal='no',ready_offset_s='0',travel_s='1')
        assert build()==clean
        item,change,copy='V02',dict(goal='unknown'),dict(item='A2',bytes_tag='r2c',goal='yes')
        b,c=build()['rows'][1:3]
        assert b['goal'] is None and c['eligible'] is True
    print('A18 pinned originals, duplicate and conflicting copies, all-reused rows, p2 and independent c')


def check_last_read():
    respond,ctx=I['response'],I['issue']()
    ns=respond.__globals__
    issuer=I['A']
    inputs=issuer['roster'].__globals__
    pairs=I['read'](K/'10A-wire.json')['base']
    log={}
    for q,answer in pairs:
        assert respond(q,ctx,log)==answer
    saved=deepcopy(log)
    def change(name,*args):
        rows=issuer['raw'](name,*args)
        if armed and name=='intake.csv':
            row=next(r for r in rows if r['item']=='V05')
            if status==409:
                rows.append(dict(row,item='V05b',bytes_tag='r5b',goal='no'))
            else:
                row['bytes_tag']='reissued'
        return rows
    def after(*args):
        nonlocal armed
        result=I['_response'](*args)
        armed=True
        return result
    roster=issuer['roster']
    def after_index(*args):
        nonlocal armed
        result=roster(*args)
        armed=True
        return result
    with patch.dict(inputs,raw=change):
        for status in (409,410):
            with patch.dict(ns,_response=after):
                for q,_ in pairs:
                    for book in ({},log):
                        armed=False
                        answer=respond(q,ctx,book)
                        assert answer['status']==status and answer['data'] is answer['snapshot'] is None
                        assert book==saved if book is log else not book
            with patch.dict(issuer,roster=after_index):
                for book in ({},log):
                    armed=False
                    answer=respond(pairs[-1][0],ctx,book)
                    assert answer['status']==status and answer['data'] is answer['snapshot'] is None
                    assert book==saved if book is log else not book
        armed=True
        for q,_ in pairs:
            assert respond(q,ctx,log)['status']==410 and log==saved
        assert respond(pairs[-1][0],ctx,{})['status']==409
    print('A19 16 final-read and 4 mid-freeze changes blocked; 4 stale keys retired; new stale selection conflicted')


def check_time_cells():
    fields=('receipt','free','deadline','travel')
    original=build()
    versions=A['roster']()['goal_inputs']
    saved={x['source']:x for x in original['rows']}
    cases=0
    def altered(name,*args):
        rows=A['raw'](name,*args)
        if name=='10A-prefix.csv':
            for record in rows:
                if record['source']==src:
                    record.update(delta)
        return rows

    with patch.dict(env,raw=altered):
        for src in 'bcdefg':
            base=saved[src]
            ref=A['data']['window_goals'][src]
            for mask in range(16):
                missing={f:'' for i,f in enumerate(fields) if mask & (1<<i)}
                for bound in (ref['deadline_ms'],None):
                    with patch.dict(ref,deadline_ms=bound):
                        for path in ('open','blocked'):
                            delta=dict(missing,path=path)
                            row=get_row(src)
                            complete=not missing and bound is not None
                            why='BLOCKED' if path=='blocked' else 'ELIGIBLE' if complete else 'PREFIX_GAP'
                            assert row['reason']==why
                            assert row['eligible'] is (False if path=='blocked' else True if complete else None)
                            if why!='ELIGIBLE':
                                assert row['adopt'] is None and row['scan']=='na'
                            for f in fields:
                                assert row[f+'_ms']==(None if f in missing else base[f+'_ms'])
                            for field in ('ready_ms','latest_ms'):
                                inputs=fields[:2] if field=='ready_ms' else fields[2:]
                                assert row[field]==(None if set(inputs)&missing.keys() else base[field])
                            assert row['slack_ms']==(None if missing else base['slack_ms'])
                            assert row['start_ms']==base['start_ms'] and row['arrival_ms']==base['arrival_ms']
                            assert row['on_time'] is (None if 'deadline' in missing else base['on_time'])
                            cases+=1
            for field in fields:
                delta={field:''}
                now=A['roster']()['goal_inputs']
                assert [s for s in now if now[s]!=versions[s]]==[src]
                assert now[src]['prefix_revision']==sha(altered('10A-prefix.csv','source',{src})[0])
                actual=build()
                assert [r['source'] for r in actual['rows'] if r!=saved[r['source']]]==[src]
                assert A['compose']('base',actual['rows'])==actual
                assert A['get_rows']([src],'base',{k:v for k,v in saved.items() if k!=src})==actual
                assert refuses(A['get_rows'],[],'base',saved)=='PREFIX_DRIFT'
                assert refuses(A['compose'],'base',original['rows'])=='PREFIX_DRIFT'
            delta={'deadline':''}
            with patch.dict(ref,deadline_ms=None):
                assert get_row(src)['goal'] is None
                if src in 'bc':
                    r=get_row(src,'goalNN')
                    assert r['eligible'] is False and r['reason']=='BLOCKED' and r['goal'] is False
            delta={}
            with patch.dict(ref,deadline_ms=ref['deadline_ms']-1):
                assert refuses(get_row,src)=='GOAL_BINDING'
            for field in ('deadline','travel'):
                for bad in ('0','-1','1.5',' +1','false',True,1):
                    delta={field:bad}
                    assert refuses(get_row,src)=='INVALID'
            delta={}
            for bad in (0,-1,False,1.0,'1560000'):
                with patch.dict(ref,deadline_ms=bad):
                    assert refuses(get_row,src)=='INVALID'
        src='c'
        delta=dict(deadline='1',receipt='',free='')
        with patch.dict(A['data']['window_goals']['c'],deadline_ms=1000):
            row=get_row('c')
            assert row['latest_ms']==-41000 and row['reason']=='TOO_LATE'
    judge=A['judge']
    assert judge(0,0,1,1,True,'open')['eligible'] is True
    for t in (10,11):
        assert judge(None,t,10,None,None,'open')['reason']=='TOO_LATE'
        assert judge(t,None,10,None,None,'blocked')['reason']=='BLOCKED'
    assert judge(9,None,10,None,None,'open')['reason']=='PREFIX_GAP'
    print('A20',cases,'time combinations, 24 revision changes, missing goal binding, zero, malformed and prior veto')


def check_time_drift():
    for fn in (build,A['qualify']):
        calls=[]
        def transient(name,*args):
            rows=A['raw'](name,*args)
            if name=='10A-prefix.csv':
                calls.append(name)
                if len(calls)==2:
                    next(x for x in rows if x['source']=='f')['travel']=''
            return rows
        with patch.dict(env,raw=transient):
            assert refuses(fn)=='PREFIX_DRIFT' and len(calls)==2
    respond,ctx=I['response'],I['issue']()
    issuer=I['A']
    log={}
    pairs=I['read'](K/'10A-wire.json')['base']
    first,freeze=pairs[0][0],pairs[-1][0]
    assert respond(first,ctx,log)==pairs[0][1]
    assert respond(freeze,ctx,log)==pairs[-1][1]
    saved=deepcopy(log)
    def replace(name,*args):
        rows=issuer['raw'](name,*args)
        if name=='10A-prefix.csv' and changed:
            next(x for x in rows if x['source']=='f')['travel']=travel
        return rows
    def after(*args):
        nonlocal changed
        result=I['_response'](*args)
        changed=True
        return result
    with patch.dict(issuer['build'].__globals__,raw=replace):
        for travel,expected in (('',410),('41',409),('0',409)):
            changed=True
            assert respond(first,ctx,log)==pairs[0][1]
            assert respond(freeze,ctx,log)['status']==expected and log==saved
            with patch.dict(respond.__globals__,_response=after):
                for book in ({},log):
                    changed=False
                    result=respond(freeze,ctx,book)
                    assert result['status']==expected and result['data'] is result['snapshot'] is None
                    assert book==saved if book is log else not book
    malformed=dict(first,key='bad-format',body=dict(first['body'],take=True))
    assert respond(malformed,ctx,log)['status']==422 and log==saved
    print('A21 transient source swap, 410 stale prefix, 409 conflicting source, 422 invalid request')


def check_revisions():
    """Same judgment, different authorized evidence. Each boundary has its own version."""
    base=build()
    saved={r['source']:r for r in base['rows']}
    def edited(name,*args):
        rows=A['raw'](name,*args)
        for r in rows:
            if name==target and r['source']==src:
                r[field]=value
        return rows
    def compare(early,late,stage):
        assert early['fingerprint']==late['fingerprint'] and early['observed_digest']!=late['observed_digest']
        assert (early['freeze']!=late['freeze']) == (stage in ('prefix','goal'))
        assert (early['choice_digest']!=late['choice_digest']) == (stage!='result')
        left,right=deepcopy(early['rows']),deepcopy(late['rows'])
        changed=[]
        for before,after in zip(left,right):
            if before!=after:
                changed.append(before['source'])
                assert before['refs'].pop(stage+'_revision')!=after['refs'].pop(stage+'_revision')
        assert changed==[src] and left==right
        assert not A['revisions_equal'](early) and A['revisions_equal'](late)
        carried={r['source']:r for r in early['rows']}
        failure=dict(prefix='PREFIX_DRIFT',goal='PREFIX_DRIFT',action='CHOICE_DRIFT',result='RESULT_DRIFT')
        assert refuses(A['get_rows'],[],'base',carried)==failure[stage]
        carried.pop(src)
        assert A['get_rows']([src],'base',carried)==late
    changes=0
    for stage,column in [('prefix','travel'),('action','start'),('result','arrival')]:
        target,field='10A-'+stage+'.csv',column
        for row in A['raw'](target):
            src,value=row['source'],row[field]
            if not value:
                continue
            value='0'+value
            with patch.dict(env,raw=edited):
                compare(base,build(),stage)
                changes+=1
    goals=A['data']['window_goals']
    target,field,value='10A-prefix.csv','receipt',''
    with patch.dict(env,raw=edited):
        for src,g in goals.items():
            prior=build()
            for label,new in [('formed_ms',g['formed_ms']-1),('deadline_ms',None)]:
                with patch.dict(g):
                    g[label]=new
                    second=build()
                    compare(prior,second,'goal')
                    g.pop(label)
                    compare(second,build(),'goal')
                    changes+=2
            with patch.dict(goals):
                goals[src]=None
                second=build()
                compare(prior,second,'goal')
                del goals[src]
                compare(second,build(),'goal')
                changes+=2
        src='c'
        a=build()
        with patch.dict(goals['c']):
            for evidence in ('unknown',None,'',None):
                if evidence is None and not goals['c'].get('goal'):
                    del goals['c']['goal']
                else:
                    goals['c']['goal']=evidence
                b=build()
                compare(a,b,'goal')
                a=b
                changes+=1
        # A non-member's order coverage can change without a visible adoption or scan difference.
        def covered(name,*args):
            rows=edited(name,*args)
            for row in rows:
                if name=='10A-action.csv' and row['source']==src:
                    row['order_covered']='gap'
            return rows
        a=build()
        with patch.dict(env,raw=covered):
            compare(a,build(),'action')
            changes+=1
        src,field='f','deadline'
        a=build()
        with patch.dict(goals['f'],deadline_ms=None):
            compare(a,build(),'goal')
            changes+=1
    # An extra field outside the task, a different view, and inaccessible f are not subscribed.
    with patch.dict(goals['b'],goal='no',other_view='private'):
        assert build()==base
    restricted=build('omit5')
    with patch.dict(goals['f'],formed_ms=True):
        assert build('omit5')==restricted and A['revisions_equal'](restricted)
    for stage in ('action','result'):
        assert refuses(A['projection_revisions'],stage,A['data']['decisions'])=='BLIND_ORDER'
    assert refuses(A['revisions_equal'],dict(A['qualify'](),scenario='base'))=='BLIND_ORDER'
    print('A22',changes,'same-value replacements, source-bound seals, full reuse rejected, one-window repair')


def check_intermediate_versions():
    # Directory, delivered row, closing directory, all within a single assembly.
    for stage,field,code in [('prefix','receipt','PREFIX_DRIFT'),('action','start','CHOICE_DRIFT'),
                             ('result','arrival','RESULT_DRIFT')]:
        for turn in (1,2,3):
            reads=[]
            def inject(name,*args):
                rows=A['raw'](name,*args)
                if name=='10A-'+stage+'.csv':
                    reads.append(name)
                    if len(reads)==turn:
                        r=next(r for r in rows if r['source']=='c')
                        r[field]='0'+r[field]
                return rows
            with patch.dict(env,raw=inject):
                assert refuses(build)==code and A['phase'].get() is None
    for turn in (1,2,3):
        reads=[]
        def goal(key,item,case):
            if key[3]=='c':
                reads.append(1)
                if len(reads)==turn:
                    with patch.dict(A['data']['window_goals']['c'],formed_ms=1749001):
                        return A['goal_input'](key,item,case)
            return A['goal_input'](key,item,case)
        with patch.dict(env,goal_input=goal):
            assert refuses(build)=='PREFIX_DRIFT'
    # Only the actual q1, q2, q8 projections and the independent accessible point enter a.
    base=build()
    with patch.dict(A['data']['prior_binding'],guarantee_through_ms=1560001):
        updated=build()
        assert updated['freeze']!=base['freeze'] and updated['rows'][1:]==base['rows'][1:]
        assert not A['revisions_equal'](base)
    def q2(auth,fact,part,seen):
        atom=A['ask'](auth,fact,part,seen)
        if part=='action':
            if omitted:
                atom.pop('coverage_closed_ms')
            else:
                atom['coverage_closed_ms']=None
        return atom
    with patch.dict(env,ask=q2):
        omitted=False
        x=build()
        omitted=True
        y=build()
        assert x['freeze']==y['freeze'] and x['choice_digest']!=y['choice_digest']
        assert x['rows'][0]['scan']==y['rows'][0]['scan']=='gap'
        assert x['rows'][0]['refs']['action_revision']!=y['rows'][0]['refs']['action_revision']
    print('A23 12 transient swaps refused, q1 registration and q2 omitted/null isolated, q8 in A14')


def check_receipt_versions():
    issuer=I['A']
    provider=issuer['qualify'].__globals__
    query=I['response']
    pairs=I['read'](K/'10A-wire.json')['base']
    search,freeze=pairs[0][0],pairs[-1][0]
    ctx=I['issue']()
    def no_read(*args):
        raise AssertionError('directory search opened a decision source')
    log={}
    with patch.dict(provider,ask=no_read,prefix_index=no_read,goal_input=no_read,signals=no_read):
        assert query(search,ctx,log)==pairs[0][1]
    assert query(freeze,ctx,log)==pairs[-1][1]
    saved=deepcopy(log)
    qualify=issuer['qualify']
    def transient(case):
        with patch.dict(issuer['data']['window_goals']['c'],formed_ms=1749001):
            return qualify(case)
    with patch.dict(issuer,qualify=transient):
        for ledger in ({},log):
            assert query(freeze,ctx,ledger)['status']==410
            assert ledger==saved if ledger is log else not ledger
    with patch.dict(issuer['data']['window_goals']['c'],formed_ms=1749001):
        assert query(search,ctx,log)==pairs[0][1]
        assert query(freeze,ctx,log)['status']==410 and log==saved
        assert query(freeze,ctx,{})['status']==200
        with patch.dict(issuer['wire']['sessions'],s1=None):
            for ledger in ({},log):
                assert query(freeze,dict(ctx,active=False),ledger)['status']==403
                assert ledger==saved if ledger is log else not ledger
    print('A24 directory-only search, transient and durable replacement, stale/fresh keys and permission first')


def check_task_revisions():
    base=build()
    for stage,code in [('action','CHOICE_DRIFT'),('result','RESULT_DRIFT')]:
        bad=deepcopy(base['rows'])
        bad[0]['refs'][stage+'_revision']='0'*64
        assert refuses(A['compose'],'base',bad)==code
        assert refuses(A['get_rows'],[],'base',{r['source']:r for r in bad})==code
    tasks=A['data']['task_windows']
    cases=0
    for row in base['rows']:
        source=row['source']
        seen=set()
        with patch.dict(tasks):
            del tasks[source]
            for key in ('absent',None,{},dict(open_ms=None),dict(key=row['source'],open_ms=4)):
                if key!='absent':
                    tasks[source]=key
                after=build()
                present=row['arrival_ms'] is not None
                assert A['revisions_equal'](after) and A['revisions_equal'](base) is (not present)
                assert after['choice_digest']==base['choice_digest']
                if not present:
                    assert after==base
                    continue
                current=next(r for r in after['rows'] if r['source']==source)
                assert current['refs']['result_conflict']['reason']=='WINDOW_UNKNOWN'
                assert after['observed_digest'] not in seen
                seen.add(after['observed_digest'])
                assert refuses(A['compose'],'base',base['rows'])=='RESULT_DRIFT'
                assert A['compose']('base',after['rows'])==after
                cases+=1
            tasks[source]['open_ms']=99
            assert build()==after  # No disclosure, even by digest, of a different key's value.
    print('A25',cases,'task revision changes, unread e ignored, wrong-window isolation, a proof tampering refused')


def action_fixture(edits,block=False):
    """Per-test in-memory action provider. Block even the result directory when requested."""
    def read(name,*args):
        if block and name in ('10A-result.csv','signals.csv'):
            raise AssertionError('opened results before resolving order ownership')
        rows=A['raw'](name,*args)
        if name=='10A-action.csv':
            for row in rows:
                row.update(edits.get(row['source'],{}))
        return rows
    def ask(auth,fact,part,seen):
        if block and part=='result':
            raise AssertionError('issued q8 before resolving order ownership')
        return A['ask'](auth,fact,part,seen)
    def blocked(*args,**kwargs):
        raise AssertionError('opened results before resolving order ownership')
    def index(stage,*args,**kwargs):
        if block and stage=='result':
            blocked()
        return A['projection_revisions'](stage,*args,**kwargs)
    guards=dict(outcome=blocked,reuse_result=blocked) if block else {}
    return patch.dict(env,raw=read,ask=ask,projection_revisions=index,**guards)


def check_attempts():
    base=build()
    old={r['source']:r for r in base['rows']}
    count=0
    for left in ('outer','short','unknown'):
        for right in ('outer','short','unknown'):
            for name in ('m2','m2r'):
                for start in ('1758',''):
                    patchset={'b':dict(route=left),'c':dict(orders=name,route=right,start=start)}
                    with action_fixture(patchset,True):
                        for change in ('base','goalNN','goalUU'):
                            assert refuses(build,change)=='ROOT_COLLISION'
                            count+=1
                        assert refuses(get_row,'b')==refuses(get_row,'c')=='ROOT_COLLISION'
                        assert A['phase'].get() is None
    with action_fixture({'c':dict(orders='m2r',route='short')},True):
        assert A['qualify']()['freeze']==base['freeze']
        assert refuses(A['get_rows'],['c'],'base',{s:r for s,r in old.items() if s!='c'})=='ROOT_COLLISION'
        assert refuses(A['compose'],'base',base['rows'])=='CHOICE_DRIFT'
        with patch.dict(A['wire']['sessions'],s1=None):
            assert refuses(build)==refuses(get_row,'b')=='DENIED'
    with action_fixture({'c':dict(orders='m2r',route='short')}):
        assert get_row('d')==old['d']
        for case in ('mixed','partial'):
            row=build(case)['rows'][2]
            assert row['orders']==[] and row['root'] is row['adopt'] is None
            assert get_row('c',case)==row
    with action_fixture({'d':dict(orders='m2r')}):
        d=build()['rows'][3]
        assert d['root']=='m2' and d['match']!=old['b']['match']
    print('A26',count,'root collisions, 72 point refusals before result index, reissue, inactive overrides, other game')


def check_decisions():
    # d: ready 1510 s, latest 1518 s. A complete scan excludes a missing or out-of-window start.
    count=0
    for start in ('1509','1510','1514','1518','1519',''):
        for route in ('outer','short','unknown'):
            for scan in ('full','gap','unscanned'):
                for order in ('','m4'):
                    with action_fixture({'d':dict(orders=order,route=route,start=start,order_covered=scan)}):
                        row=get_row('d')
                    inside=start in ('1510','1514','1518')
                    verdict=None
                    if inside and route=='outer':
                        verdict=True
                    elif scan=='full' and (not inside or route=='short'):
                        verdict=False
                    assert row['adopt'] is verdict and row['root']==(order or None)
                    assert row['start_ms']==(int(start)*1000 if start else None)
                    if start=='1509':
                        assert row['refs']['result_conflict']['reason']=='START_OUTSIDE'
                    else:
                        assert row['arrival_ms']==1560000 and row['on_time'] is True
                    count+=1
    with action_fixture({'c':dict(route='unknown')}):
        row=get_row('c')
        assert row['adopt'] is None and row['start_ms']==1758000 and row['on_time'] is False
    print('A27',count,'timing, route, order and coverage cases; independent c outcome retained')


def check_parent_chain():
    old=build()
    parents=A['data']['order_parent']
    with action_fixture({},True):
        for invalid in ('',' m3','a+b',True,[],None,'m3'):
            with patch.dict(parents,m3=invalid):
                assert refuses(build)=='ORDER_BINDING'
        for extra in (dict(m2r='other'),dict(m2='another'),dict(m3='x',x='y',y='m3')):
            with patch.dict(parents,extra):
                assert refuses(build)=='ORDER_BINDING'
        with patch.dict(parents,clear=True):
            assert refuses(build)==refuses(get_row,'c')=='ORDER_BINDING'
        with patch.dict(parents,m3='x',x='m2r'):
            assert refuses(build)==refuses(get_row,'c')=='ROOT_COLLISION'
    for bad in ('+x','x+','x++y','x+ x','x+x','x+y','x/1','1','x\n',True):
        with action_fixture({'c':dict(orders=bad)},True):
            assert refuses(build)=='ORDER_BINDING'
    with patch.dict(parents,unused='unused'):
        assert build()==old
    with patch.dict(parents,m1='m100'):
        direct=build()
        assert get_row('a')==direct['rows'][0] and direct['rows'][0]['root']=='m100'
        assert direct['freeze']==old['freeze'] and not A['revisions_equal'](old)
        with patch.dict(parents,m1='alias',alias='m100'):
            current=build()
            assert current['rows'][0]['root']=='m100' and current['rows'][1:]==direct['rows'][1:]
            assert current['choice_digest']!=direct['choice_digest'] and not A['revisions_equal'](direct)
            with action_fixture({},True):
                assert refuses(A['compose'],'base',direct['rows'])=='CHOICE_DRIFT'
            assert A['get_rows'](['a'],'base',{r['source']:r for r in direct['rows'][1:]})==current
    with patch.dict(A['data']['route_binding'],order='forged'),action_fixture({},True):
        assert refuses(build)=='ORDER_BINDING'
    with patch.dict(parents,m3='alias',alias='z'):
        first=build()
        assert first['rows'][2]['root']=='z'
        with patch.dict(parents,m3='z'):
            second=build()
            assert first['freeze']==second['freeze'] and first['choice_digest']!=second['choice_digest']
            assert first['observed_digest']!=second['observed_digest'] and not A['revisions_equal'](first)
            assert [r['source'] for r,t in zip(first['rows'],second['rows']) if r!=t]==['c']
            assert second['rows'][2]['root']=='z' and A['revisions_equal'](second)
            with action_fixture({},True):
                assert refuses(A['compose'],'base',first['rows'])=='CHOICE_DRIFT'
            retained={r['source']:r for r in first['rows'] if r['source']!='c'}
            assert A['get_rows'](['c'],'base',retained)==second
    assert build()==old
    print('A28 invalid tokens, parent chains and cross-window alias blocked, equivalent reparenting retired')


def check_point_scope():
    keys=A['data']['decisions']
    row=keys[2]
    for change in ([],[row,row],[row[:2]+[True,*row[3:]]],[row[:-1]+[1]],[['FG-02','B',1,'c',2]]):
        with patch.dict(A['data'],decisions=keys[:2]+change+keys[3:]),action_fixture({},True):
            assert refuses(get_row,'b')==refuses(build)=='CONFLICT'
    with patch.dict(A['data']['schedule'],{'ladder/02':['FG-03','g03']}),action_fixture({},True):
        assert refuses(get_row,'b')==refuses(build)=='CONFLICT'
    class Peer(dict):
        def __getitem__(self,key):
            assert key in A['KEY']+['orders']
            return super().__getitem__(key)
    def restricted(name,*args):
        rows=A['raw'](name,*args)
        if name=='10A-action.csv':
            assert args[-1] in ({'c'},{'b'})
            if args[-1]=={'b'}:
                assert check_peer
                return [Peer(r) for r in rows]
        return rows
    with patch.dict(env,raw=restricted):
        check_peer=True
        assert get_row('c')['root']=='m3'
        check_peer=False
        assert get_row('c','partial')['root'] is None
    with patch.dict(A['data']['order_parent'],m6='m6'):
        assert get_row('f','omit5') is None and len(build('omit5')['matches'])==5
    base=build()
    for i in (0,2):
        for claim in (dict(orders=['fake'],root='fake'),dict(root=None),dict(route='unknown'),
                      dict(start_ms=1520000),dict(adopt=None)):
            rows=deepcopy(base['rows'])
            rows[i].update(claim)
            with action_fixture({},True):
                assert refuses(A['compose'],'base',rows) in ('CHOICE_DRIFT','ORDER_BINDING')
    print('A29 fixed scope, sibling orders only, inactive grant isolation, 10 forged actions before results')


def check_reused_action():
    original=build()['rows']
    attempts=0
    with action_fixture({},True):
        for dest,other in ((0,1),(1,2),(2,1)):
            for name in ('prefix','goal','action','scan'):
                rows=deepcopy(original)
                rows[dest]['refs'][name]=deepcopy(original[other]['refs'][name])
                error='PREFIX_DRIFT' if name in ('prefix','goal') else 'CHOICE_DRIFT'
                assert refuses(A['compose'],'base',rows)==error
                attempts+=1
            for name in ('ordered_ms','accepted_ms'):
                rows=deepcopy(original)
                rows[dest][name]=1
                assert refuses(A['compose'],'base',rows)=='CHOICE_DRIFT'
                attempts+=1
            for name in ('prefix_override','action_override'):
                rows=deepcopy(original)
                rows[dest]['refs'][name]={}
                error='PREFIX_DRIFT' if name=='prefix_override' else 'CHOICE_DRIFT'
                assert refuses(A['compose'],'base',rows)==error
                attempts+=1
        # A source revision changed between the choice seal and the first result request.
        changed={}
        def replace(bundle,choices):
            stamp=A['seal_choices'](bundle,choices)
            changed['c']=dict(orders='m2r',route='unknown')
            return stamp
        with action_fixture(changed,True),patch.dict(env,seal_choices=replace):
            assert refuses(build)=='CHOICE_DRIFT'
    print('A30',attempts,'reused labels, false order clocks and overrides rejected; post-seal change blocked')


def check_start_domain():
    base=build()
    for src,opened in zip('abcdefg',(1488000,1499000,1749000,1499000,1489000,1508000,1509000)):
        check=A['outside_task']
        assert not check(src,None) and check(src,opened-1) and not check(src,opened)
    assert not check('b',1748999) and check('b',1749000)
    edits={'b':dict(start='1749'),'c':dict(start='1513'),'e':dict(start='1')}
    with action_fixture(edits):
        observed=build()
        assert observed['freeze']==base['freeze'] and observed['choice_digest']!=base['choice_digest']
        for row in observed['rows']:
            src=row['source']
            assert 'start_conflict' not in A['project'](row,'prefix')
            if src not in edits:
                assert 'start_conflict' not in row
                continue
            assert row['start_ms']==1000*int(edits[src]['start']) and row['adopt'] is False
            assert A['project'](row,'action')['start_conflict']=='OUTSIDE_TASK' and row==get_row(src)
            if src=='e':
                assert 'result_conflict' not in row['refs']
            else:
                assert row['refs']['result_conflict']['reason']=='START_OUTSIDE'
        assert A['revisions_equal'](observed) and A['compose']('base',observed['rows'])==observed
        with patch.dict(A['data'],task_windows={}):
            unavailable=build()
            assert unavailable['choice_digest']==observed['choice_digest']
            assert unavailable['observed_digest']!=observed['observed_digest']
        with action_fixture(edits,True):
            for i in (1,2,4):
                forged=deepcopy(observed['rows'])
                del forged[i]['start_conflict']
                assert refuses(A['compose'],'base',forged)=='CHOICE_DRIFT'
    with action_fixture({},True):
        forged=deepcopy(base['rows'])
        forged[1]['start_conflict']='OUTSIDE_TASK'
        assert refuses(A['compose'],'base',forged)=='CHOICE_DRIFT'
    with action_fixture({'b':dict(start='1748'),'c':dict(start='1749'),'d':dict(start='1509')}):
        for row in build()['rows'][1:4]:
            assert row['adopt'] is False and 'start_conflict' not in row
    # A wider eligibility interval alone cannot move a task boundary.
    def shifted(name,*args):
        rows=A['raw'](name,*args)
        for row in rows:
            if row.get('source')=='c':
                if name=='10A-prefix.csv':
                    row.update(receipt='1510',free='1510')
                if name=='10A-action.csv':
                    row.update(start='1513')
        return rows
    with patch.dict(env,raw=shifted),patch.dict(A['data']['window_goals']['c'],formed_ms=1510000):
        row=get_row('c')
        assert row['ready_ms']<=row['start_ms']<=row['latest_ms'] and row['eligible']
        assert row['start_conflict']=='OUTSIDE_TASK' and row['adopt'] is False
    print('A31 seven clocks, handover, no arrival, independent result revision, reuse and widened eligibility')


def check_live_reads():
    """Positive paths count real authorized 09 calls, not comparisons of an old digest."""
    base=build()
    prior={r['source']:r for r in base['rows']}
    events=[]
    def live(grant,req,*args):
        p=req['part']
        assert A['phase'].get()==p and grant['scope']==['observed-'+p]
        events.append(req['key'])
        return A['transfer'](grant,req,*args)
    with patch.dict(env,transfer=live):
        def check(actual,tags):
            assert events==['q'+t for t in tags] and A['phase'].get() is None
            events.clear()
            return actual
        assert check(A['qualify'](),'11')['freeze']==base['freeze']
        assert check(build(),'112128128')==base
        assert check(get_row('a'),'112128128')==prior['a']
        assert check(A['get_rows']([],'base',prior),'12128128')==base
        assert check(A['revisions_equal'](base),'12128128')
        assert check(get_row('c'),'')==prior['c']
    def unopened(*args,**kwargs):
        raise AssertionError('incomplete authority envelope opened a data stage')
    with patch.dict(env,visible=unopened,ask=unopened):
        for name in ('choice_digest','observed_digest','digest'):
            assert refuses(A['revisions_equal'],dict(base,**{name:''}))=='BLIND_ORDER'
        for name in ('start_ms','arrival_ms','on_time','adopt'):
            bad=deepcopy(base)
            del bad['rows'][-1][name]
            assert refuses(A['revisions_equal'],bad)=='BLIND_ORDER'
    print('A32 scoped live transfer sequence 2/9/9/8/8/0; seven incomplete shells stopped before reads')


def check_handoffs():
    """Switch documents at actual read boundaries and guard the very next stage, including old rows."""
    base=build()
    old={r['source']:r for r in base['rows']}
    changed=False
    def switch():
        nonlocal changed
        if changed:
            return
        changed=True
        if fault in ('goal','combined'):
            env['data']['window_goals']['c']['goal']='no'
        if fault=='protocol':
            env['data']['protocol']['question']='different'
        if fault=='parent':
            env['data']['order_parent']['m1']='m100'
        if fault=='authority':
            env['data']['issued_grants']['base']['scope']=['observed-prefix']
        if fault=='action_clock':
            A['ACTION_WINDOWS']['d']=(1,None)
    def stop(part):
        if blocked and part in forbidden:
            raise AssertionError((at,fault,mode,'premature',part))
    def raw(name,*args):
        if name.startswith('10A-'):
            stop(name[4:-4])
        rows=A['raw'](name,*args)
        if at=='action' and name=='10A-action.csv':
            initial=not changed
            switch()
            if initial and fault=='action':
                return rows  # first action read completes on the old version; the next sees the edit
        if changed:
            for row in rows:
                if fault=='prefix' and name=='10A-prefix.csv' and row['source']=='c':
                    row['receipt']='1759'
                if fault=='intake' and row.get('item')=='V03':
                    row['goal']='no'
                if fault in ('combined','action') and name=='10A-action.csv' and row['source']=='c':
                    row['start']='01758'
        return rows
    def read(path,*args):
        doc=A['read'](path,*args)
        if changed and path.name=='bridge.json':
            if fault=='q1':
                doc['prior']['delivered_ms']-=1
            if fault=='q2':
                doc['after']['coverage_closed_ms'][0]+=1
            if fault=='q8':
                doc['after']['arrived_ms']+=1
            if fault=='unused':
                doc['after']['breach_ms']+=1
        if changed and path.name=='09C-vectors.json' and fault=='C5':
            doc['search']['complete']=False
        return doc
    def wrap(name):
        def observe(*args,**kwargs):
            part={'attach':'action','outcome':'result','reuse_result':'result'}.get(name)
            if name=='ask':
                part=args[2]
            if name in ('signals','projection_revisions'):
                part=args[0]
            stop(part)
            value=A[name](*args,**kwargs)
            if name==at:
                switch()
            return value
        return observe
    guard={name:wrap(name) for name in ('freeze','seal_choices','finish','attach','ask','signals',
                                       'projection_revisions','outcome','reuse_result')}
    def run():
        nonlocal changed
        changed=False
        # Isolate every test, including the protocol object shared with the current module.
        copy=deepcopy(A['data'])
        with patch.dict(env,guard,raw=raw,read=read,data=copy,protocol=copy['protocol']), \
             patch.dict(A['ACTION_WINDOWS']):
            fn,args={
                'all':(build,()),'reuse':(A['get_rows'],([],'base',old)),
                'a':(get_row,('a',)),'c':(get_row,('c',)),
                'verify':(A['revisions_equal'],(base,))}[mode]
            if fault=='unused':
                assert fn(*args)==base
            else:
                try:
                    reply=fn(*args)
                except ValueError as error:
                    issue=str(error)
                else:
                    raise AssertionError((at,fault,mode,reply if type(reply) is bool else 'unexpected receipt'))
                if fault=='authority':
                    assert issue=='DENIED'
                elif fault=='parent':
                    assert issue=='ORDER_BINDING'
                else:
                    assert issue in ('PREFIX_DRIFT','CHOICE_DRIFT','VERSION_CONFLICT','RESULT_DRIFT'),(at,fault,mode,issue)
            assert changed and A['phase'].get() is None
    count=0
    for at in ('freeze','action','seal_choices','finish'):
        forbidden={'action','result'} if at=='freeze' else {'result'}
        blocked=at!='finish'
        faults=['goal','intake','prefix','protocol','q1','authority']
        if at in ('seal_choices','finish'):
            faults+=['action','parent','C5','q2','action_clock']
        if at=='finish':
            faults+=['q8','unused']
        for fault in faults:
            for mode in ('all','reuse'):
                run()
                count+=1
    for at,fault,mode in [('freeze','goal','c'),('seal_choices','prefix','c'),('seal_choices','C5','a'),
                          ('seal_choices','q2','a'),('freeze','q1','a'),('action','goal','verify'),
                          ('action','prefix','verify'),('action','combined','verify'),
                          ('action','action','verify'),('action','q1','verify')]:
        blocked=True
        forbidden={'action','result'} if at=='freeze' else {'result'}
        run()
        count+=1
    print('A33',count,'handoffs: actual 09, C5, intake, goals, clocks, CSV, parent, revocation and unused column')


def check_amendments():
    cases=[('late','a','free_ms',1522001),('lateReceipt','a','receipt_ms',1522001),
           ('surveyGap','f','survey',True),('once','c','route','outer'),
           ('outcomeGap','c','arrival','1803'),('whatif','a','proposed_ms',1522001)]
    for case,source,name,value in cases:
        first=build(case)
        entry=A['data']['variants'][case][source]
        with patch.dict(entry,{name:value}):
            assert not A['revisions_equal'](first)
            second=build(case)
            assert second!=first and A['revisions_equal'](second)
            assert (second['observed_digest']==first['observed_digest'])==(case=='whatif')
        assert A['revisions_equal'](first)
    print('A34 six amendments and restorations, separate what-if identity')



def check_study_lifetime():
    """A35. The first page, every continuation and the lock must see the same research edition."""
    pairs=I['read'](K/'10A-wire.json')['base']
    respond,issue=I['response'],I['issue']
    namespace=respond.__globals__
    booked={}
    for q,answer in pairs:
        assert respond(q,issue(),booked)==answer
    count=0
    for q,answer in pairs:
        for preexisting in ({},booked):
            for phase in ('initial','first_lookup','tabulated','final_lookup'):
                for name,value,expected in [('active',False,410),('watermark',2,409),
                                            ('snapshot','Ferry-2',403),('watermark',True,403),
                                            ('role',dict(issue()['role'],scope=['observed-prefix']),200)]:
                    ledger,ctx=deepcopy(preexisting),issue()
                    calls=[]
                    def change(at):
                        calls.append(at)
                        if phase==at:
                            ctx[name]=value
                    def index(*args):
                        result=I['lookup'](*args)
                        change('final_lookup' if 'first_lookup' in calls else 'first_lookup')
                        return result
                    def complete(*args):
                        result=I['_response'](*args)
                        change('tabulated')
                        return result
                    change('initial')
                    with patch.dict(namespace,lookup=index,_response=complete):
                        result=respond(q,ctx,ledger)
                    assert phase in calls and result['status']==expected,(name,phase,q,result)
                    if expected==200:
                        assert result==answer and len(ledger)==(len(booked) if preexisting else 1)
                    else:
                        assert result['snapshot'] is result['data'] is None and ledger==preexisting
                        assert respond(q,ctx,ledger)==result and ledger==preexisting
                    assert respond(q,issue(),ledger)==answer
                    count+=1
    print('A35',count,'study changes at four checkpoints, 18 original stale replies blocked, current reads restored')


def check_conditional_record():
    """A36. Compare and commit the expected receipt only. Other study work must survive."""
    respond,issue=I['response'],I['issue']
    scope=respond.__globals__
    pairs=I['read'](K/'10A-wire.json')['base']
    count=0
    for q,expected in pairs:
        ctx=issue()
        for replay in (False,True):
            ledger={}
            if replay:
                assert respond(q,ctx,ledger)==expected
            other=dict(I['first'],key='other')
            if replay:
                assert respond(other,ctx,ledger)['status']==200
            def complete(*args):
                result=I['_response'](*args)
                with patch.dict(scope,_response=I['_response']):
                    # A concurrent reader records a different work item in the same teaching ledger.
                    if replay:
                        ledger.pop(next(k for k in ledger if k[-1]=='other'))
                    else:
                        assert respond(other,ctx,ledger)['status']==200
                return result
            with patch.dict(scope,_response=complete):
                assert respond(q,ctx,ledger)==expected
            assert {k[-1] for k in ledger}==({q['key']} if replay else {q['key'],'other'})
            count+=1
        for concurrent in ('same','alternate','missing'):
            ledger={}
            if concurrent=='missing':
                assert respond(q,ctx,ledger)==expected
            alternative=deepcopy(q)
            if concurrent=='alternate':
                # Another legitimate request in this namespace. Freeze has one selection per current study.
                if q['op']=='freeze':
                    continue
                alternative['body'].update(cursor=None,take=3)
            def complete(*args):
                result=I['_response'](*args)
                if concurrent=='missing':
                    ledger.pop(next(iter(ledger)))
                else:
                    with patch.dict(scope,_response=I['_response']):
                        assert respond(alternative,ctx,ledger)['status']==200
                state.update(ledger)
                return result
            state={}
            with patch.dict(scope,_response=complete):
                refusal=respond(q,ctx,ledger)
            assert refusal['status']==(403 if concurrent=='missing' else 409)
            assert refusal['data'] is refusal['snapshot'] is None and state==ledger
            count+=1
    q,_=pairs[0]
    for changed,expected in [({'active':False},410),({'watermark':2},409),
                             ({'snapshot':'other'},403),({'active':False,'watermark':2},410),
                             ({'send':False,'active':False},403)]:
        ctx=issue()
        ledger={}
        malformed=dict(q,body=dict(q['body'],take=0))
        def complete(*args):
            result=I['_response'](*args)
            assert result['status']==422
            ctx.update(changed)
            return result
        with patch.dict(scope,_response=complete):
            reply=respond(malformed,ctx,ledger)
        assert reply['status']==expected and reply['data'] is reply['snapshot'] is None and not ledger
    print('A36',count,'independent and simultaneous receipts; 5 changes before an unsuccessful handoff')


def check_conditional_sources():
    """A37. Hold the directory alone fixed, then change an authorized qualification input."""
    respond=I['response']
    namespace=respond.__globals__
    issuer=I['A']
    count=0
    for change,source,field,new in [('late','a','free_ms',1522001),('lateReceipt','a','receipt_ms',1522001),
                                  ('surveyGap','f','survey',True),('once','c','route','outer'),
                                  ('outcomeGap','c','arrival','1803'),('whatif','a','proposed_ms',1522001)]:
        ctx=I['issue'](change)
        ledger={}
        page=respond(I['first'],ctx,ledger)
        q=dict(I['first'],key='seal',op='freeze',snapshot=page['snapshot'],
               body=dict(selection=page['data']['selection'],purpose='discovery'))
        answer=respond(q,ctx,ledger)
        assert answer['status']==200
        saved=deepcopy(ledger)
        entry=issuer['data']['variants'][change][source]
        used=field in ('free_ms','receipt_ms','survey')
        qualify=issuer['qualify']
        def transient(case):
            with patch.dict(entry,{field:new}):
                return qualify(case)
        def complete(*args):
            result=I['_response'](*args)
            entry[field]=new
            return result
        for phase in ('during','after'):
            for preexisting in ({},saved):
                ledger=deepcopy(preexisting)
                with patch.dict(entry,{}):
                    with (patch.dict(issuer,qualify=transient) if phase=='during' else
                          patch.dict(namespace,_response=complete)):
                        result=respond(q,ctx,ledger)
                    if used:
                        assert result['status']==410 and ledger==preexisting,(change,phase,result)
                        assert result['data'] is result['snapshot'] is None
                    else:
                        assert result==answer
                    assert respond(I['first'],ctx,deepcopy(saved))==page
                assert respond(q,ctx,ledger)==answer and issuer['qualification_receipt'].get() is None
                count+=1
    for change in ('base','withdraw'):
        fact='F1' if change=='base' else 'F1-withdraw'
        ctx=I['issue'](change)
        ledger={}
        page=respond(I['first'],ctx,ledger)
        q=dict(I['first'],key='seal',op='freeze',snapshot=page['snapshot'],
               body=dict(selection=page['data']['selection'],purpose='discovery'))
        answer=respond(q,ctx,ledger)
        assert answer['status']==200
        saved=deepcopy(ledger)
        amendments=I['prior_editions']
        prior=issuer['registered_prior'](fact)
        assert sha(prior)==amendments[fact]
        revision=sha(dict(prior,release_ms=prior['release_ms']+1))
        for target,value,expected in [(fact,revision,410),(fact,None,503),
                                     ('F1-withdraw' if change=='base' else 'F1',None,200)]:
            def complete(*args):
                result=I['_response'](*args)
                amendments[target]=value
                return result
            for preexisting in ({},saved):
                ledger=deepcopy(preexisting)
                with patch.dict(amendments,{}):
                    with patch.dict(namespace,_response=complete):
                        result=respond(q,ctx,ledger)
                    assert result['status']==expected,(change,target,value,result)
                    if expected==200:
                        assert result==answer
                    else:
                        assert ledger==preexisting and result['data'] is result['snapshot'] is None
                    assert respond(I['first'],ctx,deepcopy(saved))==page
                    assert respond(q,ctx,ledger)==result
                assert respond(q,ctx,ledger)==answer
                count+=1
    print('A37',count,'issuer editions and actual amendments, unused studies or later stages, suspension and recovery')


def check_read_budget():
    """A38. The authority of a prefix does not expand when confirming its edition."""
    issuer=I['A']
    respond=I['response']
    provider=issuer['qualify'].__globals__
    trace=[]
    def record(grant,request,*args):
        assert grant['scope']==['observed-prefix'] and request['part']=='prefix'
        trace.append(request['key'])
        return issuer['transfer'](grant,request,*args)
    count=0
    for change in sorted(issuer['CHANGES']):
        ctx=I['issue'](change)
        ledger={}
        reference=issuer['qualify'](change)
        with patch.dict(provider,transfer=record):
            query=I['first']
            members=[]
            while True:
                page=respond(query,ctx,ledger)
                assert page['status']==200 and trace==[]
                members.extend(r['match'] for r in page['data']['matches'])
                if page['data']['next'] is None:
                    break
                query=dict(query,key='p'+str(len(members)),snapshot=page['snapshot'],
                           body=dict(query['body'],cursor=page['data']['next']))
            assert members==[row['match'] for row in reference['intake']]
            request=dict(query,key='seal',op='freeze',
                         body=dict(selection=page['data']['selection'],purpose='discovery'))
            first=respond(request,ctx,ledger)
            assert trace==['q1','q1'] and first['data']['freeze']==reference['freeze']
            trace.clear()
            assert respond(request,ctx,ledger)==first and trace==['q1','q1']
            trace.clear()
        count+=1
    pairs=I['read'](K/'10A-wire.json')['base']
    for q,_ in pairs:
        for field,value in [('rev','V2'),('tick_ms',2)]:
            def complete(*args):
                result=I['_response'](*args)
                issuer['data']['protocol'][field]=value
                return result
            ledger={}
            with patch.dict(issuer['data']['protocol'],{}),patch.dict(respond.__globals__,_response=complete):
                result=respond(q,I['issue'](),ledger)
            if field=='rev' or q['op']=='freeze':
                assert result['status']==409 and not ledger
            else:
                assert result['status']==200
    print('A38',count,'complete studies, directory only and two q1 calls per freeze or replay; 8 protocol revisions')



def check_registration():
    """A39. The method signature cannot be inferred from a mutable or freshly loaded candidate."""
    p=A['data']['protocol']
    anchor='6e8bd77252965bddd0418d72a53cfac368c8fdafd8e0f1ddb36335005f79191c'
    directory={'study','rev','id','source','map','view','build','unit'}
    assert len(p)==32 and sha(p)==anchor==A['V1_PROTOCOL_SHA256']
    assert {k:p[k] for k in directory}==A['V1_DIRECTORY']
    assert sha(A['V1_DIRECTORY'])=='80e3500f96b2df6946f638b03e878f16c4ea05dd8d66568efd14af0e5f9bcdc8'
    base=build()
    previous={r['source']:r for r in base['rows']}
    checks=[(build,()),(A['qualify'],()),(A['roster'],()),(A['get_row'],('c',)),
            (A['get_rows'],([],'base',previous)),(A['compose'],('base',base['rows'])),
            (A['revisions_equal'],(base,))]
    def unopened(*args,**kwargs):
        raise AssertionError('wrong N19 opened the teaching observations')
    count=0
    for field,value in p.items():
        alt={str:value+'-updated' if type(value) is str else '',bool:False,int:2,list:[]}[type(value)]
        changed=dict(p,**{field:alt})
        missing={k:v for k,v in p.items() if k!=field}
        for record in (changed,missing):
            for mode in ('active','in_use','both'):
                # The supplier can replace its object, amend the one already in use, or change both.
                live=record if mode!='in_use' else p
                held=record if mode!='active' else p
                with patch.dict(env,data=dict(A['data'],protocol=live),protocol=held):
                    assert not A['protocol_ok']() and not A['protocol_ok'](base)
                    assert A['protocol_ok'](directory_only=True) is (field not in directory)
                    with patch.dict(env,raw=unopened,ask=unopened,signals=unopened):
                        for fn,args in checks:
                            assert refuses(fn,*args)=='PREFIX_DRIFT',(field,mode,fn.__name__)
                    if field in directory:
                        assert refuses(lambda:A['roster'](directory_only=True))=='PREFIX_DRIFT'
                    else:
                        assert len(A['roster'](directory_only=True)['intake'])==9
                    count+=1
    # Python equality alone accepts True == 1 and 0 == False. A tuple can stringify like a JSON list.
    for patch_value in (dict(inclusive=1),dict(tick_ms=True),dict(error_ms=False),
                        dict(stratum=tuple(p['stratum'])),dict(unregistered='extra')):
        with patch.dict(p,patch_value):
            assert refuses(A['qualify'])=='PREFIX_DRIFT'
    for name,value in [('study','another'),('rev','V2'),('protocol','0'*64),('purpose','holdout'),
                       ('watermark',True)]:
        wrong=dict(base,**{name:value})
        assert not A['protocol_ok'](wrong) and refuses(A['revisions_equal'],wrong)=='PREFIX_DRIFT'
    with patch.dict(A['data'],protocol_v2=dict(p,rev='V2',id='N19/R-FERRY/V2')):
        assert build()==base and A['revisions_equal'](base)
    print('A39',count,'N19 changes and omissions x 7 paths, five type/schema and five envelope cases, separate V2')


def check_initial_edition():
    """A40. Start up with a different registration. The first file read is not a method declaration."""
    import json
    original=Path.read_text
    def initial(path,*args,**kwargs):
        text=original(path,*args,**kwargs)
        if path.name!='10A-data.json':
            return text
        doc=json.loads(text)
        if field is None:
            del doc['protocol']
        else:
            doc['protocol'][field]=value
        return json.dumps(doc,ensure_ascii=False)
    pairs=I['read'](K/'10A-wire.json')['base']
    count=0
    for field,value,directory in [(None,None,False),('rev','V2',False),('id','N19/R-FERRY/V2',False),
                                  ('map','new',False),('tick_ms',2,True),('inclusive',False,True),
                                  ('outcome','before handover',True),('purpose','holdout',True)]:
        with patch.object(Path,'read_text',initial):
            local=runpy.run_path(str(K/'10A-index.py'))
        assert refuses(local['A']['build'])=='PREFIX_DRIFT'
        for request,answer in pairs:
            book={}
            result=local['response'](request,local['issue'](),book)
            if directory and request['op']=='search':
                assert result==answer and len(book)==1
            else:
                assert result['status']==409 and result['data'] is result['snapshot'] is None and not book
            count+=1
    print('A40',count,'cold-start pages and freezes across eight registration states; no V1 report')


def check_registration_handoffs():
    """A41. The last real supply to a stage can change the registration. Stop at this stage."""
    base=build()
    prior={r['source']:r for r in base['rows']}
    reads={'qualify':(A['qualify'],(),'pp'),'fresh':(build,(),'ppaparpar'),
           'reuse':(A['get_rows'],([],'base',prior),'paparpar'),
           'verify':(A['revisions_equal'],(base,),'paparpar'),
           'point':(get_row,('a',),'ppaparpar')}
    protocol=A['data']['protocol']
    count=0
    for mode,(fn,args,trace) in reads.items():
        for index in range(1,len(trace)+1):
            seen=[]
            def supply(grant,fact,part,previous):
                result=A['ask'](grant,fact,part,previous)
                seen.append(part[0])
                if len(seen)==index:
                    protocol['tick_ms']=2
                return result
            def columns(name,*args):
                if len(seen)>=index and name.startswith('10A-'):
                    assert name[4]==seen[-1],(mode,index,name)
                return A['raw'](name,*args)
            with patch.dict(protocol,{}),patch.dict(env,ask=supply,raw=columns):
                assert refuses(fn,*args)=='PREFIX_DRIFT',(mode,index)
                assert ''.join(seen)==trace[:index],(mode,index,seen)
            assert A['phase'].get() is None
            count+=1
    # A temporary edition that exists only while the supplier is in the call must still be refused.
    def temporary(name,part=None):
        def read(*args,**kwargs):
            nonlocal touched
            stage=args[2] if name=='ask' else args[0] if name in ('raw','signals','projection_revisions') else None
            if stage==part and not touched:
                touched=True
                with patch.dict(protocol,inclusive=False):
                    return A[name](*args,**kwargs)
            return A[name](*args,**kwargs)
        return read
    scenarios=[('raw','10A-'+p+'.csv') for p in ('prefix','action','result')]
    scenarios+=[(n,p) for n in ('signals','projection_revisions','ask') for p in ('prefix','action','result')]
    scenarios+=[(n,None) for n in ('prefix','freeze','attach','seal_choices','outcome','finish',
                                    'verify_prefix','verify_choices','verify_results','verify_simulation')]
    transients=0
    for name,part in scenarios+[('reuse_result',None)]:
        mode='reuse' if name=='reuse_result' else 'fresh'
        touched=False
        fn,args,_=reads[mode]
        with patch.dict(env,{name:temporary(name,part)}):
            assert refuses(fn,*args)=='PREFIX_DRIFT' and touched,(name,part)
        transients+=1
    for name in ('verify_prefix','verify_choices','verify_results'):
        touched=False
        with patch.dict(env,{name:temporary(name)}):
            assert refuses(A['revisions_equal'],base)=='PREFIX_DRIFT' and touched
        transients+=1
    assert build()==base and A['revisions_equal'](base)
    print('A41',count,'actual delivery boundaries and',transients,'transient variants; no later stage or stale result')


def check_registration_return():
    """A42. FG-03 both starts and arrives exactly at the two inclusive limits of this protocol."""
    original=build()
    row=next(r for r in original['rows'] if r['source']=='d')
    assert row['start_ms']==row['latest_ms']==1518000 and row['adopt'] is True
    assert row['arrival_ms']==row['deadline_ms']==1560000 and row['on_time'] is True
    assert not row['start_ms']<row['latest_ms'] and not row['arrival_ms']<row['deadline_ms']
    current=I['A']['data']['protocol']
    respond=I['response']
    cases=0
    for change in ('base','late','withdraw','omit5'):
        ledger={}
        ctx=I['issue'](change)
        page=respond(I['first'],ctx,ledger)
        lock=dict(I['first'],key='confirm',op='freeze',snapshot=page['snapshot'],
                  body=dict(purpose='discovery',selection=page['data']['selection']))
        receipt=respond(lock,ctx,ledger)
        history=deepcopy(ledger)
        assert receipt['status']==200
        for changed in (dict(rev='V2'),dict(rev='V2',id='N19/R-FERRY/V2'),dict(inclusive=False),dict(tick_ms=2)):
            with patch.dict(current,changed):
                for req in (lock,dict(lock,key='current')):
                    reply=respond(req,ctx,ledger)
                    assert reply['status']==409 and reply['data'] is reply['snapshot'] is None
                    assert respond(req,dict(ctx,active=False),ledger)['status']==410
                    assert ledger==history
                    cases+=1
            assert respond(lock,ctx,ledger)==receipt and ledger==history
    print('A42',cases,'new and previously accepted freezes conflict on active edition mismatch; retirement and restoration')


if __name__ == '__main__':
    I['seat_exercise']()
    I['group_exercise']()
    I['wire_exercise']()
    check_catalog()
    check_timing()
    check_evidence()
    check_ferry()
    check_views()
    check_goals()
    check_blind()
    check_missing_times()
    check_prior_grant()
    check_arrivals()
    check_upstream()
    check_supplement()
    check_copies()
    check_last_read()
    check_time_cells()
    check_time_drift()
    check_revisions()
    check_intermediate_versions()
    check_receipt_versions()
    check_task_revisions()
    check_attempts()
    check_decisions()
    check_parent_chain()
    check_point_scope()
    check_reused_action()
    check_start_domain()
    check_live_reads()
    check_handoffs()
    check_amendments()
    check_study_lifetime()
    check_conditional_record()
    check_conditional_sources()
    check_read_budget()
    check_registration()
    check_initial_edition()
    check_registration_handoffs()
    check_registration_return()
