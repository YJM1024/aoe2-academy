"""11C · 可复算的交接小题。输入均为固定题内的已授权投影，禁止接入原始请求。"""
from itertools import product
from pathlib import Path
from csv import DictReader
import json
import sys

K = Path(__file__).resolve().parent
W = K.parents[2]/'outputs/design-pilot/kpx-01/11/0002/out'


def trace():
    with (W/'dependencies.csv').open(encoding='utf-8-sig', newline='') as f:
        edges = {r['上游返回路径'][7:]: r['输入'] for r in DictReader(f)}
    for key, inputs in {
            'X03.a': ['P03.2','P04.1','P02.3'],
            'X03.b': ['P06.3','P07.1','P06.4'],
            'X03.c': ['P09.3','P15.2'],
            'X03.d': ['X03.a','X03.b','X03.c'],
            'X04.d': ['X04.c','P09.3','X03.d'],
            'X18.d': ['X18.c','P16.4','P15.4','X18.a','X18.b']}.items():
        assert all(edges[f'{key}.{i}']==name for i,name in enumerate(inputs,1))
    assert [edges[k] for k in ['X14.c.1','X14.c.2','X14.d.3','X23.d.4','X24.a.1','X24.c.1']] == [
        'P12.3','P09.3','X14.c','X14.d','X23.d','X24.a']


def old(actions, *, duration=4000, reserve=0, exit_ok=True, read=True):
    """六秒题的字段投影。两种结果按冻结顺序取，不与红方改判矩阵共享输入。"""
    if read is not True:
        return {'state':'UNAVAILABLE'}
    hard, gaps, invalid = [], [], []

    def valid(name, val, kind, domain=lambda v:True):
        if type(val) is kind and domain(val):
            return True
        gaps.append(name)
        if val is not None:
            invalid.append(name)
        return False

    slack = None
    if valid('duration_ms',duration,int,lambda n:0<=n<2**63):
        slack = 6000-duration
        if slack<0:
            hard.append('逾期')
    changed = None
    if valid('actions',actions,list,lambda a:len(a)==2):
        ok = [valid(f'actions/{n}',a,str,lambda v:v in ('外','短','守')) for n,a in enumerate(actions)]
        if all(ok):
            changed = actions[0]!=actions[1]
    if valid('reserve',reserve,int,lambda n:-(2**63)<=n<2**63) and reserve<0:
        hard.append('超预算')
    if valid('exit_ok',exit_ok,bool) and not exit_ok:
        hard.append('无退路')
    answer = ('排除' if hard else '不查' if changed is False else
              '待核' if gaps else '候选')
    return dict(slack_ms=slack, changed=changed, hard=hard, gaps=gaps, invalid=invalid, answer=answer)


# 11B 红方合成题。0=已复工，1=仍停工。行是策略的真实收益，列是世界状态。
PAY = {'追':(0,6),'发':(4,2)}


def red(false_start=False, false_stop=False, no_report=False):
    """实报能到，按方向另开错报，默认不谎报。无报时两种状态都可能。"""
    if any(type(x) is not bool for x in (false_start,false_stop,no_report)):
        raise ValueError('先核可达报告全集和方向')
    support = {'报复工':[0,1] if false_start else [0],
               '报停工':[0,1] if false_stop else [1]}
    if no_report:
        support['未获有效报告'] = [0,1]
    branches = {}
    for report,states in support.items():
        allowed = ('发',) if report=='未获有效报告' else ('发','追')
        floors = {a:min(PAY[a][s] for s in states) for a in allowed}
        best = max(floors.values())
        winners = [a for a in allowed if floors[a]==best]
        assert len(winners)==1  # 本题固定矩阵无并列
        branches[report] = dict(possible=states, floors=floors, choose=winners[0],
                                net=best-1)
    changed = len({b['choose'] for b in branches.values()})>1
    floor = min(b['net'] for b in branches.values())
    # 可行、即时发展保 2、等待不增益，按题设同分取早行动。
    return dict(branches=branches,changed=changed,slack_ms=776000-760000-(8000+3000+1000+2000),
                after_cost=floor,admit='候选' if changed else '不查',
                choose='先查' if changed and floor>2 else '立即发展')


