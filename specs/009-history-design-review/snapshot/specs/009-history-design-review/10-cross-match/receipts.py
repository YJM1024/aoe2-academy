"""study/1 两个单次读口的受理记录演练。由服务端提供身份与完整历史，不从请求读权。"""
from pathlib import Path
from copy import deepcopy
import runpy
K=Path(__file__).resolve().parent
D=runpy.run_path(str(K/'10D-check.py'))
R=runpy.run_path(str(K/'research.py'))
digest=R['digest']

def token(t):
    return type(t) is str and bool(t.strip())

def dispatch(request,role,op,book,once,final,source,recheck):
    # 单读产生的是待发结果。完成投影之后、写入受理账之前，再核当前两端。
    prior=deepcopy(book) if type(book) is dict else None
    pending=dict(prior) if prior is not None else None
    result=prepare(request,role,op,pending,once,final,source)
    def stop(code):
        return dict(wire='study/1',key=result['key'],status=code,
                    code={403:'DENIED',409:'CONFLICT',410:'RETIRED'}[code],data=None,snapshot=None)
    if result['status']==403:return result
    checked=recheck(result['status']==200)
    if checked!=200:return stop(checked)
    if result['status']==200:
        # 仅演练同步纯读。真实服务应按来源修订和受理键原子复核，不能重发写操作。
        revision=source['revision']
        confirmed=once(request)
        if confirmed['status']==403:return stop(403)
        checked=recheck(confirmed['status']==200)
        if checked!=200:return stop(checked)
        if confirmed['status']!=200:return confirmed
        if revision!=source['revision'] or digest(result)!=digest(confirmed):return stop(410)
        if book!=prior:return stop(409)
        book.update(pending)
    return result

def prepare(request,role,op,book,once,final,source):
    """固定主体内重放。同题重算仅限纯读，每次均从服务侧快照重验，绝不返回旧缓存的正文。"""
    q=request if type(request) is dict else {}
    key=q.get('key')
    def refuse(code):
        return dict(wire='study/1',key=key if token(key) else None,status=code,
                    code={403:'DENIED',409:'CONFLICT',410:'RETIRED',422:'INVALID'}[code],
                    data=None,snapshot=None)
    if type(book) is not dict or type(role) is not dict or q.get('op')!=op or final is not True:
        return refuse(403)
    actor=[role.get(name) for name in ['tenant','subject','purpose']]
    epoch=role.get('epoch')
    if not all(map(token,actor)) or type(epoch) is not int or epoch<1:
        return refuse(403)
    if not token(key):
        result=once(q)
        return refuse(403 if result['status']==403 else 422)
    scope=(*actor,op,key)
    saved=book.get(scope)
    if scope in book:
        if (type(saved) is not tuple or len(saved)!=4 or type(saved[0]) is not int or
                saved[0]!=epoch or type(saved[1]) is not dict or not token(saved[2])
                or digest([scope,*saved[:3]])!=saved[3]):
            return refuse(403)
        # 在同代换体的情况下，原对象与目标都须核权，不能以新读的权限取得旧件。
        if digest(saved[1])!=digest(q):
            old=once(saved[1])
            # 409 是有权看到的资料冲突。仍须核新目标，不能把旧资料冲突改报失权。
            if old['status'] not in (200,409,410):return refuse(403)
    fresh=once(q)
    if fresh['status']==403:return fresh
    if fresh['status']!=200:return fresh
    # 原件修订与可见回包分别绑定。投影相同不能证明被隔离的原件未变。
    if not token(source.get('revision')):return refuse(403)
    binding=digest([source['revision'],fresh])
    if saved is not None:
        if digest(saved[1])!=digest(q):return refuse(409)
        if saved[2]!=binding:return refuse(410)
    else:
        receipt=(epoch,deepcopy(q),binding)
        book[scope]=(*receipt,digest([scope,*receipt]))
    return fresh

