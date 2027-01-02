"""第 11 阶段整包复算。按同包模块显式选取现行入口，不执行旧试点。"""
from pathlib import Path
from itertools import product
import runpy

K=Path(__file__).resolve().parent
def source(name):
    return runpy.run_path(str(K/(name+'.py')))

timing=source('timing')
time_check=timing['time_check']
c45,field=timing['c45'],timing['field']
population_detail=c45['population_detail']
qualify=field['qualify']
wiki_cut=field['wiki_cut']
evaluate=source('recovery')['evaluate']
implication=source('implication')
search=implication['search']
prefix_detail=implication['prefix_detail']
classify=implication['classify']
scan=source('scan')
build=scan['build']
recompute=scan['recompute']
run=source('exchange')['run']

def time_tests():
    count=0
    for r,f,g,t,eq,clear in product((None,1512000,1512001,1512002),(None,1512000,1512001,1512002),
            (1511999,1512000,1512001,1512002,1512003,1560000),(None,1,2,42000),
            (True,False,None),(True,False,None)):
        actual=time_check(received=r,released=f,travel=t,goal=g,allow_equal=eq,clear=clear,as_of=1512001)
        visible=[d for d in (r,f) if d is not None and d<=1512001]
        # 独立在有限域内用可能到达时刻计算。最小耗时和一个必迟大值足以覆盖两端。
        starts=[max(1512000,*visible)] if visible else [1512000]
        if len(visible)<2:starts.append(1600000)
        possible=set()
        for start,d,allow,open_ in product(starts,[1,60000] if t is None else [t],
                [True,False] if eq is None else [eq],[True,False] if clear is None else [clear]):
            possible.add(open_ and (start+d<g or start+d==g and allow))
        assert actual['eligible'] is (next(iter(possible)) if len(possible)==1 else None), (r,f,t,g,eq,clear)
        if t is None:assert actual['slack'] is actual['latest'] is None
        count+=1
    assert time_check()['slack']==6000
    assert time_check(goal=1561000,received=1518500,as_of=1518500)['eligible'] is None
    for kwargs in ({'as_of':1511999},{'travel':True},{'travel':0},{'goal':False}):
        try:time_check(**kwargs)
        except ValueError:continue
        raise AssertionError(kwargs)
    return count

def investments():
    # 同一可行账四种输入。对照每期均扣 20，转线取其加差额，两案同有首投。
    times=[0,10000,20000,30000]
    n=0
    for cumulative in product((-1,0,1),repeat=4):
        delta=[v-u for u,v in zip((0,*cumulative),cumulative)]
        first=next((t for t,v in zip(times,cumulative) if v>=0),None)
        held=next((t for i,t in enumerate(times) if min(cumulative[i:])>=0),None)
        expect='PASS' if first is not None and first<=10000 and held is not None else 'FAIL'
        forms={'B':list(zip(times,cumulative)),'D':list(zip(times,cumulative)),
               'K23':list(zip(times,delta)),'K67':[(t,-20+x,-20) for t,x in zip(times,delta)]}
        for name,values in forms.items():
            opts=dict(spent=(0,20-delta[0]),cutoff=30000,first_due=10000,held_due=30000)
            answer=evaluate(name,values,**opts)
            assert answer['gate']==expect,(name,cumulative,answer)
            if first is not None:assert answer['first_ms']==first
            if held is not None:assert answer['held_ms']==held
            assert evaluate(name,values,**opts,permit=False)=={'status':'UNAVAILABLE'}
            n+=1
    for amount in (9,10,11):
        vals=list(zip(times,(10-amount,20-amount,5-amount,30-amount)))
        result=evaluate('D',vals,spent=(0,amount),cutoff=30000,first_due=10000,held_due=30000)
        assert result['first_ms']==(10000 if amount==11 else 0)
        assert result['held_ms']==30000 and result['gate']=='PASS'
        assert result['after_loss_ms']==(10000 if amount==11 else 30000)
    # 截断前的连续负段：d 落在两个变点中间也有独立否决。
    for d in range(31):
        answer=evaluate('D',[(0,0),(10,-1),(20,1)],spent=(0,10),cutoff=30,
                        held_due=d,complete=False,through=21)
        assert answer['gate']==('FAIL' if d<20 else 'PENDING'),(d,answer['gate'])
    return n

def bridge():
    # 固定采用真，P、Y 可以分别未知。交换两个方向后，排除集合必须随前件变化。
    n=0
    for p,y,ok,closed in product((False,None,True),(False,None,True),(False,True),(False,True)):
        pair=('辛',p,True,None if y is None else int(y))
        rows=(('己',True,True,2000),pair) if ok else (pair,)
        domain=tuple(x[0] for x in rows)
        answer=search(rows,domain,complete=closed)
        for key,a,b in [('sufficient',p,y),('necessary',y,p)]:
            if a is True and b is False:want='驳回'
            elif not closed or a is None or (a and b is None):want='未证'
            elif not ok and a is False:want='不适用'
            else:want='仅冻结全集成立'
            assert answer[key]==want,(rows,key,want,answer[key])
            n+=1
    return n