def revisit(at, available=True, first=True):
    """新复工回执送达当刻另问。只取查法与下令耗时确定的变体，first 表同刻已可读。"""
    if type(at) is not int or not 760000<=at<=776000 or type(available) is not bool:
        raise ValueError('核对本分支时钟和回执')
    if first is not None and type(first) is not bool:
        raise ValueError('先后未核')
    room = 776000-at-2000
    signal = ('已证复工' if first else '次序待核' if first is None else '尚未收报') if available else '撤回'
    return dict(signal=signal, order_slack=room, fresh_query_slack=room-12000,
                # 只判用这份报告下令的时限资格，不判实际下令。
                timely=False if room<0 or not available or first is False else first)


def funds(batch_at, *, holder='乙', confirmed=True):
    """教学小账。目标为可用差不低于零，甲可让十，乙不可亏。另有旧款五两案同时到账。"""
    if type(batch_at) is not int or batch_at not in (30000,30001):
        raise ValueError('末笔时间超出本题分支')
    if type(holder) is not str or holder not in ('甲','乙') or type(confirmed) is not bool:
        raise ValueError('预约或证据未绑定')
    possible = []
    for t in ((batch_at,) if confirmed else (30000,30001)):
        # 单位均为木，先后有据。同一时点到账先于算余额，预约持续到题末。
        paid = new = released = reserve = gain = 0
        timeline = []
        for now in sorted({10000,20000,25000,30000,t,31000}):
            if now==10000:
                paid = 10
            if now==20000:
                gain,new,released = 7,3,5
            if now==25000:
                reserve = 1
            if now==t:
                new += 1
            if now==31000:
                new += 5
            a = -paid - (reserve if holder=='甲' else 0)
            b = gain+new+released-(reserve if holder=='乙' else 0)
            # 个人差都按同一时段独退比较。独退也收旧款，差额中剔除。
            diff = b-released
            available = a+diff
            new_pending = paid-1-new
            assets = available+new_pending+reserve
            assert assets==gain-1 and new_pending>=0
            timeline.append((now,a,diff,available,new_pending,assets))
        at = next(r for r in timeline if r[0]==30000)
        first = next(r[0] for r in timeline if r[3]>=0)
        stable = next(r[0] for i,r in enumerate(timeline) if all(s[3]>=0 for s in timeline[i:]))
        assert at[2]>=0 and at[5]==6
        fail = [k for k,v in [('甲',at[1]+10),('乙',at[2]),('团队',at[3])] if v<0]
        possible.append(dict(first=first,stable=stable,at=at[1:],hard=fail))
    common = set.intersection(*(set(r['hard']) for r in possible))
    verdict = ('否决' if all(r['hard'] for r in possible) else
               '待核' if any(r['hard'] for r in possible) else '过线')
    return dict(rows=possible,certain=sorted(common),answer=verdict)


def class_item(diagnosis, *, grade=True, schedule=True, usable=True, wrong=1):
    """COA3 固定四次真空档都抓住。任务能否晋级与能否排课分别取权。"""
    unavailable = {'state':'UNAVAILABLE'}
    if usable is not True or (grade is not True and schedule is not True):
        return unavailable
    reply = {}
    if grade is True:
        if type(wrong) is not int or wrong not in (1,2):
            raise ValueError('误追数不在本例')
        reply['grade'] = '过关' if wrong==1 else '未过'
    if schedule is True:
        expected = dict(skill='止追',group='乙班同难',person='A',revision=2,
                        confirmed=True,observed=4,independent=4)
        qualified = (type(diagnosis) is dict and all(
            type(diagnosis.get(k)) is type(v) and diagnosis[k]==v for k,v in expected.items()))
        # 本题另锁目标、先修、时效、负荷、题源和未曝光资格，诊断不得由过关反推。
        if not qualified:
            reply['plan'] = '补诊断'
        elif reply.get('grade')=='过关':
            reply['plan'] = '进阶并延迟复测'
        else:
            # 未获晋级读取权时此处只依赖独立有权的分项诊断。
            label = diagnosis.get('first')
            mapping = {'辨':'真假对照','选':'放弃追击','执':'取消和撤退'}
            reply['plan'] = mapping.get(label,'先选后做') if type(label) is str else '先选后做'
    return reply


