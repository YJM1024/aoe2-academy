"""T105 离线题 1、3、4。只复算教学条件，独立于各上游复算器。"""
import csv
import hashlib
import itertools
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATCH = next(p for p in HERE.parents if (p/'11/0002/input.json').is_file())
ROUND = BATCH/'11/0002'
if not __debug__:
    raise RuntimeError("请用 python3 -B field.py，保留断言")


def read(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, path
    return data.decode('utf-8')


def package(path, filename, digest):
    index = json.loads(read(path/filename, digest))

    def load(name):
        text = read(path/'out'/name, index['files'][name])
        if name.endswith('.csv'):
            return list(csv.DictReader(text.splitlines()))
        return json.loads(text)

    return index, load


ten, study = package(BATCH/'10/0001', 'sealed.json',
    '661a411d256cf638a7813fd0593f8a77b721491083f6ebac97ec03f6e36a292c')
twelve, wiki = package(BATCH/'12/0002', 'sealed.json',
    '9aeb99a7574d820b99b5e9c427917f00ed1397938d6222830e3d9911f1029227')
c6, catalog = package(ROUND/'C6', 'manifest.json',
    '80934ffc9eea6230b7be4701c1bf5d180217b9177a411311b17576c50bcecf19')
assert c6['inputs'] == json.loads((ROUND/'input.json').read_text())
for stage, digest in (
        ('A3', '246133da619e16ffc95c370e996b87491fecd725a273f9c64721a7f5961581b9'),
        ('B4', 'ea696757a0f75354b3fb2ad8838ad08288ac951c267a3de5b3a512c443a8b8d2')):
    previous, _ = package(ROUND/stage, 'manifest.json', digest)
    assert (previous['inputs'] | {'attempt':'0002'}) == c6['inputs'] and previous['files'].items() <= c6['files'].items()
for name, digest in c6['files'].items():
    read(HERE/name, digest)
for stage, seal in [('10', ten), ('12', twelve)]:
    assert c6['inputs']['upstream'][stage]['digest'] == seal['digest']
exercise = read(BATCH/'source/docs/domain/KNOWLEDGE-V2.md',
    '503a865de8e39f3922f10168dfeb358b02299e9209b86f7032b044811e4d5b0f')
brief = read(ROUND/'independent-needs.md',
    '9addde95f1fcb2fda37a30ece6d5c05c4b60c5b0becabfcfa1f2f932926bf194')
case = read(BATCH/'source/docs/architecture/ai-review/evidence.md',
    '15c4daa24c6cf376c3b44657a10f6bc75fa0e2c1b8961622f5e4b90c3c1e9f81')
assert all('| '+key+' |' in brief for key in ['P01','P03','C01','R02'])
assert '25:10 玩家一的侦察单位' in case and '25:12 该信息送达' in case
assert '20:22–20:26' in exercise and '12:40 到 12:56' in exercise
features = {row['键']: row for row in catalog('features.csv')}
active = {r['地址']: r['可选供给'].split() for r in catalog('activation.csv')}
dims = {r['主产物']: r for r in catalog('dimensions.csv')}
for node, keys in {
    'X01.b':'k3.visible', 'X03.a':'k3.margin k3.branch', 'X04.c':'k2.terrain k3.admissible',
    'X07.a':'k4.adoption k4.presence', 'X08.a':'k2.production k2.funding k2.orders',
    'X08.b':'k3.benefit', 'X08.c':'k3.selection k3.risk', 'X09.a':'k3.replies', 'X10.a':'k3.window',
    'X10.b':'k3.netflow k6.sequence', 'X11.b':'k6.convert', 'X16.a':'k0.cash',
    'X17.b':'k3.deviation', 'X22.c':'k4.contrast k4.limits'
}.items():
    for k in keys.split():
        assert k in active[node] and node in features[k]['专业入口'].split(), (node,k)
        d = dims[k]
        assert (d['维度'], d['策略'], d['方法']) == ('q.'+k, 's.'+k, 'm.'+k)
print('锁定 10/0001、12/0002、11/A3、B4、C6，同版输入与示例绑定已核。仅教学。游戏时间默认毫秒。')
params = study('scenarios.json')
fx = wiki('fixture.json')
vec = wiki('vectors.json')
assert params['kind'] == fx['kind'] == 'synthetic-design-only'
m = fx['match']
rules = fx['rules']
assert rules['party'] == 4 and rules['motion'] == 'same_speed_clear_outer'
assert rules['rounding'] == 'ceil_ms' and rules['endpoint'] == 'inclusive'
assert rules['short_only_if_clear'] and m['build'] == 'G1'
D = m['deadline_ms']


def trip(build, road='outer', allowed=True, clear=True):
    if not allowed or build not in fx['layouts'] or not clear:
        return None
    units = fx['layouts'][build][road+'_u']
    speed = rules['speed_u_per_s']
    return (units*1000 + speed-1)//speed + rules['preparation_ms']


def verdict(lo, hi, strict=False):
    assert lo <= hi
    if lo > 0 or (lo == 0 and not strict):
        return '及时'
    return '超期' if hi < 0 or (hi == 0 and strict) else '跨界'


for v in fx['vectors']:
    travel = trip(v['build'])
    latest = D - travel
    result = (travel, latest, latest-v['ready_ms'])
    assert result == (v['outer_ms'], v['latest_ms'], v['margin_ms'])
    print('F1',v['build'], '首次可动', v['ready_ms'], '耗时/最晚/余量', result)
assert trip(None) is trip('G1','short',clear=False) is trip('G2',allowed=False) is None
assert trip('G1','short') == 18000
assert verdict(0,0) == '及时' and verdict(0,0,True) == '超期'
assert verdict(-1000,3000) == '跨界'
print('F1 边界 闭点0及时，严格0超期，[-1000,3000]跨界。缺构建/未保通近路/撤权G2均无确定行程。')

# 研究入口与每窗回执分别重算，不以 opportunities.csv 的采用或到达字段选样。
sources = study('intake.csv')
roots = defaultdict(set)
for r in sources:
    roots[r['source_key']].add(tuple(r[x] for x in
        ['context','build','goal','ready_offset_s','travel_s']))
assert all(len(values) == 1 for values in roots.values())
included = set()
for key, values in roots.items():
    _,build,goal,offset,cost = next(iter(values))
    if build == 'G1' and goal == 'yes' and int(offset)+int(cost) <= 0:
        included.add('FG-'+key.split('/')[1])
signals = study('signals.csv')
assert (len(sources),len(roots),len(included),len(signals)) == (10,9,6,7)
assert included == {s['match'] for s in signals}
assert len({(r['match'],r['actor'],r['slot'],r['source'],r['window']) for r in signals}) == 7


def wid(r):
    return r['match']+'/'+{'1':'A','2':'B'}[r['window']]


def observed(r, extra=0):
    ms = lambda field: 1000*int(r[field]) if r[field] else None
    assert r['slot']=='1' and r['actor']=='U'
    receipt, free = ms('receipt'), ms('free')
    ready = None if None in (receipt,free) else max(receipt,free)
    due, start, arrival = ms('deadline'),ms('start'),ms('arrival')
    travel = ms('travel') if r['travel']=='42' else None
    latest = None if None in (due,travel,extra) else due-travel-extra
    margin = None if None in (ready,latest) else latest-ready
    offset = None if None in (arrival,due) else arrival-due
    if margin is None or r['path']!='open':
        return dict(ready=ready,latest=latest,margin=margin,eligible=None,
                    start=start,choice='unknown',offset=offset)
    # full 只保证及时窗已穷尽。时刻在窗内但所走路线未核，不能由覆盖代替路线。
    path_code = r.get('route')
    covered = r.get('order_covered')=='full'
    if start is not None and start<ready:
        adopted='unknown'
    elif start is not None and start<=latest and path_code=='outer':
        adopted='yes'
    elif covered and (start is None or start>latest or path_code=='short'):
        adopted='no'
    else:
        adopted='unknown'
    return dict(ready=ready, latest=latest, margin=margin, eligible=margin>=0,
                start=start, choice=adopted if margin>=0 else 'out',
                offset=offset)


def pair(items):
    known = [x for x in items if x is not None]
    return sum(known),len(known)


def summary(records):
    games = defaultdict(list)
    results = {True:[],False:[]}
    votes, outcomes = [], []
    for key, r in records.items():
        if r['eligible'] is None:
            games[key.split('/')[0]].append(None) # 资格待核不进已判机会，但妨碍全局判否
            continue
        if r['eligible'] is False:
            continue
        choice = {'unknown':None,'yes':True,'no':False}[r['choice']]
        ok = None if r['offset'] is None else r['offset']<=0
        games[key.split('/')[0]].append(choice)
        votes.append(choice)
        outcomes.append(ok)
        if choice is not None:
            results[choice].append(ok)
    presence = [True if any(g) else None if None in g else False for g in games.values()]
    return pair(votes),pair(presence),pair(outcomes),pair(results[True]),pair(results[False])


actual = {wid(r): observed(r) for r in signals}
expected = study('opportunities.csv')
assert expected == wiki('opportunities.csv') and len(actual)==len(expected)
print('F2 原件/独立局/合格局/机会 10/9/6/7。末列为实到减目标，正为晚。')
for r, ref in zip(signals, expected):
    key, item = wid(r),actual[wid(r)]
    assert key == ref['match']+'/'+ref['opportunity'] and ref['build']=='G1'
    assert item['ready']-int(r['deadline'])*1000 == int(ref['ready_rel_s'])*1000
    assert int(r['travel']) == int(ref['outer_s'])
    assert item['choice'] == ref['adopt']
    assert item['offset'] == (1000*int(ref['arrive_rel_s']) if ref['arrive_rel_s'] else None)
    print(key, *(item[x] for x in ('ready','latest','margin','start','choice','offset')))
assert summary(actual) == ((4,6),(3,5),(3,6),(2,3),(1,2))
print('F2 采用/出现/按期/采用且可判按期/未采用且可判按期',summary(actual))
assert actual['FG-02/B']['choice']=='yes' and actual['FG-02/B']['offset']==3000
assert actual['FG-05/A']['choice']=='no' and actual['FG-05/A']['offset']==-2000
gaps = []
for delta,guess in itertools.product((1000,0),('yes','no')):
    filled = dict(actual)
    filled['FG-04/A'] = dict(filled['FG-04/A'],offset=delta)
    filled['FG-06/A'] = dict(filled['FG-06/A'],choice=guess)
    _,_,_,yes,no = summary(filled)
    gaps.append(Fraction(*yes)-Fraction(*no))
assert (min(gaps),max(gaps)) == (Fraction(-1,10),Fraction(5,12))
print('F2 四种缺值补全的按期率差',*(str(x) for x in gaps))

# 同局多窗。按独立窗口的原始状态推导应判分母。
for x,y in itertools.product(('yes','no','unknown','pending','out'),repeat=2):
    mixed={}
    for label,code in zip(('A','B'),(x,y)):
        mixed['M/'+label]=dict(eligible={'out':False,'pending':None}.get(code,True),
                               choice='unknown' if code=='pending' else code,offset=0)
    rate,pres=summary(mixed)[:2]
    n=[x,y].count('yes')
    assert rate==(n,n+[x,y].count('no'))
    expected=(1,1) if n else (0,1) if {x,y}<={'out','no'} and 'no' in (x,y) else (0,0)
    assert pres==expected,(x,y,pres)
for ia,ib in ((1,2),(2,1)):
    for missing in ('receipt','free','travel','path'):
        trial=dict(actual)
        trial[wid(signals[ia])]=observed(dict(signals[ia],route='short'))
        trial[wid(signals[ib])]=observed(dict(signals[ib],**{missing:''}))
        assert summary(trial)[:2]==((2,5),(2,4))
        trial[wid(signals[ib])]=observed(dict(signals[ib],receipt='2000'))
        assert summary(trial)[:2]==((2,5),(2,5))
print('F2 两窗25组与换位缺证。改走近路＋另一窗资格待核 2/5、2/4，改为确证出组 2/5、2/5。')

for path in ('unknown','',None,'other','outer','short'):
    for covered in ('full','gap'):
        rec=observed(dict(signals[3],route=path,order_covered=covered))
        trial=dict(actual)
        trial['FG-03/A']=rec
        want=((4,6),(3,5)) if path=='outer' else ((3,6),(2,5)) if path=='short' and covered=='full' else ((3,5),(2,4))
        assert summary(trial)[:2]==want
print('F2 FG-03/A 等时实启，路径待核与完整覆盖并存仍未判 3/5、2/4。明确改走近路且覆盖完整才判否 3/6、2/5。')

a = actual['FG-01/A']
assert (a['ready'],a['start'],D+a['offset']) == (m['ready_ms'],m['started_ms'],m['arrived_ms'])
assert params['ferry']['observed'] == [a['start'],m['breach_ms'],m['arrived_ms']]
assert a['ready'] < m['closed_ms'] < m['confirmed_ms'] < a['start']
anchors = a['latest']-a['start'], -a['offset'], m['breach_ms']-m['arrived_ms']
assert anchors == (-22000,-22000,-12000)
print('F3 原实启/实到',a['start'],m['arrived_ms'],'实启预计/实到/相对破口余量',*anchors)
assert params['ferry']['D']==D and params['ferry']['route']==trip('G1')
for (ready,start), branch in zip(params['ferry']['branches'], fx['branches']):
    assert (ready,start)==(branch['ready_ms'],branch['start_ms'])
    assert start>=ready
    initial, projected = D-ready-trip('G1'), D-start-trip('G1')
    assert (initial,projected,initial>=0)==(branch['initial_slack_ms'],branch['projected_margin_ms'],branch['eligible'])
    fork = dict(actual)
    # 只作资格敏感性分析，未据推演写入实到或补造结局。
    fork['FG-01/A'] = dict(a,eligible=initial>=0,choice='no' if projected<0 else 'yes',offset=None)
    freq, presence = summary(fork)[:2]
    assert freq==(branch['known_adoptions'],branch['known_choices'])
    assert presence==((3,5) if initial>=0 else (3,4))
    print('F3 推演 可动/拟启/初始余量/预计余量/预计到达/采用/出现',ready,start,initial,projected,start+trip('G1'),freq,presence)
assert len(fx['branches'])==len(params['ferry']['branches'])==2
assert D-a['ready']-trip('G2')==-2000
only_late = observed(dict(signals[0],receipt='1522',arrival=''))
assert only_late['margin']==-4000 and only_late['start']==1540000 and not only_late['eligible']
print('F3 另只推迟收报，保留原启动值作假设，初始/拟启余量',only_late['margin'],only_late['latest']-only_late['start'])
assert observed(dict(signals[0],order_covered='gap'))['choice']=='unknown'
assert observed(dict(signals[1],order_covered='gap'))['choice']=='yes'  # 仍有直接及时实启证据
assert observed(dict(signals[1],start='1504'))['choice']=='unknown'
for missing in ('receipt','free','travel','path'):
    record = observed(dict(signals[2],**{missing:''}))
    assert record['eligible'] is None and record['choice']=='unknown' and record['offset']==3000
print('F3 单缺收报、释放、行程或通行，资格待核，实到仍晚3000。')
for patch, expected_choice, rate in [
        ({'order_covered':'gap'},'yes',(4,6)),
        ({'order_covered':'gap','start':''},'unknown',(3,5)),
        ({'order_covered':'gap','start':'1759'},'unknown',(3,5)),
        ({'start':'1759'},'no',(3,6))]:
    witness = 'FG-02/B'
    local = {**actual,witness:observed(dict(signals[2], **patch))}
    full = {wid(r):observed(dict(r,**patch) if wid(r)==witness else r) for r in signals}
    assert local==full and summary(full)[0]==rate
    assert full[witness]['choice']==expected_choice and full[witness]['offset']==3000
    print('F3',witness,patch,expected_choice,rate,'实到仍晚3000，逐窗局部等于全量')

# 例外索引由本题指定组合决定。局部复核按被命中的窗口替换，再与全表重读逐字段比较。
selector = ('G1','outer','FG-01/A')
for penalty, oracle in zip(vec['extra']['penalty_ms'],vec['extra']['expected']):
    replacement = {wid(r): observed(r,penalty) for r in signals if ('G1','outer',wid(r)) == selector}
    local = {**actual,**replacement}
    full = {wid(r):observed(r,penalty if wid(r)=='FG-01/A' else 0) for r in signals}
    assert local==full and len(replacement)==1
    freq,presence = summary(local)[:2]
    assert [local['FG-01/A']['margin'],*freq,*presence] == oracle
    changed = [k for k in actual if actual[k]!=full[k]]
    print('F4 例外附加/新余量/采用/出现/值变键/局部等全量',penalty,oracle[0],freq,presence,changed,local==full)
assert summary(actual)[:2]==((4,6),(3,5)) and actual=={wid(r):observed(r) for r in signals}

# 撤单条、撤母件、仅恢复一块长度证据、整组重新获准。只验取值资格，不模拟授权系统。
for name,permit,oracle in zip(
        ['原','撤G2外','撤母件','只补G1长度','单独补齐G1外'],
        [(1,1,1,1),(1,1,0,1),(0,0,0,0),(0,0,0,0),(1,0,0,0)],vec['rights']['expected']):
    values = [trip(*key.split('.'),allowed=ok) for key,ok in zip(vec['rights']['fields'],permit)]
    assert values==oracle
    print('F4 条件行程',name,values)


def probe_detail(budget, duration, branches, reserve, fallback):
    # F5 单位为毫秒。两个分组分别为区分性有效信号、未获有效信号。
    known_time=type(duration) is int and duration>=0 and type(budget) is int
    slack=budget-duration if known_time else None
    known_cost=type(reserve) is int
    known_exit=type(fallback) is bool
    mapped=(isinstance(branches,(tuple,list)) and len(branches)==2 and
            all(type(item) is str and item in ('外','短','守') for item in branches))
    diff=branches[0]!=branches[1] if mapped else None
    deny=[name for name,blocked in [('超期',known_time and slack<0),
          ('超预算',known_cost and reserve<0),('无退路',fallback is False)] if blocked]
    need=[name for name,verified in [('时限',known_time),('成本',known_cost),
          ('退路',known_exit),('改判',mapped)] if not verified]
    status='排除' if deny else '不查' if diff is False else '待核' if need else '候选'
    # X04.d：题设另有两项已过各自底线，查法不替代这些方案。
    candidates=['立即','低承诺']+(['补侦'] if status=='候选' else [])
    return dict(slack=slack,hard=deny,gaps=need,
                summary=('时间待核' if not known_time else '及时' if slack>=0 else '超期',status),
                available=candidates,pending=['补侦'] if status=='待核' else [],unique=False)


def probe(budget, duration, branches, reserve, fallback):
    answer=probe_detail(budget,duration,branches,reserve,fallback)
    reasons=answer['hard']
    return answer['slack'],'、'.join(reasons) if reasons else answer['summary'][1]


for query,answer in [
    ((4000,('短','外'),0,True),(2000,'候选')),
    ((7000,('短','外'),0,True),(-1000,'超期')),
    ((4000,('外','外'),0,True),(2000,'不查')),
    ((4000,('外',None),0,True),(2000,'待核')),
    ((4000,(None,None),0,True),(2000,'待核')),
    ((4000,(),0,True),(2000,'待核')),
    ((4000,('短','外'),None,False),(2000,'无退路')),
    ((4000,('外','短'),-1,False),(2000,'超预算、无退路')),
    ((4000,('外','短'),-1,None),(2000,'超预算')),
    ((None,('外','短'),-1,None),(None,'超预算')),
    ((None,('短','外'),0,True),(None,'待核')),
    ((7000,('外',None),-1,False),(-1000,'超期、超预算、无退路'))]:
    val=probe(a['margin'],*query)
    assert val==answer
    view=probe_detail(a['margin'],*query)
    print('F5 补侦',query,val,view['summary'],'缺',view['gaps'],'保留',view['available'])


# 单独使用已锁定的 C6 判据交叉验证，不靠两条实现彼此相同来判通过。
import runpy
sc=runpy.run_path(str(HERE/'probe.py'))
def cross_scout():
    routes=[(('外','外'),False),(('外','短'),True),(('短','外'),True),(('短','守'),True),
            (('外',None),None),((None,None),None),((),None),(None,None),(('未知','守'),None),
            (('外','短','守'),None),(('外',),None),((False,'守'),None)]
    timings=[(0,6000),(4000,2000),(6000,0),(7000,-1000),(None,None),
             (True,None),(4000.0,None),([],None),(-1,None)]
    costs=[(0,'足'),(-1,'超'),(None,'缺'),(False,'缺'),(0.0,'缺'),({},'缺'),(float('nan'),'缺')]
    exits=[(True,'有'),(False,'无'),(None,'缺'),(1,'缺'),('yes','缺')]
    n=0
    for (bs,ch),(tt,gap),(money,room),(fb,exit_state) in itertools.product(routes,timings,costs,exits):
        n+=1
        d=probe_detail(6000,tt,bs,money,fb)
        deny=set()
        if gap==-1000:deny.add('超期')
        if room=='超':deny.add('超预算')
        if exit_state=='无':deny.add('无退路')
        holes={k for k,m in (('时限',gap is None),('改判',ch is None),
                             ('成本',room=='缺'),('退路',exit_state=='缺')) if m}
        target='排除' if deny else {False:'不查',True:'待核' if holes else '候选',None:'待核'}[ch]
        assert d['slack']==gap and set(d['hard'])==deny and set(d['gaps'])==holes
        assert d['summary'][1]==target and d['available'][:2]==['立即','低承诺']
        assert ('补侦' in d['available'])==(target=='候选') and bool(d['pending'])==(target=='待核')
        assert sc['changed'](bs) is ch
        # C 的 16 秒题与渡口为不同题。此处只对照同一余量下的判断，整数秒显式换算。
        c=sc['scout'](None if gap is None else gap//1000,ch,money,fb)
        if c['slack'] is not None:c['slack']*=1000
        assert c==d
    print('F5 X03.d → X04.d 跨段对照',n,'组。逐验硬否决、缺口、时差、改判、可用方案及待核项。')


cross_scout()
remaining = (56-40)*1000
assert [remaining-t-2000 for t in [12000,15000]]==[2000,-1000]
assert [776000-received-2000 for received in [772000,775000]]==[2000,-1000]
print('F5 独立16秒题 查12/15再下令2，余2000/-1000。免重复核查，回报772000/775000，余2000/-1000。')
# 玩家 P01。早于封锁才保安全，封锁未知不据此宣布已断。
exit_bounds = [None if block is None else block-9000 for block in (11000,7000,None)]
assert exit_bounds==[2000,-2000,None]
print('P01 最早封锁减最迟过口',exit_bounds,'仅首项可保证先过。')

# 按端点切片，不假定输入段已去重。缺轨的零下界不能解释为确认没有并行。
def measured(A, B, common):
    left,right = common
    endpoints = sorted({left,right} | {n for x,y in A+B for n in (x,y) if left<n<right})
    amounts = [0,0,0]
    for i,j in zip(endpoints,endpoints[1:]):
        first,second = [any(x<=i<j<=y for x,y in spans) for spans in [A,B]]
        for n,yes in enumerate((first,second,first and second)):
            amounts[n] += 1000*(j-i)*int(yes)
    return amounts


def facility(spans, complete=True, loss=False, takeover=False, extra=None, funded=None):
    overlap = spans[2]
    if overlap>0:
        return '支持新增产出' if extra is not None and extra>0 and funded else '已证并行'
    if not complete:
        return '待核'
    return '补位' if loss and takeover else '无重叠'


act = params['activity']
regular = measured(act['a'],act['b'],act['common'])
replace = measured(act['a'],act['replacement'],act['common'])
assert regular==[40000,25000,10000] and replace==[40000,10000,0]
assert measured(act['a']*2,act['b'],act['common'])==regular
cases = [facility(regular),facility(regular,extra=1,funded=True),
         facility(replace),facility(replace,loss=True,takeover=True),facility(replace,complete=False)]
assert cases==['已证并行','支持新增产出','无重叠','补位','待核']
print('E1 两设施各忙及交长',regular,replace,cases)
obs = vec['observed']['times']
spans = [obs[1]-obs[0],obs[2]-obs[1],obs[5]-obs[3],obs[5]-obs[4]]
assert spans==vec['observed']['expected']
print('E1 已存摘要的相邻锚点差',spans,'不补连续进度')

# 同池先看已经生效的收支，所有数字仅为本组输入。
wood = vec['wood']
initial,debit,refund,carried,sent,received = wood['events']
net = initial-debit+refund
payer = net-sent
possible = [initial-debit-sent,payer]
result = [net,payer,received,sent-received,payer+received,possible]
assert result==wood['expected'] and min(possible)<100<=max(possible)
print('E2 退款后/转出后/到账/损耗/合计/退款未知界',result,'不加携带',carried)
def fund(balance, lock, posted, need):
    return balance-lock+posted-need


funding = [fund(80,20,0,80),fund(80,20,30,80),fund(80,0,0,80)]
assert funding==[-20,10,0]
print('E2 同池80、预留20，携带30未交/交存/原80已净扣且未交，追加80后余量',funding)
tech = vec['tech']
A,B,C = [s*1000 for s in tech['work_s']]
for prior,oracle in zip([False,True],tech['expected']):
    remaining = 0 if prior else A
    start_index = int(prior)
    vals = [remaining+max(B,C),remaining+B+C,sum(tech['food'][start_index:]),sum(tech['gold'][start_index:])]
    assert vals == [oracle[0]*1000,oracle[1]*1000,*oracle[2:]]
    print('E2 A已完成',prior,'双槽/单槽/食/金',vals)
assert A+max(B,C)<=45000<A+B+C
assert tech['D'][2]-sum(tech['gold'])==40

# 固定阶梯账和截账时刻，缺行同显式未知。各点为累计净存量，缺点的符号不受相邻点约束。
steps = (0,10000,20000,30000)
curve = list(zip(steps,[-60,10,-5,20]))
NEVER, CLEAN = '期内无', '始终非负'


def ledger(trace, deadline=30000):
    assert deadline in steps
    cells = {str(t):None for t in steps}
    seen = set()
    for t,v in trace:
        assert t in steps and t not in seen
        seen.add(t)
        cells[str(t)] = v
    return dict(cells, deadline=deadline)


def possibilities(values):
    # 保存离散候选，而非把两个端点之间的所有时刻都当成可能。
    result = sorted(values, key=lambda v: (isinstance(v,str), v))
    return result[0] if len(result)==1 else tuple(result)


def first_payback(read):
    # 仍未发生首次回收的两类前缀：从未为负，或已入负且一直未回到非负。
    clean, under = True, False
    possible = set()
    deadline = read('deadline')
    for t in steps:
        if t>deadline or not (clean or under):
            break
        value = read(str(t))
        if under and (value is None or value>=0):
            possible.add(t)
        under = (clean or under) and (value is None or value<0)
        clean = clean and (value is None or value>=0)
    if clean:
        possible.add(CLEAN)
    if under:
        possible.add(NEVER)
    return possibilities(possible)


def sustained_payback(read):
    # 从末端倒查最后一个可能的负点，至首个确定负点为止。
    possible = set()
    following = NEVER
    deadline = read('deadline')
    for t in reversed(steps):
        if t>deadline:
            continue
        value = read(str(t))
        if value is None or value<0:
            possible.add(following)
        if value is not None and value<0:
            break
        following = t
    else:
        possible.add(CLEAN)
    return possibilities(possible)


def payback(trace, deadline=30000):
    read = ledger(trace, deadline).__getitem__
    return first_payback(read), sustained_payback(read)


for sample, due, want in [
        (curve,30000,(10000,30000)), (curve,20000,(10000,NEVER)),
        (curve[:-1],30000,(10000,(30000,NEVER))),
        (curve[:1]+curve[2:],30000,((10000,30000),30000)),
        (curve[:2]+curve[3:],30000,(10000,(10000,30000))),
        (curve[:1]+curve[3:],30000,((10000,20000,30000),(10000,20000,30000))),
        (curve[1:],30000,((10000,30000),30000)),
        ([(0,-60),(10000,None),(20000,-5),(30000,-1)],30000,((10000,NEVER),NEVER)),
        ([(0,0),(10000,-1),(20000,0)],20000,(20000,20000)),
        ([(0,0),(10000,1)],10000,(CLEAN,CLEAN))]:
    result = payback(sample,due)
    assert result==want
    print('E3 期限',due,'账',sample,'首次、持续各自可能值',result)


def check_payback():
    # 独立判据：逐个补全缺点的正负类，再在完整账中找首个跨越和首个全非负后缀。
    traces = completions = 0
    for n,due in enumerate(steps,1):
        for values in itertools.product((-1,0,1,None), repeat=n):
            firsts, stable = set(), set()
            for fill in itertools.product((-1,0),repeat=values.count(None)):
                guesses = iter(fill)
                whole = [v if v is not None else next(guesses) for v in values]
                completions += 1
                if min(whole)>=0:
                    firsts.add(CLEAN)
                    stable.add(CLEAN)
                    continue
                firsts.add(next((steps[i] for i in range(1,n) if whole[i-1]<0<=whole[i]),NEVER))
                stable.add(next((steps[i] for i in range(n) if min(whole[i:])>=0),NEVER))
            actual_pair = payback(zip(steps, values),due)
            for result, expected_set in zip(actual_pair,(firsts,stable)):
                assert (set(result) if isinstance(result,tuple) else {result})==expected_set
                assert isinstance(result,tuple)==(len(expected_set)>1)
            traces += 1
    assert (traces,completions)==(340,780)
    print('E3 逐点负/零/正/缺',traces,'账，逐个补全',completions,'次，两项分别与枚举一致')


check_payback()


def response(matrix, limit=12):
    assert len(set(len(v) for v in matrix.values()))==1
    if limit is None or any(not row or None in row for row in matrix.values()):
        return None, None  # 共同终点评价资料不足，不能以零补账，也不缩小比较集。
    best = [max(x) for x in zip(*matrix.values())]
    scored = {}
    for key,values in matrix.items():
        loss = max(-x for x in values)  # 维持为每景的零基线
        regret = max(b-x for b,x in zip(best,values))
        scored[key] = (loss,max(0,loss),regret)
    allowed = [k for k,(delta,down,regret) in scored.items() if down<=limit]
    floor = min((scored[k][2] for k in allowed),default=None)
    return scored,[k for k in allowed if scored[k][2]==floor]


base = {'立即':[curve[-1][1],-20], '分段':[6,-10], '维持':[0,0]}
quiet = response({k:v[:1] for k,v in base.items()})
stress = response(base)
assert quiet[1]==['立即'] and stress[1]==['分段']
assert stress[0]=={'立即':(20,20,20),'分段':(10,10,14),'维持':(0,0,20)}
assert response(base,9)[1]==['维持']
print('E3 仅保持/加入改兵，按案给最坏有符号差、下行、后悔及合格首选',quiet,stress)
print('E3 只将下行限额12改9',response(base,9)[1])
# 两阶段追投的追加条件，以未追加时可保留的分段结果为对照。
def second_commit(signal):
    # 已付10，续投的额外净变动取决于此时可知的分支，最晚追加时仍未知则守住硬底线。
    change = {'保持':16,'改兵':-10,None:None}[signal]
    if change is not None and change>0:
        return '续投',-10+change
    return '退出',-10


follow = [second_commit(s) for s in ('保持','改兵',None)]
assert [v for decision,v in follow[:2]]==base['分段'] and follow[2]==('退出',-10)
print('E3 分段到追加点，已知保持/改兵/仍未知',follow)
other_paths = {'立即改兵':(-60,-30,-25,-20), '分段保持':(-10,-10,-10,follow[0][1]),
               '分段改兵':(-10,-10,-10,follow[1][1]), '维持':(0,0,0,0)}
for plan, values in other_paths.items():
    print('E3 独立累计账',plan,values,'首次、持续',payback(zip(steps,values)))
assert payback(zip(steps,other_paths['分段保持'])) == (30000,30000)
assert payback(zip(steps,other_paths['立即改兵'])) == (NEVER,NEVER)
assert payback(zip(steps,other_paths['分段改兵'])) == (NEVER,NEVER)
assert payback(zip(steps,other_paths['维持'])) == (CLEAN,CLEAN)
# 独立问题所用参数是本脚本另设的敏感性向量，不是游戏常数。
def fish(known):
    return None if known is None else min(sum(known),100)-60


delta = [fish(x) for x in [[40]*3,[20],None]]
assert delta == [40,-40,None]
print('P03 同木材预算，海路相对陆地可交食，三群/残鱼/未探明',*delta)
def queue(available):
    return '待核' if available is None else '核操作' if available>=50 else '先查采集'


labels = [queue(x) for x in (50,40,None)]
assert labels==['核操作','先查采集','待核']
print('C01 同一练习要求50，已证可用50/40/未知',labels)
# 尝试组6胜、2负、4局升城前投降；对照5胜3负。每局一个独立观察单位。
trial = ['胜']*6+['负']*2+['早退']*4
rates = [Fraction(trial.count('胜'),len(x)) for x in [trial,[e for e in trial if e!='早退']]]
assert rates[0] < Fraction(5,8) < rates[1]
print('R02 尝试全纳/错删早退/对照',*(str(x) for x in rates),'5/8')

# 主问题四种交叉替换只为检验独立的时机与净收益判据。
pressure = params['pressure']
def timing(arrive,recover):
    if arrive is None or recover is None or None in arrive or None in recover:
        return None
    a,b = arrive
    lo,hi = recover
    return ((lo-b)*1000,(hi-a)*1000)


def gain(row, distinct=True):
    if row is None or None in row or not distinct:
        return None
    return row[0]-sum(row[1:])


windows = [timing(pressure['arrive'],x) for x in pressure['recover']]
gains = [gain(x) for x in pressure['net']]
assert windows==[(2000,13000),(-8000,3000)] and gains==[25,-5]
assert verdict(0,0,True)=='超期'
assert gain([70,None,15,10]) is gain(pressure['net'][0],False) is None
for bounds,amount in itertools.product(windows,gains):
    print('W1 时间界/严格先于/净增',bounds,verdict(*bounds,strict=True),amount)
print('W1 同刻不算先手，缺成本或未排重则净额未知。')
assert sum(gains)==20 and gains[1]<0
print('W2 另设顺序两轮且完整结转，期初0，第一轮后/第二轮后',gains[0],sum(gains),'第二轮边际',gains[1])
# 只在规定“时间稳有且净正且不侵保底”的演示政策内问是否具备续投资格。
def continue_check(window,extra,reserve,other):
    if ((reserve is not None and reserve<0) or (extra is not None and extra<=0)
            or (window is not None and window[1]<=0) or other is False):
        return '停该线'
    if extra is None or window is None or window[0]<=0 or other is None or reserve is None:
        return '待核'
    return '仅候选'


changes = [continue_check(*v) for v in [
    (windows[0],25,5,True),(windows[0],-5,5,True),(windows[1],25,5,True),
    (windows[0],None,5,True),(windows[0],25,-1,True),(windows[0],25,5,None)]]
assert changes==['仅候选','停该线','待核','待核','停该线','待核']
print('W2 初始/只换净额/只换窗口/去账/破后方底线/缺执行依据',changes)

# 有限题组的实际读取。所有返回项均被请求，常量和公式版本固定，每次只改变一个输入格。
tests = []


def replay(label, formulas, source):
    def calculate(inputs, prior=None, dirty=None):
        values, reads = {}, {}
        if prior:
            values = {k:v for k,v in prior[0].items() if k not in dirty}
            reads = {k:v for k,v in prior[1].items() if k not in dirty}

        def get(key):
            if key in inputs:
                return inputs[key]
            if key not in values:
                reads[key] = set()

                def read(dep):
                    reads[key].add(dep)
                    return get(dep)

                values[key] = formulas[key](read)
            return values[key]

        for k in formulas:
            get(k)
        return values, reads

    def show(reads):
        return ' '.join(k+'←'+','.join(sorted(v)) for k,v in sorted(reads.items()))

    initial = calculate(source)
    print(label,'原实读',show(initial[1]),'原值',initial[0])

    def revise(key, value, expected_dirty, prior=None):
        before, original = prior or (source, initial)
        assert key in before and before[key]!=value
        after = {**before,key:value}
        dirty = {key}
        while True:
            more = {k for k,deps in original[1].items() if deps & dirty} - dirty
            if not more:
                break
            dirty.update(more)
        dirty.remove(key)
        partial = calculate(after,original,dirty)
        assert partial==calculate(after) and dirty==set(expected_dirty.split())
        tests.append(len(formulas))
        print(label,'改',key,value,'重查',sorted(dirty),'变值',
              {k:v for k,v in partial[0].items() if v!=original[0][k]},
              '新实读',show({k:v for k,v in partial[1].items() if v!=original[1][k]}) or '同前',
              '等于全量')
        return after,partial

    return revise


def compare_plans(read):
    index = steps.index(read('deadline'))
    matrix = {'立即':[read('期末'),read('立即改兵')[index]],
              '分段':[read('分段保持')[index],read('分段改兵')[index]],
              '维持':[read('维持')[index]]*2}
    return response(matrix, read('limit'))


def guard(read):
    # 另问：能否从 10 秒起直至本题期末保持不亏？这不等于只按期末损失排序。
    if read('deadline')<read('保底起点'):
        return '未覆盖'
    stable = read('持续')
    answers = {v==CLEAN or (isinstance(v,int) and v<=read('保底起点'))
               for v in (stable if isinstance(stable, tuple) else (stable,))}
    return '待核' if len(answers)>1 else '守住' if True in answers else '失守'


ret = replay('E3', {'首次':first_payback,'持续':sustained_payback,'保底':guard,
                   '期末':lambda r:r(str(r('deadline'))),'排序':compare_plans},
             {**ledger(curve),**other_paths,'limit':12,'保底起点':10000})
no10 = ret('10000',None,'首次')
assert no10[1][0]['首次']==(10000,30000) and no10[1][0]['持续']==30000
assert ret('10000',0,'首次',no10)[1][0]['首次']==10000
no20 = ret('20000',None,'持续 保底')
assert no20[1][0]['保底']=='待核'
assert ret('20000',0,'持续 保底',no20)[1][0]['保底']=='守住'
both = ret('20000',None,'首次 持续 保底',no10)
assert both[1][0]['首次']==both[1][0]['持续']==(10000,20000,30000)
assert ret('10000',-1,'首次 持续 保底',both)[1][0]['首次']==(20000,30000)
no30 = ret('30000',None,'持续 保底 期末 排序')
assert no30[1][0]['排序']==(None,None) and no30[1][0]['保底']=='失守'
assert ret('30000',20,'持续 保底 期末 排序',no30)[1][0]['排序']==stress
short = ret('deadline',20000,'首次 持续 保底 期末 排序')
assert short[1][0]['排序'][1]==['维持'] and short[1][0]['持续']==NEVER
assert ret('30000',None,'',short)[1]==short[1]
assert ret('limit',9,'排序')[1][0]['排序'][1]==['维持']
eco = replay('E1–2', {'交长':lambda r:measured(act['a'],r('work'),act['common'])[2],
                    '支付余量':lambda r:fund(80,20,r('credit'),80),
                    '可立即付':lambda r:r('支付余量')>=0}, {'work':act['b'],'credit':0})
assert eco('credit',30,'支付余量 可立即付')[1][0]['可立即付']
assert eco('work',act['replacement'],'交长')[1][0]['交长']==0
wave = replay('W1–2', {'时间界':lambda r:timing(pressure['arrive'],r('recovery')),
                     '净额':lambda r:gain(r('ledger')),
                     '续压资格':lambda r:continue_check(r('时间界'),r('净额'),r('reserve'),True)},
              {'recovery':pressure['recover'][0],'ledger':pressure['net'][0],'reserve':5})
assert wave('recovery',pressure['recover'][1],'时间界 续压资格')[1][0]['续压资格']=='待核'
assert wave('ledger',pressure['net'][1],'净额 续压资格')[1][0]['续压资格']=='停该线'
assert wave('ledger',None,'净额 续压资格')[1][0]['续压资格']=='待核'
assert wave('recovery',None,'时间界 续压资格')[1][0]['续压资格']=='待核'
assert wave('reserve',None,'续压资格')[1][0]['续压资格']=='待核'
print('E、W 局部对照全量',len(tests),'次，值和实读边相同，共',sum(tests),'个返回项')
