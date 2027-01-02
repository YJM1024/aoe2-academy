"""009 r1 T029 · 对照预期与反例。只在内存中替换教学输入。"""
import csv
import json
import re
import runpy
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import stdev
from unittest.mock import patch

K = Path(__file__).resolve().parent
H = K.parents[2] / 'outputs/design-pilot/kpx-01/10/0001/out'
D = runpy.run_path(str(K / '10D.py'))
A = D['source_service']()
build, evaluate = A['build'], D['evaluate']
fixtures = json.loads((K / '10D.json').read_text(encoding='utf-8'))
legacy = json.loads((H / 'scenarios.json').read_text(encoding='utf-8'))


def rejects(fn, arg):
    try:
        fn(arg)
    except ValueError:
        return
    raise AssertionError('accepted an inconsistent projection')


def registered(src):
    """受托端独立登记，尚不取结果或返回任何在役状态。"""
    if type(src) is not dict or type(src.get('scenario')) is not str:
        return False
    scenario=src['scenario']
    if scenario not in A['CHANGES'] | A['GOAL_CASES'] or not D['upstream'](A,scenario):
        return False
    role=A['authority'](scenario)
    if type(role) is not dict:
        return False
    is_test=scenario in A['GOAL_CASES'] | (set(A['data']['variants'])-{'whatif'})
    expected=dict(study='R-FERRY',rev='V1',purpose='discovery',use='study',
                  branch='test' if is_test else 'observed', epoch=role['epoch'],
                  tenant=role['tenant'],subject=role['subject'],watermark=1,
                  snapshot='Ferry-1' if scenario in A['MIRROR'] else 'Ferry-1-'+scenario)
    return (all(type(src.get(k)) is type(v) and src[k]==v for k,v in expected.items())
            and ('simulation' in src)==(scenario=='whatif'))


def reader(src, *, audit=False):
    """模拟登记处为当前练习签发的研究权限。只接受服务内的练习名，不由请求传入。"""
    if not registered(src):
        return None
    try:
        before=D['index_stamp'](src,A)
        issued = D['current_packet'](src,A)
        D['confirm_index'](issued,A,before)
    except (ValueError, PermissionError, KeyError, TypeError):
        return None
    rights = A['authority'](issued['scenario'])
    if not registered(src) or not A['valid_grant'](rights,src['epoch'],A['OBSERVED']):
        return None
    rights['scope'] = [key for key in rights['scope'] if key != 'observed-global']
    query = any(r['source'] == 'a' and r['refs']['scan'] is not None for r in issued['rows'])
    ticket=dict(rights, study=issued['study'], rev=issued['rev'], snapshot=issued['snapshot'],
                scenario=issued['scenario'], branch=issued['branch'],op='effect',
                method=D['METHOD'], c5=query, consume=True, audit=audit is True, issue=issued['observed_digest'],
                windows=[[r[k] for k in D['KEY']] for r in issued['rows']])
    if not registered(src):
        return None
    try:
        D['require_protocol'](src,A)
    except (ValueError, PermissionError):
        return None
    return ticket


def trial_reply(req, src, principal, final, valid=True):
    """模拟受信端先核权限、最后复核的两次读取。这里不实现传输、缓存或持久状态。"""
    if type(req) is not dict:
        req = {}
    key = req.get('key')
    text = lambda x: type(x) is str and bool(x.strip())
    key = key if text(key) else None
    def reply(status, code, data=None):
        if status!=403 and (not registered(src) or not permits(principal) or not permits(final)):
            status,code,data=403,'DENIED',None
        if valid is True and status in (200,410):
            # 在役登记矛盾不能被误判为合法材料替换。明确已退役的目录项不打开。
            try:
                D['require_protocol'](src,A)
            except PermissionError:
                status,code,data=403,'DENIED',None
            except ValueError:
                status,code,data=409,'CONFLICT',None
        return dict(wire='study/1', key=key, status=status, code=code,
                    snapshot=src['snapshot'] if data is not None else None, data=data)
    def permits(session):
        required = {'observed-prefix', 'observed-action', 'observed-result'}
        detail = type(req.get('body')) is dict and req['body'].get('view')=='detail'
        if (type(session) is not dict or type(session.get('scope')) is not list or
                detail and session.get('audit') is not True or
                session.get('op')!='effect' or req.get('op')!='effect' or req.get('wire')!='study/1' or
                len(session['scope']) != len(required) or
                not all(text(k) for k in session['scope']) or required != set(session['scope'])
                or session.get('consume') is not True or type(session.get('epoch')) is not int):
            return False
        try:
            # 请求之外的可信目录和当代签发件。先核对允许范围，不把 study/1 请求当作签发来源。
            keys = [[r[k] for k in D['KEY']] for r in src['rows']]
            return (all(session[k] == src[k] for k in ('subject','tenant','epoch','study','rev','snapshot','scenario','branch'))
                    and all(text(req.get(k)) and session[k] == req[k] for k in ('study','rev','snapshot'))
                    and session['purpose'] == src['use'] == 'study' and session['issue'] == src['observed_digest']
                    and session['method'] == D['METHOD'] and D['canonical'](session['windows']) == D['canonical'](keys)
                    and session['c5'] is any(r['source']=='a' and r['eligible'] for r in src['rows']))
        except (ValueError, KeyError, TypeError):
            return False
    if (type(valid) is not bool or not registered(src)
            or any(k in req or (type(req.get('body')) is dict and k in req['body'])
                   for k in ('scene','scenario','audit','issuer'))
            or not permits(principal) or not permits(final)):
        return reply(403, 'DENIED')
    if not valid:
        return reply(410, 'RETIRED')
    ref = fixtures['request']
    b = req.get('body')
    if (set(req) != set(ref) or any(not text(req[k]) for k in req if k != 'body')
            or req['wire'] != 'study/1' or req['op'] != 'effect' or type(b) is not dict
            or set(b) != set(ref['body']) or not all(map(text, b.values()))
            or not re.fullmatch(r'[0-9a-f]{64}', b['fingerprint'])
            or b['view'] not in ('summary', 'detail')):
        return reply(422, 'INVALID')
    if (any(req[k] != src[k] for k in ('study', 'rev', 'snapshot'))
            or b['method'] != D['METHOD'] or b['fingerprint'] != src.get('fingerprint')):
        return reply(409, 'CONFLICT')
    try:
        before=D['index_stamp'](src,A)
        report = evaluate(src,issuer=A)
        summary = D['summary'](report)
        partial = (any(summary['missing'].values()) or summary['unscanned'] or
                   any(not r['survey'] or r['scan'] == 'gap' or 'result_conflict' in r['refs'] or 'start_conflict' in r
                       or any(r[k] is None for k in ('receipt_ms','free_ms','deadline_ms','travel_ms'))
                       for r in report['windows']))
        D['confirm_index'](src,A,before)
    except PermissionError:
        return reply(403, 'DENIED')
    except ValueError as err:
        if str(err)=='DENIED':
            return reply(403, 'DENIED')
        if str(err)=='source_replaced':
            return reply(410, 'RETIRED')
        return reply(409, 'CONFLICT')
    except (KeyError,TypeError):
        return reply(409,'CONFLICT')
    return reply(200, 'PARTIAL' if partial else 'OK', summary if b['view'] == 'summary' else report)


def read_test():
    q, src = fixtures['request'], build()
    sessions = A['wire']['sessions']
    first, revoked = reader(src), sessions['s2']
    assert D['canonical'](trial_reply(q, src, first, first)) == D['canonical'](fixtures['response'])
    detail = dict(q, key='d2', body=dict(q['body'], view='detail'))
    auditor=reader(src,audit=True)
    assert trial_reply(detail, src, auditor, auditor)['data'] == evaluate(src)
    for bad in (first,dict(auditor,audit=1),dict(auditor,audit=None),
                {k:v for k,v in auditor.items() if k!='audit'}):
        assert trial_reply(q,src,bad,bad)==fixtures['response']
        for valid in (True,False):
            for start,end in ((bad,auditor),(auditor,bad)):
                assert trial_reply(detail,src,start,end,valid)==dict(fixtures['denied'],key='d2')
    assert trial_reply(dict(detail,audit=True),src,first,first)['status']==403
    assert trial_reply(dict(detail,body=dict(detail['body'],audit=True)),src,first,first)['status']==403
    assert trial_reply(q, src, first, revoked, False) == fixtures['denied']
    assert trial_reply(q, src, first, first, False)['code'] == 'RETIRED'
    for who in (None, {}, sessions['s1'], revoked, sessions['s3'], sessions['s4'], dict(first, purpose='review'),
                dict(first, scope=['observed-action', 'observed-result']), dict(first, scope=None),
                dict(first, c5=False), dict(first, windows=first['windows'][:-1]), dict(first, epoch=True),
                *(dict((k,v) for k,v in first.items() if k != lost) for lost in first if lost != 'audit')):
        assert trial_reply(dict(q, rev='V0'), src, who, who) == fixtures['denied']
        assert trial_reply(q, src, first, who) == fixtures['denied']
    for key,value in [('rev','V0'),('snapshot','Ferry-2'),('study','R-EC')]:
        for valid,bad in product((True,False),(value,None,'',' ',[],False,1)):
            assert trial_reply(dict(q, **{key:bad}), src, first, first, valid) == fixtures['denied']
            assert trial_reply({k:v for k,v in q.items() if k!=key},src,first,first,valid)==fixtures['denied']
    for valid in (False,True):
        for bad in (None,{},dict(src,scenario='absent'),dict(src,scenario='whatif'),
                    dict(src,scenario='goalUY'),dict(src,epoch=True),dict(src,epoch=1.0),
                    dict(src,branch='test'),{k:v for k,v in src.items() if k!='scenario'}):
            assert reader(bad) is None
            assert trial_reply(q,bad,first,first,valid)==fixtures['denied']
        duplicate=dict(first,scope=first['scope']+[first['scope'][0]])
        assert trial_reply(q,src,duplicate,first,valid)==fixtures['denied']
        assert trial_reply(q,src,first,duplicate,valid)==fixtures['denied']
        assert trial_reply(dict(q,scenario='base'),src,first,first,valid)==fixtures['denied']
        assert trial_reply(dict(q,body=dict(q['body'],scene='base')),src,first,first,valid)==fixtures['denied']
        assert trial_reply(dict(q,issuer='base'),src,first,first,valid)==fixtures['denied']
        assert trial_reply(dict(q,body=dict(q['body'],issuer='base')),src,first,first,valid)==fixtures['denied']
        assert trial_reply(dict(q,op='freeze'),src,first,first,valid)==fixtures['denied']
        assert trial_reply(dict(q,wire='other'),src,first,first,valid)==fixtures['denied']
        assert trial_reply(q,build('whatif'),first,first,valid)==fixtures['denied']
    for bad in (None,0,1,'true',[],{}):
        assert trial_reply(q,src,first,first,bad)==fixtures['denied']
    narrow = build('omit5')
    grant = reader(narrow)
    for snap in ('Ferry-1','Ferry-2'):
        assert trial_reply(dict(q,snapshot=snap), narrow, grant, grant, False) == fixtures['denied']
    assert trial_reply(dict(q, body=dict(q['body'],fingerprint='a'*64)), src, first, first)['code'] == 'CONFLICT'
    assert trial_reply(dict(q, body=dict(q['body'],fingerprint='ab')), src, first, first)['code'] == 'INVALID'
    assert trial_reply(dict(q, body=dict(q['body'], epoch=1)), src, first, first)['code'] == 'INVALID'
    assert trial_reply(dict(q, key=1), src, first, first)['key'] is None
    new = build('recover')
    restored = reader(new)
    assert trial_reply(q, new, first, first) == fixtures['denied']
    assert trial_reply(q, new, restored, restored) == fixtures['denied']
    fresh = dict(q, key='d3', snapshot=new['snapshot'])
    assert trial_reply(fresh, new, restored, restored)['data']['epoch'] == new['epoch'] != src['epoch']
    print('study/1 effect: summary and detail, denial before version, revoked at send, reissue OK')


