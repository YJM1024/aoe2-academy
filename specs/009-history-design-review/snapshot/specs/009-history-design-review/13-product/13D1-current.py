"""009 r1 13D1 · M07 专项。仅核同版公开合成题，拒绝把退回反例签为实测。"""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
import json
from math import isqrt, isfinite
import os
import re
from pathlib import Path
from runpy import run_path

if not __debug__:
    raise SystemExit("请不要使用 -O")
N = Path(os.environ.get('AOE13_INPUT', Path(__file__).resolve().parent)).resolve()
ROOT = N.parents[2]


def read(file, expected):
    b = file.read_bytes()
    assert sha256(b).hexdigest() == expected, file.name
    return json.loads(b)


old = read(ROOT / 'outputs/design-pilot/kpx-01/10/0001/out/scenarios.json',
           '155cde8b66e94df73e03a4734709dcb54407f15afc683644aa3a8a146bcf802a')
study = read(N.parent / '10-cross-match/10C.json',
             '9b163cc80ce129febd5f22e97c1bbb312186c73ceb370bcce91a4d6335653275')


def verify(flag):
    if not flag:
        raise ValueError("输入与登记不合")


def refused(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("应停用此输入")


def integer(n):
    verify(type(n) is int and n >= 0)
    return n


def ratio(n, d):
    return F(n, d) if d else None


def ticks(n):
    verify(integer(n) >= 4)
    return [(i * (n - 1) + 1) // 3 for i in range(4)]


def edit(left, right):
    row = list(range(len(right) + 1))
    for i, x in enumerate(left, 1):
        new = [i]
        for j, y in enumerate(right, 1):
            new.append(min(new[-1] + 1, row[j] + 1, row[j - 1] + (x != y)))
        row = new
    return F(row[-1], max(len(left), len(right)))


def position(x, y, w, h, face='E'):
    x, y, w, h = map(integer, (x, y, w, h))
    verify(0 <= x <= w and 0 <= y <= h and w*h > 0 and face in ('E', 'W'))
    return F(x if face == 'E' else w-x, w), F(y, h)


def distance(p, q):
    # 此次坐标差恰好能精确开方。不得借近似数越过阈值。
    squared = sum((a-b)**2 for a, b in zip(p, q)) / 2
    exact = F(isqrt(squared.numerator), isqrt(squared.denominator))
    verify(exact**2 == squared)
    return exact


def mean_gap(a, b):
    verify(len(a) == len(b) == 4)
    return sum(abs(x-y) for x, y in zip(a, b)) / 4


def weighted(parts, weights):
    verify(len(parts) == len(weights) == 4)
    return sum(F(w)*p for p, w in zip(parts, weights))


# 原 garrison 为已筛选的四个快照。以下变体仅改 b 在第一、二读点间的生灭和归属。
def roster(events=(), new_entry=False, split_on_owner=False):
    rows = deepcopy(old['garrison'])
    gen, owner, alive = 1, 'A', True
    for event in events:
        if event == 'destroy':
            verify(alive)
            alive = False
        elif event == 'rebuild':
            verify(not alive)
            alive, owner, gen = True, 'A', gen + 1
        else:
            verify(alive and event in ('A', 'B') and event != owner)
            owner = event
            if split_on_owner:  # 仅为重现退回错误
                gen += 1
    for row in rows[1:]:
        row['eligible'].remove('b1')
        if alive and owner == 'A':
            row['eligible'].append('b' + str(gen))
    if new_entry:
        verify(alive and gen == 2)
        rows[1]['inside'].append('b2')
    return rows


def read_garrison(rows):
    counts = []
    for i in ticks(len(rows)):
        row = rows[i]
        if not row or not row['eligible'] or row['inside'] is None:
            return None
        active = set(row['eligible'])
        counts.append((len(active & set(row['inside'])), len(active)))
    return counts


def near(rows):
    counts = read_garrison(rows)
    if counts is None:
        return None
    n = old['near']
    phase = [F(x, width) for x, width in n['phases']]
    here = [position(*p) for p in n['xy']]
    curve = [F(*p) for p in counts]
    parts = [edit(*n['orders']), abs(phase[0]-phase[1]), distance(*here),
             mean_gap(curve, list(map(F, n['other'])))]
    total = weighted(parts, n['weights'])
    return counts, parts, total, total <= F(n['tau'])


base = near(roster())
assert base == ([(1, 4), (2, 4), (2, 5), (0, 4)],
                [F(1, 4), F(1, 10), F(1, 5), F(1, 10)], F(9, 50), True)
assert ticks(7) == [0, 2, 4, 6]
refused(ticks, 3)
assert near(roster(['B', 'A'])) == base
assert near(roster(['B']))[0] == [(1, 4), (1, 3), (2, 4), (0, 3)]
assert near(roster(['B']))[2:] == (F(29, 150), False)
wrong = roster(['B', 'A'], split_on_owner=True)
reborn = roster(['destroy', 'rebuild'])
for row, new_id in [(wrong, 'b3'), (reborn, 'b2')]:
    assert new_id in row[1]['eligible']
    counts, _, total, ok = near(row)
    assert counts[1] == (1, 4) and total == F(77, 400) and not ok
assert near(roster(['destroy', 'rebuild'], new_entry=True)) == base
refused(roster, ['rebuild'])
for key, value in [('eligible', []), ('eligible', None), ('inside', None)]:
    rows = roster()
    rows[1][key] = value
    assert near(rows) is None
rows = roster()
rows[1]['inside'] = []
assert near(rows)[0][1] == (0, 4)
print('garrison', base, 'owner return unchanged, rebirth without new entry', near(reborn)[2])


def movement(a, b, *, include_execution=True):
    verify(type(include_execution) is bool)
    reg = study['registration']
    phase, coords, started, executing = [], [], [], []
    c0, c1, c2 = reg['cuts']
    verify(c0 < c1 < c2 and reg['mask'] == '1111')
    for r in (a, b):
        q = r['c1']
        verify(q['whole'] is True and q['outer'] is True and q['scan'] == 'FULL')
        start = integer(q['start'][0])
        verify(c0 <= start == integer(q['start'][1]) <= c1)
        phase.append(F(start-c0, c1-c0))
        coords.append(position(*q['xy']))
        members = set(reg['roster'])
        verify(len(members) == 4)
        started.append([F(len(members if start <= t else ()), len(members)) for t in reg['samples']])
        if include_execution:
            end = integer(r['c2']['at'])
            verify(start < end <= c2)
            executing.append([F(len(members if start <= t < end else ()), len(members)) for t in reg['samples']])
    # 甲乙的同一角色、受理和整队外路实启在本题固定，动作编辑差为零。
    common = [F(0), abs(phase[0]-phase[1]), distance(*coords)]
    if not include_execution:
        return weighted(common + [mean_gap(*started)], reg['weights']), started[1]
    return [weighted(common + [mean_gap(*curve)], reg['weights'])
            for curve in (started, executing)], started[1], executing[1]


a, b = study['rows'][:2]
assert (a['match'], b['match'], b['c0']['receipt'][1], b['c1']['start'][0],
        b['c2']['at']) == ('EY-01', 'EY-02', 9400, 13000, 30000)
assert movement(a, b) == ([F(1, 25)]*2, [0, 1, 1, 1], [0, 1, 1, 1])
for end, expected in [(13500, [0]*4), (14000, [0]*4), (14001, [0,1,0,0])]:
    probe = deepcopy(b)
    probe['c2']['at'] = end
    (proper, mixed), chosen, actual = movement(a, probe)
    assert chosen == [0, 1, 1, 1] and actual == expected and proper == F(1, 25)
    if end <= 14000:
        assert mixed == F(19, 100) > F(study['registration']['tau']) >= proper
probe['c2']['at'] = 12999
refused(movement, a, probe)
assert b['c2']['at'] == 30000
print('EY-02 original 30000, variant 13500, boundary 14000/14001 OK')


# 每个例窗固定同局、同方同视角、同代、同必要动作、同问题与阶段，
# 演算中只有题类、主锚时间和条目身份变化。Audit-1 才有 1 ms 容差。
def unique(rows):
    out = {}
    for row in rows:
        verify(type(row) is list and len(row) == 3)
        key, kind, at = row
        verify(type(key) is str and re.fullmatch(r'[A-Za-z0-9_-]+', key)
               and type(kind) is str and kind and 100 <= integer(at) < 120)
        item = kind, at
        verify(out.setdefault(key, item) == item)
    return out


def pair(refs, preds, tolerance):
    verify(integer(tolerance) in (0, 1))
    def fits(i, j):
        return refs[i][0] == preds[j][0] and abs(refs[i][1]-preds[j][1]) <= tolerance

    def enumerate_sets(keys, used):
        if not keys:
            yield ()
            return
        i, rest = keys[0], keys[1:]
        yield from enumerate_sets(rest, used)
        for j in preds.keys() - used:
            if fits(i, j):
                for tail in enumerate_sets(rest, used | {j}):
                    yield ((i, j),) + tail

    def rank(edges):
        return -len(edges), sum(abs(refs[i][1]-preds[j][1]) for i, j in edges), edges

    selected = min(enumerate_sets(sorted(refs), set()), key=rank)
    left = preds.keys() - {j for _, j in selected}
    repeated = {j for j in left if any(fits(i, j) for i in refs)}
    return selected, repeated, left - repeated


def probability(value):
    # 先核 10C 的原始表示，再用精确分数核登记值。不能容许隐式整数转换。
    verify(type(value) is str and re.fullmatch(r'[1-9][0-9]*(/[1-9][0-9]*)?', value))
    pi = F(value)
    verify(pi <= 1)
    return pi


def audit(rows):
    # 传输重排或等值分数不换题。空、未判和缺整窗严格分开。
    def normalize(records):
        groups = {}
        verify(type(records) in (list, tuple))
        for r in records:
            verify(type(r) is dict and set(r) == {'id','state','pi','ref','pred'})
            verify(type(r['id']) is str and r['state'] in ('HIT','EMPTY','UNSCANNED'))
            verify((r['ref'] is None or type(r['ref']) is list) and type(r['pred']) is list)
            item = (r['state'], probability(r['pi']), None if r['ref'] is None else unique(r['ref']),
                    unique(r['pred']))
            verify(groups.setdefault(r['id'], item) == item)
        return groups
    groups = normalize(rows)
    verify(groups == normalize(study['audit']))
    sums = [F(0)]*3
    pending = []
    for group, (_, pi, truth, named) in groups.items():
        if truth is None:
            pending.extend((group, name) for name in named)
            continue
        edges, dup, other = pair(truth, named, 1)
        if group == 'W1':
            assert edges == (('a','j'), ('b','i')) and dup == {'k'} and other == {'l'}
        for k, count in enumerate([len(edges), len(truth)-len(edges), len(dup)+len(other)]):
            sums[k] += count / pi
    return sums, pending


windows = study['audit']
assert audit(windows) == ([4, 8, 4], [('W4', 'm')])
hits, misses, errors = audit(windows)[0]
assert F(misses, misses+hits) == F(2, 3) and F(errors, errors+hits) == F(1, 2)
resolved = [w for w in windows if w['ref'] is not None]
pairs = [pair(unique(w['ref']), unique(w['pred']), 1) for w in resolved]
def shares(scope):
    n = sum(len(unique(w['pred'])) for w in scope)
    return (ratio(sum(len(p[0]) for p in pairs), n), ratio(sum(len(p[1]) for p in pairs), n))
assert shares(resolved) == (F(2, 4), F(1, 4))
assert shares(windows) == (F(2, 5), F(1, 5))
retry = deepcopy(windows[0])
retry['pi'] = '2/4'
retry['pred'].reverse()
retry['pred'].append(['i','A',102])
assert audit(windows + [retry]) == audit(windows)
retry['pred'].append(['i','A',103])
refused(audit, windows + [retry])
refused(audit, windows[:-1])
mixed = deepcopy(windows)
mixed[3]['ref'] = []
refused(audit, mixed)
mixed = deepcopy(windows)
mixed[0]['pi'] = '5/8'
refused(audit, mixed)
for supplied in (True, False, 1, 1.0, F(1), None, ' 1', '1 ', '1\n', '1.0', '1e0',
                 '０', '１', '01', '+1', '0', '', '0/1', '1/0', '1/01', '-1/-1',
                 '1/ 1', '1//1', '1/', '/1', '2/1'):
    malformed = deepcopy(windows)
    malformed[3]['pi'] = supplied
    refused(probability, supplied)
    refused(audit, malformed)
for supplied in ('1', '1/1', '2/2'):
    valid = deepcopy(windows)
    valid[3]['pi'] = supplied
    assert audit(valid) == audit(windows)
refused(position, True, 1, 5, 5)
refused(pair, {}, {}, True)
refused(unique, [['a','A',101.0]])
print('Audit-1 W4 strict pi, equivalent fractions and typed inputs OK')
for order in permutations(windows[0]['pred']):
    assert pair(unique(windows[0]['ref']), unique(order), 1)[0] == (('a','j'), ('b','i'))
# 字典序必须晚于总锚差，事件锚不得借用抽样窗的 1 毫秒。
r = unique([['r','A',105]])
p = unique([['a','A',104], ['b','A',105]])
assert pair(r, p, 1)[0] == (('r','b'),)
assert not pair(r, {'a':p['a']}, 0)[0]
assert not pair(r, {'a':('A',103)}, 1)[0]
refused(unique, [['r','A',True]])
print('Audit-1 TP FN FP, unresolved, replay, 24 orders, anchor checks OK')


# 全量命名交付独立合成批。两个互不相交的核验区，统一在批内核发布号。
def publication(primary, extra=(), extra_refs=None):
    known = [['r1','A',101], ['r2','B',104], ['r3','C',107], ['r4','D',112]]
    posted = {}
    totals = [0]*5  # 唯一真命中、重复、其余错误、待核、明确阳性
    for region, rows, reference in [('main', primary, known), ('extra', extra, extra_refs)]:
        pred = unique(rows)
        for key, data in pred.items():
            verify(posted.setdefault(key, (region, data)) == (region, data))
        if reference is None:
            totals[3] += len(pred)
            continue
        refs = unique(reference)
        selected, dup, other = pair(refs, pred, 0)
        for i, count in enumerate([len(selected), len(dup), len(other), 0, len(refs)]):
            totals[i] += count
    hits, dup, other, unresolved, positives = totals
    assert hits + dup + other + unresolved == len(posted)
    return totals, ratio(hits, len(posted)), ratio(dup, len(posted)), ratio(hits, positives)


pub = [['p1','A',101], ['p2','B',104], ['p3','A',101], ['p4','X',112]]
fifth = [['p5','E',115]]
candidates = pub[:2] + [['p6','C',107]]
assert publication(candidates)[3] == F(3, 4)
assert publication(pub) == ([2,1,1,0,4], F(2,4), F(1,4), F(2,4))
pending = publication(pub, fifth)
assert pending == ([2,1,1,1,4], F(2,5), F(1,5), F(2,4))
assert publication(pub*2, fifth*2) == pending
refused(publication, pub + [['p1','B',104]])
refused(publication, pub, pub[:1])
assert publication(pub, fifth, [['r5','E',115]]) == ([3,1,1,0,5], F(3,5), F(1,5), F(3,5))
assert publication(pub, fifth, []) == ([2,1,2,0,4], F(2,5), F(1,5), F(2,4))
assert publication([])[1:] == (None, None, F(0))
print('4 + 1 named outputs, replay, pending -> confirmed / empty and zero releases OK')


# 另开采样题。登记间隔 3 ms、校准上限 1 ms。与 Audit-1、事件锚不混用。
def sample(anchor1, pair1, anchor2, pair2, interval, calibration):
    # 先独立核双方，再考虑是否能匹配。相等比较与短路都不能代替类型核查。
    def bounds(values):
        verify(type(values) in (list, tuple) and len(values) == 2)
        lo, hi = map(integer, values)
        verify(lo < hi)
        return lo, hi
    p, q = bounds(pair1), bounds(pair2)
    a, b, step, extra = map(integer, (anchor1, anchor2, interval, calibration))
    verify(step > 0)
    return (p == q and p[1]-p[0] <= step+extra
            and p[0] <= a <= p[1] and q[0] <= b <= q[1])


assert sample(101, (100,104), 103, (100,104), 3, 1)
assert not sample(101, (100,105), 103, (100,105), 3, 1)
assert not sample(104, (100,104), 104, (104,108), 3, 1)
refused(sample, 101, (100,104), 103, (100,104), 3, True)
assert sample(1, (1,5), 5, [1,5], 4, 0)
assert not sample(0, (1,5), 4, (1,5), 3, 1)
assert not sample(1, (1,5), 6, (1,5), 3, 1)
for bad in ((True,5), (1,True), (False,5), (1,5.0), (1.0,5), (1,'5'), (-1,5),
            (1,1), (5,1), None, '15', [], [1], [1,5,9], {1,5}):
    refused(sample, 2, bad, 4, (1,5), 3, 1)
    refused(sample, 2, (1,5), 4, bad, 3, 1)
for slot in (0,2,4,5):
    for bad in (True, False, 1.0, '1', -1):
        fields = [2, (1,5), 6, (5,9), 3, 1]
        fields[slot] = bad
        refused(sample, *fields)
# 同版 09 经济原件 → 10 观察 → 13 展示。先验证完整观察，后判采用。
ec = read(N.parent/'09-ai-review/economy.json',
          '3abff9fe2d874106e2b3bd50eebfa02f04189aaa73a00e18e3c1a79bd21f1e48')
cases = read(N.parent/'10-cross-match/research.json',
             'ea21d29c9744848c2ca317393b898860613f5a94c221bf19600009e41965a85d')['cases']
p = ec['plan']
limit = p['deadline'] - p['build_ms'] - p['train_ms']
assert limit == p['latest_start'] == 110000
econ_file = N.parent/'10-cross-match/economics.py'
assert sha256(econ_file.read_bytes()).hexdigest() == '9a9e31b943f25aa001b9bf0fe8f539c9fafaec5c2327f461d0e5d44b3d1a9d88'
cohort = run_path(str(econ_file))['cohort']
assert sha256(econ_file.with_name('research.py').read_bytes()).hexdigest() == 'aa2ef15706745e20d395524b59892fef483658a4c6eaf9f85f9e448db1ba5541'
receipt_file = econ_file.with_name('receipts.py')
assert sha256(receipt_file.read_bytes()).hexdigest() == '78939ac741d37fdd59cef0aeaa2883201b0105588560097e3da12170ab72f255'
receipts = run_path(str(receipt_file))


def adopted(start, closed):
    # 只对已核合法轨判窗。单测这个函数时也不得把决定前实启当作未采用。
    verify(type(closed) is bool)
    if start is not None:
        verify(integer(start) >= p['decision'])
    if start is not None and start <= limit:
        return 'yes'
    return 'no' if closed else 'unknown'


def funds(plan, paid_in):
    balance = plan['wood'] - plan['held'] - plan['price']
    credited = balance + plan['deposit']
    if paid_in in (None, plan['decision']):
        return balance, credited
    exact = credited if paid_in < plan['decision'] else balance
    return exact, exact


def expansion(rows, second, *, plan=None):
    p = globals()['p'] if plan is None else plan
    # 只接已授权的六局完整观察。先按 ER1 原件核全员，ER2 也不能绕过原件校验。
    # 协议层把冲突转成空业务体的 409，不输出部分行或比例。
    verify(type(rows) is list and all(type(r) is dict for r in rows))
    integer(second)
    try:
        # 先锁 ER1 固定条款和白名单列。只调库存不能改变截止或计划工期。
        receipts['R']['verified_economy'](dict(ec, rows=rows, plan=p))
    except (KeyError, TypeError, IndexError, OverflowError) as error:
        raise ValueError('invalid observation') from error
    table = []
    for row in sorted(rows, key=lambda r: r['game']):
        low, high = funds(p, row['deposit_ms'])
        free = low if low == high else None
        durations = (p['research_ms'][0], second)
        tech = max(durations) if row['slots'] == 2 else sum(durations)
        first = p['decision']+max(tech, p['build_ms'])+p['train_ms']
        eligible = (False if first > p['deadline'] or high < 0 else
                    True if low >= 0 else None)
        use = adopted(row['start'], row['work_closed']) if eligible else 'na'
        delivery = row['delivered']
        arrived = delivery <= p['deadline'] if delivery is not None else None
        table.append((row['game'], free, first, eligible, row['start'], delivery, use, arrived))
    return table


def rates(table):
    # 保留分子分母。不可算留空，不化成 0。
    used = [r[6] for r in table if r[6] in ('yes','no')]
    arrivals = [r[7] for r in table if r[3] is True and r[7] is not None]
    return ((used.count('yes'), len(used)) if used else None,
            (sum(arrivals), len(arrivals)) if arrivals else None)


second = p['research_ms'][1]
base = expansion(ec['rows'], second)
data = cases['expansion']['response']['data']
assert (data['rule'], data['snapshot'], data['branch']) == ('ER1', 'Econ-1', 'observed')
keys = ('match','free_wood_less_price','earliest_ms','eligible','start_ms','arrival_ms','adopt','on_time')
assert base == [tuple(r[k] for k in keys) for r in data['rows']]
assert rates(base) == ((1,2),(2,3))
alt = expansion(ec['rows'], 36000)
assert rates(alt) == (None, None) and all(r[3] is False for r in alt)
assert alt[3][1] is None and [r[2] for r in alt] == [146000,146000,166000,146000,146000,146000]

for start, positive in ((100000,True),(110000,True),(110001,False),(111000,False),(None,False)):
    for closed in (True, False):
        test = deepcopy(ec['rows'])
        test[-1].update(start=start, work_closed=closed)
        values = expansion(test, second)
        assert values[:-1] == base[:-1] and values[-1][7] is False
        assert values[-1][6] == ('yes' if positive else 'no' if closed else 'unknown')
        assert rates(values) == ((2,2) if positive else (1,2) if closed else (1,1), (2,3))
for bad in (True, False, 100000.0, -1, '110000'):
    refused(adopted, bad, True)
for bad in (1, 0, 'false', None):
    refused(adopted, 100000, bad)


def stamp(ms):
    return '未证' if ms is None else str(ms)


def display(r, *, plan=None):
    p = globals()['p'] if plan is None else plan
    game, free, first, eligible, start, delivered = r[:6]
    def amount(n):
        return f'+{n}' if n > 0 else str(n).replace('-', '−')
    money = ' 或 '.join(map(amount, funds(p, None))) if free is None else amount(free)
    reason = ('时间否决' if first > p['deadline'] else '同刻缺序' if eligible is None else
              '资金不足' if not eligible else '合格')
    return [game, money, str(first), reason, stamp(start), stamp(delivered)]


def same(a, b):
    # 避免布尔量被当成统计整数。
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


# 13C 第九版实录。序号从 1 起，按任务和落页定位，另校实际读数。
html = sha256((N/'index.html').read_bytes()).hexdigest()
assert html == 'f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14'


def reader(role, width):
    log = json.loads((N/'visits'/f'{role}-{width}.json').read_bytes())
    assert log['offline'] is True and integer(log['status']) == 0 and not log['errors']
    assert (log['version'], log['width'], log['role']) == (html, width, role)

    def at(number, case, route, *, kind="check"):
        rec = log['results'][number-1]
        assert kind in ('check','mark') and (rec['kind'], rec['route'], rec['id']) == (kind, '#'+route, 'AC'+case)
        if kind == 'check':
            assert same(rec['expected'], rec['actual']), (role, width, number)
        return rec
    return at


ferry = cases['baseline']['response']['data']
assert (ferry['snapshot'], ferry['branch']) == ('Ferry-1','observed')
third, = (r for r in ferry['rows'] if r['match'] == 'FG-03')
assert (third['window'], third['root'], third['route']) == (1, 'm4', 'outer')
assert third['start_ms'] == third['deadline_ms'] - third['travel_ms'] == 1518000
assert third['arrival_ms'] == third['deadline_ms'] == 1560000

for width in (390, 1440):
    match = reader('match', width)
    logs = [match(i, '024', 'M04') for i in range(240,243)]
    assert 'a9 · 首代 · 25:34' in logs[0]['actual'][4]
    assert logs[1]['label'] == '换代停止跟随' and logs[1]['actual'] is True
    assert logs[2]['label'] == '回原代仍在同刻' and logs[2]['actual'] is True
    research = reader('study', width)
    for i, route, used in ((65,'近路','否'),(66,'外路','是')):
        rec = research(i,'049','M04')
        assert rec['heading'].startswith('FG-03/A')
        assert rec['actual'][4:10] == ['42000 毫秒', '1518000 毫秒 · '+route, '1560000 毫秒',
                                      '0 毫秒',used,'是']
    for i in (103,104):
        assert same(research(i,'051','M01')['actual'], ['#M01',False,0])
    for begin, branch, visible, scores in (
            (107, '03 改近路', ['FG-03/A'], ['0/1','0/1','1/1']),
            (123, '03 路径未知', [], ['不可算','不可算','1/1'])):
        expected = ['#M07', True, [branch,'只看反例','按局'], visible, scores]
        assert same(research(begin,'050','M07')['actual'], expected)
        for step, topic in enumerate(('更名与增删','单位谱系','补丁生效范围')):
            offset = begin+2+step*(5 if visible else 6)
            other = research(offset,'048','W04')
            assert topic in other['label'] and same(other['actual'], [[],False])
            assert research(offset+1,'050','W04')['actual'] == ['#W04','true']
            assert research(offset+2,'048','K02')['actual'] == [
                '#K02','跨局对照 · 所选 FG-03 · '+branch,scores]
            assert same(research(offset+3,'050','M07')['actual'], expected)
    assert same(research(156,'048','K02')['actual'], [['4/6','3/5','3/6'],True,False])
    econ = reader('economy', width)
    er1 = [display(r) for r in base]
    er2 = [r+[f'{a[2]} · 时间否决'] for r,a in zip(er1,alt)]
    assert econ(172,'061','M07')['actual'] == er1
    assert econ(189,'061','W04')['actual'] == er2
    assert econ(197,'061','W04')['actual'] == er1
    for i, page in ((170,'M07'),(187,'W04'),(191,'K02'),(195,'W04')):
        fields = econ(i,'061',page)['actual'][1]
        assert fields[:4] == ['采用1/2·按期2/3','合格01、05、06','01/01、06','01、05/01、05、06']
        assert ('采用—·按期—' in fields) == (i in (187,191))
    assert econ(199,'061','M04')['actual'][1] == ['EC-05','实启覆盖不全','原字段start','扩建下令·101000']
    assert econ(203,'061','M04')['actual'][1] == ['EC-05','02:23.000·143000','原字段delivered','首件按期']
print('sampling guard, 09–10–13 EC-06, AC024/048–051/061 re-read 390/1440 OK')

# D08 · 先验证整轨，再解释闭窗。变更样本只在内存中演算，不计作页面实走。
def changed(index, **fields):
    rows = deepcopy(ec['rows'])
    rows[index].update(fields)
    return rows


def reject_observation(rows):
    for duration in (second, 36000):
        refused(expansion, rows, duration)


for start in (99998, 99999):
    for closed in (False, True):
        refused(adopted, start, closed)
        reject_observation(changed(5, start=start, work_closed=closed))
# 只核决定下界还不够。下令在决定之后、无实启、无首件时也要核其余已知时点。
for patch in (dict(order=True), dict(order=101001), dict(start=-1), dict(start=126001),
              dict(work_closed=1), dict(building_done=100500), dict(building_done=130001),
              dict(tech_done=True), dict(tech_done=130001), dict(first_work=129999),
              dict(first_work=140001), dict(delivered=True), dict(delivered=120000)):
    reject_observation(changed(0, **patch))
reject_observation(changed(4, start=100999))  # 已过决定，仍早于本局下令 101000
reject_observation(changed(1, tech_done=99999))  # 无资格且没有下游证据也不能放过
reject_observation(changed(5, tech_done=146001))  # 只知交付上界
reject_observation(changed(5, first_work=121000, tech_done=121001, delivered=None))
reject_observation(changed(0, start=None, building_done=99999, work_closed=False))
reject_observation(changed(1, game='EC-03'))
reject_observation(ec['rows'][:-1])
missing = deepcopy(ec['rows'])
del missing[0]['start']
reject_observation(missing)
assert expansion(list(reversed(ec['rows'])), second) == base
assert expansion(changed(3, deposit_ms=None), second) == base
assert rates(expansion(changed(5, delivered=None), second)) == ((1,2), (2,2))
assert rates(expansion(changed(5, tech_done=100000, building_done=120000), second)) == rates(base)
assert [r[5:] for r in alt] == [(r[5], 'na', r[7]) for r in base]

# EC-05 未见实启。技术并行，只有同线后效与闭窗空扫描矛盾。
for col in ('building_done','first_work','delivered','tech_done'):
    for at in (109999, 110000, 110001):
        for closed in (False, True):
            rows = changed(4, work_closed=closed, **{col:at})
            if closed and col != 'tech_done' and at <= limit:
                reject_observation(rows)
            else:
                table = expansion(rows, second)
                assert table[4][6] == ('no' if closed else 'unknown')
                assert rates(table) == ((1,3) if closed else (1,2), (2,3))

# 用 10 的离线受理演算核协议结果。内存中替换本次载入的题和来源读权，退出时恢复。
research_read = receipts['research']
access = receipts['R']['dat']()['grants']['ec']
request = cases['expansion']['request']
prefix = dict(request, key='prefix.06', body={'view':'prefix','match':'EC-06'})
saved = {}
expected = research_read(request, access, saved)
prior_prefix = research_read(prefix, access, saved)
assert same(expected, cases['expansion']['response']) and prior_prefix['status'] == 200
assert not {'rows','start','delivered','score','work_closed'} & prior_prefix['data'].keys()


def receive(rows, status, *, old=False, denied=None, step=1):
    ledger = deepcopy(saved) if old else {}
    before = deepcopy(ledger)
    receiver = dict(access, rights=['prefix']) if denied == 'reader' else access
    env = receipts['R']['read'].__globals__
    original = env['sample']
    saved_grant = env['ec_grant']
    visits = 0

    def fresh():
        nonlocal visits
        visits += 1
        return dict(ec, rows=rows) if visits >= step else ec

    try:
        env['sample'] = fresh
        if denied == 'source':
            env['ec_grant'] = deepcopy(saved_grant)
            env['ec_grant']['rows']['EC-06']['result'] = False
        reply = research_read(request, receiver, ledger)
        assert reply['status'] == status
        assert (visits == 0 if denied else visits >= step)
        if status != 200:
            assert reply['data'] is reply['snapshot'] is None and ledger == before
        else:
            actual = expansion(rows, second)
            remote = reply['data']
            assert same(actual, [[r[k] for k in keys] for r in remote['rows']])
            assert same(rates(actual), [remote['score'][k] for k in ('adoption','arrival')])
        # 本题用编辑的单局前缀，不扩大课堂前缀的成员范围。
        assert same(research_read(prefix, access, deepcopy(saved)), prior_prefix)
    finally:
        env['sample'] = original
        env['ec_grant'] = saved_grant


for closed in (True, False):
    for start in (99998,99999):
        broken = changed(5, start=start, work_closed=closed)
        for prior_receipt in (False, True):
            receive(broken, 403, old=prior_receipt, denied='reader')
            receive(broken, 403, old=prior_receipt, denied='source')
            for step in range(1,9):
                receive(broken, 409, old=prior_receipt, step=step)
    for start in (100000,110000,110001,111000,None):
        receive(changed(5, start=start, work_closed=closed), 200)
    for col in ('building_done','first_work','delivered'):
        for at in (110000,110001):
            receive(changed(4, work_closed=closed, **{col:at}),
                    409 if closed and at==110000 else 200)
receive(changed(5, delivered=146001), 410, old=True)
receive(ec['rows'], 200, old=True)
assert same(research_read(request, access, deepcopy(saved)), expected)
print('D08: EC-06 reversed starts rejected, 10 valid variants, EC-05 scan boundaries, 403/409/410 and recovery OK')

# D09 · 受理演算结束后仍能从原场景重算驻入，转回与重建不得混淆。
assert near(roster(['B', 'A']))[2:] == (F(9, 50), True)
assert near(roster(['destroy', 'rebuild']))[2:] == (F(77, 400), False)
assert near(roster(['destroy', 'rebuild'], new_entry=True))[2:] == (F(9, 50), True)

# 80 木为页面原件。另在内存调库存，保留时序未知和两个余额界。
for stock, bounds, counts, ratios in (
        (69, (-31,-1), (0,6,0), (None,None)),
        (70, (-30,0), (3,2,1), ((1,2),(2,3))),
        (99, (-1,29), (3,2,1), ((1,2),(2,3))),
        (100, (0,30), (5,1,0), ((1,3),(2,3))),
        (80, (-20,10), (3,2,1), ((1,2),(2,3)))):
    variant = dict(p, wood=stock)
    for timing in (None, 100000):
        sample_rows = changed(3, deposit_ms=timing)
        table = expansion(sample_rows, second, plan=variant)
        assert funds(variant, timing) == bounds and table[3][1] is None
        assert tuple(sum(r[3] is outcome for r in table) for outcome in (True,False,None)) == counts
        assert rates(table) == ratios
        native = cohort(dict(ec, plan=variant, rows=sample_rows))
        assert same(table, [[r[key] for key in keys] for r in native['rows']])
        assert 'deposit_unordered' in native['rows'][3]['reasons']
        assert rates(expansion(sample_rows,36000,plan=variant)) == (None,None)
        assert [r[5] for r in table] == [r[5] for r in base]
        assert display(table[3],plan=variant)[1] == ' 或 '.join(
            (f'+{n}' if n>0 else str(n).replace('-', '−')) for n in bounds)
    assert expansion(ec['rows'], second) == base
assert expansion(ec['rows'], second, plan=dict(p,wood=100,deposit=0))[3][1:4] == (0,140000,True)
print('EC-04 inventory bounds and recovery: 69/70/99/100/80 OK')

# 同一趟原资料、前态、目标、后退和关闭，不能取另一行的展开替代。
def check_personal(width):
    fetch = reader('owner',width)
    i = 155
    bottom = ['G2','斥候',True]
    for kind, action, page, content in (
            ('knowledge','继续读外路启动窗口','K01',['外路启动窗口','25:18']),
            ('report','续读报告','M06',['F303','续投令']),
            ('exercise','继续复习','K04',['题三 · 已见，只复习','149 秒']),
            ('plan','重开赛前计划','B01',['计划 P@1','SER-3@1','SET@1']),
            ('branch','重开渡口分支','B01',['预置版 1','25:22','西坡 2 倍'])):
        other = 'knowledge' if kind=='report' else 'report'
        for mode, opened in [('直达',[]),('只开本人',[kind]),('只开他行',[other])]:
            def step(label, value, route='W01'):
                nonlocal i
                record = fetch(i,'101',route)
                assert record['label'] == f'S02 单次 {kind} {mode} {label}'
                assert same(record['actual'],value), (i,record['actual'])
                i += 1
            step('原资料',bottom)
            step('前态',[action,opened,True])
            step('目标',['#'+page,content],page)
            if kind=='exercise':
                step('揭晓',True,page)
            item = dict(desk='我的学院',action=action,row=kind,slot='svAt-'+kind,
                        expanded=True,detail=True,active=True,inside=True,hit=True,
                        ring=True,frame=True,note='')
            step('本行展开及焦点',[item,sorted(set(opened+[kind])),bottom])
            step('关闭仍在底页',['#W01',True,bottom])
    assert i == 233


for width in (390,1440):
    check_personal(width)
    trial = reader('trial',width)
    for number, page, texts in [
            (564,'M04',['26:22','东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒',
                        'C3.arrival','FG-01/A/1','渡口 · 仅为手选场景']),
            (565,'M04',['E08.order','E08.accept','E08.start','E08.arrive','1540000','1582000']),
            (568,'M06',['F411.1','F412.2','12 秒']), (569,'M06',['F411.1','F413.1','22 秒']),
            (574,'K02',['最迟 25:18','余 6 秒']), (575,'K02',['原时限讲解暂停']),
            (583,'M07',['命令根 m1','25:40']), (587,'M04',['晚交接 22 秒','实隔 42 秒'])]:
        assert same(trial(number,'045',page)['actual'], [[texts,[]]]*2)
    for number in (581,590,596,602,608,614,620,626):
        assert same(trial(number,'045','M04')['actual'], [[['25:40','26:00'],[]]]*2)
    assert trial(636,'045','M07')['actual'] == ['Ferry-1-withdraw','4/5','3/4','3/5','−1/3']
    assert reader('report',width)(9498,'027','M04')['actual'][0] == [
        'C1.plan','FG-01/A/1','首代 a9～a12','东门内侧 G/inside','1560000 毫秒含等']
    lesson = reader('lesson',width)
    assert same(lesson(870,'080','K01')['actual'], ['#K01',1])
    assert same(lesson(871,'080','M01')['actual'], ['#M01',False,True])
print('C9 390/1440 S02 30 returns, R4 originals and withdrawal OK')

# 同一解释器复调。实启、驻入、观察与抽样不能串改原件。
def replay_cases():
    original = deepcopy((old, study, ec))
    ledger = deepcopy(saved)
    for _ in range(3):
        for when, mixed in ((13500,F(19,100)), (30000,F(1,25))):
            other = deepcopy(study['rows'][1])
            other['c2']['at'] = when
            assert movement(study['rows'][0],other)[0] == [F(1,25), mixed]
            assert near(roster(['B','A']))[2:] == (F(9,50), True)
            assert near(roster(['destroy','rebuild']))[2:] == (F(77,400), False)
            assert audit(windows[::-1]) == ([4,8,4], [('W4','m')])
            assert publication(pub[::-1],fifth) == pending
        # c1 封存读数不需要 c2。后效不明或越界时不能完成双轨对照。
        left, right = (dict(c1=row['c1']) for row in study['rows'][:2])
        refused(lambda: movement(left,right,include_execution=0))
        assert movement(left,right,include_execution=False)==(F(1,25),[0,1,1,1])
        for when in (12999,13000,None,40001):
            other = deepcopy(study['rows'][1])
            other['c2']['at'] = when
            refused(movement,study['rows'][0],other)
            assert movement(left,other,include_execution=False)==(F(1,25),[0,1,1,1])
        reject_observation(changed(5,start=99999))
        for delta in (dict(decision=99999), dict(deadline=150000), dict(price=81),
                      dict(research_ms=[20000,27000]), dict(build_ms=25001), dict(train_ms=11000)):
            for duration in (second,36000):
                refused(lambda: expansion(ec['rows'],duration,plan=dict(p, **delta)))
        assert expansion(ec['rows'],second) == base
        assert same(original, (old,study,ec))
        assert ledger.keys()==saved.keys() and all(same(ledger[k],saved[k]) for k in ledger)


def check_evidence():
    # 先核原始输入，再对照 C9 的观察、送达、实启、到场、两种比较和撤回结果。
    evidence = read(N.parent/'09-ai-review/09C-vectors.json',
                    '58cb198f24911b21d2b177f93da4564d44a53e3d3e817a59885ddcd2349aae45')
    rows = {r['id']:r for r in evidence['responses'] if r['status']=='OK'}
    c1, c2, c3 = (rows[side]['cells'] for side in ('C1','C2','C3'))
    common = evidence['common']
    plan = c1['plan']
    key, = c3['arrival']
    proof = rows['C3']['proofs'][key]
    assert proof['locator']=='E08/arrival' and plan['inclusive'] is True
    assert common['task_root']==proof['task_root']==c2['move']['task_root']=='FG-01/A/1'
    assert common['units']==proof['units']==c2['move']['units']==['a9','a10','a11','a12']
    assert plan['target']==proof['target']=='G/inside'
    assert [proof['at_ms']-t for t in (plan['arrive_by_ms'],c3['gate'],c2['start'])]==[22000,12000,42000]
    assert evidence['audit_only']['C1']==['seen'] and 'seen' not in evidence['support']['slack']
    message, = c1['msg']
    assert message['valid'] is message['earliest_verified'] is True
    assert message['delivered_ms']-c1['seen']==2000
    latest = plan['arrive_by_ms']-c1['route'][1]
    assert latest==1518000 and latest-max(message['delivered_ms'],c1['free']['release_ms'])==6000
    for width in (390,1440):
        items = reader('trial',width)
        for i, page, texts in ((566,'M04',['未取地点','晚交接 22 秒','晚破口 12 秒']),
                 (567,'M04',['26:22','晚破口 12 秒','实隔 42 秒']),
                 (570,'K02',['最迟 25:18','余 6 秒']), (571,'K02',['原时限讲解暂停']),
                 (572,'M04',['25:10','25:12','时龄 2000 毫秒']), (573,'M04',['有效首报','25:12','时龄停用']),
                 (576,'M04',['25:10','时龄停用']), (577,'M04',['25:40','26:00']),
                 (634,'M06',['F411.1','四骑于 26:22 抵达东门内侧。'])):
            assert same(items(i,'045',page)['actual'], [[texts,[]]]*2)


def report_return(width):
    def pixels(values):
        return all(type(v) in (int,float) and isfinite(v) for v in values)
    owner = reader('owner',width)
    start = [width,844 if width==390 else 900]
    # #246 为同一序列的原始字框，须和 #233～244 按行、实际宽高、顺序逐次相合。
    positions = owner(246,'101','W01',kind='mark')['actual']
    assert len(positions)==12
    for i, (key, size, layout) in enumerate(positions):
        kind = ('knowledge','report','plan','branch')[i//3]
        view = start if i==0 else [844,390] if i%3==1 else [390,844]
        item = owner(233+i,'101','W01')
        assert same([key,size,item['viewport']], [kind,view,view])
        assert same(item['actual'],[kind,view,[kind]+[True]*7+['17.5px','']])
        top, bottom, ink, above, below, height = layout
        assert pixels([top,bottom,*ink,above,below,height])
        assert len(ink)==2 and top<=ink[0]<ink[1]<=above<below<=bottom
        if i==4:  # 知识返回后改选报告，再横置。旧失败只移标题也必须拒收。
            assert height>bottom-top and ink[0]==top==97.40625 and below==370.171875
            assert ink[0]-7<top
    assert same(owner(245,'101','W01')['actual'], ['#W01','G2','斥候',True])

    # M04 独立一趟。用实录里的原句、按钮、详情和实际视口，不能从 W01 拼接。
    common = reader('common',width)
    label = 'C9 R7 M04 大字 · report '+('指针' if width==390 else '键盘')
    def read_step(i, kind='check'):
        step = common(i,'101','M06' if i==950 else 'M04',kind=kind)
        assert step['label'].startswith(label+' ') and same(step['viewport'],start if i<955 else [844,390])
        return step['actual']
    assert same(read_step(949),['续读报告',['knowledge'],'第八版短记'])
    assert same(read_step(950),['#M06',['F303','6 秒'],0])
    first = read_step(951,'mark')
    panel, origin, opened = [1,'我的学院'], ['report','svAt-report','续读报告'], ['knowledge','report']
    assert same(read_step(952),[panel,origin,True,True,True,opened,True,True,True,True,'','#M04','双汊渡口',True])
    assert first['location']==origin and first['note']=='' and first['open'] is first['readable'] is True
    value = '按 G1 / F1 / T1 / V1 / R1 从第 03 章 F303 续读。玩家二的续投令早于首轮最后一车被毁 6 秒。'
    facts = ['report','svAt-report','双汊渡口 · 第 03 章','续读报告','17.5px',True,True,True,4,
             True,True,True,True,True,'',False]
    for index, view in ((953,start),(955,[844,390])):
        box = read_step(index,'mark')
        expected_facts = facts[:-1]+[view[0]>=960]
        visible = [0,1,2] if index==953 else [0,1]
        assert same([box['view'],box['facts'],box['visible']],[view,expected_facts,visible])
        assert box['text']==first['text']==value
        assert same(read_step(index+1),[view,expected_facts,True,opened,'#M04',panel])
        assert pixels(box['port']) and pixels(box['row'])
        x,y,r,b = box['port']
        assert 0<=x<r<=view[0] and 0<=y<b<=view[1]
        def within(rect, gap=0):
            assert pixels(rect)
            x0,y0,x1,y1 = rect
            return x+gap<=x0<x1<=r-gap and y+gap<=y0<y1<=b-gap
        ring = facts[8]
        assert len(box['headline']) and all(within(rect) for rect in box['headline'])
        assert len(box['details'])==len(visible) and all(within(rect) for rect in box['details'])
        assert within(box['button'],ring)
        assert box['row'][3]-box['row'][1]>b-y or within(box['row'])
        if index==955:
            assert box['headline'][0][1]==116.40625 and b-box['button'][3]-ring==0.234375
            assert not within(box['button'],ring+0.25)

    shell = reader('shell',width)
    for i, case, expected_value in (
            (818,'101',[['knowledge'],'本次仅临时输入']),
            (820,'002',['#M04','E08.start','W','a11',1,'post']),
            (827,'101',[opened,'']), (847,'105',[True,False]),
            (849,'105',[True,True,True,'svContinue/report']), (853,'105',True),
            (980,'105',['svNote','改选私注，焦点不能跳回',True]),
            (981,'101',['#M04','access',True,'']), (982,'002',['#M04','E08.start','W','a11',1,'post']),
            (983,'101',['',[]]), (987,'105',[False,0,0,'当前内容不可用',False])):
        assert same(shell(i,case,'M04')['actual'],expected_value)
    for i, size in ((826,[844,390]), (845,[320,190]), (851,[156,240])):
        state = shell(i,'105','M04')['actual']
        assert state['title']==facts[2] and state['action']==['svContinue','report']
        assert same(state['view'],size) and state['details']==origin[1]
        assert all(state[k] is True for k in ('open','readable','inkInside','inkClear','focus','visible','hit'))


check_evidence()
report_return(390)
report_return(1440)
replay_cases()
print('C9: 09C source, S02 W01 and M04 report, AC105, three replays and registered ER1 terms OK')
