"""R-EC 设计演算。与 09 独立求值并交叉核验。业务时间为整数游戏毫秒。"""
import json,runpy
from copy import deepcopy
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'09-ai-review'
def sample():return json.loads((P/'economy.json').read_text())

def require(ok,kind):
    if not ok:raise ValueError(kind)

def one(p,v):
    t=p['decision']
    for x in [t,p['deadline'],p['wood'],p['held'],p['deposit'],p['price'],p['build_ms'],p['train_ms'],*p['research_ms']]:
        require(type(x) is int and x>=0,'unit')
    require(len(p['research_ms'])==2 and type(v['slots']) is int and v['slots'] in (1,2),'slots')
    for f in ('order','start','delivered','deposit_ms','building_done','tech_done','first_work'):
        x=v.get(f)
        require(x is None or type(x) is int and x>=0,'invalid point')
    require(type(v['work_closed']) is bool,'scan')
    seq=[x for x in [t,v['order'],v['start'],v.get('building_done'),v.get('first_work'),v['delivered']] if x is not None]
    require(seq==sorted(seq),'order conflict')
    if v.get('tech_done') is not None:
        require(t<=v['tech_done'],'tech before decision')
        for col in ('first_work','delivered'):
            require(v.get(col) is None or v['tech_done']<=v[col],'tech conflict')
    # 仅适用完整观察。题内只有一笔已知面额的可能交存，不能把面额借给前缀。
    d=v['deposit_ms']
    pending=d is None or d==t
    cash=p['wood']-p['held']-p['price']
    low=cash+(p['deposit'] if not pending and d<t else 0)
    high=cash+(p['deposit'] if pending or d<t else 0)
    net=low if low==high else None
    tech_ms=(max if v['slots']==2 else sum)(p['research_ms'])
    earliest=t+max(p['build_ms'],tech_ms)+p['train_ms']
    latest=p['deadline']-p['train_ms']-p['build_ms']
    reason=[]
    if high<0:reason.append('shortfall')
    if earliest>p['deadline']:reason.append('too_late')
    eligible=False if reason else (True if low>=0 else None)
    if pending:reason.append('deposit_unordered')
    start=v['start']
    if v['work_closed'] and start is None:
        # 闭窗内没有实启，却有同线的完成、首件开工或交付，二者矛盾。
        # 研究是并行前置，不能单独证明扩线。窗后事件不能按计划工期反推。
        require(all(v.get(col) is None or v[col]>latest
                    for col in ('building_done','first_work','delivered')),'empty scan conflict')
    if eligible is not True:
        use='na'
    elif start is not None and t<=start<=latest:
        use='yes'
    elif v['work_closed']:
        use='no'
    else:
        use='unknown'
        reason.append('start_gap')
    on_time=None if v['delivered'] is None else v['delivered']<=p['deadline']
    if eligible is True and on_time is None:reason.append('delivery_gap')
    # 账面余额、预计时限、实际首次观测各自给出。付得起不声称真实支付。
    return dict(match=v['game'],actor='X',slot=1,source='e',window=1,build='EC1',fact='EF1',
                eligible=eligible,adopt=use,on_time=on_time,reasons=reason,free_wood_less_price=net,
                earliest_ms=earliest,build_limit_ms=latest,decision_ms=t,deadline_ms=p['deadline'],
                order_ms=v['order'],start_ms=start,arrival_ms=v['delivered'],slots=v['slots'],
                refs=['economy.json#plan','economy.json#rows[game='+v['game']+']'])

def cohort(doc,rule='ER1'):
    require((doc['build'],doc['fact'],doc['rules'],doc['clock'],doc['origin'])==
            ('EC1','EF1','ER1','integer game ms','synthetic teaching only'),'edition')
    require(rule in ('ER1','ER2'),'rule')
    p=deepcopy(doc['plan'])
    if rule=='ER2':p['research_ms'][1]=36000
    rows=[one(p,v) for v in sorted(doc['rows'],key=lambda v:v['game'])]
    require([r['match'] for r in rows]==[f'EC-0{i}' for i in range(1,7)],'membership')
    admitted=[r for r in rows if r['eligible']]
    def rate(items,yes,no):
        return [items.count(yes),items.count(yes)+items.count(no)]
    def result(subset):
        return rate([r['on_time'] for r in subset],True,False)
    adoption=rate([r['adopt'] for r in admitted],'yes','no')
    score=dict(eligible=len(admitted),ineligible=sum(x['eligible'] is False for x in rows),
               pending=sum(x['eligible'] is None for x in rows),adoption=adoption,
               appearance=adoption.copy(),arrival=result(admitted),
               use_arrival=result([r for r in admitted if r['adopt']=='yes']),
               other_arrival=result([r for r in admitted if r['adopt']=='no']),
               unknown_use=[r['match'] for r in admitted if r['adopt']=='unknown'])
    return dict(rule=rule,branch='observed' if rule=='ER1' else 'simulation',rows=rows,score=score)