FIRST_READ=('q1','q1','q2','q1','q2','q8','q1','q2','q8')
REVALIDATE=('q1','q2','q1','q2','q8','q1','q2','q8')


def trace_transfers(take, expected, name, *, reject=None, prefix_only=False):
    """按调用位置拒绝一次。比较实际读取序列，禁止失权后再查任意投影或复用旧结果。"""
    service=build.__globals__
    calls=[]
    denied=False
    def check_open(where):
        assert not denied,('continued after denial',where,name,reject,calls)
    def guarded(method):
        def call(*args,**kwargs):
            check_open(method)
            if method=='empty_receipt':
                assert not prefix_only and name not in ('withdraw','late','lateReceipt') and expected
            return A[method](*args,**kwargs)
        return call
    def transfer(auth,req,fact,latest,seen):
        nonlocal denied
        check_open('transfer')
        part=req['part']
        key={'prefix':'q1','action':'q2','result':'q8'}[part]
        assert req['key']==key and req['source']=='a' and req['window']==1
        assert req['fact']==latest==('F1-withdraw' if name=='withdraw' else 'F1')
        assert auth['epoch']==A['EPOCH'].get(name,1) and auth['scope']==['observed-'+part]
        assert A['phase'].get()==part and (not prefix_only or part=='prefix')
        calls.append(key)
        assert tuple(calls)==expected[:len(calls)],(name,expected,calls)
        denied=len(calls)==reject
        answer=A['transfer'](A['wire']['sessions']['s2'] if denied else auth,req,fact,latest,seen)
        if denied:
            assert answer==dict(key=key,code='DENIED')
        else:
            assert answer['code'] in ('OK','PARTIAL') and answer['part']==part
        return answer
    def raw(table,*args,**kwargs):
        check_open(table)
        assert table in ('intake.csv','10A-prefix.csv','10A-action.csv','10A-result.csv')
        if prefix_only:
            assert table in ('intake.csv','10A-prefix.csv')
        if table in ('10A-action.csv','10A-result.csv'):
            assert table=='10A-'+A['phase'].get()+'.csv'
        return A['raw'](table,*args,**kwargs)
    def read(path,*args,**kwargs):
        check_open(path.name)
        if path.name in ('bridge.json','09C-vectors.json'):
            assert expected,('unrelated 09 source accessed',name,path.name)
        if path.name=='09C-vectors.json':
            assert not prefix_only and name!='withdraw' and A['phase'].get()=='action'
        return A['read'](path,*args,**kwargs)
    guards={method:guarded(method) for method in ('signals','ask','outcome','reuse_result','empty_receipt')}
    with patch.dict(service,guards,transfer=transfer,read=read,raw=raw):
        value=take()
    assert denied==(reject is not None) and tuple(calls)==expected[:reject],(name,calls,reject)
    assert A['phase'].get() is None
    return value


def provider_stages():
    """只有前缀权时止于资格。非 a 单窗、错层尝试、未授权的全局字段不能扩大复核范围。"""
    def error(method,code):
        try:
            method()
        except ValueError as issue:
            assert str(issue)==code,issue
            return code
        raise AssertionError(('expected rejection',code))
    src=build()
    phase=A['phase']
    authorize=A['authority']('base')
    account,issued=A['wire']['sessions'],A['data']['issued_grants']
    def wrong_stage():
        for stage in ('prefix','action','result'):
            token=phase.set(stage)
            try:
                for other in {'prefix','action','result'}-{stage}:
                    error(lambda:A['ask'](authorize,'F1',other,{}),'BLIND_ORDER')
                    error(lambda:A['signals'](other,[]),'BLIND_ORDER')
                error(lambda:A['ask'](authorize,'F1','global',{}),'DENIED')
            finally:
                phase.reset(token)
    trace_transfers(wrong_stage,(),'base')
    restricted=dict(authorize,scope=['observed-prefix'])
    with patch.dict(account,s1=restricted),patch.dict(issued,base=restricted):
        first=trace_transfers(A['qualify'],('q1','q1'),'base',prefix_only=True)
        assert first['freeze']==src['freeze'] and 'choice_digest' not in first
        for position in (1,2):
            assert trace_transfers(lambda:error(A['qualify'],'DENIED'),('q1','q1'),'base',
                                   reject=position,prefix_only=True)=='DENIED'
        for method in (build,lambda:A['revisions_equal'](src),lambda:evaluate(src,issuer=A)):
            trace_transfers(lambda:error(method,'DENIED'),(),'base',prefix_only=True)
    trace_transfers(lambda:error(lambda:A['revisions_equal'](dict(first,scenario='base')),
                                 'BLIND_ORDER'),(),'base',prefix_only=True)
    for row in src['rows'][1:]:
        name=row['source']
        assert trace_transfers(lambda:A['get_row'](name),(),'base')==row
    assert trace_transfers(lambda:A['get_row']('f','omit5'),(),'omit5') is None
    # q1、q2、q8 各自只验已使用字段。受托资料方未投影的破口值变化不得影响观察。
    documents=A['read']
    edits=[]
    def unused(path,*args,**kwargs):
        doc=documents(path,*args,**kwargs)
        if path.name=='bridge.json':
            doc['after']['breach_ms']+=1
            edits.append(phase.get())
        return doc
    with patch.dict(A,read=unused):
        assert trace_transfers(build,FIRST_READ,'base')==src
        assert trace_transfers(lambda:A['revisions_equal'](src),REVALIDATE,'base') is True
    assert len(edits)==len(FIRST_READ+REVALIDATE)
    print('09 transfer: two prefix reads, six local points and one omitted, wrong stage and unused global OK')


def provider_authorization():
    """模拟资料方模板、签发、传输与最后发送分别失权。受托研究票始终不变。"""
    assert A is D['source_service']()
    sessions,grants=A['wire']['sessions'],A['data']['issued_grants']
    counts=Counter()
    def denied(answer,at):
        assert (answer['status'],answer['code'],answer['data'],answer['snapshot'])==(403,'DENIED',None,None)
        counts[at]+=1
    for name in ('base','withdraw','recover','omit5','extra','late','gap','mixed','whatif'):
        src=build(name)
        study=reader(src,audit=True)
        orig=fixtures['request']
        q=dict(orig,snapshot=src['snapshot'],body=dict(orig['body'],fingerprint=src['fingerprint']))
        detail=dict(q,key='d2',body=dict(q['body'],view='detail'))
        wrong=dict(q,body=dict(q['body'],method='other'))
        base=trial_reply(q,src,study,study)
        assert base['status']==200 and trial_reply(wrong,src,study,study)['status']==409
        template='s5' if name=='withdraw' else 's1'
        issued=name if name in A['EPOCH'] else 'base'
        for registry,tag in ((sessions,template),(grants,issued)):
            original=registry[tag]
            scopes=original['scope']
            faults=[sessions[k] for k in ('s2','s3','s4','s6')]
            faults.extend([None,{},[],dict(original,epoch=True),dict(original,tenant='other'),
                           dict(original,purpose='review'),dict(original,scope=scopes+[scopes[0]])])
            faults.extend(dict(original,scope=[k for k in scopes if k!=missing])
                          for missing in ('observed-prefix','observed-action','observed-result'))
            for bad in faults:
                with patch.dict(registry):
                    if bad is None:
                        del registry[tag]
                    else:
                        registry[tag]=bad
                    assert reader(src) is None
                    for req,live in ((q,True),(detail,True),(wrong,True),(wrong,False)):
                        denied(trial_reply(req,src,study,study,live),'registry')
                    try:
                        evaluate(src,issuer=A)
                    except ValueError as err:
                        assert str(err)=='DENIED'
                    else:
                        raise AssertionError('revoked issuer rebuilt result')
            # 全局列不属于本题。该列单独撤销不应阻断这三种观测。
            limited=dict(original,scope=[k for k in scopes if k!='observed-global'])
            with patch.dict(registry,{tag:limited}):
                assert trial_reply(q,src,study,study)==base
        # 同名通道在多个边界重验。逐次只拒绝本次实取，不能沿用此前成功或重试后续取证。
        signing=FIRST_READ+REVALIDATE
        # whatif 对照原观察，另建一次 base。其余同域场景不读第二份受托包。
        reading=FIRST_READ*(2 if name=='whatif' else 1)+REVALIDATE*2
        def sign():
            return reader(src,audit=True)
        def once():
            return trial_reply(q,src,study,study)
        assert trace_transfers(sign,signing,name)==study
        assert trace_transfers(once,reading,name)==base
        for position in range(1,len(signing)+1):
            assert trace_transfers(sign,signing,name,reject=position) is None
            counts['issuer']+=1
        for position in range(1,len(reading)+1):
            denied(trace_transfers(once,reading,name,reject=position),'provider')
        # 整包读完后才变权。evaluate 的返回边界也须独立挡住。
        def revoke_after_build(*args):
            answer=build(*args)
            del grants[issued]
            return answer
        with patch.dict(grants):
            try:
                evaluate(src,issuer=dict(A,build=revoke_after_build))
            except ValueError as err:
                assert str(err)=='DENIED' and issued not in grants
                counts['rebuild']+=1
            else:
                raise AssertionError('returned revoked report')
        # 复算完成和回包之间单撤一端。即使摘要已算出也不可出站。
        publish=D['summary']
        for registry,tag in ((sessions,template),(grants,issued)):
            def late_revoke(report):
                answer=publish(report)
                del registry[tag]
                return answer
            with patch.dict(registry),patch.dict(D,summary=late_revoke):
                denied(trial_reply(q,src,study,study),'send')
        assert trial_reply(q,src,study,study)==base
    assert counts==dict(registry=1008,issuer=153,provider=234,rebuild=9,send=18)
    print('source revocations',dict(counts),'scope minimum, no stale issuer or partial response OK')