def research(q,grant,book,final=True):
    auth=grant if type(grant) is dict else {}
    role=dict(tenant=auth.get('tenant'),subject=auth.get('target'),
              purpose=auth.get('use'),epoch=auth.get('epoch'))
    source={}
    issued=deepcopy(auth)
    def recheck(sending):
        if not R['same_grant'](issued,auth):return 403
        code=200
        if issued.get('study')=='R-EC':
            sections=source.get('selections',[])
            if sections:
                union=tuple(x for group in sections for x in group)
                witness=[]
                if not R['source_allowed'](issued,union,witness=witness):return 403
                # 只要涉及已受理的旧件，两端读权都须核。仅成功投影需要核发件修订。
                if sending:
                    code=R['confirm_ec'](witness[0],sections[-1],source['revision'])
                if not R['ec_allowed'](union):return 403
        else:
            if not R['source_allowed'](issued):return 403
            if sending:
                code=R['confirm_ferry'](source['bundle'],R['provider'],R['analysis'])
                if not R['source_allowed'](issued):return 403
                if code!=403 and not R['same_ferry_protocol'](source['bundle'],R['provider'],R['analysis']):code=409
        return code if R['same_grant'](issued,auth) else 403
    return dispatch(q,role,'research_view',book,
                    lambda query:R['read'](query,auth,source=source),final,source,
                    recheck)

def effect(q,src,first,last,book,valid=True):
    issued=deepcopy([first,last])
    def recheck(sending):
        def current():
            return D['registered'](src) and R['same_grant'](issued,[first,last])
        if not current():return 403
        # The effect endpoint answered with its own calculator. The separate research
        # projection cannot supply or withdraw that calculation's study definition.
        code=R['confirm_ferry'](src,D['A'],D['D']) if sending else 200
        if not current() or code==403:return 403
        if sending and not R['same_ferry_protocol'](src,D['A'],D['D']):return 409
        return code
    return dispatch(q,first,'effect',book,
                    lambda query:D['trial_reply'](query,src,first,last,valid),True,
                    dict(revision=src.get('observed_digest') if type(src) is dict else None),
                    recheck)

def upstream_trials(data,check):
    # 资料方和接收者各有独立许可。插入源端拒绝，不能落账、返回旧件或暗示退役。
    provider=R['get'].__globals__
    sessions=provider['wire']['sessions']
    transfer=provider['transfer']
    for name in ('baseline','late','gap','withdraw','omit5','regrant'):
        c=data['cases'][name]
        q=c['request']
        g=data['grants'][c['given']]
        ledger={}
        base=research(q,g,ledger)
        check(base,200)
        saved=deepcopy(ledger)
        tag='s5' if name=='withdraw' else 's1'
        allowed=sessions[tag]
        grants=provider['data']['issued_grants']
        issuer=g['case'] if g['case'] in ('withdraw','omit5','recover') else 'base'
        signed=grants[issuer]
        try:
            for field in ('observed-prefix','observed-action','observed-result'):
                grants[issuer]=dict(signed,scope=[x for x in signed['scope'] if x!=field])
                check(research(q,g,ledger),403)
                assert ledger==saved
            grants[issuer]=dict(signed,scope=[x for x in signed['scope'] if x!='observed-global'])
            assert research(q,g,ledger)==base
            grants[issuer]=signed
            for alt in ('s2','s3','s4','s6'):
                sessions[tag]=sessions[alt]
                for b in ({},ledger):
                    check(research(q,g,b),403)
                    check(research(dict(q,rev='bad'),g,b),403)
                    if name=='withdraw':
                        check(research(dict(q,key='fresh',snapshot='Ferry-1'),g,b),403)
                    assert not b if b is not ledger else b==saved
            sessions[tag]=allowed
            for part in ('prefix','action','result'):
                calls=[]
                def revoke(auth,req,*args):
                    calls.append(req['part'])
                    return transfer(sessions['s2'] if req['part']==part else auth,req,*args)
                provider['transfer']=revoke
                for b in ({},ledger):
                    calls.clear()
                    check(research(q,g,b),403)
                    assert calls[-1]==part
                    assert not b if b is not ledger else b==saved
            # 三项均成功，但发出前来源端撤权。
            def last(auth,req,*args):
                ans=transfer(auth,req,*args)
                if req['part']=='result':sessions[tag]=sessions['s2']
                return ans
            provider['transfer']=last
            check(research(q,g,ledger),403)
            assert ledger==saved
        finally:
            grants[issuer]=signed
            sessions[tag]=allowed
            provider['transfer']=transfer
        assert research(q,g,ledger)==base

