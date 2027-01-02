"""T075 · 只按 11C 同版原始练习重算选窗、回本和续压。"""
from pathlib import Path
from fractions import Fraction
from itertools import product
from hashlib import sha256
import csv
import json

ROOT = Path(__file__).resolve().parents[3]
LO, HI = -(2**63), 2**63 - 1
IDS = 'abcdefg'
MS = 1000


def source(path, fingerprint):
    data = (ROOT / 'outputs/design-pilot/kpx-01' / path).read_bytes()
    if sha256(data).hexdigest() != fingerprint:
        raise ValueError('VERSION_CONFLICT ' + path)
    return (list(csv.DictReader(data.decode().splitlines()))
            if path.endswith('.csv') else json.loads(data))


def exercise():
    return {
        'intake': source('10/0001/out/intake.csv', 'e15adb0828df012bc1771d989cee76f012376ee0024f8734500d2d0013cb4d00'),
        'signals': source('10/0001/out/signals.csv', 'c282bd10760fcc8cc65e60c1b8d917f885b5f3a712b0b13b9a807776e1beb8df'),
        'cases': source('10/0001/out/scenarios.json', '155cde8b66e94df73e03a4734709dcb54407f15afc683644aa3a8a146bcf802a'),
        'wiki': source('12/0002/out/opportunities.csv', '50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866'),
        'fixture': source('12/0002/out/fixture.json', '25efa425ae165b5924f3b6a0885d1a8a3cd6e89f33dc892d6ad39dde6bb9a935'),
        'vec': source('12/0002/out/vectors.json', '36d2726b0e3cf0218f89bc276abae236256bd40a9d03450298b7e30fdfeee998')
    }


def num(x, lo=0):
    return type(x) is int and lo <= x <= HI


def qualify(receipt, free, due, travel, road, extra, goal):
    """Y 可选、N 已排、U 待核。已知一端下界也能排除。"""
    for x,minimum in ((receipt,0),(free,0),(travel,1),(due,1),(extra,0)):
        if x is not None and not num(x,minimum):
            raise ValueError('invalid F clock')
    last = due - travel - extra if (num(due) and num(travel)
             and num(extra) and travel + extra <= HI) else None
    first = max(receipt, free) if num(receipt) and num(free) else None
    slack = last-first if first is not None and last is not None else None
    late = last is not None and max([0]+[t for t in (receipt, free) if num(t)]) > last
    # 本任务行军至少 1 毫秒，另计已证准备。越界或无效合计不签精确时刻。
    floor = (travel if num(travel) else 1)+(extra if num(extra) else 0)
    late |= num(due) and floor<=HI and max([0]+[u for u in (receipt,free) if num(u)])+floor>due
    q = 'N' if late or goal == 'N' or road == 'closed' else (
        'Y' if goal == 'Y' and road == 'open' and slack is not None else 'U')
    return q, first, last, slack


def classify(window, start, route, scan, empty=False):
    q, first, last, _ = window
    if q != 'Y':
        return 'U'
    if num(start) and first <= start <= last and route == 'outer':
        return 'Y'
    negative = (num(start) and (start < first or start > last or route == 'short')) or (
        start is None and empty is True)
    return 'N' if scan == 'full' and negative else 'U'


def collapse(status):
    for key in ('Y', 'U', 'N'):
        if key in status:
            return key
    return '-'


def summary(rows):
    # (资格，采用，按期) 三列独立可查
    fit = {i:(a,o) for i,(q,a,o) in rows.items() if q == 'Y'}
    groups = {}
    for i,(q,a,_) in rows.items():
        groups.setdefault('b' if i == 'c' else i, []).append(
            a if q == 'Y' else 'U' if q == 'U' else '-')
    games = {i:collapse(v) for i,v in groups.items()}

    def rate(a):
        a = list(a)
        n = a.count('Y')+a.count('N')
        return f"{a.count('Y')}/{n}" if n else None

    y,n = [rate(o for a,o in fit.values() if a == v) for v in 'YN']
    return dict(rates=[rate(a for a,o in fit.values()), rate(games.values()),
                       rate(o for a,o in fit.values()),
                       str(Fraction(y)-Fraction(n)) if y and n else None],
                games=games, rows=rows, arms=[y,n],
                judged=''.join(i for i,(a,o) in fit.items() if a != 'U'),
                counter=[''.join(i for i,p in fit.items() if p == v)
                         for v in [('Y','N'),('N','Y')]])


def ingest(data):
    check_book()
    roots, admitted = {}, []
    for s in data['intake']:
        key = s['source_key'],s['context']
        policy = s['build'],s['goal'],int(s['ready_offset_s'])+int(s['travel_s'])
        assert roots.setdefault(key,policy) == policy
    for (source_key,ctx),(build,target,late) in roots.items():
        if build == 'G1' and target == 'yes' and late <= 0:
            admitted.append('FG-'+source_key.split('/')[1])
    assert (len(data['intake']),len(roots),len(admitted)) == (10,9,6)
    facts = {}
    for s in data['signals']:
        i = s['source']
        assert s['match'] in admitted and (s['actor'],s['slot']) == ('U','1')
        assert s['window'] == ('2' if i == 'c' else '1')
        assert s['orders'] == dict(zip(IDS,['m1','m2+m2r','m3','m4','m5','m6','']))[i]
        facts[i] = dict(goal='Y', road=s['path'], scan=s['order_covered'],
                        route=s['route'], empty=False)
        for k in ('receipt','free','deadline','travel','start','arrival'):
            facts[i][k] = MS*int(s[k]) if s[k] else None
    assert list(facts) == list(IDS) and len(data['signals']) == 7
    bridge = (Path(__file__).resolve().parents[1]/'09-ai-review/bridge.json').read_bytes()
    if sha256(bridge).hexdigest()!='3baa8069441e1f3564b52f61fa5b47f70f32f54ea584972dfb1e97e5cea1c16d':
        raise ValueError('VERSION_CONFLICT alias')
    source09 = json.loads(bridge)
    prior,after = source09['prior'],source09['after']
    assert prior['goal_ms']==TASK['a'][0] and source09['research_alias']['source']=='a'
    observed = dict(receipt=prior['delivered_ms'],free=prior['release_ms'],
                    start=after['started_ms'],arrival=after['arrived_ms'],
                    travel=prior['travel_ms'],deadline=prior['deadline_ms'])
    assert all(facts['a'][k]==v for k,v in observed.items())
    facts['a'].update(observed)
    return facts


# 10A 的七个教学任务，按五元键映射后，动作登记同版冻结。
TASK = {i:(s*MS,1749000 if i=='b' else None)
        for i,s in zip(IDS,[1488,1499,1749,1499,1489,1508,1509])}


def check_book():
    raw = (Path(__file__).resolve().parents[1]/'10-cross-match/10A-data.json').read_bytes()
    if sha256(raw).hexdigest()!='4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7':
        raise ValueError('VERSION_CONFLICT task')
    book = json.loads(raw)
    for i,ident in zip(IDS,'1223456'):
        t = book['task_windows'][i]
        assert t['key']==['FG-0'+ident,'U',1,i,2 if i=='c' else 1]
        assert (t['open_ms'],t['next_ms'])==TASK[i]
        if i!='a':
            goal = book['window_goals'][i]
            assert goal['key']==t['key'] and goal['formed_ms']==TASK[i][0]


def first_arrival(i,s,lower,high):
    # 上游登记按窗固定，本次增删读数不可捎带重签另一本登记。
    start = s['start']
    point = s['arrival']
    if point is None:
        return None,None
    reg = s.get('result',TASK[i])
    if not (type(reg) in (tuple,list) and len(reg)==2 and num(reg[0])
            and (reg[1] is None or num(reg[1])) and tuple(reg)==TASK[i]):
        return 'WINDOW_UNKNOWN',None
    if point<lower:
        return 'BEFORE_WINDOW',None
    if high is not None and point>=high:
        return 'AFTER_WINDOW',None
    if start is not None:
        if start<lower or high is not None and start>=high:
            return 'START_OUTSIDE',None
        if point<start:
            return 'BEFORE_START',None
    return None,point