def source_copies():
    """先受理一致副本，再改原件。单读、发前复核与带旧账读取共用同一来源。"""
    service=runpy.run_path(str(K/'receipts.py'))
    t=service['D']
    issuer=t['A']
    run,sign,read,compute=(t[k] for k in ('build','reader','trial_reply','evaluate'))
    raw=issuer['raw']
    q=t['fixtures']['request']
    detail=dict(q,key='details',body=dict(q['body'],view='detail'))
    base=run()
    original=compute(base,issuer=issuer)
    target='V05'
    primary,other={},dict(item='V05b',bytes_tag='r5b')
    before=False
    def copies(*args,**kwargs):
        rows=raw(*args,**kwargs)
        if args[0]=='intake.csv':
            for n,row in enumerate(rows):
                if row['item']==target:
                    rows[n]=dict(row,**primary)
                    rows.insert(n if before else n+1,dict(row,**other))
                    break
        return rows
    def refuse(response,status):
        assert response['status']==status and response['data'] is response['snapshot'] is None,response['code']
        assert response['code']=={403:'DENIED',409:'CONFLICT',410:'RETIRED'}[status]
    with patch.dict(run.__globals__,raw=copies):
        src=run()
        report=compute(src,issuer=issuer)
        assert t['D']['source_index'](src)==issuer['source_digest'](src['intake'])
        assert report['windows']==original['windows'] and report['attempts']==original['attempts']
        assert t['D']['summary'](report)==t['D']['summary'](original)
        assert src['observed_digest']!=base['observed_digest'] and sign(base) is None
        ticket=sign(src,audit=True)
        book={}
        def effect(req,ledger,packet=src,role=ticket):
            return service['effect'](req,packet,role,role,ledger)
        accepted=effect(q,book)
        assert accepted['status']==200
        saved=deepcopy(book)
        before=True
        assert run()==src and effect(q,book)==accepted and book==saved
        for before in (False,True):
            for conflict in (dict(goal='no'),dict(ready_offset_s='-48'),dict(travel_s='41'),
                             dict(item='V05'),dict(item='V05',goal='no'),dict(item='V02')):
                with patch.dict(other,conflict):
                    assert sign(src) is None
                    rejects(lambda a:compute(a,issuer=issuer),src)
                    refuse(read(detail,src,ticket,ticket),409)
                    fresh={}
                    refuse(effect(q,fresh),409)
                    refuse(effect(q,book),409)
                    assert not fresh and book==saved
                    sessions=issuer['wire']['sessions']
                    with patch.dict(sessions,s1=sessions['s2']):
                        refuse(effect(q,book),403)
                        assert book==saved
        # 两份同声但都与逐窗明细矛盾，不能互相作证。
        with patch.dict(primary,travel_s='41'),patch.dict(other,travel_s='41'):
            assert sign(src) is None
            refuse(effect(q,book),409)
        # 同一个内容线索改为新原件版本，主分母和摘要都不变。旧键仍须退役。
        with patch.dict(other,bytes_tag='r5c'):
            latest=run()
            new=sign(latest,audit=True)
            assert latest['fingerprint']==src['fingerprint'] and latest['observed_digest']!=src['observed_digest']
            assert sign(src) is None and new
            refuse(read(q,src,ticket,ticket),410)
            refuse(effect(q,book),410)
            refuse(effect(q,book,latest,new),410)
            assert book==saved
            renewed=effect(dict(q,key='fresh'),{},latest,new)
            assert renewed['status']==200 and renewed['data']==accepted['data']
            forged=deepcopy(src)
            forged['intake'][4]['items'].append('fake')
            forged['digest']=issuer['sha']({k:v for k,v in forged.items() if k!='digest'})
            assert sign(forged) is None
            refuse(effect(q,book,forged),409)
        # 预测出分后再改来源，不能让早先的合法性替代发送复验。
        summarize=t['D']['summary']
        for diff,code in ((dict(goal='no'),409),(dict(bytes_tag='r5new'),410)):
            def intervene(report):
                output=summarize(report)
                other.update(diff)
                return output
            with patch.dict(other),patch.dict(t['D'],summary=intervene):
                refuse(effect(q,book),code)
                assert book==saved
        # 名称排在主件前、对手视角和相邻任务都不得夺走本席首窗。
        with patch.dict(other,item='A05'):
            assert compute(run(),issuer=issuer)['windows']==original['windows']
            borrowed=deepcopy(src['rows'][5])
            borrowed['refs'].update(item='A05',goal=['intake.csv','A05','goal'])
            rejects(t['D']['window'],borrowed)
        borrowed=deepcopy(src['rows'][0])
        borrowed['refs']['item']='V01b'
        rejects(t['D']['window'],borrowed)
        with patch.dict(other,view='p2',goal='no',ready_offset_s='-1',travel_s='41'):
            assert compute(run(),issuer=issuer)['windows']==original['windows']
            with patch.dict(primary,view='p2'):
                assert sign(src) is None
                refuse(effect(q,book),409)
        assert effect(q,book)==accepted and book==saved
        target='V02'
        other.update(item='A02',bytes_tag='r2b')
        with patch.dict(primary,goal='unknown'):
            packet=run()
            windows=compute(packet,issuer=issuer)['windows']
            b,c=windows[1:3]
            assert b['goal'] is b['eligible'] is b['adopt'] is None
            assert c['goal'] is c['eligible'] is c['adopt'] is True
            assert b['refs']['item']==c['refs']['item']=='V02' and b['refs']['goal']!=c['refs']['goal']
    print('duplicate IDs, opposing evidence, fresh/old reads, mid-read drift, views, adjacent tasks OK')


def evidence_changes():
    """原值换件但业务行不变。各阶段只承接已授权的修订，旧账独立于展示数值。"""
    service=runpy.run_path(str(K/'receipts.py'))
    t=service['D']
    issuer,analysis=t['A'],t['D']
    load,grant,read=t['build'],t['reader'],t['trial_reply']
    request=t['fixtures']['request']
    revision_fields=(*analysis['CHOICE_VERSIONS'],'result_revision')
    edits={}
    def changed(name,*args,**kwargs):
        rows=issuer['raw'](name,*args,**kwargs)
        for row in rows:
            if name=='intake.csv' and row['item']=='V01b' and 'opponent' in edits:
                row['goal']=edits['opponent']
            if row.get('source')==target:
                for key in set(edits)&set(row):
                    row[key]=edits[key]
        return rows
    def normalized(rows):
        return [dict(r,refs={k:v for k,v in r['refs'].items() if k not in revision_fields}) for r in rows]
    def stopped(answer,status):
        assert answer['status']==status and answer['snapshot'] is answer['data'] is None
    missing=object()
    # source, initial signal gaps, raw target set-up, changed field and replacement, first affected revision.
    cases=[
        ('c',{'receipt':''},{},'goal','unknown','goal_revision'),
        ('c',{'receipt':''},{},'formed_ms',1749001,'goal_revision'),
        ('c',{'receipt':''},{'goal':None},'goal',missing,'goal_revision'),
        ('f',{'deadline':''},{},'deadline_ms',None,'goal_revision'),
        ('f',{'deadline':''},{'deadline_ms':None},'deadline_ms',missing,'goal_revision'),
        ('f',{}, {},'free','01511','prefix_revision'),
        ('f',{'travel':''},{},'order_covered','gap','action_revision'),
        ('b',{}, {},'start','01513','action_revision'),
        ('c',{}, {},'arrival','01803','result_revision')
    ]
    target='f'
    env=load.__globals__
    with patch.dict(env,raw=changed):
        for target,initial,setup,key,value,version in cases:
            record=issuer['data']['window_goals'][target]
            with patch.dict(edits,initial),patch.dict(record,setup):
                def replace():
                    if version=='goal_revision':
                        if value is missing:
                            del record[key]
                        else:
                            record[key]=value
                    else:
                        edits[key]=value
                before=load()
                ticket=grant(before,audit=True)
                q=dict(request,body=dict(request['body'],fingerprint=before['fingerprint']))
                seen={}
                def send(packet,role,book=seen,query=q):
                    return service['effect'](query,packet,role,role,book)
                first=send(before,ticket)
                assert first['status']==200 and 'revision' not in analysis['canonical'](first['data'])
                saved=deepcopy(seen)
                # 先读合法包，在汇总后才换件。无须等到外层重读才发现。
                def late(report):
                    answer=summary(report)
                    replace()
                    return answer
                summary=analysis['summary']
                with patch.dict(analysis,summary=late):
                    stopped(read(q,before,ticket,ticket),410)
                after=load()
                assert before['fingerprint']==after['fingerprint'] and normalized(before['rows'])==normalized(after['rows'])
                differences={(v['source'],k) for u,v in zip(before['rows'],after['rows'],strict=True)
                             for k in revision_fields if u['refs'][k]!=v['refs'][k]}
                assert differences=={(target,version)},differences
                for field in ('source_revision','prefix_digest','freeze'):
                    assert (before[field]!=after[field])==(version in analysis['PRIOR_VERSIONS']),field
                assert (before['choice_digest']!=after['choice_digest'])==(version!='result_revision')
                assert all(before[k]!=after[k] for k in ('observed_digest','digest'))
                assert grant(before) is None
                rejects(lambda x:analysis['evaluate'](x,issuer=issuer),before)
                rows={r['source']:r for r in before['rows']}
                rejects(lambda old:issuer['get_rows']([],reused=old),rows)
                partial=issuer['get_rows']([target],reused={k:r for k,r in rows.items() if k!=target})
                assert partial==after
                score=analysis['evaluate'](after,issuer=issuer)
                local=analysis['tabulate'](partial['rows'],partial['freeze'],partial['choice_digest'])
                assert local=={k:score[k] for k in local}
                assert analysis['summary'](score)==first['data']
                newer=grant(after,audit=True)
                stopped(send(before,ticket),410)
                stopped(send(after,newer),410)
                stopped(send(after,ticket),403)
                with patch.dict(issuer['wire']['sessions'],s1=issuer['wire']['sessions']['s2']):
                    stopped(send(before,ticket),403)
                    assert grant(after) is None
                assert seen==saved
                fresh=send(after,newer,{},dict(q,key='new'))
                assert fresh['status']==200 and fresh['data']==first['data']
        # 未消费的对手目标和已撤局都不能成为本题的修订输入。
        target='f'
        base=load()
        with patch.dict(edits,opponent='no'):
            assert load()==base
        limited=load('omit5')
        with patch.dict(edits,free='0',start='0',arrival='0'),patch.dict(issuer['data']['window_goals']['f'],deadline_ms=None):
            assert load('omit5')==limited
        for field in revision_fields:
            for bad in (None,'',True,'1'*63,'Z'*64):
                row=deepcopy(base['rows'][2])
                row['refs'][field]=bad
                rejects(analysis['window'],row)
            del row['refs'][field]
            rejects(analysis['window'],row)
        previous=deepcopy(base)
        for row in previous['rows']:
            for name in revision_fields:
                del row['refs'][name]
        previous.pop('source_revision')
        assert grant(previous) is None
        rejects(analysis['tabulate'],previous['rows'])
    print('unchanged projections',len(cases),'retired, prior/action/result boundaries, reuse and limited scope OK')


def unresolved(report):
    """存在合格窗，但无法构造整批可行域。没有尝试过任何配置，空臂计数也为零。"""
    assert report['eligible']>0 and report['bounds'] is None
    assert report['unavailable']['bounds']=='unresolved_task_binding'
    assert report['trials']==[] and report['undefined']==0


def task_revisions():
    base=build()
    q=fixtures['request']
    original=reader(base)
    table=A['data']['task_windows']
    seen=[]
    lookup=D['task_reader'](A)
    def query(source):
        seen.append(source)
        return lookup(source)
    run=lambda token:D['tabulate'](base['rows'],base['freeze'],token,task_at=query)
    rejects(run,'bad')
    assert not seen
    assert run(base['choice_digest'])['arrival']==[3,6] and seen==list('abcdfg')
    rejects(D['task_reader'](A,'omit5'),'f')
    assert D['task_reader'](A,'omit5')('c')==table['c']
    with patch.dict(A['data']['schedule']):
        del A['data']['schedule']['ladder/02']
        rejects(lookup,'c')
        assert lookup('d')==table['d']
    decisions=A['data']['decisions']
    for bad in ([],[decisions[2],decisions[2]],[['FG-02','U',True,'c',2]],[['FG-02','U',1,'c',1]]):
        with patch.dict(A['data'],decisions=bad):
            rejects(lookup,'c')
    with patch.dict(table):
        del table['e']
        assert build()==base and A['revisions_equal'](base)
        del table['c']
        assert not A['revisions_equal'](base)
        assert trial_reply(q,base,original,original)['status']==410
        prior=build()
        score=evaluate(prior)
        assert score['arrival']==[3,5] and score['windows'][2]['refs']['result_conflict']['reason']=='WINDOW_UNKNOWN'
        unresolved(score)
        assert score['delta']==[1,2]
        rejects(D['tabulate'],prior['rows'])
        for value in (None,{'open_ms':None},table['b']):
            ticket=reader(prior)
            table['c']=value
            updated=build()
            assert updated['choice_digest']==prior['choice_digest']
            assert updated['observed_digest']!=prior['observed_digest']
            assert trial_reply(q,prior,ticket,ticket)['status']==410
            stale={r['source']:r for r in prior['rows']}
            rejects(lambda old:A['get_rows']([],reused=old),stale)
            del stale['c']
            assert A['get_rows'](['c'],reused=stale)==updated
            assert D['summary'](evaluate(updated))==D['summary'](score)
            prior=updated
    assert build()==base and evaluate(base)['arrival']==[3,6]
    print('current task registration: missing, null, malformed, foreign, no arrival, repair OK')


