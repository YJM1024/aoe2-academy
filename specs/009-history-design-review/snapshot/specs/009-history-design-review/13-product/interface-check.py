"""交接级联验。只改已登记的合成样例，非通用接收端。"""
import io,runpy,contextlib,copy
from pathlib import Path
N=Path(__file__).resolve().parent
def load(name):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(N/(name+'.py')))
c,a,q,x=map(load,['13D1-current','13D1-api','13D1-qa','../11-knowledge/exchange'])
def audit():
    baseline=c['study']['audit']
    def must_fail(fn):
        try:fn()
        except (TypeError,ValueError):return
        raise AssertionError('不应受理')
    for kind in [True,1,' 1','1/1']:
        rows=copy.deepcopy(baseline)
        next(r for r in rows if r['id']=='W4')['pi']=kind
        if kind=='1/1':assert c['audit'](rows)==c['audit'](baseline)
        else:must_fail(lambda:c['audit'](rows))
    for side in range(2):
        pair=[(1,5),(1,5)]
        pair[side]=(True,5)
        must_fail(lambda:c['sample'](2,pair[0],4,pair[1],3,1))
    print('审计与样本追加题',6)

def budget():
    base=x['n23'](1)
    assert base==a['source']('../11-knowledge/11A1.json')['request']
    lines=base['budget']
    count=0
    # 首发、已受理分别用全量原生入口裁决。先核授权，数据合格才对照下游局部算例。
    for prior in (False,True):
        prefix=[['analyse',1]] if prior else []
        def submit(body,want):
            nonlocal count
            replies=x['run'](prefix+[['submit',1,body]])
            result=replies[-1]
            assert result['reply']['state']==want,(result,want)
            assert result['audit']['accepted']==int(prior or want=='已校验')
            if want=='已校验' and prior:assert replies[0]['reply']==result['reply']
            if want!='已校验':assert result['reply']=={'state':want}
            count+=1
        for i in (0,1):
            for v in [0,60,61,2**63-1,2**63,-1,True,1.0,None,'1']:
                items=copy.deepcopy(lines)
                items[i]['value']=v
                body=base|{'budget':items}
                good=type(v) is int and 0<=v<2**63
                expected=('已校验' if good and v==lines[i]['value'] else
                          'KEY_CONFLICT' if good and prior else 'INVALID')
                submit(body,expected)
                assert q['budget_items'](items,prior)==(('receipt' if prior else 'accept')
                        if expected=='已校验' else expected)
                assert a['budget_decision'](body,base,True,prior)==expected
            for wrong in (None,False,6,['value','unit'],{'value':1},{'unit':'s','value':1}):
                items=copy.deepcopy(lines)
                items[i]=wrong
                body=base|{'budget':items}
                submit(body,'INVALID')
                submit(body|{'purpose':'分析'},'UNAVAILABLE')
                assert q['budget_items'](items,prior)=='INVALID'
                assert a['budget_decision'](body,base,True,prior)=='INVALID'
                assert a['budget_decision'](body,base,False,prior)=='UNAVAILABLE'
        submit(base|{'requested':'Manifest/F1@9'},'STALE')
        submit(base|{'requested':'Manifest/F1@9','budget':[]},'INVALID')
    print('时限题原生入口',count)

def position():
    # 对 S02 既有槽位，在一次成功后丢响应的序列里追加请求。
    # bookmark 内部先验实时权和完整目标，且断言总提交及事件仍为一次。
    group=a['s']['conflicts']
    start=len(group)
    ref=q['body']['target']
    assert a['s']['S02']['send']['body']==q['body']
    try:
        for attempt in ('retry','other'):
            key=q['state']['write']['key'] if attempt=='retry' else 'q2'
            conflict='KEY_CONFLICT' if attempt=='retry' else 'STALE'
            for change in [dict(revision=True),dict(id=''),dict(kind='Plan'),dict(id=None)]:
                for live in (True,False):
                    group.append([attempt,{'target':ref|change},live,'INVALID' if live else 'UNAVAILABLE'])
                    assert q['replay'](key,q['body']|{'target':ref|change},live)==('INVALID' if live else 'UNAVAILABLE')
            for delta,expected in [({},'OK' if attempt=='retry' else 'STALE'),
                                   ({'chapter':4},conflict),({'expect':True},'INVALID')]:
                group.append([attempt,delta,True,expected])
                assert q['replay'](key,q['body']|delta)==('receipt' if expected=='OK' else expected)
        a['bookmark']()
        print('续读补充请求',len(group)-start)
    finally:del group[start:]