def alternatives(s,q,x,o,lower,high,point,*,full):
    # 只接已核合格且任务绑定闭合的行。逐对验证，同一次补时刻不增根。
    start,route = s['start'],s['route']
    seen = num(start) or s.get('started') is True
    out = []
    for use,hit in product('NY' if x=='U' else x,'NY' if o=='U' else o):
        # 首达含等，未知且试作未按期时允许最终未到。
        end = min(HI if high is None else high-1,HI if point is None else point,
                  s['deadline'] if hit=='Y' else HI)
        if end<lower or num(start) and start>end:
            continue
        latest = min(q[2],end)
        if use=='N':
            # 同次有外路实启正证，须能把它置于及时窗之后才能假设否。
            if seen and route=='outer' and (start if num(start) else end)<=latest:
                continue
        else:
            if lower>latest:
                continue
            same = route!='short' and (start is None or lower<=start<=latest)
            # 缺扫才容许另次启动。唯一及时点如被近路占用，不得重叠；
            # 若近路只有存在证，则其自身可选时刻不限于及时窗。
            clash = (route=='short' and seen and lower==latest and
                     (start if num(start) else end)==lower)
            if not same and (full or clash):
                continue
        out.append(use+hit)
    return out


def possibilities(choices,blocked):
    totals,trials = [],[]
    undefined = 0
    if choices and not blocked:
        for combination in product(*choices.values()):
            pairs = dict(zip(choices,combination))
            a = [pair[1]=='Y' for pair in combination if pair[0]=='Y']
            b = [pair[1]=='Y' for pair in combination if pair[0]=='N']
            value = None
            if a and b:
                value = Fraction(sum(a),len(a))-Fraction(sum(b),len(b))
                totals.append(value)
            else:
                undefined+=1
            trials.append(dict(pairs=pairs,delta=None if value is None else str(value)))
    bounds = [[x.numerator,x.denominator] for x in (min(totals),max(totals))] if totals else None
    reason = ('unresolved_task_binding' if blocked else 'no_eligible_window' if not choices
              else 'no_defined_completion' if not totals else None)
    return dict(stop_bounds=bool(blocked),blocked=blocked,bounds=bounds,
                trials=trials,undefined=undefined,reason=reason,
                unavailable={} if reason is None else {'bounds':reason})


def evidence(i,s,q):
    start = s['start']
    for t in (start,s['arrival']):
        if t is not None and not num(t):
            raise ValueError('invalid F result clock')
    opened,high = TASK[i]
    # 已核原目标形成和任务开窗在本练习同时，无权查结果时跳过该读口。
    lower = max([opened]+[v for v in (s['receipt'],s['free']) if num(v)])
    action = 'OUTSIDE_TASK' if num(start) and (
        start<opened or high is not None and start>=high) else None
    # 同版练习未另附签证时 full 表示本分支重核。显式 scope 用来试撤证和异窗。
    full = q[0]=='Y' and s['scan']=='full'
    if full:
        key = (i,'G1',q[1],q[2])
        proof = s.get('scope',key)
        full = (type(proof) in (tuple,list) and len(proof)==4
                and all(num(v) for v in proof[2:]) and tuple(proof)==key)
    x = classify(q,start,s['route'],'full' if full else 'gap') if q[0]=='Y' else 'U'
    if full:
        # 此处仅接本窗已核的证。已排及时外路和已排全程启动分开取。
        empty,never = s.get('empty') is True,s.get('never') is True
        if action:
            x = 'N'
        elif (never and (num(start) or s.get('started') is True)) or (empty and x=='Y'):
            action,x = 'START_CONFLICT','U'
        elif empty or never:
            x = 'N'
    issue,point = first_arrival(i,s,lower,high)
    o = 'U' if point is None or not num(s['deadline']) else (
        'Y' if point<=s['deadline'] else 'N')
    blocked = q[0]=='Y' and (action is not None or issue in ('WINDOW_UNKNOWN','START_OUTSIDE')
              or num(start) and start<lower or high is not None and lower>=high)
    options = alternatives(s,q,x,o,lower,high,point,full=full) if q[0]=='Y' and not blocked else []
    if q[0]=='Y' and not blocked and not options:
        # 只有经核准的首达才能约束同次时刻。矛盾不抹掉首达或改写封存的前缀。
        action,x,blocked = 'START_CONFLICT','U',True
    bad = dict(action=action,result=issue) if action or issue else None
    return dict(row=(q[0],x,o),issue=bad,blocked=blocked,choices=options,
                scan=s['arrival'] is not None)


def batch(proofs):
    ordered = [i for i in IDS if i in proofs]
    report = summary({i:proofs[i]['row'] for i in ordered})
    issues = {i:proofs[i]['issue'] for i in ordered if proofs[i]['issue']}
    blocked = ''.join(i for i in ordered if proofs[i]['blocked'])
    choices = {i:proofs[i]['choices'] for i in ordered if proofs[i]['choices']}
    scans = ''.join(i for i in ordered if proofs[i]['scan'])
    return dict(**report,issues=issues,scans=scans,**possibilities(choices,blocked))


def observed(report):
    # 12 仅给标签，和旧的增量练习只对照原款实绩，补全另验。
    return summary(report['rows'])

def sample(facts, edits=None, additions=None, omit='', *, permit=True):
    if permit is not True:
        return {'status':'DENIED'}
    rows = {}
    for i,raw in facts.items():
        if i in omit:
            continue
        s = raw | (edits or {}).get(i,{})
        d = s['deadline']
        q = qualify(s['receipt'],s['free'],d,s['travel'],s['road'],
                    (additions or {}).get(i,0),s['goal'])
        rows[i] = evidence(i,s,q)
    return batch(rows)


def wiki_cut(data, facts, delta, exact=''):
    """仅固定原次。exact 明示另有同一根毫秒点，不能据此判别整个搜索窗。"""
    cut,revised = {},{}
    for i,s in zip(IDS,data['wiki'],strict=True):
        assert (s['study'],s['build'],s['match'],s['opportunity']) == (
            'R-FERRY','G1','FG-0'+str('1223456'[IDS.index(i)]),'B' if i=='c' else 'A')
        lag = s['arrive_rel_s']
        o = 'U' if not lag else 'Y' if int(lag) <= 0 else 'N'
        a = {'yes':'Y','no':'N','unknown':'U'}[s['adopt']]
        extra = delta.get(i,0)
        assert num(extra)
        due = -int(s['outer_s'])*MS-extra
        first = int(s['ready_rel_s'])*MS
        q = 'Y' if first <= due else 'N'
        cut[i] = q,a,o
        if q=='Y' and extra and a=='Y':
            a = 'U'
            if i in exact:
                point = facts[i]['start']-facts[i]['deadline']
                assert first <= point <= due+extra
                a = 'Y' if point <= due else 'N'
        revised[i] = q,a,o
    return summary(cut), summary(revised)