def verify(base, cases):
    b = cases['base']
    assert [r['slack_ms'] for r in b['windows']] == [6000,13000,4000,8000,18000,7000,5000]
    assert [r['arrival_lag_ms'] for r in b['windows']] == [22000,-5000,3000,0,None,-2000,1000]
    assert b['matches'][1]['outcomes']['use'] == dict(yes=1, no=1, unknown=0, mixed=True)
    # 历史退修例。给一局额外追加一个合格但选择未知的独立窗，不能先删未知。
    for focus, expected in [('FG-01',[3,4]), ('FG-03',[3,5])]:
        def plus_one(match):
            values = [w['adopt'] for w in b['windows'] if w['match']==match]
            return D['appearance'](values + ([None] if match==focus else []), True)
        assert D['rate'](plus_one(m['match']) for m in b['matches']) == expected
    assert [r['key'][-1] for r in b['attempts']] == ['m1','m2','m3','m4','m5']
    assert b['attempts'][1]['orders'] == ['m2','m2r']
    assert b['attempts'][0]['started'] and b['windows'][0]['choice_reason'] == 'late_outer'
    assert {tuple(t['delta']) for t in b['trials']} == {(1,6),(-1,10),(5,12),(1,10)}
    assert b == cases['whatif'] and b['windows'][0]['start_ms'] == 1540000
    sim = build('whatif')['simulation']
    assert [sim[k] for k in ('proposed_ms','slack_ms','expected_arrival_ms')] == [1522000,-4000,1564000]
    changed, omitted = cases['late'], cases['omit5']
    for c, fld, atom in [('late','free_ms','E06.c'), ('lateReceipt','receipt_ms','E06.d')]:
        current = cases[c]['windows'][0]['effective_prefix']
        assert atom not in current['refs'] and current['test'] == {fld:1522000}
    assert changed['fingerprint'] != omitted['fingerprint']
    assert changed['eligible_execution'] == [4,4] and changed['execution'] == [5,5]
    assert not omitted['counterexamples']['other_but_met'] and changed['counterexamples']['other_but_met']
    lost = cases['withdraw']['windows'][0]
    assert lost['eligible'] is None and lost['on_time'] is False and 'E06.d' not in lost['refs']['prefix']
    assert cases['gap']['eligible'] == 7 and not cases['gap']['unscanned']
    assert cases['unscanned']['unscanned'] == [b['windows'][0]['key']]
    assert cases['outcomeGap']['counterexamples']['timely_but_failed'] == []
    assert len(cases['bothGap']['trials']) == 8 and len(cases['bothGap']['unknown']['both']) == 1
    assert cases['recover']['observed_digest'] != b['observed_digest']
    assert cases['positive']['windows'][3]['adopt'] is True
    assert cases['silent']['windows'][-1]['adopt'] is False
    assert cases['surveyGap']['appearance'] == [3,4] and b['appearance'] == [3,5]
    assert cases['mixed']['appearance'] == [2,4] and cases['mixed']['equal_match'] == [2,5]
    assert cases['partial']['appearance'] == [3,5] and cases['once']['equal_match'] == [1,2]
    assert cases['extra']['fingerprint'] == b['fingerprint'] != cases['lateReceipt']['fingerprint']
    for name, result in cases.items():
        expected = build(name)
        assert reader(expected)['c5'] is (name not in ('late','lateReceipt','withdraw'))
        assert result['observed_digest'] == expected['observed_digest']
        for r, raw in zip(result['windows'], expected['rows'], strict=True):
            assert D['canonical']({k:r[k] for k in raw}) == D['canonical'](raw)
        assert result['both'] + sum(len(result['unknown'][k]) for k in ('both','choice','arrival')) == result['eligible']
        print(name, *(result[k] for k in ('adoption','appearance','execution','arrival','delta','bounds')))
    assert base == build()


def adversarial(src):
    first = src['rows'][0]
    faults = [('slot',True),('latest_ms',1518001),('goal',False),('path','blocked'),('survey',0),
              ('refs',{}),('arrival_ms',1582000.0),('root','m2'),('adopt',0),('window',1.0)]
    for key, value in faults:
        rejects(D['window'], dict(first, **{key:value}))
        bad = deepcopy(src)
        bad['rows'][0][key] = value
        bad['digest'] = A['sha']({k:v for k,v in bad.items() if k != 'digest'})
        rejects(evaluate, bad)
    for span in [None, [], [1512000], [1512000,1517999], [1512000,True], [1512000,0]]:
        row = deepcopy(first)
        row['refs']['scan']['action_closed_ms'] = span
        rejects(D['window'], row)
        row.update(scan='gap', adopt=None)
        if span not in (None,[1512000,1517999]):
            rejects(D['window'], row)
            continue
        row['refs']['scan'].update(cell='UNKNOWN', reason='GAP')
        out = D['window'](row)
        assert out['eligible'] is True and out['start_ms'] == 1540000 and out['on_time'] is False
    rejects(D['tabulate'], [first,first])
    single = D['tabulate']([first])
    assert single['use_arrival'] is None and single['delta'] is None and single['undefined'] == 1
    assert single['unavailable']['delta'] == 'empty_arm'
    empty = D['tabulate']([])
    assert empty['unavailable']['adoption'] == 'no_eligible_window' and not empty['trials']
    assert all(empty[k] is None for k in ('adoption','appearance','equal_match','execution','arrival','delta','bounds'))
    ledger = D['attempts'](src['rows'] + [first] + fixtures['attempt_test'])
    assert D['rate'](r['started'] for r in ledger) == [5,6]
    assert [r['key'][3] for r in ledger if r['started'] is None] == ['ty']
    print('rejected', len(faults), 'corruptions locally and at intake, 6 coverage faults, duplicate; empty arm, roots OK')


def goal_cases():
    """独立按五个不变窗，加上两窗是否合格推算。N 与 U 不合并为一个状态。"""
    names = {'goal'+b+c for b,c in product('YNU',repeat=2)} | {'fGap'}
    assert A['GOAL_CASES']==names and len(A['CHANGES'])==18 and not names & A['CHANGES']
    reports = {}
    for name in sorted(names):
        src = build(name)
        r = reports[name] = evaluate(src)
        assert r['choice_digest']==src['choice_digest']
        assert r['branch']=='test'
        role = reader(src)
        q = deepcopy(fixtures['request'])
        q.update(snapshot=src['snapshot'],key='test-'+name)
        q['body']['fingerprint']=src['fingerprint']
        response = trial_reply(q,src,role,role)
        assert response['code']=='PARTIAL' and response['data']==D['summary'](r)
        if name=='fGap':
            assert [r[k] for k in ('adoption','appearance','arrival','delta')] == [[4,5],[3,4],[3,6],[2,3]]
            assert r['bounds']==[[-1,10],[4,5]]
            assert {k[3] for k in r['unknown']['choice']} == {'f','g'}
            assert r['counterexamples']==dict(other_but_met=[],timely_but_failed=[r['windows'][2]['key']])
            continue
        b,c = name[-2:]
        n = (b=='Y') + (c=='Y')
        included = int(n>0)
        a,b_row,c_row,*_ = r['windows']
        assert a['source']=='a' and b_row['source']=='b' and c_row['source']=='c'
        assert c_row['refs']['goal']!=b_row['refs']['goal']
        for cell, marker in [(b_row,b),(c_row,c)]:
            g = {'Y':True,'N':False,'U':None}[marker]
            assert cell['goal'] is g and cell['eligible'] is g
            assert cell['goal_ms'] is None if g is not True else type(cell['goal_ms']) is int
            assert cell['adopt'] is (True if g else None)
            assert cell['scan']==('full' if g else 'na')
            assert cell['choice_reason']=={'Y':'timely_outer','U':'eligibility_pending','N':'no_opportunity'}[marker]
        assert b_row['on_time'] is True and c_row['on_time'] is False
        assert r['eligible']==5+n and r['games']==5+included and r['both']==3+n and r['joint_games']==3+included
        assert r['adoption']==[2+n,4+n] and r['appearance']==[2+included,4+included]
        assert r['equal_match']==([3,5] if included else [1,2])
        assert r['arrival']==[2+int(b=='Y'),4+n]
        assert r['execution']==[5,5] and r['eligible_execution']==[3+n,3+n]
        use = 1+int(b=='Y')
        assert r['use_arrival']==[use,1+n] and r['other_arrival']==[1,2]
        assert Q(*r['delta']) == Q(use,1+n)-Q(1,2)
        assert list(map(lambda p:Q(*p),r['bounds'])) == [Q(use,3+n)-Q(1,2), Q(use+1,2+n)-Q(1,3)]
        assert len(r['unknown']['eligibility'])==name.count('U') and D['summary'](r)['excluded']==name.count('N')
        row = r['matches'][1]
        assert row['status']==('IN' if included else 'PENDING' if 'U' in name else 'OUT')
        assert row['appeared'] is (True if included else None)
        assert row['outcomes']['use']['mixed'] is (n==2)
        assert {k[3] for k in r['counterexamples']['timely_but_failed']}==({'c'} if c=='Y' else set())
        assert [k[3] for k in r['counterexamples']['other_but_met']]==['f']
    # 仅作局内三态真值核验。如果唯一已合格的 b 不是正例，c 未决和明确无资格对出现不同。
    for use in (True,False,None):
        for c in ('U','N'):
            b_row,c_row = reports['goalY'+c]['windows'][1:3]
            game = D['summarize_match']('FG-02',[dict(b_row,adopt=use),c_row])
            expected = True if use else False if use is False and c=='N' else None
            assert game['appeared'] is expected
    old = build()
    bad = deepcopy(old['rows'][2])
    bad['refs']['goal']=old['rows'][1]['refs']['goal']
    rejects(D['window'],bad)
    for raw in (old['rows'][0],old['rows'][1],old['rows'][2],build('withdraw')['rows'][0]):
        limit = raw['receipt_ms'] if raw['source']!='a' else 1512000
        rejects(D['window'],dict(raw,goal_ms=limit+1))
    rejects(D['window'],dict(old['rows'][0], winner='U'))
    rejects(D['window'],dict(old['rows'][0],refs=dict(old['rows'][0]['refs'],result=['q9'])))
    assert D['tabulate'](iter(old['rows']))==D['tabulate'](old['rows'])
    bad = build('goalUY')
    bad['scenario']='base'
    rejects(evaluate,bad)
    # 再从底层两个不同来源分别撤证，不依赖测试别名给出的分支名。
    for remove_b,remove_c,case in [(True,False,'goalUY'),(False,True,'goalYU'),(True,True,'goalUU')]:
        producer=runpy.run_path(str(K/'10A.py'))
        def original(name,field=None,accepted=None):
            raw=producer['raw'](name,field,accepted)
            if remove_b and name=='intake.csv':
                for item in raw:
                    if item['item']=='V02':
                        item['goal']='unknown'
            return raw
        if remove_c:
            producer['data']['window_goals']['c']['goal']='unknown'
        producer['build'].__globals__['raw']=original
        from_source=producer['build']()
        recomputed=D['tabulate'](from_source['rows'],from_source['freeze'],from_source['choice_digest'])
        assert all(recomputed[k]==reports[case][k] for k in
                   ('eligible','adoption','appearance','arrival','delta','matches','counterexamples','unknown'))
        rejects(evaluate,from_source)  # 另一受信目录的同名基线，不接收换源旧标识。
    for case in ('goalUY','goalYU','goalUU','goalNN','fGap'):
        r = reports[case]
        print(case, r['matches'][1]['status'], *(r[k] for k in ('adoption','appearance','arrival','delta','bounds')))
    print('independent window goals 9/9, f gap, unknown vs disqualified and forged references OK')


