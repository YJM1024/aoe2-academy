"""T103 离线设计实验。人工规定的耗时与字元预算，只复算选择、结果与计量。"""
from collections import Counter,defaultdict
import json
from pathlib import Path
def case(key,group,work,expected,**kwargs):
    return (key,group,work,tuple(expected.split()),kwargs)
batch=[
 case('s1','地图','route','可赶 可动 按时 留守待核 待核',ready=1512,start=1518,hold=None),
 case('s2','地图','route','可赶 可动 按时 禁离 否决',ready=1512,start=1518,hold=True),
 case('s3','地图','route','可赶 可动 晚发 可离 否决',ready=1512,start=1522,hold=False),
 case('s4','地图','route','过期 可动 晚发 可离 否决',ready=1522,start=1522,hold=False),
 case('s5','地图','route','跨零 资格待核 按时 可离 待核',ready=1516,start=1516,hold=False,err=3),
 case('s6','地图','route','隔离 错版',ready=1512,start=1518,hold=False,build='G2'),
 case('s7','地图','route','不可用',ready=1512,start=1518,hold=False,allow=False),
 case('s8','地图','route','未知 补视角',ready=1512,start=1518,hold=False,pov=False),
 case('s9','地图','route','可赶 尚未可动 按时 可离 否决',ready=1516,start=1512,hold=False),
 case('s10','地图','route','可赶 资格待核 按时 可离 待核',ready=1515,err=2,start=1515,hold=False),
 case('s11','地图','route','可赶 可动 按时 可离 合格',ready=1515,start=1515,hold=False),
 case('s12','地图','route','可赶 已释放 按时 可离 否决',ready=1515,start=1516,stop=1516,hold=False),
 case('s13','地图','route','可赶 可动 晚发 可离 否决',ready=1512,start=1540,hold=False),
 case('s14','地图','route','跨零 资格待核 按时 禁离 否决',ready=1516,start=1516,hold=True,err=3),
 case('s15','地图','route','跨零 可动 晚发 可离 否决',ready=1516,start=1522,hold=False,err=3),
 case('s16','地图','route','可赶 可动 晚发 留守待核 否决',ready=1512,start=1522,hold=None),
 case('s17','地图','route','跨零 资格待核 晚发 留守待核 否决',ready=1518,start=1519,hold=None,err=2),
 case('s18','地图','route','可赶 尚未可动 按时 禁离 否决',ready=1516,start=1512,hold=True),
 case('s19','地图','route','可赶 可动 按时 可离 合格',ready=1512,start=1518,hold=False),
 case('q1','侦察','scout','及时 不查',duration=12,reserve=0,fallback=True,changes=False),
 case('q2','侦察','scout','及时 候选',duration=12,reserve=0,fallback=True,changes=True),
 case('q3','侦察','scout','超期 排除',duration=15,reserve=0,fallback=True,changes=True),
 case('p1','经济','queue','重叠 可付',windows=((5,15),(11,21)),paid=80),
 case('p2','经济','queue','重叠 缺款',windows=((5,15),(11,21)),paid=40),
 case('p3','经济','queue','交接 可付',windows=((5,15),(15,21)),paid=80),
 case('p4','经济','queue','未知 可付',windows=None,paid=80),
 case('p5','经济','queue','交接 可付',windows=((15,21),(5,15)),paid=80),
 case('p6','经济','queue','无效 可付',windows=((15,15),(5,15)),paid=80),
 case('u1','未命名','meaning','两义 待审',text='近似',source='a'),
 case('u2','未命名','meaning','两义 待审',text='近似',source='a'),
 case('u3','未命名','meaning','异类 反例',text='目标相反',source='b'),
 case('u4','未命名','meaning','待核 无证',text='无依据',source='c'),
 case('u5','未命名','meaning','失败 待对账',text='无回执',source='d'),
 case('u6','未命名','meaning','隔离 引用错误',text='越界',source='e'),
 case('u7','未命名','meaning','两义 待审',text='近似',source='f'),
]
# 耗时单位为模拟毫秒。单工人，含相同队列顺序。无真实模型。
def unit(x):
    return x if type(x) is int else None


def bool_field(x):
    return x if type(x) is bool else None


