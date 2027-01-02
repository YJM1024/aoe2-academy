"""11D 例五、六，教学输入与指定分项复测。"""
from pathlib import Path
from fractions import Fraction
from itertools import combinations
from collections import namedtuple
import hashlib
import json
import csv

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('请保留断言运行 python3 -B choice.py')
batch = next(p for p in ROOT.parents if (p/'11/0002/input.json').is_file())
manifest = (batch/'11/0002/C6/manifest.json').read_bytes()
assert hashlib.sha256(manifest).hexdigest()=='80934ffc9eea6230b7be4701c1bf5d180217b9177a411311b17576c50bcecf19'
frozen = json.loads(manifest)
assert frozen['inputs']==json.loads((batch/'11/0002/input.json').read_text())
for stage, attempt in [('10','0001'),('12','0002')]:
    seal = json.loads((batch/stage/attempt/'sealed.json').read_text())
    assert frozen['inputs']['upstream'][stage]['digest']==seal['digest']
for name, digest in frozen['files'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest


def table(name):
    with (ROOT / (name + '.csv')).open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


dim = {row['主产物']: row for row in table('dimensions')}
features = {row['键']: row for row in table('features')}
edges = {(row['输入'], row['输出']) for row in table('graph')}
ports = {(r['消费节点'], r['序']): r for r in table('dependencies')}
for node, seq, target in [('X23.c', '3', 'X11.c'), ('X23.c', '4', 'X12.c'),
                          ('X23.d', '4', 'X14.d'), ('X11.b', '3', 'X10.d'),
                          ('X15.a', '3', 'P02.4'), ('X23.a', '4', 'P02.4')]:
    p = ports[node, seq]
    assert p['输入'] == target and p['角色'] == '条'
    assert p['上游返回路径'] == 'supply.' + node + '.' + seq

visited = set()
checks = []


class Run:
    """只缓存本题已读的值与直接输入。场景控制量和查空同样登记，原文不进入输出日志。"""
    def __init__(self, src, fns, roots, prior=None):
        self.src, self.done, self.reads, self.fresh = src, {}, {}, set()
        dirty = set()
        if prior:
            assert src.keys() == prior.src.keys()
            dirty = {k for k in src if src[k] != prior.src[k]}
            assert len(dirty) == 1, dirty
            self.change = next(iter(dirty))
            while True:
                more = {k for k, deps in prior.reads.items() if deps & dirty} - dirty
                if not more:
                    break
                dirty |= more
            self.invalid = dirty - src.keys()

        def get(key):
            if key in src:
                return src[key]
            if key in self.done:
                return self.done[key]
            self.reads[key] = set()

            def read(dep):
                if dep in features and key in features:
                    assert (dep, key) in edges, (dep, key)
                self.reads[key].add(dep)
                return get(dep)

            if key.startswith('k'):
                visited.add(key)
                assert dim[key]['维度'] == features[key]['生产维度'] == 'q.' + key
                assert features[key]['方法'] == 'm.' + key
            if prior and key in prior.done and key not in dirty:
                for dep in sorted(prior.reads[key]):
                    read(dep)
                value = prior.done[key]
            else:
                value = fns[key](read)
                self.fresh.add(key)
            self.done[key] = value
            return value

        for key in roots:
            get(key)
        self.inputs = set().union(*self.reads.values()) & src.keys()


def names(keys):
    return ','.join(sorted(keys)) or '∅'


def scenario(label, src, fns, *roots):
    def evaluate(case, prior=None, **patch):
        inputs = {**(prior.src if prior else src), **patch}
        run = Run(inputs, fns, roots, prior)
        if prior:
            full = Run(inputs, fns, roots)
            assert (run.done, run.reads, run.inputs) == (full.done, full.reads, full.inputs)
            checks.append(len(full.done))
            changed = {k for k in run.done if k not in prior.done or run.done[k] != prior.done[k]}
            print(' ', case, '改', run.change, '重算', names(run.fresh),
                  '值变或新增', names(changed), '关闭', names(prior.done.keys() - run.done.keys()),
                  '复用', len(run.done) - len(run.fresh), '全量相同', len(full.done))
        else:
            print('\n', label, case, '实读', names(run.inputs))
            print('  实读链', ' '.join(k + '←' + names(ds) for k, ds in run.reads.items()))
        print('  ', ' '.join(k + '=' + str(run.done[k]) for k in roots))
        return run
    return evaluate


# 5A 结算时仅用可支配盈余，正值越大越好。余量均在同一情景内计算。
def situation(r):
    ours, enemy, t = r('ours'), r('enemy'), r('band')
    if None in (ours,enemy,t) or None in ours or None in enemy:
        return '未知', None
    a, b = ours
    c, d = enemy
    lo, hi = a - d, b - c
    if lo > t:
        state = '领先'
    elif hi < -t:
        state = '落后'
    elif -t <= lo <= hi <= t:
        state = '相持'
    else:
        state = '未知'
    return state, (lo, hi)


def joint(r):
    # (需求身份, [起,止), 代次集合)。同一需求重复投影只用一次，异需求共享代次必须查。
    jobs = r('jobs')
    capacity = r('capacity')
    if not jobs or capacity is None:
        return '待核'
    cuts = sorted({x for _, a, b, _ in jobs for x in [a, b]})
    for a, b in zip(cuts, cuts[1:]):
        active = {}
        for goal, start, end, units in jobs:
            if start <= a < end:
                active.setdefault(goal, set()).update(units)
        for n in range(1, len(active) + 1):
            bad = []
            for subset in combinations(sorted(active), n):
                required = sum(len(active[g]) for g in subset)
                distinct = len(set().union(*(active[g] for g in subset)))
                excess = max(required - capacity, required - distinct)
                if excess > 0:
                    bad.append((subset, excess))
            if bad:
                return (a, b), tuple(bad)
    return None


def promise(r):
    if not r('comms_ok'):
        return '待核'
    if r('cancelled') is True or r('authorized') is False:
        return '失效'
    if r('exclusive') is True:
        return '互斥'
    expires, end = r('expires'), r('end')
    if None not in (expires,end) and expires<end:
        return '失效'
    accepted = r('accept_at')
    if (None in (accepted,expires,end,r('cut'),r('cancelled'),r('authorized'),r('exclusive'))
            or accepted > r('cut')):
        return '待核'
    return '确认'


def relay(r):
    # 前手至 end，后手至少持续到 end，按指定最短重叠量验接力。
    arrival, end, overlap = r('arrival'), r('end'), r('overlap')
    if None in (arrival,end,overlap):
        return None, None
    lo, hi = arrival
    latest = end - overlap
    return (None if hi is None else latest-hi, None if lo is None else latest-lo)


def cooperate(r):
    status = r('k6.promise')
    lo, hi = r('k6.relay')
    # 此案只派西，双派冲突不否决单派，单派自己的缺口仍否决。
    conflict = r('k6.joint')
    western = [job for job in r('jobs') or () if job[0]=='西']
    capacity = r('capacity')
    sent, received, extra = r('transfer') or (None,None,None)
    a = None if sent is None else -sent
    b = None if None in (received,extra) else received+extra
    total = None if None in (a,b) else a+b
    failures, pending = [], []
    for key, amount, floor in [('甲',a,r('personal_floor')),('乙',b,r('partner_floor')),
                               ('全队',total,r('team_floor'))]:
        if None in (amount,floor):
            pending.append(key+'账或底线')
        elif amount < floor:
            failures.append(key+'破底线')
    if status in ('互斥','失效'):
        failures.append(status)
    elif status!='确认':
        pending.append('承诺')
    solo = joint({'jobs':western,'capacity':capacity}.__getitem__)
    if isinstance(solo,tuple):
        failures.append('单派不足')
    elif solo=='待核' or conflict=='待核':
        pending.append('单派占用')
    if hi is not None and hi<0:
        failures.append('错窗')
    elif None in (lo,hi) or lo<0:
        pending.append('同步')
    result = '排除协作' if failures else '有条件' if pending else '可协作'
    return result, (lo,hi), ((a,b),total), tuple(failures), tuple(pending)


def window(r):
    effect, recovery = r('effect'), r('recovery')
    if effect is None or recovery is None or None in effect or None in recovery:
        return None, None
    a, b = effect
    c, d = recovery
    return c - b, d - a


def sequence(r):
    lo, hi = r('k3.window')
    net, reserve = r('k3.netflow'), r('reserve')
    if ((reserve is not None and reserve<0) or (hi is not None and hi<=0)
            or (net is not None and net<=0)):
        return '停压'
    if None in (lo,hi,net,reserve) or lo<=0:
        return '撤确定续压'
    return '可续压'


def convert(r):
    amount, floor, loss = r('spendable'), r('floor'), r('k6.response')
    if None in (amount,floor):
        return '保底待核'
    if amount < floor or (loss is not None and amount-floor-max(0,loss)<0):
        return '收缩'
    if loss is None:
        return '保底待核'
    trigger=r('press')
    if trigger is False:return '锁定'
    if trigger is True:return r('k6.sequence')
    return ('方案待核',('锁定方案','锁定'),('续压方案',r('k6.sequence')))


def recover(r):
    gap, repair, switch = r('gap'), r('repair'), r('switch_cost')
    return None if None in (gap,repair,switch) else max(0,gap-repair+switch)


def worst(r):
    responses = r('responses')
    if not responses or any(None in row for row in responses):
        return None
    return max(base-value for base,value in responses)


def netflow(r):
    flows = r('flows')
    return None if not flows or None in flows else flows[0]-flows[1]


def rank(r):
    state, delta = r('k6.situation')
    verdict = []
    if state in ('领先', '相持'):
        verdict.append(('X11.c', r('k6.convert')))
    if state in ('落后', '相持'):
        verdict.append(('X12.c', r('k6.recover')))
    if not verdict:
        verdict.append(('待判', '仅独立退路'))
    # 此项是团队救援方案的独立资格分项，不代表已经应当采纳。
    team = r('mode')
    support = r('k6.cooperation') if team == '团队' else ('关闭' if team == '单挑' else '模式待核')
    return state, delta, tuple(verdict), support, r('k6.joint')


Exit = namedtuple('Exit', '退路 最晚 余量 分侧')


def fallback(r):
    _, _, routes, support, _ = r('k6.rank')
    # 先独立验撤改。即便接力条件全过也必须留下时限、硬否决和缺证。
    end, cost, signal, ready = (r(k) for k in ('retreat_end','retreat_cost','signal','ready'))
    independent = r('fallback_ok')
    last = None if None in (end,cost) else end-cost
    slack = None if None in (last,signal,ready) else last-max(signal,ready)
    latest = end if last is None else last  # 成本非负，缺上界时末限仍是必要条件。
    if independent is False:
        backup = '无可用独守案'
    elif latest is not None and any(t is not None and t>latest for t in (signal,ready)):
        backup = '既定退路已过期'
    elif slack is None or independent is not True:
        backup = '独守待核'
    else:
        backup = '独守'

    # 相持时保持两条互斥假设。协作、每侧保底及可执行退路分别通过才列可承诺候选。
    decisions = []
    for side, guard in routes:
        if side=='待判':
            action = '不选侧'
        elif side=='X11.c' and isinstance(guard,tuple):
            action = '先核是否续压，仅列条件支路'
        elif (side=='X11.c' and guard not in ('锁定','可续压')) or (side=='X12.c' and guard!=0):
            action = '该侧未过保底或续压条件'
        elif not isinstance(support,tuple) or support[0]!='可协作':
            action = '不依赖接力'
        elif backup!='独守':
            action = '不承诺接力，另核退路'
        else:
            action = '接力候选，保留独守'
        decisions.append((side,action))
    return Exit(backup,last,slack,tuple(decisions))


four = ('A@1', 'B@1', 'C@1', 'D@1')
west = ('西', 20000, 32000, four)
east = ('东', 28000, 36000, four)
team_src = dict(ours=(10, 11), enemy=(6, 7), band=2, jobs=(west, west, east), capacity=4,
                mode='团队', cut=20000, comms_ok=True, accept_at=19000, expires=35000,
                cancelled=False, authorized=True, exclusive=False, arrival=(24000, 25000), end=30000,
                overlap=5000, transfer=(10, 9, 7), personal_floor=-10, effect=(1222000, 1226000),
                recovery=(1228000, 1235000), flows=(12, 9), reserve=1, press=False,
                spendable=9, floor=6, responses=((0, -3), (0, -1)), repair=6, gap=5, switch_cost=1,
                partner_floor=0, team_floor=0, fallback_ok=True,
                retreat_end=30000, retreat_cost=4000, signal=20000, ready=20000)
team_fns = {'k6.situation': situation, 'k6.joint': joint, 'k6.promise': promise,
            'k6.relay': relay, 'k6.cooperation': cooperate, 'k3.window': window,
            'k3.netflow': netflow,
            'k6.sequence': sequence, 'k6.convert': convert,
            'k6.response': worst, 'k6.recover': recover,
            'k6.rank': rank, 'k6.fallback': fallback}
t = scenario('5A', team_src, team_fns, 'k6.rank', 'k6.fallback')
a = t('T0')
assert a.done['k6.joint'] == ((28000, 32000), ((('东', '西'), 4),))
assert a.done['k6.cooperation'] == ('可协作', (0, 1000), ((-10, 16), 6), (), ())
assert a.done['k6.fallback']==Exit('独守',26000,6000,(('X11.c','接力候选，保留独守'),))
timing_keys = {'retreat_end','retreat_cost','signal','ready','fallback_ok'}
assert a.reads['k6.fallback']==timing_keys|{'k6.rank'}
assert 'k6.sequence' not in a.done and 'k6.recover' not in a.done
assert t('T1', a, jobs=(west, west, ('东', 32000, 36000, four))).done['k6.joint'] is None
assert t('T2', a, capacity=8).done['k6.joint'][1][0][1] == 4
solo = t('T3', a, mode='单挑')
assert set(solo.done).isdisjoint({'k6.cooperation', 'k6.relay', 'k6.promise'})
assert not {'accept_at', 'arrival', 'transfer'} & solo.inputs and 'k6.joint' in solo.done
assert not t('T4', a, mode=None).inputs & {'accept_at', 'arrival'}
for case, patch, expected in [
    ('T5', {'accept_at': None}, '有条件'), ('T6', {'accept_at': 20001}, '有条件'),
    ('T7', {'exclusive': True}, '排除协作'), ('T8', {'expires': 29999}, '排除协作'),
    ('T9', {'arrival': (24000, 29000)}, '有条件'),
    ('T10', {'arrival': (26000, 28000)}, '排除协作'),
    ('T11', {'personal_floor': -8}, '排除协作'), ('T12', {'cancelled': True}, '排除协作')]:
    z = t(case, a, **patch)
    assert z.done['k6.cooperation'][0] == expected
    assert z.done['k6.fallback'][0] == '独守'
no = t('T13', a, comms_ok=False)
assert 'accept_at' not in no.inputs
assert t('T14', no, signal=26000).done['k6.fallback'][:3] == ('独守', 26000, 0)
assert t('T15', no, signal=26001).done['k6.fallback'][2] == -1
for case, enemy, state, switches in [
    ('T16', (14, 15), '落后', (False, True)), ('T17', (9, 12), '相持', (True, True)),
    ('T18', (7, 9), '未知', (False, False))]:
    z = t(case, a, enemy=enemy)
    assert z.done['k6.rank'][0] == state
    assert tuple(k in z.done for k in ['k6.convert', 'k6.recover']) == switches
assert t('T19', a, responses=((0, -4), (0, -1))).done['k6.convert'] == '收缩'
press = t('T20', a, press=True)
assert press.done['k3.window'] == (2000, 13000) and press.done['k6.sequence'] == '可续压'
assert t('T21', press, reserve=-1).done['k6.convert'] == '停压'
loss = t('T22', press, flows=(8, 9))
assert loss.done['k6.sequence']=='停压'
assert t('T23', press, flows=None).done['k6.sequence'] == '撤确定续压'
risk = t('T24', press, recovery=(1218000, 1225000))
assert risk.done['k3.window'] == (-8000, 3000) and risk.done['k6.convert'] == '撤确定续压'
assert t('T25', press, recovery=(1222000, 1222000)).done['k6.convert'] == '停压'
assert 'k6.sequence' not in t('T26', press, enemy=(14, 15)).done
assert t('T27', press, enemy=(9, 12)).done['k6.rank'][2] == (('X11.c', '可续压'), ('X12.c', 0))
assert 'k6.sequence' not in t('T28', press, enemy=(7, 9)).done
assert t('T29', a, accept_at=20000).done['k6.promise'] == '确认'
assert t('T30', a, expires=30000).done['k6.promise'] == '确认'
assert t('T31', a, arrival=(25000, 25000)).done['k6.relay'] == (0, 0)
assert t('T32', a, responses=((0, 2), (0, 1))).done['k6.response'] == -1


def viable(run):
    return tuple(side for side,action in run.done['k6.fallback'].分侧 if action=='接力候选，保留独守')


for case, patch, expected in [
        ('T33',{'retreat_cost':10000},('独守',20000,0)),
        ('T34',{'retreat_cost':10001},('既定退路已过期',19999,-1)),
        ('T35',{'retreat_cost':None},('独守待核',None,None)),
        ('T36',{'ready':26001},('既定退路已过期',26000,-1)),
        ('T37',{'signal':26000},('独守',26000,0)),
        ('T38',{'signal':26001},('既定退路已过期',26000,-1)),
        ('T39',{'signal':None},('独守待核',26000,None)),
        ('T40',{'ready':None},('独守待核',26000,None)),
        ('T41',{'retreat_end':None},('独守待核',None,None)),
        ('T42',{'fallback_ok':False},('无可用独守案',26000,6000)),
        ('T43',{'fallback_ok':None},('独守待核',26000,6000)),
        ('T44',{'retreat_end':24000},('独守',20000,0))]:
    z = t(case,a,**patch)
    assert z.done['k6.fallback'][:3]==expected and z.fresh=={'k6.fallback'}
    assert z.done['k6.cooperation']==a.done['k6.cooperation']
    assert viable(z)==(('X11.c',) if expected[0]=='独守' else ())
    if case=='T34':
        expired = z
assert t('T45',expired,retreat_cost=4000).done==a.done
late = t('T46',expired,arrival=(26000,28000))
assert late.done['k6.cooperation'][0]=='排除协作' and late.done['k6.fallback'].退路=='既定退路已过期'
assert not viable(late)
assert not viable(t('T47',expired,signal=None))
for case, patch, expected in [
        ('T48',{'partner_floor':17},'排除协作'), ('T49',{'team_floor':7},'排除协作'),
        ('T50',{'team_floor':6},'可协作'), ('T51',{'transfer':(10,9,None)},'有条件'),
        ('T52',{'transfer':(11,None,None)},'排除协作'), ('T53',{'personal_floor':None},'有条件'),
        ('T54',{'authorized':False},'排除协作'), ('T55',{'expires':None},'有条件'),
        ('T56',{'arrival':(24000,None)},'有条件'), ('T57',{'arrival':(26000,None)},'排除协作'),
        ('T58',{'capacity':3},'排除协作'), ('T59',{'capacity':None},'有条件'),
        ('T60',{'arrival':None},'有条件')]:
    z = t(case,a,**patch)
    assert z.done['k6.cooperation'][0]==expected and bool(viable(z))==(expected=='可协作')
    assert z.done['k6.fallback'][:3]==('独守',26000,6000)

for case, parent, patch in [
        ('T61',a,{'floor':7}), ('T62',a,{'responses':None}), ('T63',press,{'reserve':-1}),
        ('T64',press,{'reserve':None}), ('T65',press,{'flows':(9,9)}),
        ('T66',press,{'recovery':None}), ('T67',a,{'enemy':None})]:
    z = t(case,parent,**patch)
    assert z.done['k6.cooperation'][0]=='可协作' and not viable(z)
    assert 'k6.cooperation' not in z.fresh and z.done['k6.fallback'].退路=='独守'
tied = t('T68',a,enemy=(9,12))
assert viable(tied)==('X11.c','X12.c')
assert viable(t('T69',tied,repair=3))==('X11.c',)
assert viable(t('T70',tied,floor=7))==('X12.c',)
assert not viable(t('T71',tied,retreat_cost=10001))
assert viable(t('T72',tied,repair=None))==('X11.c',)

# 西侧独立用时段内的人数并集。东侧另有冲突不应掩盖西侧稍后发生的冲突。
cap3 = t("T73",a,capacity=3)
w1 = ('西',20000,32000,four[:2])
w2 = ('西',20000,32000,four[2:])
for label,base,jobs,ok in (
        ('T74',cap3,(w1,w2,east),False),('T75',a,(w1,w2,east),True),
        ('T76',cap3,(w1,w1,east),True),
        ('T77',cap3,(w1,('西',32000,34000,four[2:]),east),True),
        ('T78',cap3,(w1,('西',31999,34000,four[2:]),east),False),
        ('T79',cap3,(('东',18000,19000,four),w2,w1),False)):
    z=t(label,base,jobs=jobs)
    assert bool(viable(z))==ok
    assert z.done['k6.cooperation'][0]==('可协作' if ok else '排除协作')
    assert ('单派不足' in z.done['k6.cooperation'][3]) != ok

for name,parent,answer in [('T80',loss,'停压'),('T81',a,'可续压'),('T82',risk,'撤确定续压')]:
    u=t(name,parent,press=None)
    assert u.done['k6.convert']==('方案待核',('锁定方案','锁定'),('续压方案',answer))
    assert not viable(u) and 'k6.sequence' in u.done
    if name=='T80':undecided=u
assert not viable(t('T83',undecided,press=True))
assert viable(t('T84',undecided,press=False))==('X11.c',)
assert 'k6.sequence' not in t('T85',undecided,enemy=(14,15)).done
assert not viable(t('T86',undecided,flows=(12,9)))
assert 'k6.sequence' not in t('T87',undecided,floor=7).done

# 直接按原始时刻与底线枚举，不用 fallback 或 rank 生成预期。
cross = 0
for spendable in (8,9):
    for accepted in (None,20000,20001):
        for cost in (None,9999,10000,10001):
            for signal in (20000,20001,None):
                for ready in (20000,20001,None):
                    src = dict(team_src,spendable=spendable,accept_at=accepted,
                               retreat_cost=cost,signal=signal,ready=ready)
                    check = Run(src,team_fns,['k6.fallback'])
                    permitted = (spendable>=6+3 and accepted==20000 and
                                 None not in (signal,ready,cost) and
                                 signal+cost<=30000 and ready+cost<=30000)
                    assert bool(viable(check))==permitted
                    assert timing_keys<=check.inputs
                    cross += 1
print('  接力承诺交叉复核',cross,'组，按保底、已确认、信号和释放两条完成期限独立判定')

# 5B P02。共用四骑，独立测两翼自救后的边际可避免损失。量纲依次为死亡数、停工人秒。
def wings(r):
    if r('shelter') is None or r('gold_idle') is None:
        return None
    left = (0, 10 * 2) if r('shelter') else (3, 0)
    right = (0, 4 * r('gold_idle'))
    return left, right


def rescue(r):
    conflict = r('k6.joint')
    losses = r('k6.cooperation')
    if not isinstance(conflict,tuple) or losses is None:
        return '须补可达或避险条件'
    if any(len(group)==1 for group,_ in conflict[1]):
        return '单派也超额，撤排序'
    left, right = losses
    choice = '左' if left > right else '右' if right > left else '两案并列'
    return choice, left, right


p = scenario('5B P02', dict(jobs=(west, east), capacity=4, shelter=True, gold_idle=20),
             {'k6.joint': joint, 'k6.cooperation': wings, 'k6.rank': rescue}, 'k6.rank')
p0 = p('P02-0')
assert p0.done['k6.rank'] == ('右', (0, 20), (0, 80))
assert p('P02-1', p0, shelter=False).done['k6.rank'][0] == '左'
assert p('P02-2', p0, shelter=None).done['k6.rank'] == '须补可达或避险条件'
assert p('P02-3', p0, gold_idle=5).done['k6.rank'][0] == '两案并列'
assert p('P02-4', p0, capacity=3).done['k6.rank']=='单派也超额，撤排序'
assert p('P02-5', p0, capacity=None).done['k6.rank']=='须补可达或避险条件'
assert p('P02-6', p0, gold_idle=None).done['k6.rank']=='须补可达或避险条件'
assert p('P02-7', p0, gold_idle=4).done['k6.rank'][0]=='左'

# 5C P04。运输不等于全部入藏。时间为教学场景指定值，不引用游戏默认倒计时。
def trigger(r):
    if r('relic_rule') is False:
        return '关闭'
    if r('relic_rule') is None:
        return '规则待核'
    if r('all_stored') is None:
        return '入藏待核'
    return '启动' if r('all_stored') else '运输中'


def route(r):
    event = r('k0.rule')
    if event == '启动':
        if None in (r('stored_at'),r('timer')):
            return event, None
        return event, r('stored_at') + r('timer')
    return event, None


def intercept(r):
    state, deadline = r('k6.routes')
    if state == '关闭':
        return '不以倒计时换兵，经济另核'
    if state == '启动':
        if deadline is None or r('breach') is None:
            return '运输截击已过，破门余量待核'
        return '运输截击已过，改查破门', deadline - r('breach')
    if state != '运输中':
        return '条件分支，补设置或入藏证据'
    # 仅在确会按期入藏且保持、截击可改变结果的假设下考虑牺牲。
    if None in (r('breach'),r('predicted_storage'),r('timer')):
        return '时限或替代路线待核'
    if r('breach') < r('predicted_storage') + r('timer'):
        return '有独立破门路线，保留轻骑'
    if r('hit') is None:
        return '截击时限待核'
    if r('hit') >= r('predicted_storage'):
        return '来不及，核替代路线'
    if r('stops_loss') is None:
        return '截击效果待核'
    return '仅条件截击' if r('stops_loss') else '无保胜依据'


v = scenario('5C P04', dict(relic_rule=False, all_stored=False, stored_at=9000,
             timer=60000, breach=80000, predicted_storage=9000, hit=8000, stops_loss=True),
             {'k0.trigger': trigger, 'k0.rule': lambda r: r('k0.trigger'),
              'k6.routes': route, 'k6.rank': intercept}, 'k6.routes', 'k6.rank')
v0 = v('P04-0')
v1 = v('P04-1', v0, relic_rule=True)
assert v0.done['k6.routes'] == ('关闭', None)
assert v1.done['k6.routes'] == ('运输中', None) and v1.done['k6.rank'] == '仅条件截击'
assert v('P04-2', v1, all_stored=True).done['k6.rank'] == ('运输截击已过，改查破门', -11000)
assert v('P04-3', v1, relic_rule=None).done['k6.routes'][0] == '规则待核'
assert v('P04-4', v1, all_stored=None).done['k6.routes'][0] == '入藏待核'
assert v('P04-5', v1, hit=9000).done['k6.rank'].startswith('来不及')
assert v('P04-6', v1, breach=68000).done['k6.rank'].startswith('有独立')
assert v('P04-7', v1, stops_loss=False).done['k6.rank'] == '无保胜依据'
assert v('P04-8', v1, stops_loss=None).done['k6.rank']=='截击效果待核'
assert v('P04-9', v1, breach=None).done['k6.rank']=='时限或替代路线待核'

# 6A R03。每个局位从合法初池重放到目标方手序 3，赛后公开的未知前缀不作已知。
def pool(r):
    eligible = []
    for actions in r('drafts'):
        if actions is None:
            eligible.append(None)
            continue
        available = {'甲', '乙', '丙'}
        for turn, target in sorted(set(actions)):
            if turn < 3:
                available.discard(target)
        eligible.append('甲' in available)
    return tuple(eligible)


def series(r):
    slots = r('k0.pool')
    used = r('appearances')
    if any(pick and ok is False for pick, ok in zip(used, slots)):
        return '记录冲突'
    if len(used)!=len(slots) or None in used:
        return '局位或登场待核'
    if None in slots:
        return sum(used), '仅登场，禁选待核'
    n = sum(slots)
    return sum(used), n, str(Fraction(sum(used), n)) if n else '无机会', '禁选次序未定'


banned = ((1, '甲'), (1, '甲'))
late = ((4, '甲'),)
draft = scenario('6A R03', dict(appearances=(1, 1, 0, 0, 0), drafts=((),) * 5),
                 {'k0.pool': pool, 'k6.series': series}, 'k0.pool', 'k6.series')
d0 = draft('R03-0')
assert d0.done['k6.series'][:3] == (2, 5, '2/5')
d1 = draft('R03-1', d0, drafts=((), ()) + (banned,) * 3)
assert d1.done['k6.series'][:3] == (2, 2, '1')
assert draft('R03-2', d0, drafts=(None,) * 5).done['k6.series'][1].startswith('仅登场')
assert draft('R03-3', d0, drafts=((), ()) + (late,) * 3).done['k6.series'] == d0.done['k6.series']
assert draft('R03-4', d0, drafts=(banned,) + ((),) * 4).done['k6.series'] == '记录冲突'
assert draft('R03-5', d0, drafts=((),)*3+(banned,)*2).done['k6.series'][:3]==(2,3,'2/3')
assert draft('R03-6', d0, drafts=((),)*4).done['k6.series']=='局位或登场待核'

# 6B 只评同一玩家本期正赛的自主选择。每行是 32 根、当时可行集、36 的已核选择。
def free(r):
    rows = {}
    for key, options in r('options'):
        if key in rows:
            assert options == rows[key]
        rows[key] = options
    return tuple((k, '未知' if choices is None else '自主' if len(set(choices)) >= 2
                  else '被迫' if choices else '无可行项') for k, choices in rows.items())


def preference(r):
    choices = r('chosen')
    xs = [choices.get(k) for k, flag in r('k7.free') if flag == '自主']
    a, b, u = xs.count('攻'), xs.count('守'), xs.count(None)
    assert len(xs) == a + b + u
    n = len(xs)
    bounds = (str(Fraction(a, n)), str(Fraction(a + u, n))) if n else None
    return a, b, u, str(Fraction(a, a + b)) if a + b else None, bounds


def original(r):
    # 先核许可和代次，查空/不可读时不取正文。禁止从行为或手选倒写。
    if r('grant') is None or r('grant') != r('required_generation'):
        return None
    return r('stated')


def practice(r):
    quote = r('k7.position')
    return None if quote is None else quote[1]


def concordance(r):
    predicted = r('k7.practice')
    if predicted is None:
        return None
    chosen = r('chosen')
    covered = [(key, chosen[key]) for key, flag in r('k7.free')
               if flag == '自主' and chosen.get(key) is not None]
    return (sum(v == predicted for _, v in covered), len(covered),
            tuple(key for key, v in covered if v != predicted)) if covered else None


def personal(r):
    # 演示投影 X19.c → X24.b。同一证据不因多个入口重复计数。
    behavior = r('k7.preference') if r('matches') else None
    position = r('k7.position')
    verify = r('k7.concordance') if position and r('matches') else None
    return behavior, position, verify, r('manual')


def public(r):
    a, b, c, manual = r('X24.b')
    if not r('matches'):
        return '仅原述可读' if b else '暂不可用'
    feasible = r('X24.a')
    # 本轮目标与可执行路径分开，练进攻并不解除实战封路。
    play = '可练进攻' if manual == '练习进攻' and '攻' in feasible else feasible
    return ('本局手选' if manual else '本局可行项', manual, a, b, c, play)


def visibility(src):
    return src['grant'] is not None and src['grant'] == src['required_generation']


options = tuple((k, '攻守') for k in 'ABCDE') + (('A', '攻守'), ('F', '守'), ('G', None), ('H', ''))
style_src = dict(options=options, chosen=dict(A='攻', B='攻', C='攻', D='守', E=None, F='守', G='守'),
                 matches=True, grant=1, required_generation=1, manual=None, stated=('S@1', '守'),
                 hard_pass=('攻', '守'))
style_fns = {'k7.free': free, 'k7.preference': preference, 'k7.position': original,
             'k7.practice': practice, 'k7.concordance': concordance, 'X24.b': personal,
             'X24.a': lambda r: r('hard_pass'), '新投影': public}
s = scenario('6B', style_src, style_fns, '新投影')
s0 = s('S0')
assert s0.done['k7.preference'] == (3, 1, 1, '3/4', ('3/5', '4/5'))
assert s0.done['k7.concordance'] == (1, 4, ('A', 'B', 'C'))
lone = s('S1', s0, matches=False)
assert 'k7.free' not in lone.done and 'options' not in lone.inputs and lone.done['k7.position'] == ('S@1', '守')
forced = s('S2', s0, options=(('F', '守'), ('G', None)))
assert forced.done['k7.preference'][3:] == (None, None) and forced.done['k7.concordance'] is None
unknown = s('S3', s0, chosen={**style_src['chosen'], **dict.fromkeys('ABCDE')})
assert unknown.done['k7.preference'][3:] == (None, ('0', '1'))
revoked = s('S4', s0, required_generation=2)
assert not visibility(revoked.src) and 'stated' not in revoked.inputs
assert 'k7.concordance' not in revoked.done and 'S@1' not in repr(revoked.done)
assert revoked.done['k7.preference'] == s0.done['k7.preference']
assert 'k7.preference' not in revoked.fresh and '新投影' in revoked.fresh
assert {'k7.position', 'k7.concordance', 'X24.b', '新投影'} <= revoked.invalid
print('  S4 禁用闭包', names(revoked.invalid), '新投影仅重绑独立行为，旧代次回执不可用')
manual = s('S5', revoked, manual='练习进攻')
assert manual.done['k7.position'] is None and manual.done['新投影'][1] == '练习进攻'
assert s('S6', lone, required_generation=2).done['新投影'] == '暂不可用'
absent = s('S7', s0, stated=None)
assert absent.done['k7.position'] is None and 'k7.practice' not in absent.done
restored = s('S8', absent, stated=('S@2', '攻'))
assert restored.done['k7.concordance'] == (3, 4, ('D',))
assert 'k7.preference' not in restored.fresh
changed = s('S9', s0, chosen={**style_src['chosen'], 'A': '守'})
assert changed.done['k7.preference'][3] == '1/2' and 'k7.position' not in changed.fresh
assert s('S10', revoked, matches=False).done['新投影'] == '暂不可用'
assert s('S11', manual, hard_pass=('守',)).done['新投影'][-1] == ('守',)
assert manual.done['新投影'][-1] == '可练进攻'
assert s('S12',s0,chosen={k:v for k,v in style_src['chosen'].items() if k!='E'}).done==s0.done
unverified = s('S13',s0,grant=None)
assert 'stated' not in unverified.inputs
assert 'stated' not in s('S14',unverified,required_generation=None).inputs


# 6B 的独立偏好轴。一次仅改变并发任务数，选择本身不生成信念。
def tradeoff(r):
    data = r('trials')
    if not data or any(None in row for row in data):
        return '需补有效答卷'
    if len({risk for _, risk, _, _ in data}) != 1:
        return '风险同时改变'
    choices = {}
    for tasks, _, accept, order in data:
        responses = choices.setdefault(tasks, {})
        if order in responses and responses[order]!=accept:
            return '答卷冲突'
        responses[order] = accept
    if any(set(record) != {1, 2} or len(set(record.values())) != 1 for record in choices.values()):
        return '需补反序复测'
    accepted = [n for n, record in choices.items() if record[1]]
    declined = [n for n, record in choices.items() if not record[1]]
    if not accepted or not declined or max(accepted) >= min(declined):
        return '无单一反转界'
    return max(accepted), min(declined)


trials = ((2, 1, True, 1), (2, 1, True, 2), (3, 1, False, 1), (3, 1, False, 2))
axis = scenario('6B 复选', dict(trials=trials), {'k7.tradeoff': tradeoff}, 'k7.tradeoff')
u0 = axis('U0')
assert u0.done['k7.tradeoff'] == (2, 3)
assert axis('U1', u0, trials=trials[:-1]).done['k7.tradeoff'] == '需补反序复测'
assert axis('U2', u0, trials=trials[:2] + ((3, 2, False, 1), (3, 2, False, 2))).done['k7.tradeoff'] == '风险同时改变'
assert axis('U3', u0, trials=trials[:2]).done['k7.tradeoff'] == '无单一反转界'
assert axis('U4',u0,trials=trials+((2,1,False,1),)).done['k7.tradeoff']=='答卷冲突'
assert axis('U5',u0,trials=trials[:2]+((3,1,None,1),(3,1,None,2))).done['k7.tradeoff']=='需补有效答卷'

# 6C E04。原始事件及当时判据独立于采访。该投影不可写入实时意图。
def diagnosis(r):
    return ('预设诱敌', '临机反打') if r('k3.visible') else ('证据不足',)


def report(r):
    return r('observed'), r('k3.diagnosis'), r('k7.position'), '事前意图未证'


e = scenario('6C E04', dict(observed=('撤村', '击杀追兵'), grant=1, required_generation=1,
             signal_at=39000, cut=40000,
             stated=('I@1', '赛后自称预设诱敌')),
             {'k3.visible': lambda r: (None if None in (r('signal_at'),r('cut'))
                                       else r('signal_at')<=r('cut')),
              'k3.diagnosis': diagnosis, 'k7.position': original, '战报': report}, '战报')
e0 = e('E04-0')
e1 = e('E04-1', e0, stated=('I@2', '赛后自称漏看后反打'))
assert e0.done['战报'][:2] == e1.done['战报'][:2] and 'k3.diagnosis' not in e1.fresh
assert e0.done['战报'][2] != e1.done['战报'][2] and e1.done['战报'][-1] == '事前意图未证'
e2 = e('E04-2', e1, required_generation=2)
assert 'stated' not in e2.inputs and e2.done['战报'][2] is None and e2.done['战报'][0] == e0.done['战报'][0]
e3 = e('E04-3', e0, observed=('撤村',))
assert e3.done['战报'][1] == e0.done['战报'][1] and 'k3.diagnosis' not in e3.fresh
e4 = e('E04-4', e0, signal_at=40001)
assert e4.done['战报'][1] == ('证据不足',) and e4.done['战报'][0] == e0.done['战报'][0]
e5 = e('E04-5', e0, signal_at=None)
assert e5.done['k3.visible'] is None and e5.done['战报'][1]==('证据不足',)
print('\n实际触及', len(visited), '个 C6 分项', names(visited))
print('局部对照全量', len(checks), '次，逐键值、启用集合与实读边均相同，合计', sum(checks), '个全量分项')