def blind_order():
    """独立探针，第一遍禁止行动与结果，第二遍先封存所有选择，再允许任一路结果。"""
    issuer = runpy.run_path(str(K/'10A.py'))
    env = issuer['build'].__globals__
    calls = []
    def accept(part):
        if part=='action':
            assert allow_actions, 'action before qualification'
        if part=='result':
            assert 'choice_digest' in calls, 'result before choice seal'
        calls.append(part)
    def ask(auth,fact,part,seen):
        accept(part)
        return issuer['ask'](auth,fact,part,seen)
    def signals(stage,expected):
        accept(stage)
        return issuer['signals'](stage,expected)
    def observe(*args,**kwargs):
        value = issuer['observation'](*args,**kwargs)
        calls.append('choose')
        return value
    def freeze(change,rows,*args):
        for row in rows:
            assert {k for k in row['refs'] if k.endswith('_revision')}==set(D['PRIOR_VERSIONS'])
        return issuer['freeze'](change,rows,*args)
    def seal(bundle,rows):
        assert calls.count('choose')==7 and 'result' not in calls
        assert all(D['blind'](w)==w for w in rows)
        assert all({k for k in r['refs'] if k.endswith('_revision')}==set(D['CHOICE_VERSIONS']) for r in rows)
        token = issuer['seal_choices'](bundle,rows)
        calls.append('choice_digest')
        return token
    env.update(ask=ask,signals=signals,observation=observe,seal_choices=seal,freeze=freeze)
    allow_actions=False
    issuer['qualify']()
    assert 'prefix' in calls and 'action' not in calls and 'result' not in calls
    calls.clear()
    allow_actions=True
    src=issuer['build']()
    assert calls.count('result')>=2 and calls.index('choice_digest')<calls.index('result')
    # 跨快照只比较选择内容。封存摘要本身含快照和资格冻结引用。
    alternate=build('outcomeGap')
    assert [D['blind'](r) for r in src['rows']]==[D['blind'](r) for r in alternate['rows']]
    assert src['choice_digest']!=alternate['choice_digest']
    assert [D['blind'](r) for r in src['rows']]!=[D['blind'](r) for r in build('fGap')['rows']]
    # 隔离副本改末层一个原始值，不改登记。接收人不得把新包混在原批。
    other=runpy.run_path(str(K/'10A.py'))
    def mutate(name,field=None,accepted=None):
        rows=other['raw'](name,field,accepted)
        if name=='10A-result.csv':
            for r in rows:
                if r['source']=='c':
                    r['arrival']='1799'
        return rows
    other['build'].__globals__['raw']=mutate
    shifted=other['build']()
    assert src['choice_digest']==shifted['choice_digest'] and src['observed_digest']!=shifted['observed_digest']
    same_source=D['tabulate'](shifted['rows'],shifted['freeze'],shifted['choice_digest'])
    assert same_source['arrival']==[4,6] and same_source['delta']==[1,2]
    rejects(evaluate,shifted)
    rejects(lambda x:issuer['signals']('result',x),[])
    rejects(lambda x:issuer['ask'](issuer['authority']('base'),'F1','result',x),{})
    rejects(D['choose'],src['rows'][0])
    # D 无需重取原件。使所有后效列在校验全部选择前都不可碰，错摘要也不得越过。
    analysis=runpy.run_path(str(K/'10D.py'))
    verified=[]
    read=[]
    def choose(row):
        assert D['blind'](row)==row
        value=analysis['choose'](row)
        verified.append(row['source'])
        return value
    class Protected(dict):
        def __getitem__(self,k):
            if k in ('arrival_ms','on_time','result','result_override','result_conflict','result_revision'):
                assert len(verified)==7
                read.append(k)
            return super().__getitem__(k)
        def get(self,k,default=None):
            return self[k] if k in self else default
    analysis['tabulate'].__globals__['choose']=choose
    rows=[Protected(r,refs=Protected(r['refs'])) for r in src['rows']]
    rejects(lambda h:analysis['tabulate'](rows,src['freeze'],h),'0'*64)
    assert len(verified)==7 and not read
    verified.clear()
    actual=analysis['tabulate'](rows,src['freeze'],src['choice_digest'])
    assert actual['delta']==[1,6] and read.count('arrival_ms')==7 and read.count('result_revision')>=7
    print('qualification without post data, sealed choices before both result reads, local replay OK')


def order_ownership():
    """令根归属与执行分离。两窗以任意顺序到达，都不能提前访问一个结果字段。"""
    base=build()
    class Closed(dict):
        def __getitem__(self,k):
            if k in (*D['RESULT_REFS'],'on_time','arrival_ms'):
                raise AssertionError(('premature result',k))
            return super().__getitem__(k)
        def get(self,k,default=None):
            return self[k] if k in self else default
    def protect(row):
        return Closed(row,refs=Closed(row['refs']))
    def forbidden(*args,**kwargs):
        raise AssertionError('result requested before command ownership checked')
    def collision(rows,order_at=None):
        guarded=list(map(protect,rows))
        stamp=A['sha'](dict(freeze=base['freeze'],rows=[D['blind'](r) for r in guarded]))
        for batch in (guarded,list(reversed(guarded))):
            try:
                D['tabulate'](batch,base['freeze'],stamp,task_at=forbidden,order_at=order_at)
            except ValueError as error:
                assert str(error)=='root_collision',error
            else:
                raise AssertionError('same root used by multiple decisions')
        rejects(lambda value:D['attempts'](value,order_at=order_at),guarded)

    count=0
    routes=('outer','short','unknown')
    for pair in map(''.join,product('YNU',repeat=2)):
        b,c=build('goal'+pair)['rows'][1:3]
        for left,right,begin,end in product(routes,routes,(None,b['start_ms']),(None,c['start_ms'])):
            def assigned(row,route,start):
                known=row['eligible'] is True
                pick=(None if not known or start is not None and route=='unknown'
                      else start is not None and route=='outer')
                return dict(row,start_ms=start,route=route,adopt=pick)
            collision([assigned(b,left,begin),dict(assigned(c,right,end),orders=['m2r'],root='m2')])
            count+=2
    assert count==648
    b,c=base['rows'][1:3]
    for field in ('action','prefix','goal','scan'):
        wrong=dict(c,refs=dict(c['refs'],**{field:b['refs'][field]}))
        rejects(D['tabulate'],[protect(b),protect(wrong)])
    for field in ('accepted_ms','ordered_ms'):
        rejects(D['tabulate'],[protect(dict(c,**{field:1}))])
    for diff in ({'start':'1759'},{'orders':'m2r'},{'route':'short'},{'order_covered':'gap'},{}):
        rejects(D['tabulate'],[protect(dict(c,refs=dict(c['refs'],action_override=diff)))])
    malformed=[None,'m3',(),[''],[' '],['m3',''],[True],['3'],['m 3'],['m3+'],
               ['m3','m3'],['m3','m2'],['m3','m3r'],['m3',None],['m3',[]]]
    for sequence in malformed:
        rejects(D['window'],protect(dict(c,orders=sequence)))
    for bad in (None,{}, {'m2r':'m2','m2':'m1'}, {'m2r':'m3'}, {'m2r':'m2r'}):
        with patch.dict(D['DESIGN'],order_parent=bad):
            rejects(D['window'],protect(b))
    # 仅受托来源新增多级父关系。D 独立解析实际链，未用旁支有坏边不影响该窗。
    parents=A['data']['order_parent']
    access=D['order_reader'](A)
    with patch.dict(parents,edit='relay',relay='m2r',irrelevant=None):
        alias=dict(c,orders=['edit'],root='m2')
        collision([b,alias],access)
        for wrong in ('edit','relay','m2r',None):
            rejects(lambda r:D['window'](r,order_at=access),protect(dict(alias,root=wrong)))
        for parent in ('edit','relay','',0,None,'m 2'):
            with patch.dict(parents,relay=parent):
                rejects(lambda r:D['window'](r,order_at=access),protect(alias))
        # 异局同号不冲突。禁止客户端拼接窗口或以撤窗探查询问父关系。
        d=dict(base['rows'][3],orders=['edit'],root='m2')
        assert D['tabulate']([b,d],order_at=access)['execution']==[2,2]
        rejects(access,dict(c,window=1))
        rejects(D['order_reader'](A,'omit5'),base['rows'][5])
    q=fixtures['request']
    role=reader(base)
    a=base['rows'][0]
    rejects(D['window'],protect(dict(a,orders=['m100'],root='m100')))
    with patch.dict(parents,m1='m100'):
        changed=build()
        first=changed['rows'][0]
        assert first['orders']==['m1'] and first['root']=='m100'
        assert first['refs']['action_revision']!=a['refs']['action_revision']
        assert evaluate(changed)['execution']==[5,5]
        assert trial_reply(q,base,role,role)['status']==410
        new=reader(changed)
        assert trial_reply(q,changed,new,new)['status']==200
    bad=deepcopy(base)
    bad['rows'][2].update(orders=['m2r'],root='m2',route='short',adopt=False)
    bad['rows']=list(map(protect,bad['rows']))
    with patch.dict(A,build=forbidden):
        assert reader(bad) is None
        rejects(evaluate,bad)
        assert trial_reply(q,bad,role,role)['status']==409
        assert trial_reply(q,bad,role,None)['status']==403
    print('before outcome:',count,'root collisions; malformed tokens, parent binding, old and revoked reads OK')


