"""009 r1 T092 · 只核 K03/K02 表中限定的合成场景，无网络或写入。
从项目根执行 python3 -IBS specs/009-history-design-review/13-product/13B3-method.py
"""
from copy import deepcopy
import json
import re
from itertools import product
from pathlib import Path


def check(condition, note):
    if not condition:
        raise AssertionError(note)


def opening(food, credit, accepted=None, effective=None, release=60000):
    # 定点验 60 秒。credit 为唯一能补足的交存，已有全窗证明。
    # 未传交存表示缺后续轨。accepted/effective 只装同支回顾回执。
    can_pay = food >= 50
    ready = 60000 if can_pay else credit
    join = max(ready, release) if ready is not None else None
    first = None if join is None else join + 10000
    return [can_pay, join, first, None if join is None else 63000-join,
            None if accepted is None else 63000-accepted,
            None if effective is None else 73000-effective]


def windows(ledger, *, cutoff=30000, spent=True, held_due=30000):
    """表中 D 类独立累计变点，0 起投。逐景穷尽两种符号。
    只验两窗和独立第三问。额外约束会缩小可行景，不能套此函数。
    """
    if spent is False:
        return [], 'NA'
    if spent is None:
        return [], 'MISSING'
    rows = [(i * 10000, v) for i, v in enumerate(ledger) if i * 10000 <= cutoff]
    triples = set()
    for path in product(*[(-1, 0) if x is None else (x,) for _, x in rows]):
        hits = [t for (t, _), value in zip(rows, path) if value >= 0]
        loss = [t for (t, _), value in zip(rows, path) if value < 0]
        first = min(hits, default=None)
        held = min((t for t in hits if all(t > x for x in loss)), default=None)
        returned = min((t for t in hits if t > min(loss)), default=None) if loss else None
        triples.add((first, held, returned))
    votes = {f is not None and f <= 10000 and h is not None and h <= held_due
             for f, h, _ in triples}
    gate = {frozenset([True]): 'PASS', frozenset([False]): 'FAIL'}.get(frozenset(votes), 'PENDING')
    return sorted(map(list, triples), key=lambda line: [v if v is not None else 10**9 for v in line]), gate


def ec(p, row, second):
    decision = p['decision']
    deadline = p['deadline']
    lower = p['wood']-p['held']-p['price']
    delta = row['deposit_ms']-decision
    lo = lower + (p['deposit'] if delta < 0 else 0)
    hi = lower + (p['deposit'] if delta <= 0 else 0)
    research = [p['research_ms'][0], second]
    tail = (max if row['slots'] == 2 else sum)(research)
    earliest = decision+max(p['build_ms'], tail)+p['train_ms']
    latest_build = deadline-p['train_ms']-p['build_ms']
    possible = False if hi < 0 or earliest > deadline else (True if lo >= 0 else None)
    vote = 'na'
    timely = None
    if possible and second == p['research_ms'][1]:
        start = row['start']
        if start is not None and decision <= start <= latest_build:
            vote = 'yes'
        elif row['work_closed']:
            vote = 'no'
        else:
            vote = 'unknown'
        if row['delivered'] is not None:
            timely = row['delivered'] <= deadline
    return [lo, hi, earliest, possible, vote, timely]


def stats(rows):
    return [sum(a[4] == 'yes' for a in rows), sum(a[4] in ('yes','no') for a in rows),
            sum(a[5] is True for a in rows), sum(a[5] is not None for a in rows)]


def pressure(recovery, costs, floor=5, exit_ok=True, load=True, effect=(22000,26000)):
    # 相对 20:00 的毫秒，完整独立窗，另设并行恢复情景须先求最早一路。
    for a,b in (recovery, effect):
        if a > b:
            return ['CONFLICT']
    left, right = recovery[0]-effect[1], recovery[1]-effect[0]
    net = None if costs is None else 70-sum(costs)
    hard = (True if left > 0 else False if right <= 0 else None,
            None if net is None else net > 0, floor >= 0, exit_ok, load)
    return [left, right, net, '停' if False in hard else '待核' if None in hard else '候选']


def choice(payoffs, limit):
    # 场景行，立即、分段、维持三列
    loss = [max(0,-min(v)) for v in zip(*payoffs)]
    regret = [max(max(row)-row[i] for row in payoffs) for i in range(3)]
    candidates = [i for i in range(3) if loss[i] <= limit]
    return [loss, regret, [i for i in candidates if regret[i] == min(regret[k] for k in candidates)]]