def ferry(data):
    fx, facts = data['fixture'], ingest(data)
    r = fx['rules']
    assert r['motion']=='same_speed_clear_outer' and r['party']==4
    speed = r['speed_u_per_s']
    trips = [(x*MS+speed-1)//speed+r['preparation_ms']
             for v in fx['layouts'].values() for x in v.values()]
    assert trips == [42000,18000,50000,18000]
    masks = [[t if bit=='1' else None for bit,t in zip(mask,trips)] for mask in
             ('1111','1101','0000','0000','1000')]
    assert masks[1]==[42000,18000,None,18000] and masks[-1]==[42000,None,None,None]
    m = fx['match']
    assert all(s['travel']==trips[0] for s in facts.values())
    original = sample(facts)
    assert observed(original) == wiki_cut(data,facts,{})[0]
    assert original['rates']==['4/6','3/5','3/6','1/6']
    assert original['counter']==['c','f']
    d = m['deadline_ms']
    example = [(a,b,d-a-trips[0],d-b-trips[0],b+trips[0])
               for a,b in data['cases']['ferry']['branches']+[[1522000,1540000]]]
    assert [x[2:] for x in example]==[(6000,-4000,1564000),(-4000,-4000,1564000),
                                      (-4000,-22000,1582000)]
    assert (m['started_ms']+trips[0]-d,m['arrived_ms']-d,
            m['arrived_ms']-m['breach_ms'], d-trips[2]-m['ready_ms']) == (
            22000,22000,12000,-2000)
    bounds = {sample(facts,dict(e=dict(arrival=out),
                           g=dict(start=1518000,route=route,scan='full')))['rates'][3]
              for out,route in product([1560000,1560001],['outer','short'])}
    assert bounds=={'-1/10','1/6','1/10','5/12'}
    assert 117000-100000-18000==-1000 and 119000-100000-16000==3000
    for i in IDS:
        s = facts[i]
        q = qualify(s['receipt'],s['free'],s['deadline'],s['travel'],s['road'],0,'Y')
        assert q[3] == MS*[6,13,4,8,18,7,5][IDS.index(i)]
    # 对旧 D1、D2、D3 的反例逐题更换独立输入。
    for j,k in ('bc','cb'):
        for hole in ('receipt','free','travel','road'):
            z = sample(facts,{j:{'route':'short'},k:{hole:None}})
            assert z['rates'][:2]==['2/5','2/4']
            assert sample(facts,{j:{'route':'short'},k:{hole:None,'goal':'N'}})['rates'][:2]==['2/5','2/5']
        for x,y in product('YNU?-',repeat=2):
            def edit(code):
                return {'Y':{},'N':dict(route='short'),'U':dict(route=None),
                        '?':dict(goal='U'),'-':dict(goal='N')}[code]
            gs = sample(facts,{j:edit(x),k:edit(y)})['games']
            expected = 'Y' if 'Y' in x+y else 'U' if set('U?')&set(x+y) else (
                '-' if x+y=='--' else 'N')
            assert gs['b'] == expected
    for i,path,scan in product('cd',('outer','short',None,'unknown','new',''),('full','gap')):
        result = sample(facts,{i:dict(route=path,scan=scan)})
        assert result['rows'][i][1] == ('Y' if path=='outer' else 'N'
                                        if path=='short' and scan=='full' else 'U')
        if path is None:
            assert result['rates']==(['3/5','3/5','3/6','1/2'] if i=='c'
                                    else ['3/5','2/4','3/6','0'])
    for start,scan,ans in [(1758,'gap','Y'),(None,'gap','U'),(1759,'gap','U'),
                           (1759,'full','N'),(1753,'full','N'),(None,'full','U')]:
        row = sample(facts,dict(c=dict(start=start and start*MS,scan=scan)))
        assert row['rows']['c']==('Y',ans,'U' if start==1753 else 'N')
    gap = sample(facts,dict(a=dict(scan='gap')))
    drop = sample(facts,omit='f')
    assert gap['rates']==['4/5','3/4','3/6','-1/3']
    assert drop['rates']==['4/5','3/4','2/5','2/3']
    a0,a1 = [sample(facts,additions={'a':delta}) for delta in (6000,6001)]
    assert a0==original and a1['rates']==['4/5','3/4','3/5','-1/3']
    for value,other,state in [(1518000,1512000,'Y'),(1518000,None,'U'),
                              (1518001,None,'N'),(None,1518001,'N')]:
        assert qualify(value,other,d,42000,'open',0,'Y')[0]==state
    grid = {}
    for key,ds,expect in [
            ('c1',{'c':1}, ['4/6','3/5','3/5','3/5','3/6','3/5']),
            ('all1',dict.fromkeys(IDS,1),['4/6','3/5','0/2','0/2','2/6','2/5']),
            ('all6001',dict.fromkeys(IDS,6001),['3/4','3/4','0/1','0/1','1/4','1/4']),
            ('all7001',dict.fromkeys(IDS,7001),['3/3','3/3',None,None,'1/3','1/3'])]:
        cut,tag = wiki_cut(data,facts,ds)
        fixed = wiki_cut(data,facts,ds,IDS)[1]
        whole = sample(facts,additions=ds)
        grid[key] = cut['rates'][:2]+tag['rates'][:2]+fixed['rates'][:2]
        assert grid[key]==expect, grid
        assert fixed['rates']==whole['rates'] and fixed['judged']==whole['judged']
    pair = [wiki_cut(data,facts,dict.fromkeys(IDS,6001),i)[1] for i in 'bd']
    assert [p['judged'] for p in pair]==['bf','df'] and all(
        p['rates'][0]=='0/2' for p in pair)
    assert sample(facts,dict(c=dict(arrival=1799000)))['counter']==['','f']
    assert sample(facts,dict(a=dict(free=1518000,scan='gap')))['rates'][:2]==['4/5','3/4']
    return dict(**original, rights=masks, a6000=a0['rates'],a6001=a1['rates'],drop_f=drop['rates'],
                gap=gap['rates'], global6001=grid['all6001'],cuts=grid,branches=example,
                completion=sorted(bounds,key=Fraction), P01=[(v-9)*MS if v else None
                                                          for v in [11,7,None]])

def scout_checks():
    # 11C 本版函数只作被测消费方，原 C4/C6 均不运行。每项输入预置独立期望。
    import runpy
    module = Path(__file__).with_name('11C3.py')
    if sha256(module.read_bytes()).hexdigest()!='b18bff68af0a9a00ea97f9c07462e16de30c374ce8b7a1dfc665b40bb37d907f':
        raise ValueError('11C3 mismatch')
    call = runpy.run_path(str(module))['scout']
    maps = [(('外','外'),'same'),(('外','短'),'change'),(('短','外'),'change'),
            (('短','守'),'change')]+[(p,'?') for p in [
             ('外',None),(None,None),(),None,('未知','守'),('外','短','守'),('外',),(False,'守')]]
    times = [(0,6000),(4000,2000),(6000,0),(7000,-1000),
             (None,None),(True,None),(4000.0,None),([],None),(-1,None),
             (6001,-1),(5999,1),(HI,6000-HI),(HI+1,None)]
    budget = [(0,1),(-1,0),(None,-1),(False,-1),(0.0,-1),({},-1),
              (float('nan'),-1),(LO,0),(HI,1),(LO-1,-1),(HI+1,-1)]
    exits = [(True,1),(False,0),(None,-1),(1,-1),('yes',-1)]
    counts = {}
    for (paths,diff),(t,m),(money,b),(way,e) in product(maps,times,budget,exits):
        params = dict(duration=t,branches=paths,reserve=money,fallback=way)
        got = call(params, lambda k,p,op:op(*p), clock=(6000,0))
        fails = {k for k,v in [('超预算',b),('无退路',e),('超期',m is None or m>=0)] if not v}
        holes = {k for k,v in [('时限',m is None),('成本',b<0),('退路',e<0),
                               ('改判',diff=='?')] if v}
        result = ('排除' if fails else '不查' if diff=='same' else
                  '待核' if holes else '候选')
        time = '时间待核' if m is None else '超期' if m < 0 else '及时'
        assert got == ((time,result),m,fails,holes,
                       {'立即','低承诺'}|({'补侦'} if result=='候选' else set()),
                       {'补侦'} if result=='待核' else set(),False)
        counts[result] = counts.get(result,0)+1
    assert sum(counts.values())==8580
    assert [(776000-(760000+t)-2000) for t in (12000,15000)]==[2000,-1000]
    assert [776000-s-2000 for s in (772000,775000)]==[2000,-1000]
    # 上界和下界分开。上界不足以证明必迟。
    def clock(start):
        return '保证' if 776000-start>=14000 else '必迟' if 776000-start<2000 else '失保'
    assert [clock(t) for t in (762000,762001,774000,774001)]==['保证','失保','失保','必迟']
    return counts