def before_send(data,check):
    current=data['cases']['baseline']['request']
    auth=data['grants']['research']
    src=D['build']()
    reader=D['reader'](src)
    for service,name,authority,fn in [
        (R,'read',R['provider'],lambda b:research(current,auth,b)),
        (D,'trial_reply',D['A'],lambda b:effect(D['fixtures']['request'],src,reader,reader,b))]:
        sessions=authority['wire']['sessions']
        previous=sessions['s1']
        once=service[name]
        book={}
        check(fn(book),200)
        for b in [book,{}]:
            saved=deepcopy(b)
            def revoked(*args,**kwargs):
                ans=once(*args,**kwargs)
                assert ans['status']==200
                sessions['s1']=sessions['s2']
                return ans
            try:
                service[name]=revoked
                check(fn(b),403)
                assert b==saved
            finally:
                service[name]=once
                sessions['s1']=previous
            check(fn(b),200)

def ec_source_trials(data,check):
    # 取证方只能按本次所需原局和列读取。拒绝发生在任何时点均不可写新账。
    env=R['read'].__globals__
    material,original,issue=env['sample'],R['read'],env['ec_grant']
    def unavailable(*a,**kw):raise PermissionError('DENIED')
    def one(name):
        c=data['cases'][name]
        return c['request'],data['grants'][c['given']]
    for name in ('expansion','pay_early','pay_late','pay_tie'):
        q,g=one(name)
        book={}
        first=research(q,g,book)
        check(first,200)
        old=deepcopy(book)
        need=q['body'].get('match')
        try:
            for game in env['EC_GAMES']:
                for field in env['EC_FIELDS']:
                    grant=deepcopy(issue)
                    env['ec_grant']=grant
                    grant['rows'][game][field]=False
                    blocks=not need or need==game and field=='prefix'
                    if blocks:
                        # 缺权时不接触业务原件。
                        def forbidden():raise AssertionError('unauthorized fetch')
                        env['sample']=forbidden
                        check(research(q,g,book),403)
                        check(research(dict(q,rev='V2'),g,{}),403)
                        env['sample']=material
                    else:
                        assert research(q,g,book)==first
                    assert book==old
            for key,wrong in [('epoch',True),('epoch',2),('tenant','x'),('subject','editor'),
                              ('use','lesson'),('rule','ER2'),('snapshot',None),('rows',{})]:
                env['ec_grant']=dict(issue,**{key:wrong})
                check(research(q,g,book),403)
                check(research(dict(q,rev='V2'),g,{}),403)
            for moment in ('source','grant','reader'):
                for ledger in ({},book):
                    before=deepcopy(ledger)
                    auth=deepcopy(g)
                    def mid(*args,**kwargs):
                        ans=original(*args,**kwargs)
                        assert ans==first
                        if moment=='source':env['sample']=unavailable
                        if moment=='grant':env['ec_grant']=None
                        if moment=='reader':auth['rights']=[]
                        return ans
                    env['ec_grant']=issue
                    R['read']=mid
                    check(research(q,auth,ledger),403)
                    R['read']=original
                    check(research(dict(q,key='unknown',rev='V2'),auth,ledger),403)
                    assert ledger==before
                    env['sample']=material
        finally:
            env['sample']=material
            env['ec_grant']=issue
            R['read']=original
        assert research(q,g,book)==first
    # 同键原来查第一局，后来改查第二局。只撤回原局读权须优先拒绝。
    q,g=one('pay_early')
    q2,_=one('pay_late')
    book={}
    check(research(q,g,book),200)
    try:
        env['ec_grant']=deepcopy(issue)
        env['ec_grant']['rows']['EC-01']['prefix']=False
        check(research(dict(q2,key=q['key']),g,book),403)
        check(research(q2,g,book),200)
    finally:env['ec_grant']=issue