def lesson_open():
    cases = [opening(50,None,62000,72000), opening(49,64000), opening(49,None),
             opening(50,None,64000,74000), opening(49,63000), opening(49,63001)]
    check(cases == [[True,60000,70000,3000,1000,1000],
                    [False,64000,74000,-1000,None,None],
                    [False,None,None,None,None,None],
                    [True,60000,70000,3000,-1000,-1000],
                    [False,63000,73000,0,None,None],
                    [False,63001,73001,-1,None,None]], 'AC079')
    check(opening(49,64000,release=64000)[2] ==
          opening(49,62000,release=64000)[2] ==
          opening(49,64000,release=62000)[2] == 74000 and
          opening(49,62000,release=62000)[2] == 72000, '联合解除')
    return cases


def lesson_cash():
    e3 = [-60,10,-5,20]
    raw = windows(e3)
    reduced = windows(e3, cutoff=20000)
    masked = windows([-60,10,None,20])
    check(raw == ([[10000,30000,10000]], 'PASS'), 'AC059 原')
    check(reduced == ([[10000,None,10000]], 'FAIL'), 'AC059 缩')
    check(masked == ([[10000,10000,10000],[10000,30000,10000]],'PASS'), 'AC059 缺20')
    check(windows([-60,None,-5,20])[0] == [[10000,30000,10000],[30000,30000,30000]], '缺10')
    both = windows([-60,None,None,20])
    check([r[:2] for r in both[0]] == [[10000,10000],[10000,30000],[20000,20000],[30000,30000]]
          and both[1] == 'PENDING', '两点可行对')
    eq = [sum(a-b for a,b in zip([-10,10,-15,25][:i],[-10,0,0,0][:i])) for i in range(1,5)]
    check(eq == [0,10,-5,20], 'AC062 入账')
    check(windows(eq) == ([[0,30000,30000]], 'PASS') and windows(eq, held_due=29999)[1]=='FAIL'
          and windows(eq, spent=None) == ([], 'MISSING') and windows(eq, spent=False) == ([], 'NA'), 'AC062')
    return [raw, reduced, masked, both, windows(eq)]


def lesson_ec(folder):
    raw = json.loads((folder/'09-ai-review/economy.json').read_text(encoding='utf-8'))
    p, rows = raw['plan'], raw['rows']
    source = (folder/'10-cross-match/research.json').read_text(encoding='utf-8')
    answer = json.loads(source)['cases']['expansion']['response']['data']
    check(answer['snapshot']=='Econ-1' and answer['rule']==raw['rules']=='ER1', '研究绑定')
    check(len(rows) == len(answer['rows']) == 6 and
          len({r['game'] for r in rows}) == 6, '局数')
    baseline = [ec(p,r,30000) for r in rows]
    other = [ec(p,r,36000) for r in rows]
    for r,out,known in zip(rows,baseline,answer['rows']):
        lo,hi,t,eligible,adopt,ontime = out
        projection = dict(match=r['game'],actor='X',slot=1,source='e',window=1,
            build='EC1',fact='EF1',slots=r['slots'],free_wood_less_price=lo if lo==hi else None,
            earliest_ms=t, eligible=eligible,adopt=adopt,on_time=ontime,start_ms=r['start'],
            order_ms=r['order'],arrival_ms=r['delivered'],build_limit_ms=110000)
        check(all(type(known[k]) is type(v) and known[k]==v for k,v in projection.items()),r['game'])
    check(stats(baseline)==[1,2,2,3] and stats(other)==[0,0,0,0], 'AC061')
    check(all(r[3] is False for r in other) and other[3][:2]==[-20,10], 'ER2 时间否决')
    check(ec(p,dict(rows[0],deposit_ms=100001),30000)[:2]==[-20,-20] and
          ec(p,dict(rows[0],slots=1),30000)[2]==160000 and rows[0]['delivered']==140000, 'AC060')
    return [baseline, other]


def lesson_pressure():
    normal, early = (28000,35000), (18000,25000)
    a,b = (20,15,10), (35,20,20)
    outcomes = [pressure(x,y) for x,y in product([normal,early],[a,b])]
    check(outcomes == [[2000,13000,25,'候选'],[2000,13000,-5,'停'],
                       [-8000,3000,25,'待核'],[-8000,3000,-5,'停']], 'AC063')
    check(pressure((26000,26000),a,effect=(26000,26000))[-1]=='停' and
          {(24000+d)-(22000+d) for d in range(4001)}=={2000},'严格先手与共延迟')
    check(pressure(normal,None)==[2000,13000,None,'待核'] and
          pressure(normal,None,floor=-1)[-1]=='停' and
          pressure(normal,a,floor=0)[-1]=='候选' and
          pressure(normal,a,floor=-1)[-1]=='停', 'AC064 底线')
    check(outcomes[0][2]+outcomes[1][2]==20 and pressure(normal,a,exit_ok=None)[-1]=='待核',
          'AC064 结转、退出')
    return outcomes