def route_and_execution():
    """V1 选择闭窗逐毫秒比较。独立执行只看已证尝试，不能从到达猜启动。"""
    base=build()
    d=base['rows'][3]
    times=(None,1509999,1510000,1510001,1517999,1518000,1518001)
    tally=Counter()
    for order,route,t,coverage in product((True,False),('outer','short','unknown'),times,('full','gap','unscanned')):
        row=deepcopy(d)
        timely=t in (1510000,1510001,1517999,1518000)
        adopted=None
        if timely and route=='outer':
            adopted=True
        elif coverage=='full' and not (timely and route=='unknown'):
            adopted=False
        row.update(route=route,start_ms=t,scan=coverage,adopt=adopted)
        row['refs']['scan'][-1]=coverage
        if not order:
            row.update(orders=[],root=None)
        if t==1509999:
            row['refs']['result_conflict']=dict(reason='START_OUTSIDE',raw_ms=1560000)
            row.update(arrival_ms=None,on_time=None)
        report=D['tabulate']([row])
        cell=report['windows'][0]
        assert cell['adopt'] is adopted and cell['start_ms']==t and cell['scan']==coverage
        assert cell['on_time'] is (None if t==1509999 else True)
        assert report['adoption']==report['appearance']==(None if adopted is None else [int(adopted),1])
        if timely and route=='unknown':
            assert cell['choice_reason']=='route_unknown'
            rejects(D['window'],dict(row,adopt=False))
        confirmed=order and route=='outer'
        assert len(report['attempts'])==int(confirmed)
        assert report['execution']==report['eligible_execution']==([1,1] if confirmed and t is not None else None)
        assert len(report['unknown']['execution'])==int(confirmed and t is None)
        tally[adopted]+=1
    assert tally=={True:24,False:26,None:76},tally
    x,y=fixtures['attempt_test']
    rows=base['rows']+[x,y,x,y]
    ledger=D['attempts'](rows)
    assert len(ledger)==7 and D['rate'](r['started'] for r in ledger)==[5,6]
    for altered in (dict(x,start_ms=101),dict(x,cancelled_before_start=1),
                    {k:v for k,v in x.items() if k!='termination'},dict(x,accepted_ms=None)):
        rejects(D['attempts'],[altered])
    proof=x['termination']
    for diff in (dict(root='ty'),dict(key=y['key']),dict(restarted=True),dict(no_start=1),
                 dict(coverage=[101,120]),dict(coverage=[100,119]),dict(end_ms=119),dict(cancel_ms=99)):
        rejects(D['attempts'],[dict(x,termination=dict(proof,**diff))])
    for field in proof:
        rejects(D['attempts'],[dict(x,termination={k:v for k,v in proof.items() if k!=field})])
    rejects(D['attempts'],[x,dict(x,route='short')])
    print('d route x clock x order x coverage',dict(tally),'cancellation, lost tracking and duplicate proofs OK')


def action_windows():
    """行动层独立授权，越界保留点证，不计执行。结果登记和可动约束另验。"""
    original=build()
    openings=(1488000,1499000,1749000,1499000,1489000,1508000,1509000)
    checks=0
    for source,lower,row in zip('abcdefg',openings,original['rows'],strict=True):
        tests=[(lower-1,True),(lower,False),(lower+1,False)]
        if source=='b':
            tests.extend([(1748999,False),(1749000,True),(1749001,True)])
        for start,outside in tests:
            minimal={k:row[k] for k in D['KEY']}
            minimal['start_ms']=start
            bad=dict(minimal)
            (minimal if outside else bad)['start_conflict']='OUTSIDE_TASK'
            assert D['attributed_start'](minimal)==(None if outside else start)
            rejects(D['attributed_start'],bad)
            rejects(D['attributed_start'],dict(minimal,start_conflict=None))
            checks+=1
    assert checks==24
    # 即使算术上的及时窗很宽，任务尚未成立的实启也不能置真。e 没有到场证明。
    e=deepcopy(original['rows'][4])
    e.update(receipt_ms=0,free_ms=0,goal_ms=0,ready_ms=0,slack_ms=e['latest_ms'],
             start_ms=1000,start_conflict='OUTSIDE_TASK',adopt=False)
    for coverage in ('full','gap','unscanned'):
        e['scan']=e['refs']['scan'][-1]=coverage
        e['adopt']=False if coverage=='full' else None
        local=D['tabulate']([e])
        assert local['execution'] is None and local['attempts'][0]['started'] is None
        unresolved(local)
        rejects(D['window'],dict(e,adopt=True))
        rejects(D['window'],dict(e,start_conflict='START_OUTSIDE'))
    cases=[('b',1498),('b',1499),('b',1504),('b',1505),('b',1748),('b',1749),('b',1750),
           ('c',1513),('c',1748),('c',1749),('c',1750),('c',1753),('c',1754),('c',1758),
           ('d',1498),('d',1499),('e',1),('e',1488),('e',1489),('f',1507),('f',1508),
           ('g',1508),('g',1509)]
    def override(name,*args,**kwargs):
        records=A['raw'](name,*args,**kwargs)
        if name in ('signals.csv','10A-action.csv'):
            for item in records:
                if item['source']==source:
                    item.update(start=str(t),route='outer',order_covered='full')
                    if source=='g':
                        item['orders']='m7'
        return records
    before={r['source']:r for r in original['rows']}
    ticket=reader(original)
    q=fixtures['request']
    with patch.dict(build.__globals__,raw=override):
        for source,t in cases:
            i='abcdefg'.index(source)
            altered=build()
            outside=t*1000<openings[i] or source=='b' and t>=1749
            report=D['tabulate'](altered['rows'],altered['freeze'],altered['choice_digest'])
            first=altered['rows'][i]
            cell=report['windows'][i]
            attempt=next(x for x in report['attempts'] if x['window']==cell['key'])
            for view in (cell,first,attempt):
                assert view['start_ms']==t*1000
                assert (view.get('start_conflict')=='OUTSIDE_TASK' if outside else 'start_conflict' not in view)
            assert attempt['started'] is (None if outside else True)
            assert cell['adopt'] is (not outside and first['ready_ms']<=t*1000<=first['latest_ms'])
            if outside or t*1000<first['ready_ms']:
                unresolved(report)
            else:
                assert report['bounds'] is not None and report['trials']
            count=5+int(source in 'fg')-int(outside)
            assert report['execution']==report['eligible_execution']==[count,count]
            assert len(report['unknown']['execution'])==int(outside)
            if outside and source!='e':
                assert cell['refs']['result_conflict']['reason']=='START_OUTSIDE'
            if source=='e':
                assert cell['on_time'] is None and 'result_conflict' not in cell['refs']
            partial=A['get_rows']([source],reused={k:v for k,v in before.items() if k!=source})
            assert partial==altered and A['get_row'](source)==first
            if outside:
                bad=deepcopy(first)
                del bad['start_conflict']
                rejects(D['tabulate'],[bad])
                rejects(lambda carried:A['get_rows']([],reused=carried),
                        {r['source']:(bad if r['source']==source else r) for r in altered['rows']})
            if (source,t) in (('b',1749),('c',1513),('e',1)):
                assert trial_reply(q,original,ticket,ticket)['status']==410
                new=reader(altered)
                response=trial_reply(q,altered,new,new)
                assert response['status']==200 and response['code']=='PARTIAL'
                complete=evaluate(altered)
                assert all(complete[k]==v for k,v in report.items())
                assert response['data']==D['summary'](complete)
                with patch.dict(A['data']['task_windows']):
                    del A['data']['task_windows'][source]
                    current=build()
                    assert current['choice_digest']==altered['choice_digest']
                    assert evaluate(current)['attempts']==report['attempts']
        source,t='c',1513
        for case in ('goalYU','goalYN','once','partial','mixed'):
            packet=build(case)
            result=evaluate(packet)
            cell=result['windows'][2]
            if case=='once':
                unresolved(result)
            else:
                assert result['bounds'] is not None
            if case in ('partial','mixed'):
                assert cell['start_ms'] is None and 'start_conflict' not in cell
            else:
                assert cell['start_conflict']=='OUTSIDE_TASK' and cell['adopt'] is not True
    assert original==build()
    print('action ownership',checks,'millisecond boundaries,',len(cases),'source changes, reuse and 5 variants OK')


def completion_times():
    """已观测分组不随补全假设变化。另从原始时点核每个允许的差值。"""
    service=runpy.run_path(str(K/'receipts.py'))
    t=service['D']
    a,d=t['A'],t['D']
    q=t['fixtures']['request']
    original=t['build']()
    role=t['reader'](original)
    ledger={}
    def send(packet,ticket,book):
        return service['effect'](q,packet,ticket,ticket,book)
    prior=send(original,role,ledger)
    saved=deepcopy(ledger)
    def edited(name,*args,**kwargs):
        data=a['raw'](name,*args,**kwargs)
        for row in data:
            if row.get('source')=='e':
                if 'start' in row:
                    row['start']=str(start)
                if 'arrival' in row:
                    row['arrival']='' if end is None else str(end)
        return data
    count=0
    with patch.dict(t['build'].__globals__,raw=edited):
        for start,end in product((1559,1560,1561),(None,1559,1560,1561)):
            src=t['build']()
            keep=deepcopy(src)
            report=d['evaluate'](src,issuer=a)
            observed=None if end is None or end<start else end<=1560
            row=report['windows'][4]
            assert row['adopt'] is False and row['on_time'] is observed
            assert row['arrival_ms']==(None if observed is None else 1000*end)
            assert ('result_conflict' in row['refs'])==(end is not None and end<start)
            if observed is None:
                assert report['arrival']==[3,6] and report['delta']==[1,6]
                assert report['unknown']['arrival']==[row['key']]
            expected={}
            for e,g in product((False,True),repeat=2):
                if (observed is not None and e!=observed) or (e and start>1560):
                    continue
                expected[e,g]=Q(2,3+g)-Q(1+e,4-g)
            actual={}
            for trial in report['trials']:
                patches={h['key'][3]:h for h in trial['hypotheses']}
                assert set(patches)==({'e','g'} if observed is None else {'g'})
                assert patches['g']['on_time'] is False
                if 'e' in patches:
                    assert patches['e']['adopt'] is False
                pair=(patches['e']['on_time'] if 'e' in patches else observed,patches['g']['adopt'])
                actual[pair]=Q(*trial['delta'])
            assert expected==actual and len(report['trials'])==len(actual) and report['undefined']==0
            assert [Q(*x) for x in report['bounds']]==[min(expected.values()),max(expected.values())]
            assert keep==src and report['attempts'][4]['start_ms']==start*1000
            current=t['reader'](src)
            assert send(original,role,ledger)['status']==send(src,current,ledger)['status']==410
            assert send(src,role,ledger)['status']==403
            assert ledger==saved
            reply=send(src,current,{})
            assert reply['status']==200 and reply['data']==d['summary'](report)
            count+=1
    assert send(original,role,ledger)==prior and ledger==saved
    for tick in (1559999,1560000,1560001):
        e=dict(original['rows'][4],start_ms=tick,adopt=False)
        def no_task_read(_):
            raise AssertionError('missing observation cannot open a result registry')
        result=d['tabulate']([e],task_at=no_task_read)
        possible={x['hypotheses'][0]['on_time'] for x in result['trials']}
        assert possible==({False} if tick>1560000 else {True,False})
        assert result['windows'][0]['on_time'] is None
        assert result['undefined']==len(possible)
    print(count,'deadline and activation combinations: all feasible deltas, original ledger and restore OK')