def activity(a,b):
    def busy(ranges):
        return {s for x,y in ranges for s in range(max(0,x),min(60,y))}
    # 原题全为整秒端点。按秒格精确求并，输出统一毫秒。
    u,v = busy(a),busy(b)
    return [MS*len(x) for x in (u,v,u&v)]


def funding(credit, reserved=20):
    if num(credit) and num(reserved):
        return 80-reserved+credit-80


def recovery(read, mode):
    """小题各缺点符号独立。首次按前缀判，持续按后缀判。"""
    t = list(range(0,read('limit_ms')+1,10000))
    outcomes = set()
    signs = lambda x: [False,True] if x is None else [x<0]
    if mode=='first':
        paths = {()}
        for k in t:
            values = signs(read(str(k)))
            pending = set()
            for path,neg in product(paths,values):
                if neg or not any(path):
                    pending.add(path+(neg,))
                else:
                    outcomes.add(k)
            paths = pending
            if not paths:
                break
        outcomes.update('无' if any(path) else '始终非负' for path in paths)
    else:
        for j in reversed(range(len(t))):
            sign = signs(read(str(t[j])))
            if True in sign:
                outcomes.add(t[j+1] if j+1<len(t) else '无')
            if False not in sign:
                break
        else:
            outcomes.add('始终非负')
    return sorted(outcomes,key=lambda x:(0,x) if type(x) is int else (1,x))


def oracle(trace):
    possible = set()
    for path in product(*[(-1,0) if x is None else (x,) for x in trace]):
        loss = [i for i,x in enumerate(path) if x<0]
        if not loss:
            possible.add(('始终非负','始终非负'))
            continue
        options = [i for i,x in enumerate(path) if x>=0 and i>loss[0]]
        held = [i for i in options if all(x>=0 for x in path[i:])]
        possible.add(tuple(10000*min(x) if x else '无' for x in (options,held)))
    return possible


def payoff(last, end=30000, cap=12, signals='both', allowed=(0,1,2)):
    if not num(last,LO) or not allowed:
        return None
    # 行序为立即、分段、维持。无报是两种真态下未得到信号，各自停追加。
    alt = end<30000
    matrix = [[last,-25 if alt else -20],[-10 if alt else 6,-10],[0,0]]
    if signals=='quiet':
        matrix = [row[:1] for row in matrix]
    elif signals=='loss':
        matrix = [matrix[0]*2,matrix[1]+[-10,-10],[0]*4]
    best = [max(col) for col in zip(*(matrix[i] for i in allowed))]
    scores = {}
    for i in allowed:
        row = matrix[i]
        raw = -min(row)
        scores[i] = raw,max(raw,0),max(a-b for a,b in zip(best,row))
    filtered = [i for i in allowed if scores[i][1]<=cap]
    return list(scores.values()),[i for i in filtered if all(
        scores[i][2]<=scores[j][2] for j in filtered)]


def economy(data):
    a,v = data['cases']['activity'], data['vec']
    assert a['common']==[0,60]
    work = [activity(a['a'],b) for b in (a['b'],a['replacement'])]
    assert work==[[40000,25000,10000],[40000,10000,0]]
    assert activity(a['a']*2,a['b'])==work[0]

    def plant(span,full=True,lost=None,same=None,extra=None,receipt=None,active_stop=None):
        if span:
            return '支持扩产' if receipt is True and num(extra,1) else '并行'
        if not full:
            return '待核'
        if lost is True and same is True:
            return '补位'
        return '主动停产' if active_stop is True and lost is False else '无重叠'
    u,v0 = [w[-1] for w in work]
    labels = [plant(u),plant(u,extra=1,receipt=True),plant(u,extra=1),
              plant(v0),plant(v0,lost=True,same=True),
              plant(v0,full=False),plant(v0,lost=False,active_stop=True)]
    assert labels==['并行','支持扩产','并行','无重叠','补位','待核','主动停产']
    t = v['observed']['times']
    spans = [t[b]-t[a] for a,b in [(0,1),(1,2),(3,5),(4,5)]]
    assert spans==[3159,1001,819,13]
    cash,debit,refund,carried,sent,accepted = v['wood']['events']
    paid = cash-debit+refund
    wood = [paid,paid-sent,accepted,sent-accepted,paid-sent+accepted,cash-debit-sent]
    assert wood==[175,135,36,4,171,60] and carried==20
    account = [funding(0),funding(30),funding(0,0),funding(0,None)]
    assert account==[-20,10,0,None]
    tech = v['tech']
    projects = []
    for prior in (0,1):
        a0,b,c = tech['work_s']
        rest = (1-prior)*a0
        projects.append([(rest+max(b,c))*MS,(rest+b+c)*MS,
                         sum(tech['food'][prior:]),sum(tech['gold'][prior:])])
    assert projects==[[42000,62000,90,60],[30000,50000,50,60]]
    assert tech['D'][2]-projects[0][3]==40
    n=m=0
    for length in range(1,5):
        for row in product([-1,0,1,None],repeat=length):
            table = {str(i*10000):x for i,x in enumerate(row)}
            table['limit_ms'] = (length-1)*10000
            pairs = oracle(row)
            for i,kind in enumerate(['first','held']):
                assert set(recovery(table.get,kind))=={p[i] for p in pairs}
            n+=1
            m+=2**row.count(None)
    assert (n,m)==(340,780)
    assert oracle([-50,None,None,3])=={
        (10000,10000),(10000,30000),(20000,20000),(30000,30000)}
    exposure = payoff(20)
    assert exposure==([(20,20,20),(10,10,14),(0,0,20)],[1])
    assert payoff(20,signals='quiet')==([(-20,0,0),(-6,0,14),(0,0,20)],[0])
    assert payoff(20,signals='loss')==([(20,20,20),(10,10,30),(0,0,20)],[2])
    assert payoff(20,cap=9)[1]==[2] and payoff(20,cap=9,allowed=(0,1))[1]==[]
    assert payoff(-5,20000)==([(25,25,25),(10,10,10),(0,0,0)],[2])
    assert payoff(None) is None
    policy = [-10+(16 if report=='same' else 0) for report in ['same','changed',None]]
    assert policy==[6,-10,-10]
    cases = [[-60,10,-5,20],[-60,None,-5,20],[-60,10,None,20],[-60,10,-5,None],
             [-60,10,-5],[-60,-30,-25,-20],[-10,-10,-10,6],[-10]*4,[0]*4]
    pairs = [sorted(oracle(row),key=str) for row in cases]
    assert set(pairs[1])=={(10000,30000),(30000,30000)}
    assert set(pairs[2])=={(10000,10000),(10000,30000)}
    fish = [None if n is None else min(n,100)-60 for n in [3*40,20,None]]
    assert fish==[40,-40,None] and Fraction(6,12)<Fraction(5,8)<Fraction(6,8)
    return dict(work=work, labels=labels, observed_ms=spans, wood=wood, funding=account,
                tech=projects, recovery=pairs, risk=exposure, oldP03=fish,
                oldC01=[x-50 if x is not None else None for x in (50,40,None)])


def closed_pair(pair, minimum=0, maximum=HI):
    return (type(pair) in (list,tuple) and len(pair)==2
            and all(num(t,minimum) and t<=maximum for t in pair) and pair[0]<=pair[1])