def lesson_tech(folder):
    raw = json.loads((folder/'12-wiki-data/resume.json').read_text(encoding='utf-8'))
    c = raw['request']['query']['context']
    start = c['at_ms']
    finished = [start+12000-t+tail for tail in [30000,50000] for t in [0,1999,2000,5000]]
    check(finished == [47000,45001,45000,42000,67000,65001,65000,62000] and
          raw['expect']['data']['hypothesis']['finish_ms']==[finished[3]]*2, '科技')
    return finished


def lesson_switch():
    two = [(20,6,0),(-20,-10,0)]
    result = [choice(two,12),choice(two,9),choice(two+[ (20,-10,0) ],12)]
    check(result == [[[20,10,0],[20,14,20],[1]],[[20,10,0],[20,14,20],[2]],
                     [[20,10,0],[20,30,20],[2]]], 'F57.02')
    return result


def readpacket(amount=49, *, permit=True, same_version=True, sent=True):
    """合成 N23 付款分项的课堂审计片，非授权服务。演示 Run 在应用受理前已取得三份签发输入。"""
    import hashlib

    def digest(o):
        text = json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))
        return hashlib.sha256(text.encode()).hexdigest()

    if permit is not True:
        return {'state':'UNAVAILABLE'}
    if type(amount) is not int or amount not in (49,50):
        return {'state':'INVALID'}
    if same_version is not True:
        return {'state':'STALE'}
    selector = dict(workspace='W',purpose='开局支付',generation=6,build='FoodDrill',
                    view='X',cut_ms=60000,reveal=False,question='Open/X/1/'+str(amount))
    inputs = [('price','Evidence/cost50@1','价格'),('wallet','Evidence/food%d@1'%amount,'实存'),
              ('hold','Recording/holds@1','未扣预约查空')]
    edges = [dict(consumer='Run/pay%d@1'%amount,input=source,port=port,role=role,
                  hits=int(port!='hold'),selector=selector) for port,source,role in inputs]
    anchor = dict(context=payment_request(amount)['context'],root=selector['question'],instance='Recording/pay%d@1'%amount,field='payment',
                  branch='food%d'%amount,entry='X16.a',purpose='开局支付',manifest='Manifest/pay%d@1'%amount,
                  snapshot=digest(sorted(map(digest,edges))))
    if sent is not True:
        return {'state':'UNAVAILABLE'}
    return {'anchor':anchor, 'delta':amount-50}


def payment_request(amount):
    """只按合成课题两组独立登记构造预期，不能从待核响应反向补登记。"""
    return dict(request_key=f'W/Open/pay{amount}/1',
                targets=[f'Opportunity/Open{amount}@1','Option/Queue@1'],
                purpose='开局支付',mode='模拟',requested=f'Manifest/pay{amount}@1',
                budget=[dict(value=80,unit='ms'),dict(value=0,unit='token')],
                context=dict(workspace='W',view='X',grantEpoch=6,
                             question='Category/X16@1',node='Category/X16.a@1',fields=['payment'],
                             claim='TacticalMethod/OpenFood@1',build='FoodDrill',
                             fact=f'FactRevision/Open{amount}@1',assessment=f'AssessmentRevision/Open{amount}@1',
                             asOfGameMs=60000,reveal=False,goalGameMs=60000,allowEqual=True))


def read_examples():
    source = Path(__file__).with_suffix('.md').read_text(encoding='utf-8')
    def unique(items):
        check(len(items) == len(dict(items)), '交付报文重复键')
        return dict(items)
    blocks = re.findall(r'~~~json\n(.*?)\n~~~', source, re.S)
    check(len(blocks)==6, '两组完整报文')
    return [list(map(lambda t: json.loads(t, object_pairs_hook=unique), blocks[i:i+3])) for i in (0,3)]


def same(left, right):
    def encoded(obj):
        return json.dumps(obj, sort_keys=True, allow_nan=False)
    return encoded(left) == encoded(right)


def payment_nav(amount):
    """服务登记的一次导航与付款题整体对照，应用视图代次独立于许可代次。"""
    return {'from':'K03','to':'K02','action':'查付款','field':'payment',
                    'source':dict(kind='TacticalMethod',id='OpenFood',revision=1),
                    'focusRef':dict(kind='Procedure',id='Queue',revision=1),'returnKey':'b30',
                    'viewKey':'v31' if amount==49 else 'v32',
                    'request':'u31' if amount==49 else 'u32','epoch':8 if amount==49 else 9}