def evidence():
    return dict(skill='止追',group='乙班同难',person='A',revision=2,
                confirmed=True,observed=4,independent=4,first='执')


def examples():
    return {
        'A1':old(['外','外']),
        'A2':old(['外','短']),
        'A3':old(['外',None]),
        'A4':old([None,None]),
        'A5':old([]),
        'A6':old(['外','短'],reserve=-1,exit_ok=None),
        'A7':old(['外','短'],reserve=-1,exit_ok=False),
        'A8':old(['外',None],duration=None,reserve=-1,exit_ok=None),
        'A9':old(['外','短'],duration=False,read=False),
        'A10':old(['外','短'],duration=False),
        'R1':red(), 'R2':red(no_report=True),
        'R3':red(false_stop=True), 'R4':red(false_start=True),
        'T1':funds(30000), 'T2':funds(30001), 'T3':funds(30000,holder='甲'),
        'T4':funds(30000,confirmed=False), 'T5':funds(30000,confirmed=False,holder='甲'),
        'D1':class_item(evidence()), 'D2':class_item([(None,None,None)]),
        'D3':class_item(evidence(),schedule=False),
        'D4':class_item(evidence(),grade=False),
        'D5':class_item(evidence(),usable=False),
        'D6':class_item(evidence(),wrong=2),
    }