def timing_proof(recover, act=(22,26), *, permit=True):
    # 取数授权前置。此分项仅接受两条以同一零点计的闭区间（非负整数秒）。
    def status(pair):
        if pair is None:
            return '待核'
        if (type(pair) not in (list,tuple) or len(pair)!=2 or
                any(t is not None and not (num(t) and t<=HI//MS) for t in pair)):
            return '拒收'
        if None in pair:
            return '待核'
        return '完整' if pair[0]<=pair[1] else '冲突'
    if permit is not True:
        return dict(status='不可用',window_ms=None)
    checks = dict(recover=status(recover),act=status(act))
    state = next(x for x in ('拒收','冲突','待核','完整') if x in checks.values())
    span = [(recover[0]-act[1])*MS,(recover[1]-act[0])*MS] if state=='完整' else None
    return dict(status=state,window_ms=span,checks=checks)


def timing(recover, act=(22,26), *, permit=True):
    # 只投影完整值。单边约束转例五，不在这里填值。
    return timing_proof(recover,act,permit=permit)['window_ms']


def relative(ledger, distinct=True):
    if ledger and all(num(v) for v in ledger) and distinct is True:
        return ledger[0]-sum(ledger[1:])


def keep(window, gain, budget, capacity, response):
    checks = {'时机': None if not closed_pair(window,LO) else (
               True if window[0]>0 else False if window[1]<=0 else None),
              '净增': None if gain is None else gain>0,
              '保底': None if budget is None else budget>=0,
              '执行':capacity, '应答':response}
    failures = [k for k,v in checks.items() if v is False]
    gaps = [k for k,v in checks.items() if v is None]
    return ('停' if failures else '待核' if gaps else '候选',failures,gaps)


def timing_drill():
    tests = 0
    for a,b,c,d in product((None,21,22,26,27,28,35),repeat=4):
        def kind(lo,hi):
            if lo is None or hi is None:
                return '待核'
            return '冲突' if lo>hi else '完整'
        record = timing_proof((a,b),(c,d))
        expected = [kind(a,b),kind(c,d)]
        state = '冲突' if '冲突' in expected else '待核' if '待核' in expected else '完整'
        assert record['status']==state and list(record['checks'].values())==expected
        span = timing((a,b),(c,d))
        if state=='完整':
            diffs = [(x-y)*MS for x in (a,b) for y in (c,d)]
            assert span==[min(diffs),max(diffs)]
        else:
            assert span is None and keep(span,25,5,True,True)[0]=='待核'
        tests+=1
    for bad in (False,1,(),(22,),[],{},(22,23,24),('22',23),(1.5,2),(True,2),(-1,1),(0,HI)):
        assert timing_proof(bad)['status']=='拒收' and timing((28,35),bad) is None
    for token in (False,None,1,[],{}):
        assert timing_proof((28,27),permit=token)==dict(status='不可用',window_ms=None)
        assert timing((28,35),permit=token) is None
        assert sample(None,permit=token)==dict(status='DENIED')
    assert timing((26,26),(26,26))==[0,0]
    assert keep((1000,0),25,5,True,True)==('待核',[],['时机'])
    assert keep((1000,None),-1,5,True,True)==('停',['净增'],['时机'])
    assert timing((28,35))==[2000,13000]
    return tests


def wave(data):
    p = data['cases']['pressure']
    intervals = [timing(x,p['arrive']) for x in p['recover']]
    assert intervals==[[2000,13000],[-8000,3000]]
    assert {(24000+d)-(22000+d) for d in range(4001)}=={2000}
    gains = [relative(x) for x in p['net']]
    assert gains==[25,-5] and sum(gains)==20
    assert relative(p['net'][0],False) is relative([70,None,15,10]) is None
    grid = [keep(t,g,5,True,True)[0] for t,g in product(intervals,gains)]
    assert grid==['候选','停','待核','停']
    assert keep([-3000,0],25,None,True,None)==('停',['时机'],['保底','应答'])
    assert keep([0,0],25,5,True,True)[0]=='停'
    assert keep(None,0,-1,True,None)==('停',['净增','保底'],['时机','应答'])
    counts = {}
    for t,g,r,exe,reply in product(intervals+[[0,0],None],[25,0,-5,None],
                                   [5,0,-1,None],[True,False,None],[True,False,None]):
        value = keep(t,g,r,exe,reply)[0]
        if t==[0,0] or g in (0,-5) or r==-1 or exe is False or reply is False:
            assert value=='停'
        elif t==intervals[0] and g==25 and num(r) and exe and reply:
            assert value=='候选'
        else:
            assert value=='待核'
        counts[value] = counts.get(value,0)+1
    return dict(window_ms=intervals,net=gains,policy=grid,counts=counts,proofs=timing_drill())


def c_test(facts):
    results = []
    for t,scan in [(1753000,'full'),(1753000,'gap'),(1748999,'full'),(1758000,'full'),
                   (1748999,'gap')]:
        z = sample(facts,dict(c=dict(start=t,scan=scan)))
        issue = z['issues'].get('c',{})
        conflict = issue.get('action')
        early = t < 1754000
        assert z['stop_bounds']==early and (conflict is not None)==(t<1749000)
        assert z['bounds']==(None if early else [[-1,10],[5,12]])
        n = sum(r['route']=='outer' and r['start'] is not None and
                (key!='c' or not conflict) for key,r in facts.items())
        results.append(dict(rates=z['rates'],start_conflict=conflict,
                            execution=f'{n}/{n}',unknown=int(bool(conflict)),
                            outcome=issue.get('result','late'),
                            bounds=None if z['bounds'] is None else [str(Fraction(*u)) for u in z['bounds']]))
    assert results[0]['rates']==results[2]['rates']==['3/6','3/5','3/5','1/2']
    assert results[1]['rates']==results[4]['rates']==['3/5','3/5','3/5','1/2']
    assert [x['execution'] for x in results]==['5/5','5/5','4/4','5/5','4/4']
    for s,f,d,t in [(1560000,None,1560000,None),(None,1560001,1560000,None),
                    (None,None,41999,42000)]:
        assert qualify(s,f,d,t,None,0,'U')==('N',None,None if t is None else -1,None)
    assert sample(facts,dict(g=dict(scan='full',empty=True)))['rates'][0]=='4/7'
    assert sample(facts,dict(g=dict(scan='full')))['rates'][0]=='4/6'
    assert sample(facts,dict(g=dict(start=1515000,route='outer')))['rates'][:3]==[
        '5/7','4/6','3/6']
    assert qualify(1554000,None,1560000,None,None,6000,'U')[0]=='N'
    assert qualify(1553999,None,1560000,None,None,6000,'U')[0]=='U'
    return results


def replay(data):
    """只重放本题声明的派生读。每轮比对所有值、凭据修订、空查询与实际未读。"""
    facts = ingest(data)
    p,a = data['cases']['pressure'],data['cases']['activity']
    raw = {str(i*10000):v for i,v in enumerate([-60,10,-5,20])}
    raw.update(limit_ms=30000, cap=12, jobB=a['b'], credit=0,
               recovery=p['recover'][0], ledger=p['net'][0], reserve=5, skill=True,
               vote=True, rule=42000, route_c='outer', receipt_a=1512000)
    # 空查询的选择键包含本构建、外路、本机会。独立行程撤销影响全部实读窗。
    def window(read,i):
        r = facts[i]
        travel = read('rule')
        extra = read('G1/outer/'+i)
        return qualify(read('receipt_a') if i=='a' else r['receipt'],
                       r['free'],r['deadline'],travel,r['road'],0 if extra=='空' else extra,
                       r['goal'])

    def action(read,i):
        q = read('q'+i)
        if q[0]!='Y':
            return 'U'
        s = facts[i]
        route = read('route_c') if i=='c' else s['route']
        return classify(q,s['start'],route,s['scan'])

    def overall(read):
        rows = {}
        for i in IDS:
            q = read('q'+i)
            a1 = read('x'+i)
            row = facts[i]
            o = 'U' if row['arrival'] is None else (
                'Y' if row['arrival']<=row['deadline'] else 'N')
            rows[i] = q[0],a1,o
        return summary(rows)

    def guard(read):
        held = read('held')
        safe = {x=='始终非负' or (x!='无' and x<=10000) for x in held}
        return safe.pop() if len(safe)==1 else None

    tests = {
        'first':lambda read:recovery(read,'first'),
        'held':lambda read:recovery(read,'held'),
        'guard':guard, 'final':lambda read:read(str(read('limit_ms'))),
        'ranking':lambda read:payoff(read('final'),read('limit_ms'),read('cap')),
        'parallel':lambda read:activity(a['a'],read('jobB')) if read('jobB') is not None else None,
        'margin':lambda read:funding(read('credit')),
        'pay':lambda read:None if read('margin') is None else read('margin')>=0,
        'timing':lambda read:timing(read('recovery')),
        'net':lambda read:relative(read('ledger')),
        'continue':lambda read:keep(read('timing'),read('net'),read('reserve'),
                                    read('skill'),read('vote')),
    }
    for i in IDS:
        tests['q'+i] = lambda read,i=i:window(read,i)
        tests['x'+i] = lambda read,i=i:action(read,i)
    tests['cohort'] = overall

    def compute(values, versions, previous=None, changed=None):
        dirty = {changed}
        output = {}
        for key,calc in tests.items():
            if previous and dirty.isdisjoint(previous[key][1]):
                output[key] = previous[key]
                continue
            reads = {}
            def read(k):
                if k in tests:
                    value,_,token = output[k]
                else:
                    value = values.get(k,'空')
                    token = (k,versions.get(k,0),value)
                reads[k] = token
                return value
            ans = calc(read)
            ident = sha256(repr((key,ans,sorted(reads.items()))).encode()).hexdigest()
            output[key] = ans,reads,ident
            dirty.add(key)
        return output,sorted(dirty-{changed})

    result = []
    base = compute(raw,{})[0]
    assert base['cohort'][0]==observed(sample(facts))
    assert set(base['first'][1])=={'limit_ms','0','10000'}
    assert set(base['held'][1])=={'limit_ms','30000','20000'}

    def chain(*steps):
        old,values,versions = base,dict(raw),{}
        for key,value,expect in steps:
            same = value==values.get(key,'空')
            values[key] = value
            versions[key] = versions.get(key,0)+1
            inc,dirty = compute(values,versions,old,key)
            assert dirty==sorted(expect.split()),(dirty,key,expect)
            assert inc==compute(values,versions)[0]
            changed = [k for k in dirty if inc[k][0]!=old[k][0]]
            assert all(inc[k][2]!=old[k][2] for k in dirty)
            assert all(inc[k]==old[k] for k in tests if k not in dirty)
            if same:
                assert not changed and dirty
            result.append(dict(edit=[key,value], reread=dirty,changed=changed,
                               source_only=same,
                               reads={k:sorted(inc[k][1]) for k in dirty}))
            old = inc
        return {k:v[0] for k,v in old.items()}

    assert chain(('10000',None,'first'),('10000',0,'first'))['first']==[10000]
    assert chain(('20000',None,'held guard'),('20000',0,'held guard'))['guard'] is True
    assert chain(('10000',None,'first'),('20000',None,'first held guard'),
                 ('10000',-1,'first held guard'))['first']==[20000,30000]
    endkeys = 'held guard final ranking'
    assert chain(('30000',None,endkeys))['ranking'] is None
    assert chain(('30000',None,endkeys),('30000',20,endkeys))['ranking']==payoff(20)
    assert chain(('limit_ms',20000,endkeys+' first'),('30000',None,''))['ranking'][1]==[2]
    assert chain(('cap',9,'ranking'))['ranking'][1]==[2]
    assert chain(('credit',30,'margin pay'))['pay'] is True
    assert chain(('jobB',a['replacement'],'parallel'))['parallel'][-1]==0
    for key,value,expect,status in [
            ('recovery',p['recover'][1],'timing continue','待核'),
            ('ledger',p['net'][1],'net continue','停'),
            ('ledger',None,'net continue','待核'),
            ('recovery',None,'timing continue','待核'),
            ('reserve',None,'continue','待核'),
            ('skill',None,'continue','待核'),
            ('vote',None,'continue','待核')]:
        assert chain((key,value,expect))['continue'][0]==status
    affected = 'qa xa cohort'
    assert chain(('G1/outer/a',6000,affected),
                 ('G1/outer/a',6001,affected))['cohort']==observed(sample(facts,additions={'a':6001}))
    assert chain(('G2/outer/a',6000,''))['cohort']==observed(sample(facts))
    assert chain(('receipt_a',None,affected),('receipt_a',1512000,affected))['cohort']==observed(sample(facts))
    assert chain(('route_c',None,'xc cohort'))['cohort']['counter']==['','f']
    assert chain(('route_c','outer','xc cohort'))['cohort']==observed(sample(facts))
    allf = 'cohort '+' '.join(k+i for i in IDS for k in 'qx')
    z = chain(('rule',None,allf),('route_c',None,''),('rule',42000,allf))
    assert z['cohort']==observed(sample(facts,dict(c=dict(route=None))))
    assert chain(('rule',None,allf))['cohort']['rates']==[None]*4
    assert chain(('credit',0,'margin pay'),('ledger',p['net'][0],'net continue'),
                 ('30000',20,endkeys))['ranking']==payoff(20)
    # 故意破坏反查边，验证即便首值相同也能检出。
    misses = []
    for field,dep,value in [('qa','G1/outer/a',6001),('held','20000',None),
                            ('margin','credit',30),('net','ledger',p['net'][1])]:
        damaged = dict(base)
        answer,reads,token = damaged[field]
        damaged[field] = answer,{k:v for k,v in reads.items() if k!=dep},token
        vals = raw | {dep:value}
        partial = compute(vals,{dep:1},damaged,dep)[0]
        full = compute(vals,{dep:1})[0]
        assert partial[field][0]!=full[field][0]
        misses.append([field,dep])
    return dict(fields=len(tests),steps=len(result),checks=len(result)*len(tests),
                detected=misses,base={k:sorted(item[1]) for k,item in base.items()},
                log=result)


def result_drill(facts):
    # 空查、同值换源与资格变化逐窗重签，比较增量结果与同版全量。
    def signed(i,entry,epoch):
        inputs = {}
        class Reads:
            def __getitem__(self,key):
                value = entry[key]
                inputs[key] = (value,epoch.get((i,key),0))
                return value
            def get(self,key,default=None):
                value = entry.get(key,default)
                inputs[key] = (value,epoch.get((i,key),0))
                return value
        s = Reads()
        q = qualify(s['receipt'],s['free'],s['deadline'],s['travel'],s['road'],0,s['goal'])
        answers = evidence(i,s,q)
        assert ('result' in inputs)==answers['scan']
        return answers,inputs

    def freeze(table):
        report = batch({i:v[0] for i,v in table.items()})
        ref = sha256(json.dumps([table,report],sort_keys=True).encode()).hexdigest()
        # 仅承接本片实际供给的 X21.a 样本及 X21.c 引用。
        # 例七本支比较还需 G1 的 a 窗成立。否则 .a 可读，.c 及四个投影未开启。
        eligible = report['rows']['a'][0]=='Y'
        channel = {'X21.a':ref}
        for name in ('X21.c','index','cache','card','export'):
            channel[name] = ref if eligible else None
        return report,channel

    base = {i:signed(i,facts[i],{}) for i in IDS}
    initial = freeze(base)
    expected = sample(facts)
    assert initial[0]==expected
    count = 0
    log = {}

    def verify(i,edit,key=None):
        nonlocal count
        count+=1
        local = dict(base)
        epochs = {(i,name):count for name in edit}
        snapshot = facts|{i:facts[i]|edit}
        if set(edit).intersection(base[i][1]):
            local[i] = signed(i,snapshot[i],epochs)
        full = {j:signed(j,snapshot[j],epochs) for j in IDS}
        assert local==full and all(local[j] is base[j] for j in IDS if j!=i)
        projection = freeze(local)
        record = sample(facts,{i:edit})
        assert projection==freeze(full) and projection[0]==record
        assert projection[1]['X21.a']
        assert all((item is None)==(record['rows']['a'][0]!='Y')
                   for k,item in projection[1].items() if k!='X21.a')
        assert (projection[1]==initial[1])==(local==base)
        local[i] = signed(i,facts[i],{})
        assert local==base and freeze(local)==initial
        if key is not None:
            log[key] = dict(edit=[i,edit],issues=record['issues'],blocked=record['blocked'],
                rates=record['rates'],bounds=record['bounds'],scans=record['scans'],
                count=len(record['trials']),undefined=record['undefined'],
                rebound=projection[1]!=initial[1],read=sorted(full[i][1]))
        return record

    for i in IDS:
        src = facts[i]
        first = max(src['receipt'],src['free'])
        lo,high = TASK[i]
        for t in (lo-1,lo,first-1,first,first+1):
            edit = dict(start=t,arrival=first+1,route='outer',scan='full')
            z = verify(i,edit,i+'Early' if t==first-1 else None)
            assert z['stop_bounds']==(t<first)
            assert (z['issues'].get(i,{}).get('action')=='OUTSIDE_TASK')==(t<lo)
            assert z['rows'][i][2]==('U' if t<first else 'Y')
            empty = verify(i,edit|dict(arrival=None,result=None))
            assert i not in empty['scans'] and empty['stop_bounds']==(t<first)
            for goal in 'NU':
                restricted = verify(i,edit|dict(goal=goal,result=None))
                assert not restricted['stop_bounds'] and restricted['rows'][i][0]==goal
                assert restricted['issues'][i]['result']=='WINDOW_UNKNOWN'
        for t,issue in [(first-1,'BEFORE_WINDOW'),(first,'BEFORE_START'),
                        (first+1,None),(first+2,None)]:
            z = verify(i,dict(start=first+1,arrival=t))
            assert z['issues'].get(i,{}).get('result')==issue and not z['stop_bounds']
        missing = verify(i,dict(result=None,arrival=src['deadline']))
        assert missing['stop_bounds'] and missing['issues'][i]['result']=='WINDOW_UNKNOWN'
        changed = verify(i,dict(result=TASK[i]),'reissue'+i)
        assert changed==expected and log['reissue'+i]['rebound']==(i!='e')

    # 错点、任务归属、空查与兼容补全分开验。
    for t,code in [(1555000,'BEFORE_WINDOW'),(1757000,'BEFORE_START')]:
        z = verify('c',dict(arrival=t),str(t))
        assert z['issues']['c']['result']==code and not z['stop_bounds']
        assert z['rates']==['4/6','3/5','3/5','1/2']
        assert z['bounds']==[[-1,10],[2,3]] and len(z['trials'])==8

    for t in [1748999,1749000,1749001]:
        late = t>=1749000
        b = verify('b',dict(arrival=t),'bEnd'+str(t))
        assert not b['stop_bounds'] and (b['issues'].get('b',{}).get('result')=='AFTER_WINDOW')==late
        y = verify('b',dict(start=t,arrival=None))
        assert y['stop_bounds']==late and ('b' in y['issues'])==late
    assert verify('c',dict(start=1753000,arrival=1555000),'dual')['stop_bounds']
    assert verify('c',dict(result=None),'registry')['stop_bounds']
    assert verify('e',dict(start=1499999),'absent')['stop_bounds']
    assert verify('d',dict(start=1509999),'d1')['rates']==['3/6','2/5','2/5','0']
    assert not verify('d',dict(start=1510000))['stop_bounds']
    for t in (1559999,1560000,1560001):
        z = verify('e',dict(start=t,arrival=None),'canMeet'+str(t))
        assert len(z['trials'])==(4 if t<=1560000 else 2)
        assert z['bounds']==([[-1,6],[5,12]] if t<=1560000 else [[1,6],[5,12]])
    z = verify('e',dict(start=1561000,arrival=1560000),'late')
    assert z['issues']['e']['result']=='BEFORE_START' and z['bounds']==[[1,6],[5,12]]
    assert not z['stop_bounds'] and len(z['trials'])==2
    assert all(item['pairs']['e']=='NN' for item in z['trials'])
    for t,stop in ((1518000,False),(1518001,False)):
        edit = dict(start=t,route='short',scan='gap',free=1518000)
        z = verify('d',edit)
        assert z['stop_bounds']==stop and z['rows']['d'][1]=='U'
        assert {v['pairs']['d'][0] for v in z['trials']}==({'N'} if t==1518000 else {'N','Y'})
    alone = sample(facts,omit='abcdgf')
    assert alone['reason']=='no_defined_completion' and alone['undefined']==2
    vacant = sample(facts,omit=IDS)
    assert vacant['reason']=='no_eligible_window' and not vacant['stop_bounds']
    partial = sample(facts,dict(c=dict(route=None),d=dict(route='short')))
    assert partial['rates']==['2/5','2/5','3/6','1/3'] and not partial['counter'][0]
    original = count
    for i in IDS:
        edit = dict(scan='full',start=None,route='outer')
        first = max(facts[i]['receipt'],facts[i]['free'])
        last = facts[i]['deadline']-facts[i]['travel']
        key = (i,'G1',first,last)
        for order in (edit,edit|dict(route=None)):
            z = verify(i,order)
            assert z['rows'][i][1]=='U' and {t['pairs'][i][0] for t in z['trials']}==set('YN')
        z = verify(i,edit|dict(route='short'))
        assert z['rows'][i][1]=='U' and {t['pairs'][i][0] for t in z['trials']}=={'N'}
        for flag in ('empty','never'):
            covered = edit|{flag:True,'scope':key}
            assert verify(i,covered)['rows'][i][1]=='N'
            for mismatch in (None,(i,'G2',first,last),(i,'G1',first,last+1),('-',*key[1:])):
                lost = verify(i,covered|dict(scope=mismatch))
                assert lost['rows'][i][1]=='U' and {t['pairs'][i][0] for t in lost['trials']}==set('YN')
            conflict = verify(i,covered|dict(started=True,arrival=last))
            assert conflict['issues'][i]['action']=='START_CONFLICT' and conflict['stop_bounds']
            assert conflict['rows'][i][1:]==('U','Y')
            valid = verify(i,covered|dict(started=True,arrival=last+1))
            assert valid['stop_bounds']==(flag=='never')
    # 空键也在读集中。同值签发换代重算。无全扫时不读负证，无确启时查存在证。
    c = facts['c']|dict(start=None)
    signatures = []
    for edit in ({},dict(started=True),dict(scan='gap',empty=True),
                 dict(scope=None),dict(empty=True),dict(never=True),{}):
        result,reads = signed('c',c|edit,{})
        signatures.append((result,reads))
        assert 'started' in reads
        assert ('empty' in reads)==('never' in reads)==('scan' not in edit and 'scope' not in edit)
        assert result==signed('c',c|edit,{('c','started'):2})[0]
        assert reads!=signed('c',c|edit,{('c','started'):2})[1]
    assert signatures[0]==signatures[-1]
    return dict(checked=original,recovered=original,records=log,
                extra=count-original,extra_recovered=count-original,masked_reads=sorted(signatures[0][1]))


def cross_reference(facts):
    # 只复用同轮 10D 两个公开的逐窗教学判据，以独立的七窗代码为被核方。
    import runpy
    path = Path(__file__).resolve().parents[1]/'10-cross-match/10D.py'
    if sha256(path.read_bytes()).hexdigest()!='40d9d8e7b514dfb279e3f1ce46dc79f047602781e03858de34f52a19915d95ed':
        raise ValueError('VERSION_CONFLICT 10D')
    d = runpy.run_path(str(path))
    tally = {}
    for i,incoming in facts.items():
        key = d['DESIGN']['task_windows'][i]['key']
        lo,hi = TASK[i]
        due = incoming['deadline']
        first = max(incoming['receipt'],incoming['free'])
        last = due-incoming['travel']
        q = ('Y',first,last,last-first)
        points = [None,lo-1,lo,first-1,first,first+1,last,last+1,due,due+1]
        if hi is not None:
            points += [hi-1,hi]
        for start,at,route,scan in product(points,points,['outer','short','unknown'],['gap','full']):
            # 原 10D 的 full + 空登记本已排除及时实启。这里显式给同题查空证，
            # 不把删点仍保留同次线索、却没有此证的新题交给该局部函数。
            s = incoming|dict(start=start,arrival=at,route=route,scan=scan,
                              empty=start is None and scan=='full')
            answer = evidence(i,s,q)
            row = dict(zip(d['KEY'],key))
            row.update(key=key,eligible=True,receipt_ms=s['receipt'],free_ms=s['free'],goal_ms=lo,
                       latest_ms=last,deadline_ms=due,start_ms=start,route=route,scan=scan,refs={})
            why = d['result_reason'](row,at)
            issue = answer['issue'] or {}
            assert why==issue.get('result')
            tally[i] = tally.get(i,0)+1
            outside = start is not None and (start<lo or hi is not None and start>=hi)
            if outside:
                row['start_conflict'] = 'OUTSIDE_TASK'
            if why:
                row['refs']['result_conflict'] = dict(reason=why,raw_ms=at)
            assert issue.get('action')==row.get('start_conflict')
            row['arrival_ms'] = None if why else at
            row['on_time'] = None if why or at is None else at<=due
            # 从独立的任务归属与 10D 选择顺序取得前置，不能回填本片结论。
            stamp = d['attributed_start'](row)
            if stamp is not None and first<=stamp<=last and route!='short':
                row['adopt'] = True if route=='outer' else None
            else:
                row['adopt'] = False if scan=='full' else None
            assert answer['row'][1]=={True:'Y',False:'N',None:'U'}[row['adopt']]
            expected = {('Y' if x else 'N')+('Y' if y else 'N')
                        for x,y in d['completion_options'](row)}
            assert expected==set(answer['choices']) and (not expected)==answer['blocked']
    return tally


def masking_drill(facts):
    # 题面独算：b、c、d、e 分别压线或晚 1，g 两种启动，e 两种首达。
    edges = dict(b=1518000,c=1758000,d=1518000,e=1518000,g=1518000)
    baseline = sample(facts)
    rows,total = {},0
    for mask in product((0,1),repeat=4):
        lost = ''.join(i for i,b in zip('bcde',mask) if b)
        edits = {i:dict(start=None) for i in lost}
        partial = sample(facts,edits)
        assert all(partial['rows'][i][1]=='U' for i in lost)
        expected = set()
        for bits in product((0,1),repeat=len(lost)+2):
            late = dict(zip(lost+'g',bits[:-1]))
            adopted = {i for i in 'bcdeg' if not late.get(i,0)}
            other = set(IDS)-adopted
            reached = set('bdf' if bits[-1] else 'bdef')
            diff = (str(Fraction(len(reached&adopted),len(adopted))
                    -Fraction(len(reached&other),len(other))) if adopted else None)
            states = ''.join(('Y' if i in adopted else 'N')+('Y' if i in reached else 'N')
                             for i in IDS)
            expected.add((states,diff))
            reveal = {i:dict(start=edges[i]+d,route='outer',scan='full') for i,d in late.items()}
            reveal.setdefault('e',{})['arrival'] = 1560000+bits[-1]
            resolved = sample(facts,reveal)
            assert resolved['rates'][3]==diff and len(resolved['trials'])==1
            assert ''.join(resolved['trials'][0]['pairs'].values())==states
        actual = {(''.join(t['pairs'][i] for i in IDS),t['delta']) for t in partial['trials']}
        assert actual==expected and len(actual)==len(partial['trials'])==4*2**len(lost)
        valid = [Fraction(d) for _,d in actual if d is not None]
        assert partial['bounds']==[[d.numerator,d.denominator] for d in (min(valid),max(valid))]
        assert partial['undefined']==len(actual)-len(valid)
        rows[lost or '-'] = dict(count=len(actual),rates=partial['rates'],bounds=partial['bounds'],
                                undefined=partial['undefined'])
        assert sample(facts)==baseline
        total+=len(actual)
    assert len(rows)==16 and total==324
    assert rows['c']['bounds']==[[-1,10],[3,4]]
    assert rows['d']['bounds']==[[-5,12],[5,12]]
    assert rows['bcde']['bounds']==[[-4,5],[4,5]] and rows['bcde']['undefined']==2
    return dict(total=total,inputs=rows)


def narrow_drill(facts):
    # 缩到可逐毫秒穷举的 e 变体。用真实可列的时刻造证，不调用候选筛选式。
    h = 1500000
    count = blocked = 0
    for last,start,point,route,scan,started,cert in product(
            (h,h+1),[None,h,h+1,h+2,h+3],[None,h,h+1,h+2,h+3],
            ('outer','short','unknown'),('full','gap'),(False,True),('none','empty','never')):
        # 先隔离实到早于已知实启的点。没有该次时点时，令本身允许未启动。
        first = None if point is not None and start is not None and point<start else point
        times = [start] if start is not None else list(range(h,h+4))
        if start is None and not started:
            times.append(None)
        paths = ('outer','short') if route=='unknown' else [route]
        other = [None] if scan=='full' else [None,*range(h,last+1)]
        # 若缺到场，h+3 既可作首次迟达，也可代表没有按期到场。
        ends = [first] if first is not None else [h,h+1,h+2,h+3]
        allowed = set()
        for time,path,extra,end in product(times,paths,other,ends):
            starts = [u for u in (time,extra) if u is not None]
            if len(starts)!=len(set(starts)) or any(u>end for u in starts):
                continue
            yes = extra is not None or time is not None and time<=last and path=='outer'
            if scan=='full' and (cert=='never' and starts or cert=='empty' and yes):
                continue
            allowed.add(('Y' if yes else 'N')+('Y' if end<=h+2 else 'N'))
        edits = dict(start=start,arrival=point,route=route,scan=scan,started=started,
                     never=cert=='never',empty=cert=='empty',deadline=h+2,travel=h+2-last)
        z = sample(facts,{'e':edits},omit='abcdfg')
        assert {pair['pairs']['e'] for pair in z['trials']}==allowed,(edits,allowed,z)
        assert len(allowed)==z['undefined']
        assert z['stop_bounds']==(not allowed)
        if not allowed:
            assert z['issues']['e']['action']=='START_CONFLICT'
            assert z['rows']['e'][1]=='U'
            blocked+=1
        count+=1
    return dict(checked=count,conflicts=blocked)


def run():
    if not __debug__:
        raise RuntimeError('运行时保留课堂断言')
    data = exercise()
    case = ferry(data)
    case['masked'] = masking_drill(ingest(data))
    case['narrow'] = narrow_drill(ingest(data))
    case.update(reference=cross_reference(ingest(data)),D05=result_drill(ingest(data)),c_test=c_test(ingest(data)),scout=scout_checks())
    return json.loads(json.dumps(dict(F=case,E=economy(data),W=wave(data),
                                      replay=replay(data))))


if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True,separators=(',',':')))