def version():
    x=scan['seed'](scan['source']()[0])
    seed=x|{'next':('A2',[104000]),'cut':('A3',[102000])}
    n=0
    for root,merged,stamp,hits in product(('cut','next'),(False,True),
            (None,'','未知','unknown','   '),(False,True)):
        initial=seed|({'pre.B':seed['pre.A']} if merged else {})
        entry=(stamp,[102000 if root=='cut' else 104000] if hits else [])
        change=initial|{root:entry}
        base=build(initial)
        table,_,bad=recompute(initial,change,base)
        assert not bad and table==build(change) and recompute(change,initial,table)[0]==base
        values=scan['values'](table)
        assert values['scan0' if root=='cut' else 'scan1'] is None
        if root=='cut':
            assert values['find.A']=='missing' and values['lineage']!='variant'
            assert 'end.A' not in table['test'][1] and 'N27' not in table['test'][1]
            assert ('end.B' in table['test'][1]) is (not merged)
            if not merged:assert values['test']['B'][1]=='refute'
        else:assert table['test']==base['test']
        n+=1
    for token,extra in product(('未知','  UNKNOWN ',None),([],[6001])):
        alt=x|{'patch':(token,extra)}
        base=build(x)
        table,_,bad=recompute(x,alt,base)
        assert not bad and table==build(alt) and recompute(alt,x,table)[0]==base
        v=scan['values'](table)
        assert v['exception']==(None,None) and v['a'][0][0]=='U'
        assert v['X21.a'] and all(v[k] is None for k in ('X21.b','X21.c',*scan['CHANNEL']))
    return n

def events():
    def check(seq,states):
        out=run(seq)
        got=[v['reply']['state'] for v in out]
        assert got==states,(seq,got,states)
        assert all(z['reply']=={'state':'UNAVAILABLE'} for z in out if z['reply']['state']==deny)
        return out
    deny='UNAVAILABLE'
    start=['analyse',1]
    parent=['stop','Recording/G1@1']
    switch=['restore',1,'r2']
    receipt='Evidence/received@1'
    n=0
    for key in ('Recording/prefix@1','Evidence/goal@1','Evidence/route@1','Evidence/released@1',
                receipt,'AccessGrant/F1@3'):
        for prefix in ([],[parent,switch,['analyse',2]]):
            cases=[start,*prefix,['race',1,'editor',key],['read',1,'editor'],['read',1,'actual'],
                   ['stop',receipt],['research','withdraw']]
            base='PARTIAL' if key=='AccessGrant/F1@3' else deny
            alt='PARTIAL' if key in (receipt,'AccessGrant/F1@3') else deny
            check(cases,['已校验']+(['COMMIT','COMMIT','已校验'] if prefix else [])+
                  [base,base,'OK','COMMIT',alt])
            n+=1
    for key in ('AccessGrant/F1@5','Recording/independent-G1@1','Ruleset/F1-G1@2','Manifest/F1@2'):
        # 同样的禁线应覆盖三处并发位置。全程无权读取停用对象。
        for i in (0,1,2):
            seq=[parent,[*switch,'before']]
            seq.insert(i,['stop',key])
            out=run([start,*seq,switch,['analyse',2],['read',2,'link']])
            assert out[i+1]['reply']=={'state':'COMMIT'}
            assert out[-3]['reply']['state']==deny and out[-1]['reply']['state']==deny
            assert all(z['audit']['watermark']==1 for z in out)
            n+=1
    wrong={'requested':'Manifest/F1@9'}
    for ver,prefix in ((1,[]),(2,[parent,switch])):
        for first in ([],[['analyse',ver]]):
            for extra in ({'purpose':'分析'},{'targets':['Opportunity/FG01A@1','Option/outer@2']},{}):
                out=run(prefix+first+[['analyse',ver,wrong|extra]])
                assert out[-1]['reply']=={'state':deny if extra else 'STALE'}
                assert out[-1]['audit']['accepted']==len(first)
                n+=1
    for navi,remain in [('07','P03.2'),('03','P07.3')]:
        r=check([start,['race',1,'nav','Recording/ui'+navi+'@1'],['read',1,'nav'],
                 ['read',1,'graph'],['read',1,'raw']],['已校验',deny,'OK','OK','OK'])
        assert r[2]['reply']['navigation']==[remain] and len(r[3]['reply']['places'])==2
    return n