def projection_trials(data,check):
    # 取证内部撤销接收登记。首读、受理后重放，初取及复取时均要保留旧账。
    env=R['read'].__globals__
    n=0
    for name in ('baseline','pay_early','expansion'):
        case=data['cases'][name]
        q,g=case['request'],data['grants'][case['given']]
        fn='observations' if q['body']['view']=='observations' else 'qualify_prefix'
        book={}
        check(research(q,g,book),200)
        original=env[fn]
        for b in (book,{}):
            saved=deepcopy(b)
            calls=[]
            def probe(*a,**kw):
                record=original(*a,**kw)
                calls.append(1)
                if len(calls)==when:
                    if field=='*':auth.clear()
                    else:del auth[field]
                return record
            def count(*a,**kw):
                calls.append(1)
                return original(*a,**kw)
            try:
                env[fn]=count
                check(research(q,g,deepcopy(b)),200)
                steps=len(calls)
                assert steps>=2
                env[fn]=probe
                for when in range(1,steps+1):
                    for field in ['*',*g]:
                        calls=[]
                        auth=deepcopy(g)
                        check(research(q,auth,b),403)
                        assert len(calls)==when and b==saved
                        n+=1
            finally:env[fn]=original
    print('reader withdrawals at internal projection boundaries',n)

def final_source_trials(data,check):
    env=R['read'].__globals__
    get=env['sample']
    n=0
    for name in ('expansion','pay_early','pay_late','pay_tie'):
        case=data['cases'][name]
        q,g=case['request'],data['grants'][case['given']]
        book={}
        check(research(q,g,book),200)
        for b in (book,{}):
            saved=deepcopy(b)
            for at in range(3,9):
                for event,code in [('withdraw',403),('wrong',409),('new',410)]:
                    calls=[]
                    def change():
                        calls.append(1)
                        doc=get()
                        if len(calls)>=at:
                            if event=='withdraw':raise PermissionError('DENIED')
                            if event=='new':doc['plan']['wood']+=10
                            else:doc['rules']='ER2'
                        return doc
                    env['sample']=change
                    try:
                        check(research(q,g,b),code)
                        assert len(calls)>=at and b==saved
                        n+=1
                    finally:env['sample']=get
        assert research(q,g,book)==case['response']
    # 当前或旧目标失权优先于旧行冲突，其他合法目标仍能用新键读取。
    grant=env['ec_grant']
    for old,new in [('pay_early','pay_late'),('pay_late','pay_tie'),('pay_tie','pay_early')]:
        q=data['cases'][old]['request']
        z=data['cases'][new]['request']
        g=data['grants'][data['cases'][old]['given']]
        book={}
        check(research(q,g,book),200)
        saved=deepcopy(book)
        for fault in ('type','missing','duplicate'):
            doc=get()
            item,=[v for v in doc['rows'] if v['game']==q['body']['match']]
            if fault=='type':item['slots']=True
            if fault=='missing':doc['rows'].remove(item)
            if fault=='duplicate':doc['rows'].append(deepcopy(item))
            try:
                env['sample']=lambda:doc
                check(research(q,g,book),409)
                check(research(z,g,{}),200)
                for deny in (None,q['body']['match'],z['body']['match']):
                    env['ec_grant']=deepcopy(grant)
                    if deny:env['ec_grant']['rows'][deny]['prefix']=False
                    check(research(dict(z,key=q['key']),g,book),403 if deny else 409)
                    assert book==saved
                    n+=1
            finally:
                env['sample']=get
                env['ec_grant']=grant
    print('EC source changes and target switches',n)