def key_value(x):
    # 仅本演算器受理的有限类型。正式键另含证据及计量域。
    if x is None:return ('missing',)
    if type(x) in (bool,int,str):return (type(x).__name__,x)
    if type(x) in (tuple,list):return (type(x).__name__,tuple(key_value(i) for i in x))
    raise ValueError('未经校验的缓存输入')


def valid_payload(op,p):
    # 其余三个任务只接收题设中的固定形状，错形单项隔离。
    if op=='route':
        return all(type(n) is int and n>=0 for n in (p.get('ready'),p.get('start'),p.get('err',0),p.get('stop',1600))) and (
            p.get('hold') is None or type(p['hold']) is bool)
    if op=='queue':
        w=p.get('windows')
        return type(p.get('paid')) is int and (w is None or (
            isinstance(w,(tuple,list)) and len(w)==2 and all(isinstance(pair,(tuple,list)) and len(pair)==2 and
            all(type(n) is int and n>=0 for n in pair) for pair in w)))
    if op=='meaning':
        return p.get('text') in ('无依据','近似','目标相反','越界','无回执') and type(p.get('source')) is str
    return op=='scout'


def changed(branches):
    # 仅本双结果试件，首格为有据回报，次格为无有效回报时显式选择。
    if not isinstance(branches,(list,tuple)) or len(branches)!=2:return None
    if not all(v in ('外','短','守') for v in branches):return None
    return branches[0]!=branches[1]


def scout(slack,changes,reserve,fallback):
    # 先独立判据，再作摘要。无退路与未获证实为两种状态。
    slack,changes,reserve,fallback=unit(slack),bool_field(changes),unit(reserve),bool_field(fallback)
    hard=[];gaps=[]
    if slack is None:gaps.append('时限')
    elif slack<0:hard.append('超期')
    if reserve is None:gaps.append('成本')
    elif reserve<0:hard.append('超预算')
    if fallback is False:hard.append('无退路')
    elif fallback is not True:gaps.append('退路')
    if changes is not True and changes is not False:gaps.append('改判')
    time='时间待核' if slack is None else '超期' if slack<0 else '及时'
    verdict='排除' if hard else '不查' if changes is False else '待核' if gaps else '候选'
    # X04.d 的即时与低承诺集合由其自身证据决定。试件设两项均已独立核定。
    choices=['立即','低承诺']
    if verdict=='候选':choices.append('补侦')
    return dict(slack=slack,hard=hard,gaps=gaps,summary=(time,verdict),
                available=choices,pending=['补侦'] if verdict=='待核' else [],unique=False)


def errors(expect,got):
    # 错误确定含把未判当成否定。另报全部错值，避免仅依漏项计数。
    definitive={'可动','可离','合格','可赶','按时','及时','候选','重叠','可付','排除','不查',
                '超期','过期','否决','晚发','禁离','已释放','尚未可动','交接','分离','缺款','异类'}
    return dict(required=len(expect),correct=sum(x==y for x,y in zip(expect,got)),
                missing=max(0,len(expect)-len(got)),extra=max(0,len(got)-len(expect)),
                wrong=sum(x!=y for x,y in zip(expect,got)),
                false_positive=sum(x!=y and y in definitive for x,y in zip(expect,got)))