def receipt_cases():
    # 对照业务交接给定的单次实例。位置、请求号和服务端绑定分别给出，不把示例号当全局常量。
    from datetime import datetime
    original=copy.deepcopy(a['s'])
    def check(records,binding):
        for group in ('S01','S02','S03','S04'):
            a['envelope'](group,records[group])
        one=records['S01']['receive']
        assert one['snapshot']=='st3' and one['scope']=='本局赛后引文' and one['next'] is None
        assert one['items']==[dict(sentence='F303',report='Report/R1@1',atoms=['E04.order','E05.destroy'],
                                   focus='句旁查证',proofKey='p303')]
        saved=records['S02']
        removed=saved['removed']
        assert removed['folder']==saved['undo']['body']['folder']==saved['found']['folder']
        assert removed['revision']==saved['found']['revision']+1 and removed['linked'] is False
        shared=records['S03']
        found=shared['found']
        assert found['snapshot']=='t3' and found['prompt']=='还要核实什么？' and found['scope']=='题三.已开放题面'
        status=shared['partial']
        assert status['blocked'] is True and status['reason']=='未确认' and status['retries']==0
        assert type(status['checkedAt']) is str and datetime.fromisoformat(status['checkedAt']).utcoffset() is not None
        done,failed=status['completed'],status['failed']
        assert type(done) is type(failed) is list
        assert set(done).isdisjoint(failed) and set(done+failed)=={'缓存','临时包','索引'}
        assert len(done+failed)==shared['blocked']['pending']==3 and failed==['索引']
        proposal=records['S04']
        source=proposal['nativeReply']
        native=proposal['native']
        assert native['object']==dict(kind='Recording',id='G1',revision=1)
        cond=native['condition']
        assert cond['build']==native['object']['id'] and cond['origin']=='open-first'
        assert cond['source']=='layout1@1' and cond['budget'] is None
        view=proposal['receive']
        assert source==dict(request=proposal['native']['request'],issue=binding[0],state='待审')
        assert view['receipt']==binding[1] and view['scope']=='本人异议' and view['status']=='待核'
        assert all(type(s) is str and s.strip() for s in (removed['receipt'],shared['receive']['receipt'],
                                                         view['receipt'],source['issue']))
    link=('N26/distance@1','err-receipt')
    check(original,link)
    invalid=[]
    for group,name,fields in [('S01','receive','snapshot scope next'),('S02','removed','receipt folder'),
                              ('S03','receive','receipt'),('S03','found','snapshot prompt'),
                              ('S03','partial','reason checkedAt'),('S04','receive','receipt scope'),
                              ('S04','nativeReply','issue')]:
        for field in fields.split():
            bad=copy.deepcopy(original)
            bad[group][name][field]=True if field=='next' else None
            invalid.append(bad)
    for i in range(8):
        bad=copy.deepcopy(original)
        native=bad['S04']['nativeReply']
        if i==0:del native['issue']
        if i==1:native['epoch']=14
        if i==2:native['issue']='other'
        if i==3:bad['S01']['receive']['items'][0]['note']='私注'
        if i==4:bad['S02']['removed']['folder']='other'
        if i==5:bad['S03']['partial']['completed'].append('索引')
        if i==6:bad['S03']['partial']['completed'].append('缓存')
        if i==7:bad['S04']['native']['condition']['build']='G2'
        invalid.append(bad)
    for bad in invalid:
        try:check(bad,link)
        except AssertionError:continue
        raise AssertionError('错件、越权内容或撤回状态冲突')
    other=copy.deepcopy(original)
    other['S03']['partial']['completed'].reverse()
    check(other,link)
    other['S04']['send']['request']=other['S04']['receive']['request']=other['S04']['lost']['request']='u-other'
    check(other,link)
    other['S04']['nativeReply']['issue']='N26/distance@2'
    other['S04']['receive']['receipt']='err2'
    check(other,('N26/distance@2','err2'))
    assert a['s']==original
    check(original,link)
    print('四组原题，逐字段及嵌套错例拒收',len(invalid),'合法重排、请求与绑定更换后复原')

def lost_title(row):
    assert row['route']=='#M04' and row['heading']=='当前内容不可用'
    assert row['focus']==['H1','',None,row['heading']] and row['actual']==row['expected']==[[],[],[]]

def estimate():
    # 只变更推演参数。登记原件仍须按第十阶段 ER1 原始输入校验。
    d=load('13D1-decision')
    original=copy.deepcopy(c['ec'])
    assert original==d['economy']
    observed=c['receipts']['R']['verified_economy']
    observed(original)
    for t in (35000,35001,36000,30000):
        before=c['rates'](c['expansion'](original['rows'],t))
        other=d['measure'](d['ec']([20000,t],d['economy']['rows']))[0]
        assert before==(((1,2),(2,3)) if t<=35000 else (None,None))
        assert other==(([1,2],[1,2],[2,3]) if t<=35000 else (None,None,None))
        if t!=30000:
            wrong=copy.deepcopy(original)
            wrong['plan']['research_ms'][1]=t
            try:observed(wrong)
            except ValueError:pass
            else:raise AssertionError('推演参数写入原件')
    assert original==c['ec']==d['economy']
    print('研究变参，恰好截止与逾期 1 毫秒分判，登记原件不动')

def handoff():
    receive=load('13D1-receive')
    visits=load('13C1-check')
    for width in (390,1440):
        seq=receive['results']('owner',width)
        visits['check_return'](seq,width)
        receive['one_trip'](width,seq)
        visits['check_rotation'](seq,width)
        visits['check_bounds'](receive['results']('shell',width))
        row=receive['results']('common',width)[1057]
        lost_title(row)
        for change in (dict(heading='F303'),dict(focus=['H1','',None,'F303'])):
            try:lost_title(row|change)
            except AssertionError:continue
            raise AssertionError('撤权仍读旧标题')
        visits['check_arrival'](receive['results']('trial',width))
    receive['arrival']()
    print('同趟还焦和展开 30 趟，实到与计划双宽')

if __name__=='__main__':
    audit()
    budget()
    position()
    receipt_cases()
    estimate()
    handoff()