def validation_order(data,check):
    # 两次读取和两次提交前复核中，经济观察的列、时钟和工作轨必须有一致语义。
    env=R['read'].__globals__
    original=env['sample']
    n=0
    faults=(dict(order=True),dict(order=101001),dict(start=-1),dict(start=99999),
            dict(start=126001),dict(work_closed=1),dict(building_done=100500),
            dict(building_done=130001),dict(tech_done=True),dict(tech_done=130001),
            dict(first_work=129999),dict(first_work=140001),dict(delivered=True),dict(delivered=120000))
    for name in ('expansion','pay_early'):
        example=data['cases'][name]
        q=example['request']
        auth=data['grants'][example['given']]
        entries={}
        expected=research(q,auth,entries)
        check(expected,200)
        for prior in (entries,{}):
            for patch in faults:
                for step in range(1,9):
                    visits=[]
                    def update():
                        v=original()
                        visits.append(True)
                        if len(visits)>=step:v['rows'][0].update(patch)
                        return v
                    try:
                        env['sample']=update
                        book=deepcopy(prior)
                        answer=research(q,auth,book)
                        assert len(visits)>=step
                        if name=='expansion':
                            check(answer,409)
                            assert book==prior
                        else:
                            assert expected==answer and book==entries
                        n+=1
                    finally:env['sample']=original
        assert research(q,auth,entries)==expected
    print('independent of time of invalid work record, observation vs prefix',n)

def registration_trials(data,check):
    """Study V1 distinguishes the method on file from a new version or a changed endpoint."""
    from unittest.mock import patch
    item=data['cases']['baseline']
    req=item['request']
    grant=data['grants'][item['given']]
    source=D['build']()
    original=D['reader'](source)
    other=data['cases']['expansion']
    eq,eg=other['request'],data['grants'][other['given']]
    changes=({'rev':'V2'},{'rev':'V2','id':'N19/R-FERRY/V2'},{'inclusive':False},
             {'option':'short'},{'tick_ms':2},{'purpose':'validation'},
             {'adopt':'by order'},{'outcome':'first team arrival < D'})
    for kind in ('research','effect'):
        if kind=='research':
            issuer=R['provider']
            q=req
            def call(request,ledger):
                return research(request,grant,ledger)
        else:
            issuer=D['A']
            q=D['fixtures']['request']
            def call(request,ledger):
                return effect(request,source,original,original,ledger)
        ledger={}
        initial=call(q,ledger)
        check(initial,200)
        kept=deepcopy(ledger)
        current=issuer['data']['protocol']
        for change in changes:
            with patch.dict(current,change):
                check(call(q,ledger),409)
                check(call(dict(q,key='read-again'),ledger),409)
                assert ledger==kept
                if kind=='research':
                    check(R['read'](q,grant),409)
                    check(research(q,data['grants']['withdraw'],{}),410)
                    check(research(q,data['grants']['withdraw'],ledger),403)
                    check(research(q,dict(grant,retired=[q['snapshot']]),{}),403)
                    check(research(q,dict(grant,rights=[]),ledger),403)
                else:
                    check(effect(q,source,original,original,ledger,False),410)
            assert ledger==kept
        # The same original is still usable when its actual V1 supply is restored.
        assert call(q,ledger)==initial and ledger==kept
        # Deliver a registration amendment just after the last source confirmation.
        confirm=R['confirm_ferry']
        for reuse in (False,True):
            records=[]
            def replace(bundle,service,calculator):
                status=confirm(bundle,service,calculator)
                records.append(status)
                if len(records)==2:current['inclusive']=False
                return status
            copy=deepcopy(kept if reuse else {})
            before=deepcopy(copy)
            with patch.dict(current,{}),patch.dict(R,confirm_ferry=replace):
                check(call(q,copy),409)
                assert records==[200,200] and copy==before
            assert call(q,copy)==initial and copy==kept
    with patch.dict(R['provider']['data']['protocol'],inclusive=False):
        assert research(eq,eg,{})==other['response']
    print('R-FERRY: 8 study changes, two consumers, current and new keys, four changes at issue, independent R-EC')