def run(reuse,bug=False):
    cache={};counts=Counter();scores=defaultdict(Counter);answers={};durations=[]
    for i,group,op,expect,p in batch:
        before=counts['ms']
        # 每次初读都按请求重新检查。不同请求的业务输入只允许在相同子步骤上共享。
        counts.update(read=1,ms=1)
        def get(port,inputs,fn,kind='cpu'):
            key=('V1','U@1','seatA','pre','analysis@1','auth7','manifest1',port,key_value(inputs))
            if reuse:
                counts.update(lookup=1,ms=1)
                if key in cache:
                    counts.update(hit=1)
                    return cache[key]
            counts.update({kind:1,'ms':{'cpu':5,'light':50,'high':120}[kind]})
            value=fn()
            if value not in ('超时','错引'):cache[key]=value
            return value
        if p.get('allow',True) is not True:got=('不可用',)
        elif p.get('build','G1')!='G1':got=('隔离','错版')
        elif p.get('pov',True) is not True:got=('未知','补视角')
        elif not valid_payload(op,p):got=('隔离','格式错误')
        elif op=='route':
            d=p['ready'];e=p.get('err',0)
            lo,hi=get('slack',(d,e,42,1560),lambda:(1518-d-e,1518-d+e))
            initial='过期' if hi<0 else '跨零' if lo<0 else '可赶'
            a=p['start'];end=p.get('stop',1600)
            def eligibility():
                if a>=end:return '已释放'
                if a<d-e:return '尚未可动'
                if a<d+e:return '资格待核'
                return '可动'
            active=get('active',(d,e,a,end),eligibility)
            time=get('projected',(a,42,1560,'closed_deadline'),lambda:'晚发' if a+42>1560 else '按时')
            hold='留守待核' if p.get('hold') is None else '禁离' if p['hold'] else '可离'
            hard=active in ('已释放','尚未可动') or time=='晚发' or hold=='禁离' or initial=='过期'
            verdict='否决' if hard else '待核' if active=='资格待核' or hold=='留守待核' or initial=='跨零' else '合格'
            got=(initial,active,time,hold,verdict)
        elif op=='scout':
            duration=unit(p.get('duration'))
            change=bool_field(p.get('changes'))
            reserve=unit(p.get('reserve'))
            fallback=bool_field(p.get('fallback'))
            left=None if duration is None or duration<0 else get('scout',(duration,16,2),lambda:16-duration-2)
            if 'branches' in p:
                b=changed(p['branches'])
                change=b if 'changes' not in p or change is b else None
            got=scout(left,change,reserve,fallback)['summary']
        elif op=='queue':
            w=p.get('windows')
            def overlap():
                if any(a>=b for a,b in w):return '无效'
                dt=min(b for a,b in w)-max(a for a,b in w)
                return '重叠' if dt>0 else '交接' if dt==0 else '分离'
            typ='未知' if w is None else get('overlap',w,overlap)
            got=(typ,get('pay',(p['paid'],80),lambda:'可付' if p['paid']>=80 else '缺款'))
        elif p['text']=='无依据':got=('待核','无证')
        else:
            token=(p['source'],p['text'])
            result=get('label',token,lambda:{'近似':'多解','目标相反':'异类','无回执':'超时','越界':'错引'}[p['text']],'light')
            if result=='多解':
                got=get('dispute',token,lambda:('两义','待审'),'high')
            else:got={'异类':('异类','反例'),'超时':('失败','待对账'),'错引':('隔离','引用错误')}[result]
        if bug and i in ('p4','u3'):got=() if i=='u3' else ('重叠','可付')
        answers[i]=got
        scores[group].update(items=1,**errors(expect,got))
        durations.append(counts['ms']-before)
    counts['ms_p95']=sorted(durations)[(95*len(durations)+99)//100-1]
    counts['pending']=sum(a==('失败','待对账') for a in answers.values())
    # 演算每发 E3 上限 80 入/20 出，E4 200 入/60 出。区分预留和确认。
    counts['tokens_reserved']=100*counts['light']+260*counts['high']
    counts['tokens_ack_assumed']=counts['tokens_reserved']-counts['pending']*100
    return answers,dict(counts),dict(scores)
if __name__=='__main__':
    full,c,s=run(False);opt,d,t=run(True)
    want={i:x for i,_,_,x,_ in batch}
    assert full==opt==want and s==t
    wrong,_,z=run(True,True)
    assert wrong!=want and z['经济']['false_positive']==1 and z['未命名']['missing']==2
    print('原始逐项期望与实得相同',len(full),'项')
    print('全量',c);print('复用',d)
    for g in s:print(g,dict(s[g]))
    # 预设模拟单价每普通输入1、输出3记账单位，缓存读不发模型请求。
    for mode,val in [('full',c),('reuse',d)]:
        cap=140*val['light']+380*val['high']
        print(mode,'费用上界',cap,'依模拟回执确认',cap-140*val['pending'],'未决上界',140*val['pending'])
    print('故意破坏后拦截',sorted(i for i in want if wrong[i]!=want[i]))
    for i in want:print(i,*full[i])

    # 与 35 题基准分离。保留查法实际输出与账本，交叉覆盖所有三态和截止等时。
    from itertools import product
    original=batch
    batch=[]
    count=0
    for duration,change,reserve,fallback in product((12,14,15,None),(True,False,None),(-1,0,None),(False,True,None)):
        time={12:'及时',14:'及时',15:'超期',None:'时间待核'}[duration]
        stop=duration==15 or reserve==-1 or fallback is False
        expect='排除' if stop else {False:'不查',None:'待核',True:'候选' if None not in (duration,reserve,fallback) else '待核'}[change]
        detail=scout({12:2,14:0,15:-1,None:None}[duration],change,reserve,fallback)
        assert detail['summary']==(time,expect)
        for criterion,missing,bad,flag in (('时限',duration is None,duration==15,'超期'),
                                          ('成本',reserve is None,reserve==-1,'超预算'),
                                          ('退路',fallback is None,fallback is False,'无退路')):
            assert (criterion in detail['gaps'])==missing and (flag in detail['hard'])==bad
        assert ('改判' in detail['gaps'])==(change is None)
        assert ('补侦' in detail['available'])==(expect=='候选') and not detail['unique']
        assert bool(detail['pending'])==(expect=='待核')
        count+=1
        batch.append(case('extra'+str(count),'侦察','scout',time+' '+expect,
                          duration=duration,changes=change,reserve=reserve,fallback=fallback))
    for branches,expected in [(('外','外'),'不查'),(('外','短'),'候选'),(('外',None),'待核'),
                              ((None,None),'待核'),((), '待核'),(None,'待核'),(('外',),'待核'),
                              (('外','未知'),'待核'),(('外','守'),'候选')]:
        batch.append(case('map'+str(len(batch)),'侦察','scout','及时 '+expected,
                          duration=12,branches=branches,reserve=0,fallback=True))
    batch.append(case('q4','侦察','scout','及时 待核',duration=12,changes=None))
    batch.append(case('q5','侦察','scout','及时 待核',duration=12,reserve=0,fallback=True))
    batch.append(case('q6','侦察','scout','及时 待核',duration=12,changes=True,branches=(),reserve=0,fallback=True))
    batch.append(case('q7','侦察','scout','及时 待核',duration=12,changes=False,branches=('短','外'),reserve=0,fallback=True))
    for reuse in (False,True):
        answers,_,scores=run(reuse)
        assert answers=={i:x for i,_,_,x,_ in batch}
        assert scores['侦察']['correct']==2*len(batch)
    for fake in ('不查','候选','排除'):
        mark=errors(('及时','待核'),('及时',fake))
        assert mark['wrong']==mark['false_positive']==1 and not mark['missing']
    print('另验 X03、X04',count,'组交叉，另',len(batch)-count,'组缺件、补证和冲突，两路一致',2*len(batch),'字段。未知误签三类各拦截一次。')
    batch=original

    # 反向重放，防止 Python 的布尔、整数和浮点值在查询缓存前折叠。
    batch=[]
    for ok,bad in ((1,True),(0,False),(12,12.0),(12,-1),(0,0.0),(1,'1'),(12,float('nan')),
                   (1,float('inf')),(1,[]),(0,{}),(1,None)):
        for seq in ((ok,bad),(bad,ok)):
            for x in seq:
                verdict='及时 候选' if x is ok else '时间待核 待核'
                batch.append(case('mix'+str(len(batch)),'侦察','scout',verdict,duration=x,
                                  reserve=0,fallback=True,branches=('外','短')))
    for bad in (True,False,float('nan'),float('inf'),'-1',0.0,[],{},None):
        for fallback,expected in ((True,'待核'),(False,'排除')):
            batch.append(case('budget'+str(len(batch)),'侦察','scout','及时 '+expected,
                              duration=1,changes=True,reserve=bad,fallback=fallback))
    for bad in (0,1,[],{},'false'):
        batch.append(case('exit'+str(len(batch)),'侦察','scout','及时 待核',
                          duration=1,changes=True,reserve=0,fallback=bad))
        batch.append(case('change'+str(len(batch)),'侦察','scout','及时 待核',
                          duration=1,changes=bad,reserve=0,fallback=True))
        batch.append(case('over'+str(len(batch)),'侦察','scout','时间待核 排除',
                          duration=False,changes=bad,reserve=-1,fallback=bad))
    for seq in (batch[:],batch[::-1]):
        batch=seq
        for mode in (False,True):
            assert run(mode)[0]=={i:x for i,_,_,x,_ in batch}
    assert key_value((True,[False]))!=key_value((1,[0]))
    print('另验整数、布尔、浮点、空值及错形',len(batch),'项。正反序各跑全量及复用。')
    batch=original