def receive(amount, packet, current, *, active=True):
    """应用收件检查。仅返回该投影或空值，原始导航及原生四键回执各自核验。"""
    nav, request, reply = packet
    if active is not True or type(amount) is not int or amount not in (49, 50):
        return None
    if not same(nav, current) or not same(current, payment_nav(amount)):
        return None
    if not same(request,payment_request(amount)) or set(reply) != {'task','state','answer','anchor'}:
        return None
    expected = readpacket(amount)
    if not same(reply['anchor'], expected['anchor']):
        return None
    ctx = reply['anchor']['context']
    if not same(ctx,request['context']):
        return None
    delta = expected['delta']
    answer = dict(node='Category/X16.a@1',field='payment',branch=f'food{amount}',
                  result=f'DimensionResult/pay{amount}@1',claim='TacticalMethod/OpenFood@1',
                  feature=f'FeatureValue/pay{amount}@1',interval=[delta,delta],unit='food',clock='game',
                  latest=60000,allowEqual=True,status='已知',verdict='本刻可付' if delta>=0 else '本刻不可付',
                  scope='FoodDrill/X/60000',evidence=['Evidence/cost50@1',f'Evidence/food{amount}@1'],
                  falsifier='同池先序可用不足50食' if delta>=0 else '同池先序可用达到50食',
                  limits=['未判整窗','未判是否排队'],gaps=[])
    if reply['task'] != f'AnalysisTask/pay{amount}@1' or reply['state'] != '已校验' or not same(reply['answer'],answer):
        return None
    return dict(at_ms=ctx['asOfGameMs'],seat=ctx['view'],grant=ctx['grantEpoch'],
                delta=reply['answer']['interval'][0],snapshot=reply['anchor']['snapshot'])


def exercise_delivery():
    small, enough = read_examples()
    accepted = []
    wrong = 0
    for amount, packet, other in ((49,small,enough),(50,enough,small)):
        nav, req, response = packet
        baseline = payment_nav(amount)
        projection = receive(amount, packet, baseline)
        check(projection is not None and projection['at_ms']==60000 and projection['seat']=='X'
              and projection['grant']==6 and projection['delta']==amount-50, '从交付报文还原')
        accepted.append(projection)
        def reject(p, why):
            check(receive(amount,p,baseline) is None,why)
        for key,bad in [('view','Y'),('grantEpoch',5),('asOfGameMs',60001),('reveal',0)]:
            for side in ('receipt','request','both'):
                attempt = deepcopy(packet)
                if side!='request':
                    attempt[2]['anchor']['context'][key]=bad
                if side!='receipt':
                    attempt[1]['context'][key]=bad
                reject(attempt,(key,side))
                wrong += 1
        attempt = deepcopy(packet)
        attempt[2]['context'] = attempt[2]['anchor'].pop('context')
        reject(attempt,'旧错误层级')
        attempt = deepcopy(packet)
        del attempt[2]['anchor']['context']['asOfGameMs']
        reject(attempt,'缺时刻')
        attempt = deepcopy(packet)
        attempt[2]['anchor']['snapshot'] = other[2]['anchor']['snapshot']
        reject(attempt,'调换摘要')
        attempt = deepcopy(packet)
        attempt[2]['answer']['interval'] = other[2]['answer']['interval']
        reject(attempt,'调换差额')
        reject([nav,req,other[2]],'调换整份回执')
        wrong += 5
        # 完整业务体与旧内容一起迟到。即使被贴上新导航，也不能通过。
        check(receive(amount,[other[0],req,response],other[0]) is None, '混接另一支导航')
        for key in ('viewKey', 'request', 'epoch'):
            false_nav = nav | {key:other[0][key]}
            check(receive(amount,[false_nav,req,response],false_nav) is None, ('导航错位',key))
        check(receive(amount,packet,nav,active=False) is None,'交付前失权')
    check(accepted[0]['snapshot'] != accepted[1]['snapshot'], '两支快照混同')
    current = enough[0]
    visible = receive(50,enough,current)
    for amount, prior, newer in [(49,small,current),(50,enough,current | {'request':'u33'}),
                                  (50,enough,current | {'epoch':10})]:
        stale = receive(amount,prior,newer)
        check(stale is None, '迟回被接收')
        if stale is not None:
            visible = stale
    check(visible==accepted[1] and visible['delta']==0, '迟回写入')
    check(readpacket(same_version=False)=={'state':'STALE'} and
          readpacket(False)=={'state':'INVALID'} and
          readpacket(permit=False,same_version=False)==readpacket(sent=False)=={'state':'UNAVAILABLE'},
          '验权、错版及发送中撤权')
    return dict(projected=accepted, bad_packets=wrong, wrong_navigation=8, stale_dropped=3)


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(dict(opening=lesson_open(),cash=lesson_cash(),economic=lesson_ec(root),
                          pressure=lesson_pressure(),tech=lesson_tech(root),switch=lesson_switch(),
                          delivery=exercise_delivery()),
                     ensure_ascii=False))