def report_handoff(data,check):
    """Use the source and calculation that actually made this report."""
    from unittest.mock import patch
    from itertools import product
    packet=D['build']()
    viewer=D['reader'](packet,audit=True)
    q0=D['fixtures']['request']
    study=data['cases']['baseline']
    # These are local copies. A correction to the shared upstream applies to both.
    services={'effect':(D['A'],D['D']),'research':(R['provider'],R['analysis'])}
    changes=[{'inclusive':False},{'rev':'V2','id':'N19/R-FERRY/V2'},{'tick_ms':2}]
    confirm=R['confirm_ferry']
    checks=0
    for mode in ('summary','detail','observations'):
        if mode=='observations':
            service='research'
            def issue(book):
                return research(study['request'],data['grants'][study['given']],book)
        else:
            service='effect'
            q=dict(q0,key='study-'+mode,body=dict(q0['body'],view=mode))
            def issue(book):
                return effect(q,packet,viewer,viewer,book)
        full={}
        answer=issue(full)
        check(answer,200)
        for which,position,prior,change in product(services,('source','analysis'),(False,True),changes):
            pair=services[which]
            protocol=pair[0]['data']['protocol'] if position=='source' else pair[1]['DESIGN']['protocol']
            marks=[]
            def amend(bundle,issuer,calculator):
                assert issuer is services[service][0] and calculator is services[service][1]
                verdict=confirm(bundle,issuer,calculator)
                marks.append(verdict)
                if len(marks)==2:protocol.update(change)
                return verdict
            book=deepcopy(full if prior else {})
            before=deepcopy(book)
            with patch.dict(protocol,{}),patch.dict(R,confirm_ferry=amend):
                sent=issue(book)
                assert marks==[200,200]
                if service==which:
                    check(sent,409)
                    assert book==before
                else:assert sent==answer and book==full
            assert issue(book)==answer and book==full
            checks+=1
    print('R-FERRY: actual and independent editions, ordered summaries, details and observations',checks)