def completion_choices():
    """枚举一个或两个可用毫秒，与按区间求存在性独立比对。"""
    base=build()
    b,c,d=base['rows'][1:4]
    count=0
    lo=1510000
    for width,scan,route,orders,t,end in product((0,1),('full','gap','unscanned'),
            ('outer','short','unknown'),(True,False),(None,lo,lo+1,lo+2),(None,lo,lo+1,1560001)):
        raw=deepcopy(d)
        high=lo+width
        raw.update(travel_ms=1560000-high,latest_ms=high,slack_ms=width,scan=scan,route=route,start_ms=t)
        raw['refs']['scan'][-1]=scan
        if not orders:
            raw.update(orders=[],root=None)
        timely=t is not None and t<=high
        if timely and route=='outer':
            use=True
        elif scan=='full' and not (timely and route=='unknown'):
            use=False
        else:
            use=None
        valid=end
        if t is not None and end is not None and end<t:
            raw['refs']['result_conflict']=dict(reason='BEFORE_START',raw_ms=end)
            valid=None
        y=None if valid is None else valid<=1560000
        raw.update(adopt=use,arrival_ms=valid,on_time=y)
        row=D['window'](raw)
        values=deepcopy(row)
        ends=(False,True) if y is None else (y,)
        for single in (False,True):
            possible={use} if use is not None else {False}
            if use is None:
                for ms in range(lo,high+1):
                    if valid is not None and ms>valid:
                        continue
                    if single:
                        allowed=route!='short' and (t is None or ms==t)
                    elif scan=='full':
                        allowed=ms==t and route=='unknown'
                    else:
                        allowed=ms!=t or route!='short'
                    if allowed:
                        possible.add(True)
            expected=set(product(possible,ends))
            assert set(D['completion_options'](row,single_start=single))==expected
            bounds,trials,undefined=D['scenarios']([row],single_start=single)
            assert bounds is None and undefined==len(trials)==len(expected)
            assert all(trial['delta'] is None for trial in trials)
            assert row==values
        count+=1
    assert count==576
    # b 的下一个互斥任务恰在 1749000 毫秒开启。多余的可用毫秒不得借给 b。
    for earliest in (1748998,1748999):
        r=deepcopy(b)
        r.update(free_ms=earliest,ready_ms=earliest,deadline_ms=1800000,latest_ms=1758000,
                 slack_ms=1758000-earliest,route='short',start_ms=earliest,scan='gap',
                 arrival_ms=None,on_time=None,adopt=None)
        r['refs']['scan'][-1]='gap'
        r['refs']['result_conflict']=dict(reason='AFTER_WINDOW',raw_ms=1749000)
        options=D['completion_options'](D['window'](r))
        assert {a for a,_ in options}==({True,False} if earliest==1748998 else {False})
    r['refs'].pop('result_conflict')
    r.update(free_ms=1749000,ready_ms=1749000,start_ms=None,slack_ms=9000)
    unresolved(D['tabulate']([r]))
    # 有可行补全却只剩一臂，或仅部分补全有两臂，都与归属未决不同。
    one=D['tabulate']([b])
    assert one['undefined']==1 and one['unavailable']['bounds']=='no_defined_completion'
    mixed=D['tabulate']([b,base['rows'][6]])
    assert mixed['undefined']==1 and mixed['bounds']==[[1,1],[1,1]]
    rejects(D['scenarios'],[D['window'](b),D['window'](b)])
    rejects(D['scenarios'],[D['window'](b),dict(D['window'](c),root='m2')])
    for name in ('gap','unscanned','fGap'):
        report=evaluate(build(name))
        keep=deepcopy(report)
        assert report['bounds']==([[-1,10],[4,5]] if name=='fGap' else [[-2,3],[5,12]])
        admitted=[r for r in report['windows'] if r['eligible']]
        limits,conditions,empty=D['scenarios'](admitted,single_start=True)
        assert limits==[[-1,10],[5,12]] and empty==0 and len(conditions)==4
        assert len(report['trials'])==8 and report==keep
    print(count,'choice cells twice; exact milliseconds, empty arms and three single-start contrasts OK')


def clock_matrix():
    """六窗同时撤任意组合的时间证据，逐项核算。a 的 09 证据固定不动。"""
    api=runpy.run_path(str(K/'10A.py'))
    env=api['build'].__globals__
    original=api['build']()
    cols=('receipt','free','deadline','travel','start','arrival')
    flags=cols+('registration','blocked')
    def redact(name,*args,**kwargs):
        rows=api['raw'](name,*args,**kwargs)
        if name in ('signals.csv','10A-prefix.csv','10A-action.csv','10A-result.csv'):
            for row in rows:
                if row['source'] not in 'bcdefg':
                    continue
                for col in cols:
                    if col in row and col in lost:
                        row[col]=''
                if 'path' in row and 'blocked' in lost:
                    row['path']='blocked'
        return rows
    empty=0
    for mask in product((False,True),repeat=len(flags)):
        lost={k for k,v in zip(flags,mask) if v}
        goals=deepcopy(api['data']['window_goals'])
        if 'registration' in lost:
            for rec in goals.values():
                rec['deadline_ms']=None
        with patch.dict(env,raw=redact),patch.dict(api['data'],window_goals=goals):
            bundle=api['build']()
            old={r['source']:r for r in bundle['rows']}
            assert api['get_rows']([],reused=old)==bundle
        grouped=D['tabulate'](bundle['rows'],bundle['freeze'],bundle['choice_digest'])
        assert bundle['rows'][0]==original['rows'][0]
        eligible=(False if 'blocked' in lost else
                  None if lost.intersection({'receipt','free','deadline','travel','registration'}) else True)
        reason='BLOCKED' if eligible is False else 'PREFIX_GAP' if eligible is None else 'ELIGIBLE'
        for r,prior in zip(grouped['windows'][1:],original['rows'][1:],strict=True):
            for k in cols:
                assert r[k+'_ms']==(None if k in lost else prior[k+'_ms'])
            for key,needs in [('ready',{'free','receipt'}),('latest',{'deadline','travel'}),
                              ('slack',{'free','receipt','deadline','travel'})]:
                assert r[key+'_ms']==(None if lost & needs else prior[key+'_ms'])
            assert r['eligible'] is eligible and r['reason']==reason
            adoption=None if eligible is not True or prior['scan']=='gap' else (
                False if 'start' in lost else prior['adopt'])
            assert r['adopt'] is adoption and r['scan']==(prior['scan'] if eligible else 'na')
            met=None if 'deadline' in lost or 'arrival' in lost else prior['on_time']
            assert r['on_time'] is met
            assert r['arrival_lag_ms']==(None if met is None else prior['arrival_ms']-prior['deadline_ms'])
        if eligible is not True:
            six=D['tabulate'](bundle['rows'][1:])
            assert six['eligible']==six['games']==0 and not six['trials']
            assert all(six[k] is None and six['unavailable'][k]=='no_eligible_window'
                       for k in ('adoption','appearance','arrival','use_arrival','other_arrival','delta','bounds'))
            assert grouped['adoption']==[0,1] and grouped['delta'] is None
            assert grouped['unavailable']['delta']=='empty_arm'
            empty+=1
    assert empty==252
    print('256 time masks x 6 windows, fully reused packets, no eligible denominator',empty)


def time_endpoints():
    """同一实例经实际签票、效果读取、空值重用及回包前变更。"""
    baseline=build()
    q=fixtures['request']
    old=reader(baseline)
    raw=A['raw']
    current={}
    def edited(name,*args,**kwargs):
        rows=raw(name,*args,**kwargs)
        if name in ('signals.csv','10A-prefix.csv'):
            for row in rows:
                if row['source']==source:
                    row.update(current)
        return rows
    def verify_gap():
        packet=build()
        req=dict(q,body=dict(q['body'],view='detail',fingerprint=packet['fingerprint']))
        ticket=reader(packet,audit=True)
        reply=trial_reply(req,packet,ticket,ticket)
        assert (reply['status'],reply['code'])==(200,'PARTIAL')
        report=reply['data']
        x,=[r for r in report['windows'] if r['source']==source]
        assert x['eligible'] is (False if current.get('path')=='blocked' else None)
        assert x['adopt'] is None and x['scan']=='na'
        prior,=[r for r in baseline['rows'] if r['source']==source]
        assert (x['start_ms'],x['arrival_ms'])==(prior['start_ms'],prior['arrival_ms'])
        assert x['on_time'] is (None if 'deadline' in current else prior['on_time'])
        if x['on_time'] is None:
            assert x['arrival_lag_ms'] is None
        if source=='f':
            assert [report[k] for k in ('adoption','appearance','arrival','delta')]==[[4,5],[3,4],[2,5],[2,3]]
        if source in ('b','c'):
            other=report['windows'][1 if source=='c' else 2]
            assert other['adopt'] is True and other['eligible'] is True
            assert report['appearance']==[3,5]
        reused={r['source']:r for r in packet['rows'] if r['source']!=source}
        assert A['get_rows']([source],reused=reused)==packet
        assert trial_reply(q,baseline,old,old)['status']==410
    with patch.dict(build.__globals__,raw=edited):
        for source in 'bcdefg':
            record=A['data']['window_goals'][source]
            for new,registry_missing in ((dict(travel=''),False),(dict(travel='',path='blocked'),False),
                                         (dict(deadline=''),False),({},True),(dict(deadline=''),True)):
                with patch.dict(current,new),patch.dict(record):
                    if registry_missing:
                        record['deadline_ms']=None
                    verify_gap()
        source='c'
        for change,expected in (
            (dict(receipt='0',free='0'),'PREFIX_GAP'),
            (dict(receipt='',free='',travel='1801'),'TOO_LATE'),
            (dict(receipt='',free='',travel='1800'),'PREFIX_GAP'),
            (dict(receipt='1800',free='',travel=''),'TOO_LATE'),
            (dict(receipt='',free='1800',travel=''),'TOO_LATE'),
            (dict(receipt='',free='1799',travel=''),'PREFIX_GAP'),
            (dict(receipt='1800',free='',travel='',path='blocked'),'BLOCKED')):
            with patch.dict(current,change):
                point=evaluate(build())['windows'][2]
                assert point['reason']==expected
                if change.get('travel')=='1801':
                    assert point['latest_ms']==-1000 and point['slack_ms'] is None
        with patch.dict(current,deadline='',travel=''):
            denied=evaluate(build('goalYN'))['windows'][2]
            assert denied['reason']=='BLOCKED' and denied['goal'] is False
            assert denied['arrival_ms']==1803000 and denied['on_time'] is None
        source='f'
        for change in (dict(deadline='1561'),dict(travel='41'),dict(deadline='0'),
                       dict(travel='0'),dict(travel='-1'),dict(deadline='1.2')):
            with patch.dict(current,change):
                assert reader(baseline) is None
                reply=trial_reply(q,baseline,old,old)
                assert reply['status']==409 and reply['data'] is reply['snapshot'] is None
                with patch.dict(A['wire']['sessions'],s1=A['wire']['sessions']['s2']):
                    assert trial_reply(q,baseline,old,old)==fixtures['denied']
        # 单读必须独立复核前缀修订，即使外层尚未开始核账。
        summarize=D['summary']
        for change,status in ((dict(travel=''),410),(dict(travel='41'),409)):
            def replace(report):
                summary=summarize(report)
                current.update(change)
                return summary
            with patch.dict(current),patch.dict(D,summary=replace):
                result=trial_reply(q,baseline,old,old)
                assert result['status']==status and result['data'] is result['snapshot'] is None
    assert trial_reply(q,baseline,old,old)==fixtures['response']
    row=baseline['rows'][5]
    for name in ('receipt','free','deadline','travel','start','arrival'):
        faults=[False,True,-1,1.0,'0']+([0] if name in ('deadline','travel') else [])
        for value in faults:
            rejects(D['window'],dict(row,**{name+'_ms':value}))
    print('30 live gaps, partial reuse, zero clocks, vetoes, incompatible values, post-score revisions OK')


