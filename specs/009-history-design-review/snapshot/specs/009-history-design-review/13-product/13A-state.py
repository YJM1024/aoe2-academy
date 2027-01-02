"""009 r1，13A 设计测试向量。事实由题面给定，瞬时许可由测试替身提供。
仅对声明的合法题与变体求判据。不能充当面向任意输入的鉴权、账本或业务服务。
"""
import json
from copy import deepcopy
from itertools import product
from pathlib import Path
v=json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def same(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b

def exact(origin,target,guards,old_grant=3,current_grant=3,focus=True):
    # 来源和目标独立核权，真实系统未获权不取目标。此处只给受控合成输入。
    if any(guards.get(k) is not True for k in v['guards']):return 'UNAVAILABLE'
    if not same(old_grant,current_grant) or not same(origin,target):return 'STALE'
    return 'RESTORE' if focus else 'TITLE'

def cases():
    a=v['A']
    t=dict(a,**v['Tdiff'])
    ok=dict.fromkeys(v['guards'],True)
    assert (a['at'],t['at'])==(1582000,1540000)
    assert v['intent']['focusRef']==a['ref'] and v['intent']['field']==a['field']
    expect=v['result']['projection']
    assert expect['event']==a['ref']['id']
    assert all(same(a[k],r) for k,r in expect.items() if k not in ('event','source','unit'))
    assert all(v['result'][k]==v['packet'][k] for k in ('request','epoch','snapshot'))
    assert exact(a,a,ok)=='RESTORE' and exact(t,t,ok)=='RESTORE'
    assert exact(a,t,ok)=='STALE' and exact(a,a,ok,focus=False)=='TITLE'
    # 同刻不同子项、嵌套字段类型、漏字段、新授权都不还原旧载荷。
    changed=[dict(t,field='accepted'),dict(t,field='issued')]
    for k in t:
        u=deepcopy(t)
        del u[k]
        changed.append(u)
    for k in ('space','person','slot','purpose','question','branch','build','pov','order','item','coordinate','track'):
        changed.append(dict(t,**{k:t[k]+'2'}))
    for k in t['versions']:
        changed.append(dict(t,versions=dict(t['versions'],**{k:k+'2'})))
    for z in (True,1.0,2):changed.append(dict(t,ref=dict(t['ref'],revision=z)))
    changed.extend([dict(t,at=1540001),dict(t,selection=['a9@2']),dict(t,cutoff=1512000),dict(t,extra=0)])
    for other in changed:
        assert exact(t,other,ok)=='STALE'
        for k in ok:assert exact(t,other,dict(ok,**{k:False}))=='UNAVAILABLE'
    assert exact(a,a,ok,3,4)=='STALE' and exact(a,a,ok,4,4)=='RESTORE'
    # 阶段未知也禁辅助，开赛先于原窗口截止。
    def authorized(ms,phase):
        return phase=='局间' and 0<=ms<180000 and ms<150000
    assert [authorized(x,'局间') for x in (-1,0,149999,150000,180000)]==[False,True,True,False,False]
    assert not authorized(5000,'未知')
    print('定位差异',len(changed),'种，叠加单项失权',len(changed)*len(ok),'种。原位、标题、重取与早开赛已区分')

def visible(keys):
    # 测试账无循环。对每个受控投影逐项验实际依赖，不以同名代替。
    # 只有明确撤送达且获新凭据才有 F1-withdraw。两种互斥修订混接时不展示两种答案。
    if {'E06.d','F1-withdraw'}<=keys:keys=keys-{'E06.d','F1-withdraw'}
    result=set()
    pending=v['dependencies']
    while True:
        new={k for k,deps in pending.items() if set(deps)<=keys|result}
        if new==result:return new
        result=new

def withdrawals():
    present={'E08','E09','E06.a','E06.d','free','road','prefix','G1','G2','scenario','lesson','after','wiki','compare'}
    baseline=set(v['dependencies'])-{'gapAnswer'}
    assert visible(present)==baseline
    parts={'initial','branch'}
    assert visible(present-{'E09'})==baseline-{'breachGap'}
    assert visible(present-{'G1'})==baseline-parts-{'difference'}
    assert visible(present-{'E06.d'})==baseline-parts
    assert visible(present-{'E06.a'})==baseline-parts-{'handoverGap'}
    assert visible(present-{'after'})==baseline-{'handoverGap','breachGap','endpoints'}
    assert visible(present|{'F1-withdraw','gap-use','explicit'})==baseline-parts
    remaining=present-{'E06.d'}
    for ask,new,allow,prefix in product([0,1],repeat=4):
        state=remaining-{'prefix'}
        state|={k for k,i in zip(('explicit','F1-withdraw','gap-use','prefix'),(ask,new,allow,prefix)) if i}
        assert visible(state)==baseline-parts|({'gapAnswer'} if ask and new and allow and prefix else set())
    print('原件/用途单撤 5 类，缺证题 16 组。重开限新题，不复用旧回答')

def ordering():
    old=v['packet']
    current=dict(old,request='r43',condition='c8')
    def can_paint(ticket,reply,revoked=False):
        return not revoked and same(ticket,reply)
    assert not can_paint(current,old) and can_paint(current,current)
    assert not can_paint(current,current,True)
    for k in current:assert not can_paint(current,dict(current,**{k:None}))
    # 同时到达两种结果，重试一个不扩大另一个结果槽。
    other=dict(old,slot='fact',request='r44')
    retry=dict(current,request='r45')
    assert not can_paint(retry,current) and can_paint(other,other)
    print('晚到、撤权、重试和独立结果分开')

def write():
    # 已过格式闸的固定报告收藏示例。事务按实际提交次序串行列举。
    base=v['write']
    for first,second in [('q','q2'),('q2','q')]:
        rev=1
        accepted={}
        def save(od,permitted=True,abort=False):
            nonlocal rev
            if not permitted:return 'UNAVAILABLE'
            k=tuple(od[x] for x in ('space','caller','operation','key'))
            body=od['body']
            if type(body['chapter']) is not int or not 1<=body['chapter']<=6:return 'INVALID'
            if k in accepted:return 'REPLAY' if same(body,accepted[k]) else 'KEY_CONFLICT'
            if not same(body['expect'],rev):return 'STALE'
            if abort:return 'ABORT'
            rev+=1
            accepted[k]=deepcopy(body)
            return 'OK'
        a,b=dict(base,key=first),dict(base,key=second)
        assert save(dict(a,body=dict(a['body'],chapter=True)))=='INVALID'
        assert save(a,abort=True)=='ABORT' and rev==1 and not accepted
        assert save(a)=='OK' and save(b)=='STALE' and save(a)=='REPLAY'
        assert save(dict(a,body=dict(a['body'],chapter=3)))=='KEY_CONFLICT'
        assert save(a,False)==save(b,False)=='UNAVAILABLE' and rev==2 and len(accepted)==1
    print('收藏提交顺序 2 种，撤权优先，非法、回滚、同号重取、异体与旧前版分别查验')

# AC101：仅核已经重取、获权的合成行集合。实际可见性、视口遮挡及历史行为由原型另验。
def personal(place,opened,rows,permitted):
    if permitted is not True:return ('UNAVAILABLE',None,set())
    matches=[row for row in rows if same(row,place)]
    if len(matches)!=1:
        return ('TITLE','learning' if place[0]=='exercise' else 'list',set())
    keep={p for p in opened if sum(same(p,q) for q in rows)==1}
    return ('RESTORE',matches[0],keep|{matches[0]})

def personal_cases():
    labels=('report','knowledge','exercise','plan','branch')
    live=[(k,1,'continue') for k in labels]
    count=0
    for flags in product((False,True),repeat=len(labels)):
        opened=[p for p,on in zip(live,flags) if on]
        for row in live:
            alternatives=[r for r in live if r!=row]
            for order in [live,list(reversed(live))]:
                state,key,details=personal(row,opened,order,True)
                assert state=='RESTORE' and key==row
                assert all((p in details)==(p==row or flag) for p,flag in zip(live,flags))
                count+=1
            for new in [[],[row,row],[(row[0],2,row[2])],[(row[0],True,row[2])],[(row[0],1,'other')]]:
                changed=alternatives+new
                title='learning' if row[0]=='exercise' else 'list'
                assert personal(row,opened,changed,True)==('TITLE',title,set())
                for denial in [False,None]:
                    assert personal(row,opened,changed,denial)==('UNAVAILABLE',None,set())
            altered=list(alternatives[0])
            altered[1]+=1
            assert personal(row,opened,[row,tuple(altered)],True)[2]=={row}
    print('本人原行动作和展开',count,'组，原行缺失、重复、被覆盖、类型错误、动作失效及失权另验')

if __name__=='__main__':
    personal_cases()
    cases()
    withdrawals()
    ordering()
    write()