def limits():
    # 同样的 4/5、3/4 可以来自相反的机会判断，必须逐窗重核。
    u=2**63-1
    x=scan['seed'](scan['source']()[0])
    base=build(x)
    data=field['exercise']()
    facts=field['ingest'](data)
    n=0
    for extra in (0,5999,6000,6001,u-42001,u-42000,u-41999,u):
        fast=field['observed'](field['sample'](facts,additions={'a':extra}))
        original=field['wiki_cut'](data,facts,{'a':extra})[0]
        y=x|{'patch':('bookD',[extra])}
        tab,_,bad=recompute(x,y,base)
        assert not bad and tab==build(y) and recompute(y,x,tab)[0]==base
        d=scan['values'](tab)
        window=d['a'][0]
        within=42000+extra<=u
        expect='U' if not within else 'N' if extra>6000 else 'Y'
        assert window[0]==fast['rows']['a'][0]==original['rows']['a'][0]==expect
        assert d['a'][2]==22000 and original['rows']['a'][-1]==fast['rows']['a'][-1]=='N'
        assert window[2:4]==((1518000-extra,6000-extra) if within else (None,None))
        if not within:
            assert window[5] is None
            assert all(d[k] is None for k in ('X21.b','X21.c',*scan['CHANNEL']))
            assert fast['rates'][:2]==original['rates'][:2]==['4/5','3/4']
        n+=1
    for side,speed in product(('north','south'),(1,2,3,1000)):
        last=min(u,u*speed//1000)
        for length in (last-1,last,last+1):
            if length>u:continue
            y=x|{'permit':(1,True,side,'r@2'),side:('r@2',length,speed)}
            tab,_,bad=recompute(x,y,base)
            assert not bad and tab==build(y) and recompute(y,x,tab)[0]==base
            d=scan['values'](tab)
            duration=-(-length*1000//speed)
            if duration>u:
                assert all(d[k] is None for k in ('g2.time','X21.b','X21.c',*scan['CHANNEL']))
            else:assert d['g2.time'][0]==duration
            assert d['a'][0][0]=='Y'
            n+=1
    for goal,dt in product((1,1511998,1511999,1512000),(0,-1,-2)):
        t=u+dt
        allowed=goal-t-1512000
        slack=allowed if allowed>=-u-1 else None
        a=time_check(goal=goal,travel=t)
        p=c45['population_detail'](1512000,1512000,goal,t)
        q=field['qualify'](1512000,1512000,goal,t,'open',0,'Y')
        assert a==dict(eligible=False,latest=goal-t,slack=slack)
        assert p['slack']==q[-1]==slack and q[0]=='N' and p['status']=='TOO_LATE'
        n+=1
    return n

def shared_clock():
    # 三家源在同域中分别判，同钟同单位比较可见分量，独立证据停用不跨域。
    u=2**63-1
    count=0
    ticks=(None,0,1,1512000,u-1,u)
    for r,f,d,t,a in product(ticks,ticks,(None,1,1511998,1511999,1560000,u),
                              (None,1,42000,u-1,u),(None,0,1,u-42000,u-41999,u)):
        look={'pa':(r,f,d,t,'open','Y'),'g1.time':t,'exception':(None,None) if a is None else (1,a),
              'G1':None if t is None else (t,1000)}
        q=scan['qualify'](look.__getitem__,'a')[:4]
        one=qualify(r,f,d,t,'open',a,'Y')
        assert q==one,(r,f,d,t,a,q,one)
        if a==0:
            p=population_detail(r,f,d,t)
            assert (p['status'],p['ready'],p['latest'],p['slack'])==(
                {'Y':'ELIGIBLE','N':'TOO_LATE','U':'PREFIX_GAP'}[q[0]],*q[1:]),(r,f,d,t,p,q)
        count+=1
    return count

def endpoints():
    n=0
    for v in (1,2):
        start=([['stop','Recording/G1@1'],['restore',1,'r2']] if v==2 else [])+[['analyse',v]]
        fatal=('Category/P03.2@1','Category/P07.3@1','Relation/at03@1','Relation/at07@1',
               'ConditionalRule/R@1','Recording/catalog1@1')
        for key in fatal:
            seq=[['race',v,'nav',key],['read',v,'nav'],['read',v,'graph'],['read',v,'raw']]
            results=[row['reply'] for row in run(start+seq)[-4:]]
            assert results[:3]==[{'state':'UNAVAILABLE'}]*3 and results[3]['state']=='OK',(v,key,results)
            n+=1
        for key,want in [('FactRevision/FG01@1',True),('FactRevision/FG01-withdraw@1',False),
                         ('Recording/prefix@1',False),('Evidence/route@1',False),('Evidence/goal@1',False),
                         ('Recording/answer@'+str(v),True),('DimensionResult/time@'+str(v),True),
                         ('FeatureValue/slack@'+str(v),True),('AccessGrant/editor@5',True)]:
            receipt=['stop','Evidence/received@1']
            action=['stop',key]
            for ops in ([action,receipt],[receipt,action]):
                events=start+list(ops)+[['gap',v],['research','withdraw'],['read',1,'actual']]
                gap,editor,post=[row['reply'] for row in run(events)[-3:]]
                if want:assert gap['state']=='待补' and gap['answer']['latest']==1518000,(key,gap)
                else:assert gap=={'state':'UNAVAILABLE'},(key,gap)
                assert editor['state']==('PARTIAL' if want and key!='AccessGrant/editor@5' else 'UNAVAILABLE')
                assert post['state']=='OK'
                n+=1
    return n

def disposition():
    # 不通过曾否受理、旧链接或待发件判断他人的当前权限。
    n=0
    channels='match wiki graph room cache link export quote practice queue raw analyse'.split()
    for start in ([],[['analyse',1]],[['stop','Recording/G1@1'],['restore',1,'r2','before']]):
        for name in channels:
            for revoked in ('AccessGrant/F1@3','AccessGrant/'+('receipt' if name=='analyse' else name)+'@1'):
                wrong=['read',2,name]
                for earlier in (True,False):
                    cut=['stop',revoked] if earlier else ['race',2,name,revoked]
                    rows=run(start+[cut,wrong,['stop','AccessGrant/F1@5'],wrong])
                    for i in ((-3,-1) if earlier else (-4,-3,-1)):
                        assert rows[i]['reply']=={'state':'UNAVAILABLE'},(start,name,revoked,i,rows[i]['reply'])
                    assert rows[-1]['audit']['accepted']==int(start==[['analyse',1]])
                    n+=1
    for v in (1,2):
        base=[] if v==1 else [['stop','Recording/G1@1'],['restore',1,'r2']]
        template=source('exchange')['n23'](v)
        budget=template['budget']
        # 有权原题中的字段错误与合法异体分别求值，保留旧受理的原始状态。
        bad=[{'requested':None},{'requested':0},{'budget':None},{'budget':[]},
             {'budget':[budget[0],budget[1]|{'value':False}]},
             {'budget':[budget[0]|{'extra':1},budget[1]]},
             {'budget':[budget[0]|{'unit':'wood'},budget[1]]}]
        bad.extend({'context':template['context']|{name:value}} for name,value in
                    [('asOfGameMs',True),('goalGameMs',None),('allowEqual',1),('extra','unused')])
        normal=['analyse',v]
        for accepted in (0,1):
            cases=[*( (p,'INVALID') for p in bad ),
                   ({'requested':'Manifest/F1@9'},'STALE'),
                   ({'budget':[budget[0]|{'value':61},budget[1]]},'KEY_CONFLICT' if accepted else 'INVALID')]
            for patch,wanted in cases:
                for scope in ({},{'purpose':'分析'}):
                    trial=['analyse',v,patch|scope]
                    rows=run(base+[normal]*accepted+[trial,normal,trial,normal])
                    # 重试顺序是同一问题、同一受众和用途范围，合法首答只记一次。
                    a,b,c,d=rows[-4:]
                    repeat='KEY_CONFLICT' if patch==cases[-1][0] else wanted
                    assert a['reply']=={'state':'UNAVAILABLE' if scope else wanted},(v,patch,a['reply'])
                    assert c['reply']=={'state':'UNAVAILABLE' if scope else repeat},(v,patch,c['reply'])
                    assert a['audit']['accepted']==accepted and b['reply']==d['reply']
                    assert d['reply']['state']=='已校验' and d['audit']['accepted']==1
                    n+=1
        r=run(base+[['race',v,'gap','Evidence/received@1'],['gap',v],['gap',v]])[-3:]
        assert r[0]['audit']['gap_tasks']==0 and r[0]['reply']['state']!='待补'
        assert r[1]['reply']==r[2]['reply'] and r[1]['reply']['state']=='待补'
        assert r[2]['audit']['gap_tasks']==1
        n+=1
    return n

if __name__=='__main__':
    assert timing['EDITION']=='009/11/T078/timing@6'
    assert scan['EDITION']=='009/11/T078/scan@3'
    assert implication['VERSION']=='D-bridge@1/implication@3'
    for name,fn in [('时限',time_tests),('截断另验 31 条，回收四表',investments),('双向查证',bridge),('耗时与终值',limits),('同口径边界',shared_clock),('目录和缺证',endpoints),('误投、错形和交错',disposition),
                    ('规则修订另验 6 条，双窗凭据',version),('导航另验 2 种，出站与切换',events)]:
        print(name,fn())