def result_windows():
    """逐毫秒比对判据。只替换受托演算的本地读数，不向调用方开放改值入口。"""
    reference = {r['source']:r for r in build()['rows']}
    fixture = fixtures['arrival_test']
    for source,start,ms,choice,why,met in fixture['rows']:
        row = deepcopy(reference[source])
        row.update(start_ms=start,adopt=choice,arrival_ms=None if why else ms,on_time=met)
        if source=='b' and start==1749000:
            row['start_conflict']='OUTSIDE_TASK'
        if why:
            row['refs']['result_conflict']=dict(reason=why,raw_ms=ms)
        checked=D['window'](row)
        assert checked['adopt'] is choice and checked['on_time'] is met
        assert checked['refs']==row['refs'] and checked['start_ms']==start
        assert checked['arrival_lag_ms']==(None if why or ms is None else ms-row['deadline_ms'])
        if why:
            # 无审计痕迹的矛盾时间不能经纯算术入口冒充有效结果。
            row['refs'].pop('result_conflict')
            row.update(arrival_ms=ms,on_time=ms<=row['deadline_ms'])
            rejects(D['window'],row)
    # 失去或篡改归属凭据时，检查邻窗不受牵连。未观测到读数时不制造原值。
    table=A['data']['task_windows']
    b,c=table['b'],table['c']
    damaged=[None,{},dict(table,c=None),dict(table,c=b),
             dict(table,c=dict(c,open_ms=1749000.0)),dict(table,c=dict(c,open_ms=1748999)),
             dict(table,c=dict(c,next_ms=1749000)),dict(table,c=dict(c,key=['FG-02','U',True,'c',2]))]
    for lost in damaged:
        with patch.dict(A['data'],task_windows=lost),patch.dict(D['DESIGN'],task_windows=lost):
            bundle=build()
            result=D['tabulate'](bundle['rows'],bundle['freeze'],bundle['choice_digest'])
            rows={r['source']:r for r in result['windows']}
            assert rows['c']['refs']['result_conflict']==dict(reason='WINDOW_UNKNOWN',raw_ms=1803000)
            assert rows['c']['on_time'] is rows['c']['arrival_ms'] is rows['c']['arrival_lag_ms'] is None
            assert 'result_conflict' not in rows['e']['refs']
            assert result['adoption']==[4,6] and result['appearance']==[3,5]
            if lost:
                assert rows['b']['arrival_ms']==1555000 and result['arrival']==[3,5]
            else:
                assert result['arrival'] is result['delta'] is None
            rejects(D['window'],reference['c'])
    rejects(D['unique'],[('b',b),('b',b)])
    assert D['window'](reference['c'])['on_time'] is False
    # 次窗本席的计划状态不改变前窗上界。无实启只剩已核归属下界。
    for name in ('goalYY','goalYN','goalYU'):
        first=next(r for r in build(name)['rows'] if r['source']=='b')
        first.update(arrival_ms=None,on_time=None)
        first['refs']['result_conflict']=dict(reason='AFTER_WINDOW',raw_ms=1749000)
        assert D['window'](first)['adopt'] is True
    for name,source,low,why in (('withdraw','a',1540000,'BEFORE_START'),
                                 ('partial','c',1754000,'BEFORE_WINDOW')):
        raw=next(r for r in build(name)['rows'] if r['source']==source)
        assert D['window'](dict(raw,arrival_ms=low,on_time=True))['on_time'] is True
        raw['refs']['result_conflict']=dict(reason=why,raw_ms=low-1)
        assert D['window'](dict(raw,arrival_ms=None,on_time=None))['arrival_lag_ms'] is None
    # 各场景只撤指定一项。资格、扫描、选择、终点缺证各自生效。
    for name,source,eligible,adopt,arrival,met in (
            ('withdraw','a',None,None,1582000,False),('gap','a',True,None,1582000,False),
            ('partial','c',True,None,1803000,False),('goalYN','c',False,None,1803000,False),
            ('outcomeGap','c',True,True,None,None),('bothGap','g',True,None,None,None)):
        r=D['window'](next(r for r in build(name)['rows'] if r['source']==source))
        assert r['eligible'] is eligible and r['adopt'] is adopt and r['arrival_ms']==arrival
        assert r['on_time'] is met and 'result_conflict' not in r['refs']
    print('result clocks',len(fixture['rows']),'registration faults',len(damaged),'and 6 isolated gaps OK')


def crossed_result():
    """两个结果来源同时错列，授权服务也会拿到错值。校验主表、局部、读票与恢复。"""
    class Shift(csv.DictReader):
        def __init__(self,file,*args,**kwargs):
            self.changed=Path(file.name).name in ('signals.csv','10A-result.csv')
            super().__init__(file,*args,**kwargs)
        def __next__(self):
            row=super().__next__()
            if self.changed and row['source']=='c':
                row['arrival']='1555'
            return row
    baseline=build()
    prior=evaluate(baseline)
    old=reader(baseline,audit=True)
    q=fixtures['request']
    detail=dict(q,key='d2',body=dict(q['body'],view='detail'))
    expected=fixtures['arrival_test']['conflict']
    with patch.object(csv,'DictReader',Shift):
        src=build()
        assert src['choice_digest']==baseline['choice_digest'] and src['freeze']==baseline['freeze']
        assert src['observed_digest']!=baseline['observed_digest']
        class Sealed(dict):
            def __getitem__(self,k):
                assert k!='result_conflict', 'early conflict read'
                return super().__getitem__(k)
            def get(self,k,default=None):
                return self[k] if k in self else default
        protected=[dict(r,refs=Sealed(r['refs'])) for r in src['rows']]
        rejects(lambda h:D['tabulate'](protected,src['freeze'],h),'0'*64)
        score=evaluate(src)
        local=D['tabulate'](src['rows'],src['freeze'],src['choice_digest'])
        assert local=={k:score[k] for k in local}
        c=next(r for r in score['windows'] if r['source']=='c')
        for name,value in expected.items():
            if name=='refs':
                assert all(c['refs'][k]==v for k,v in value.items())
            else:
                assert D['canonical']((c if name in c else score)[name])==D['canonical'](value)
        assert score['attempts']==prior['attempts'] and len(score['trials'])==8
        assert [r for r in score['windows'] if r!=c]==[r for r in prior['windows'] if r['source']!='c']
        assert [k[3] for k in score['unknown']['arrival']]==['c','e']
        assert not score['counterexamples']['timely_but_failed']
        assert [k[3] for k in score['counterexamples']['other_but_met']]==['f']
        match=next(m for m in score['matches'] if m['match']=='FG-02')
        assert match['outcomes']['use']==dict(yes=1,no=0,unknown=1,mixed=False)
        rejects(evaluate,baseline)
        basic,auditor=reader(src),reader(src,audit=True)
        assert trial_reply(q,src,old,old)==fixtures['denied']
        summary=trial_reply(q,src,basic,basic)
        assert summary['code']=='PARTIAL' and summary['data']==D['summary'](score)
        assert 'raw_ms' not in D['canonical'](summary)
        assert trial_reply(detail,src,auditor,auditor)['data']==score
        for entry,exit_ in ((basic,auditor),(auditor,basic),(basic,basic)):
            assert trial_reply(detail,src,entry,exit_)==dict(fixtures['denied'],key='d2')
        # 改原值但仍命中同一原因，纯时间判断无法识别。必须交回同版来源复核。
        forged=deepcopy(src)
        wrong=next(r for r in forged['rows'] if r['source']=='c')
        wrong['refs']['result_conflict']['raw_ms']+=1
        forged['observed_digest']=A['sha']({k:v for k,v in forged.items()
                                            if k not in ('scenario','observed_digest','digest')})
        forged['digest']=A['sha']({k:v for k,v in forged.items() if k!='digest'})
        rejects(evaluate,forged)
    bad=deepcopy(next(r for r in src['rows'] if r['source']=='c'))
    for note in (None,{},dict(reason='BEFORE_START',raw_ms=1555000),
                 dict(reason='BEFORE_WINDOW',raw_ms=True),dict(reason='BEFORE_WINDOW',raw_ms=-1),
                 dict(reason='BEFORE_WINDOW',raw_ms=1803000),dict(reason='BEFORE_WINDOW',raw_ms=1555000,extra=0)):
        rejects(D['window'],dict(bad,refs=dict(bad['refs'],result_conflict=note)))
    rejects(D['window'],dict(bad,refs=dict(bad['refs'],result=['signals.csv','FG-02','b','arrival'])))
    rejects(D['window'],dict(bad,arrival_ms=1555000))
    rejects(D['window'],dict(bad,on_time=True))
    rejects(evaluate,src)
    fresh=build()
    assert trial_reply(q,fresh,auditor,auditor)==fixtures['denied']
    assert evaluate(fresh)==prior
    print('crossed arrival, local/full equality, 8 completions, audit-only detail, source recovery OK')


def appearances():
    # 独立判据：数完所有二元补全。未知能翻转有无出现时必须回空值。
    n = 0
    for length in range(1,5):
        for cells in product((True,False,None), repeat=length):
            opts = [(x,) if x is not None else (True,False) for x in cells]
            results = set(map(any, product(*opts)))
            expected = results.pop() if len(results) == 1 else None
            assert D['appearance'](cells, True) is expected
            assert D['appearance'](cells, False) is (True if True in cells else None)
            n += 1
    assert n == 120
    print('appearance', n, 'complete and', n, 'incomplete surveys OK')


def compare_groups(result):
    # 每局整组，保留 FG-02 的两次选择和两个不一致的终点。空臂单列。
    groups = [m['outcomes'] for m in result['matches'] if m['eligible']]
    totals = Counter()
    for draw in product(groups, repeat=len(groups)):
        def ratio(which):
            hits = sum(m[which]['yes'] for m in draw)
            n = hits + sum(m[which]['no'] for m in draw)
            return Q(hits, n) if n else None
        a, b = ratio('use'), ratio('other')
        totals[None if a is None or b is None else a-b] += 1
    assert sum(totals.values()) == 46656 and totals[None] == 2*4**6-2**6 == 8128
    # 不能用自身或同源组作参照。下例从独立局值表取 z，仅核算术。
    ref = legacy['reference']
    assert -(15-sum(ref)/len(ref))/stdev(ref) == 0.5 and stdev([10,10,10]) == 0
    assert result['interval'] is None and result['recommendation'] is None
    print('group draws',sum(totals.values()), 'valid',sum(totals.values())-totals[None], 'empty',totals[None])


def postgame():
    p = legacy['pressure']
    lag = [[lo-p['arrive'][1],hi-p['arrive'][0]] for lo,hi in p['recover']]
    assert lag == [[2,13],[-8,3]]
    def net(tags):
        if (not tags['disjoint'] or len(set(tags['units'])) != 1 or
                not all(tags['opportunity_cost_witness'])):
            return None
        return [gain-paid-alt-loss for gain,paid,alt,loss in p['net']]
    tags = fixtures['pressure_test']
    assert net(tags) == [25,-5]
    assert net(dict(tags, disjoint=False)) is None
    assert net(dict(tags, units=['wood','wood','food','wood'])) is None
    assert net(dict(tags, opportunity_cost_witness=['', 'P1'])) is None
    game = fixtures['postgame_test']
    def channel(claims, which):
        def value(side):
            observations = {v for key, ch, party, v in claims if ch == which and party == side}
            if not observations:
                return 'unknown'
            return observations.pop() if len(observations) == 1 else 'conflict'
        return [value(side) for side in game['parties']]
    initial = game['claims']
    assert channel(initial,'game') == ['win','loss']
    assert channel(initial[1:],'game') == ['unknown','loss']
    conflict = initial + initial + game['competing']
    assert channel(conflict,'game') == ['conflict','conflict']
    assert channel(conflict,'ruling') == ['loss','win']
    assert channel(game['competing'],'game') == ['loss','win']
    print('pressure endpoints', lag, 'net', net(tags), 'M7 channel separation OK')


if __name__ == '__main__':
    src = build()
    cases = {c:evaluate(build(c)) for c in sorted(A['CHANGES'])}
    verify(src, cases)
    adversarial(src)
    goal_cases()
    blind_order()
    order_ownership()
    route_and_execution()
    action_windows()
    completion_times()
    completion_choices()
    clock_matrix()
    time_endpoints()
    result_windows()
    crossed_result()
    appearances()
    compare_groups(cases['base'])
    postgame()
    read_test()
    provider_stages()
    provider_authorization()
    source_copies()
    evidence_changes()
    task_revisions()