def main():
    doc=sample()
    v=cohort(doc)
    print(v['score'])
    assert v['score']==dict(eligible=3,ineligible=2,pending=1,adoption=[1,2],appearance=[1,2],
                         arrival=[2,3],use_arrival=[1,1],other_arrival=[0,1],unknown_use=['EC-05'])
    upstream=runpy.run_path(str(P/'cases.py'))['economic']
    for old,new in zip(doc['rows'],v['rows']):
        assert (new['free_wood_less_price'],new['earliest_ms'],new['eligible'],new['adopt'],new['on_time'])==upstream(doc['plan'],old)
    alternate=cohort(doc,'ER2')
    assert alternate['score']['eligible']==0 and alternate['score']['ineligible']==6
    assert [x['arrival_ms'] for x in alternate['rows']]==[x['arrival_ms'] for x in v['rows']]
    assert alternate['score']['arrival']==[0,0] and doc==sample()
    a=doc['rows'][0]
    b=doc['rows'][3]
    for work, verdict in [(35000,None),(35001,False)]:
        edge=one(dict(doc['plan'],research_ms=[20000,work]),b)
        assert edge['eligible'] is verdict and edge['free_wood_less_price'] is None
    for delta,expected in [(-1,True),(0,None),(1,False)]:
        assert one(doc['plan'],dict(b,deposit_ms=100000+delta))['eligible'] is expected
    # 付款能力、精确余额、交存排序、施工与交付分别核。能付但没有实启证据是新的缺项。
    for at in (None,100000):
        for amount in (0,1,30,100):
            for stock in (0,69,70,80,99,100,101):
                p=dict(doc['plan'],wood=stock,deposit=amount)
                item=dict(b,deposit_ms=at)
                x=one(p,item)
                answers={stock+paid-20>=80 for paid in (0,amount)}
                assert x['eligible'] is (answers.pop() if len(answers)==1 else None)
                assert x['free_wood_less_price']==(stock-100 if amount==0 else None)
                assert ('shortfall' in x['reasons'])==(stock+amount<100)
                assert 'deposit_unordered' in x['reasons'] and x['on_time'] is None
                assert x['adopt']==('unknown' if stock>=100 else 'na')
                assert one(p,dict(item,slots=1))['eligible'] is False
    print('56 unordered or missing deposits, two balances and both schedule variants')
    six=doc['rows'][5]
    for diff,use in [(0,'yes'),(1,'no')]:
        assert one(doc['plan'],dict(six,start=110000+diff))['adopt']==use
    assert one(doc['plan'],dict(six,work_closed=False))['adopt']=='unknown'
    assert one(doc['plan'],dict(a,work_closed=False))['adopt']=='yes'
    for arg in [dict(doc,rows=doc['rows']+[a]),dict(doc,clock='seconds'),dict(doc,rules='ER2')]+[
        dict(doc,rows=[dict(a,**kw)]+doc['rows'][1:]) for kw in [dict(slots=True),dict(start=99999),dict(order=110000),dict(work_closed=1),dict(first_work=129999)]]:
        try:cohort(arg)
        except ValueError:pass
        else:raise AssertionError('accepted invalid fixture')
    n=0
    for orig in doc['rows']:
        for later in (None,140000):
            for work in (None,130000):
                for done in (99999,100000,130000,130001,140001):
                    row=dict(orig,tech_done=done,first_work=work,delivered=later)
                    allowed=done>=100000 and all(x is None or done<=x for x in (work,later))
                    try:one(doc['plan'],row)
                    except ValueError:
                        if allowed:raise
                    else:assert allowed
                    n+=1
    print(n,'technology observations checked against independent known bounds')
    for complete in (True,False):
        for col in ('building_done','first_work','delivered','tech_done'):
            for at in (109999,110000,110001):
                test=dict(doc['rows'][4],work_closed=complete,**{col:at})
                conflict=complete and col!='tech_done' and at<=110000
                try:result=one(doc['plan'],test)
                except ValueError as e:assert conflict and str(e)=='empty scan conflict'
                else:assert not conflict and result['adopt']==('no' if complete else 'unknown')
    print('24 closed or incomplete windows checked against independent milestones')
    print('EC6 rows cross-checked; ER2 observed endpoints retained, 0 eligible. Eight invalid fixtures rejected.')
if __name__=='__main__':main()