def check():
    trace()
    blocked = {'state':'UNAVAILABLE'}
    x = examples()
    assert [x['A'+str(n)]['answer'] for n in range(1,9)]==[
        '不查','候选','待核','待核','待核','排除','排除','排除']
    assert x['A3']['gaps']==['actions/1'] and x['A3']['invalid']==[]
    assert x['A5']['invalid']==['actions']
    assert x['A6']['gaps']==['exit_ok'] and x['A6']['hard']==['超预算']
    assert x['A7']['hard']==['超预算','无退路']
    assert x['A8']['gaps']==['duration_ms','actions/1','exit_ok']
    assert x['A9']==blocked and x['A10']['invalid']==['duration_ms']
    assert old(['外','短'],duration=0)['slack_ms']==6000
    for d,expected in [(2**63-1,'排除'),(2**63,'待核')]:
        r=old(['外','短'],duration=d)
        assert r['answer']==expected and (r['slack_ms'] is None)==(d==2**63)
    for n in (-2**63-1,2**63):
        for safe in (True,False):
            r=old(['外','短'],reserve=n,exit_ok=safe)
            assert r['invalid']==r['gaps']==['reserve'] and r['slack_ms']==2000
            assert r['hard']==([] if safe else ['无退路'])
            assert r['answer']==('待核' if safe else '排除')
    assert old(['外','短'],reserve=-2**63)['hard']==['超预算']
    assert old(['外','短'],reserve=2**63-1)['answer']=='候选'
    reports=x['R2']['branches']
    assert {k:v['possible'] for k,v in reports.items()}=={
        '报复工':[0],'报停工':[1],'未获有效报告':[0,1]}
    assert reports['未获有效报告']['floors']=={'发':2}
    # 只变补侦拟启。查证非负、上界12000，定长令时2000。零只用作物理下界。
    for start,lo,hi in ((774000,-12000,0),(774001,-12001,-1)):
        assert (776000-start-12000-2000,776000-start-2000)==(lo,hi)
    n=0
    for duration,pair,budget,safe in product(
            (None,5999,6000,6001),product(['外','短',None],repeat=2),(-1,0,None),(True,False,None)):
        a=old(list(pair),duration=duration,reserve=budget,exit_ok=safe)
        # 从四种独立条件逐项组装预期，倒查判决与缺项，含同选但仍有独立否决。
        assert ('逾期' in a['hard'])==(duration==6001)
        assert ('超预算' in a['hard'])==(budget==-1)
        assert ('无退路' in a['hard'])==(safe is False)
        assert len(a['gaps'])==(duration,*pair,budget,safe).count(None)
        if duration==6001 or budget==-1 or safe is False:
            expect='排除'
        elif pair in (('外','外'),('短','短')):
            expect='不查'
        elif None in (duration,*pair,budget,safe):
            expect='待核'
        else:
            expect='候选'
        assert a['answer']==expect
        n+=1
    assert n==324
    for wrong in (False,0.0,'0',[],{'n':0}):
        for k,v in [('duration','duration_ms'),('reserve','reserve')]:
            assert v in old(['外','短'],**{k:wrong})['invalid']
    assert old(['外','短'],exit_ok=1)['invalid']==['exit_ok']
    # 不通过上面的动态最优函数导出对照。直接冻结每支解及整案阈值。
    for fs,ft,none in product([True,False],repeat=3):
        b=red(fs,ft,none)
        assert b['branches']['报复工']['choose']=='发'
        assert b['branches']['报停工']['choose']==('发' if ft else '追')
        assert b['changed']==(not ft)
        assert b['after_cost']==(1 if any((fs,ft,none)) else 3)
        assert b['choose']==('立即发展' if any((fs,ft,none)) else '先查')
    assert revisit(772000)==dict(signal='已证复工',order_slack=2000,fresh_query_slack=-10000,timely=True)
    assert revisit(772000,False)['signal']=='撤回' and revisit(772000,False)['timely'] is False
    assert [revisit(774000,first=u)['timely'] for u in (True,None,False)]==[True,None,False]
    assert revisit(774001)['order_slack']==-1 and revisit(774001)['timely'] is False
    assert revisit(762000)['fresh_query_slack']==0
    assert x['T1']['rows'][0]==dict(first=20000,stable=30000,at=(-10,10,0,5,6),hard=[])
    assert x['T2']['rows'][0]==dict(first=20000,stable=30001,at=(-10,9,-1,6,6),hard=['团队'])
    assert [x[k]['answer'] for k in ['T1','T2','T3','T4','T5']]==['过线','否决','否决','待核','否决']
    assert x['T5']['certain']==['甲']
    assert funds(30001,confirmed=False)==x['T4']
    assert x['D1']==dict(grade='过关',plan='进阶并延迟复测')
    assert x['D2']==dict(grade='过关',plan='补诊断')
    assert x['D3']==dict(grade='过关') and x['D4']==dict(plan='取消和撤退')
    assert x['D5']==blocked and x['D6']==dict(grade='未过',plan='取消和撤退')
    for k in evidence().keys()-{'first'}:
        bad=evidence()
        del bad[k]
        assert class_item(bad)==x['D2']
    for bad in (None,[],{},[{}],evidence()|{'confirmed':1},evidence()|{'revision':2.0},
                evidence()|{'person':'B'},evidence()|{'skill':'追击'},evidence()|{'independent':3}):
        assert class_item(bad)==x['D2']
    for label,plan in [('辨','真假对照'),('选','放弃追击'),('执','取消和撤退'),
                       (None,'先选后做'),('并列','先选后做'),([], '先选后做')]:
        d=evidence()|{'first':label}
        assert class_item(d)==x['D1']
        assert class_item(d,grade=False)=={'plan':plan}
    without=evidence()
    del without['first']
    assert class_item(without)==x['D1'] and class_item(without,wrong=2)['plan']=='先选后做'
    assert class_item(evidence(),grade=False,wrong=2)==x['D4']
    assert class_item(evidence(),grade=False,schedule=False)==blocked
    assert len(x)==25
    return x


if __name__=='__main__':
    assert __debug__
    out=check()
    if len(sys.argv)==1:
        print('25 个交接样例，旧补侦 324 组，红方 8 组，分批到账与独立排课均符合')
    else:
        print(json.dumps({k:out[k] for k in sys.argv[1:]},ensure_ascii=False,indent=2))