def exercise():
    def check(result,expected):
        assert result['status']==expected,(result['status'],expected)
        if expected!=200:assert result['data'] is result['snapshot'] is None
    data=R['dat']()
    registration_trials(data,check)
    report_handoff(data,check)
    ec_source_trials(data,check)
    projection_trials(data,check)
    final_source_trials(data,check)
    validation_order(data,check)
    before_send(data,check)
    upstream_trials(data,check)
    grants=data['grants']
    base=data['cases']['baseline']['request']
    for key in [base['key'],'example-837']:
        q=dict(base,key=key)
        book={}
        check(research(q,grants['research'],book),200)
        checkpoint=deepcopy(book)
        check(research(q,grants['research'],book),200)
        check(research(q,grants['research'],book,False),403)
        check(research(q,grants['research'],None),403)
        for alias in ['recover','omit5','withdraw']:
            grant=grants[alias]
            now=dict(q,snapshot=grant['active'])
            for trial in [now,q,dict(now,rev='V9')]:
                check(research(trial,grant,book),403)
            check(research(dict(now,key='new'),grant,{}),200)
        check(research(dict(q,key='fresh'),grants['withdraw'],book),410)
        check(research(q,grants['some'],book),403)
        assert checkpoint==book
        check(research(dict(q,key='new',snapshot=grants['recover']['active']),grants['recover'],book),200)
    # 同代、同键、同体并不足够。签发结果必须可用，异体不得替换原受理。
    prefix=data['cases']['pay_early']['request']
    new=data['cases']['pay_late']['request']
    book={}
    check(research(prefix,grants['lesson'],book),200)
    check(research(dict(new,key=prefix['key']),grants['lesson'],book),409)
    check(research(dict(new,key=prefix['key']),dict(grants['lesson'],matches=['EC-02']),book),403)
    key=next(iter(book))
    book[key][1]['body']['match']='EC-05'
    check(research(prefix,grants['lesson'],book),403)
    check(research(new,grants['lesson'],book),200)
    # 同一局的前缀重取不能成为探测后来完工或送达时间的途径。
    local={}
    first=research(prefix,grants['lesson'],local)
    check(first,200)
    env=R['read'].__globals__
    original=env['sample']
    change=original()
    row,=[x for x in change['rows'] if x['game']==prefix['body']['match']]
    try:
        env['sample']=lambda:change
        all_rows=data['cases']['expansion']['request']
        views=[(all_rows,grants['ec']),(prefix,grants['lesson'])]
        for query,role in views:
            ledger={}
            approved=research(query,role,ledger)
            check(approved,200)
            record=deepcopy(ledger)
            for obj,field,value in [
                (change,'origin','match'),(change,'build','EC2'),(change,'fact','EF2'),
                (change,'rules','ER2'),(change,'clock','seconds'),
                (change['plan'],'research_ms',[20000,36000]),(change['plan'],'wood',True),
                (row,'slots',True),(row,'deposit_ms',-1),(change,'rows',change['rows']+[dict(row)])]:
                was=obj[field]
                obj[field]=value
                check(research(query,role,{}),409)
                check(research(query,role,ledger),409)
                check(research(query,dict(role,rights=[]),ledger),403)
                assert ledger==record
                obj[field]=was
            row['net_delta_wood'][0]-=1
            change['plan']['latest_start']+=10000
            assert research(query,role,ledger)==approved
            change['plan']['latest_start']-=10000
            row['net_delta_wood'][0]+=1
            change['rows'].reverse()
            assert research(query,role,ledger)==approved
            change['rows'].reverse()
        row['delivered']+=10000
        assert research(prefix,grants['lesson'],local)==first
        row['deposit_ms']+=1000
        check(research(prefix,grants['lesson'],local),410)
    finally:
        env['sample']=original
    a,b=[D['build'](x) for x in ('base','recover')]
    p1,p2=[D['reader'](x) for x in (a,b)]
    req=D['fixtures']['request']
    for key in ['d1','arbitrary-92']:
        q=dict(req,key=key)
        book={}
        check(effect(q,a,p1,p1,book),200)
        checkpoint=deepcopy(book)
        check(effect(q,a,p1,p1,book),200)
        check(effect(q,a,p1,p1,book,False),410)
        check(effect(q,a,p1,p2,book,False),403)
        detail=dict(q,body=dict(q['body'],view='detail'))
        audit=D['reader'](a,audit=True)
        check(effect(detail,a,p1,p1,book),403)
        check(effect(detail,a,audit,p1,book,False),403)
        check(effect(detail,a,audit,audit,book),409)
        check(effect(q,a,p1,p1,None),403)
        retry=dict(q,snapshot=b['snapshot'],body=dict(q['body'],fingerprint=b['fingerprint']))
        for current in (True,False):
            for trial in (q,retry):
                check(effect(trial,b,p2,p2,book,current),403)
        assert checkpoint==book
        check(effect(dict(retry,key='fresh'),b,p2,p2,book,False),410)
        check(effect(dict(retry,key='fresh'),b,p2,p2,book),200)
    import csv
    old=csv.DictReader
    class Shift(old):
        def __next__(self):
            row=super().__next__()
            if row.get('source')=='c' and 'arrival' in row:row['arrival']=value
            return row
    try:
        csv.DictReader=Shift
        rb,db={},{}
        public,private=[],[]
        for value,status in [('1555',200),('1555',200),('1556',410)]:
            src=D['build']('base')
            reader=D['reader'](src)
            private.append(src['observed_digest'])
            issue=R['read'](base,grants['research'])
            public.append(issue['data']['content'])
            assert issue['code']=='PARTIAL' and 'revision' not in issue['data']
            check(research(base,grants['research'],rb),status)
            check(effect(req,src,reader,reader,db),status)
            if status==200:kept=deepcopy([rb,db])
            else:assert [rb,db]==kept
        assert len(set(public))==1 and len(set(private))==2
    finally:
        csv.DictReader=old
    print('effect and research_view: original and arbitrary keys, same-epoch mismatch, role loss, retirement, regrant and hidden source drift')
if __name__=='__main__':exercise()
