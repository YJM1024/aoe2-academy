"""009 T078，投资两窗与亏后回正。只读作用域内的课堂输入，整数游戏毫秒。"""
from hashlib import sha256
from itertools import product, accumulate
import json

FIRST = '11.invest/2.first'
HELD = '11.invest/2.held'
RETURN = '11.loss-return/1'
KEYS = (FIRST, HELD, RETURN)
HI = 2**63 - 1


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def stamp(value):
    return sha256(wire(value).encode()).hexdigest()


def ticks(t):
    return type(t) is int and 0 <= t <= HI


def seq(row):
    return type(row) in (tuple, list)


class EvidenceError(Exception):
    pass


def require(valid, code):
    if not valid:
        raise EvidenceError(code)


def table(source, rows, lo, hi):
    """按首投重开同窗。B/D 已经重置累计差，K23/K67 从该笔起积。"""
    require(source in ('B', 'K23', 'K67', 'D'), 'SOURCE')
    if type(rows) is dict and source == 'K23':
        require(all(ticks(t) for t in rows), 'CLOCK')
        rows = [(t, rows[t]) for t in sorted(rows) if lo <= t <= hi]
    require(seq(rows), 'ROWS')
    out = {}
    previous = -1
    for row in rows:
        require(seq(row) and row and ticks(row[0]), 'CLOCK')
        t = row[0]
        require(t > previous, 'ORDER')
        previous = t
        if t < lo or t > hi:
            continue
        require(len(row) == (3 if source == 'K67' else 2), 'ARITY')
        require(all(v is None or type(v) is int and -HI-1 <= v <= HI for v in row[1:]), 'QUANTITY')
        out[t] = tuple(row[1:])
    return out


def differences(source, book):
    return [None if None in values else values[0] - (values[1] if source == 'K67' else 0)
            for values in book.values()]


def cumulative(source, series):
    if source in ('B', 'D'):
        return series
    total, out = 0, []
    for value in series:
        total = None if value is None or total is None else total + value
        out.append(total)
    return out


def signs(source, book):
    """完整变点表，缺量独立且取原输入整数域。只枚举可达的符号，不估算金额。"""
    vals = differences(source, book)
    if source in ('B', 'D'):
        yield from product(*[(False, True) if v is None else (v >= 0,) for v in vals])
        return
    # 增量缺点后传播全部可达整数余额，按符号分支裁切。同一前缀下
    # 余额区间与增量区间相加仍是无洞整数区间，因此无需猜测缺款数。
    if None not in vals:
        yield tuple(x >= 0 for x in accumulate(vals))
        return

    def extent(value):
        return (-HI-1, HI) if value is None else (value, value)

    possible = [(0, 0, 0)]
    for row in book.values():
        low, high = extent(row[0])
        if source == 'K67':
            a, b = extent(row[1])
            low -= b
            high -= a
        next_part = []
        for start, end, path in possible:
            left, right = start+low, end+high
            if left < 0:
                next_part.append((left, min(-1, right), 2*path))
            if right >= 0:
                next_part.append((max(0, left), right, 2*path+1))
        possible = next_part
        require(len(possible) <= 4096 and len(possible)*len(vals) <= 1_000_000, 'SCENARIOS')
    for low, high, path in possible:
        yield tuple(bool(path & (1 << i)) for i in reversed(range(len(vals))))


def alternatives(source, book, worlds, start, end):
    if worlds is None:
        yield from signs(source, book)
        return
    # 一整套合法现金流代表一景。保持时钟对齐及原来所有已知分量。
    require(seq(worlds) and worlds, 'EMPTY_SET')
    for scenario in worlds:
        if seq(scenario) or type(scenario) is dict:
            require(len(scenario) <= 16384, 'SIZE')
        candidate = table(source, scenario, start, end)
        require(tuple(candidate) == tuple(book), 'MISALIGNED')
        for t, group in candidate.items():
            require(all(x is not None and (y is None or x == y)
                        for x, y in zip(group, book[t])), 'INCONSISTENT')
        yield from signs(source, candidate)


def windows(times, ok, complete, take):
    """对一条可行轨迹顺扫、逆扫。take 登记分量级实际取用。"""
    first = next((t for t, v in zip(times, ok) if take(FIRST, t, v)), None)
    held = None
    if complete:
        for t, v in zip(reversed(times), reversed(ok)):
            if not take(HELD, t, v):
                break
            held = t
    negative, recovery = False, None
    for t, v in zip(times, ok):
        if not take(RETURN, t, v):
            negative = True
        elif negative:
            recovery = t
            break
    return first, held, recovery, negative


def evaluate(source, values, *, spent, cutoff, first_due=None, held_due=None,
             complete=True, permit=True, baseline=True, through=None, worlds=None,
             revisions=None, generation=1, scope='lesson/W/wood', edition='11.invest/2'):
    """首笔支出独立作证。输入是同题、同单位、同景已对齐的阶梯账。
    已证无投资用 False。缺证用 None。worlds 仅接已核穷尽的整条联动补全。
    """
    if permit is not True or not ticks(generation) or not generation:
        return {'status': 'UNAVAILABLE'}
    if edition != '11.invest/2':
        return {'status': 'STALE'}
    if spent is False:
        return {'status': 'NOT_APPLICABLE', 'gate': 'NA'}
    if spent is None or baseline is not True or cutoff is None:
        return {'status': 'MISSING', 'gate': 'PENDING',
                'need': [k for k, v in (('spent', spent is None), ('baseline', baseline is not True),
                                       ('cutoff', cutoff is None)) if v]}
    try:
        require(type(scope) is str and scope.strip(), 'SCOPE')
        require(seq(spent) and len(spent) == 2 and ticks(spent[0])
                and ticks(spent[1]) and spent[1] > 0, 'SPENT')
        start, amount = spent
        require(ticks(cutoff) and start <= cutoff, 'CUTOFF')
        first_due = cutoff if first_due is None else first_due
        held_due = cutoff if held_due is None else held_due
        require(ticks(first_due) and ticks(held_due), 'DUE')
        require(type(complete) is bool, 'COVERAGE')
        if (seq(values) or type(values) is dict) and len(values) > 16384:
            return {'status': 'UNSUPPORTED', 'reason': 'SIZE', 'gate': 'PENDING'}
        end = cutoff if through is None else through
        require(ticks(end) and start <= end <= cutoff and (not complete or end == cutoff), 'THROUGH')
        if not complete and through == cutoff:
            return {'status': 'CONFLICT', 'reason': 'THROUGH', 'gate': 'PENDING'}
        book = table(source, values, start, end)
        if start not in book:
            return {'status': 'MISSING', 'gate': 'PENDING', 'need': ['at_first_debit']}
        times = tuple(book)
        end = times[-1] if not complete and through is None else end
        versions = {} if revisions is None else revisions
        require(type(versions) is dict and
                all(type(k) is str and type(v) is str and v.strip() for k, v in versions.items()),
                'REVISION')
        # 可核的教学容量，不截尾、不抽景。联动时只按显式同景枚举。
        gaps = sum(None in group for group in book.values())
        if ((worlds is None and gaps > 12) or
                (worlds is not None and seq(worlds) and len(worlds) > 4096)):
            return {'status': 'UNSUPPORTED', 'reason': 'SCENARIOS', 'gate': 'PENDING'}
        reads = {k: set() for k in KEYS}
        def take(part, t, value):
            reads[part].add(t)
            return value

        possible, gates = set(), set()
        for number, signs_row in enumerate(alternatives(source, book, worlds, start, end), 1):
            if number > 4096 or number * len(times) > 1_000_000:
                return {'status': 'UNSUPPORTED', 'reason': 'SCENARIOS', 'gate': 'PENDING'}
            first, held, back, loss = windows(times, signs_row, complete, take)
            possible.add((first, held, back, loss))
            if complete:
                passed = first is not None and first <= first_due and held is not None and held <= held_due
                gates.add('PASS' if passed else 'FAIL')
            else:
                # 截断不签持续，但已过首次期限、已跌回等仍可独立否决。
                miss = first_due < start or held_due < start or (
                    first > first_due if first is not None else end >= first_due)
                # 每条已知阶梯延续至下一变点前一毫秒，最后一条含证据末点。
                right = [t-1 for t in times[1:]] + [end]
                late_loss = any(not v and r >= held_due for r, v in zip(right, signs_row))
                gates.add('FAIL' if miss or late_loss else 'PENDING')
        gate = next(iter(gates)) if len(gates) == 1 else 'PENDING'

        def part(index):
            choices = {item[index] for item in possible}
            if len(choices) != 1:
                return 'PENDING', None
            value = next(iter(choices))
            if value is not None:
                return 'FOUND', value
            if not complete:
                return 'PENDING', None
            if index == 2:
                losses = {item[3] for item in possible}
                if len(losses) > 1:
                    return 'PENDING', None
                if not losses.pop():
                    return 'NO_LOSS', None
            return 'ABSENT', None
        outcomes = [part(i) for i in range(3)]
        values_ms = [v for _, v in outcomes]
        known = cumulative(source, differences(source, book))

        # 先在账簿层验全行，再分别记录消费者实读。K 的累计点依赖全部前驱流水。
        graph = {key: ['scope', 'spent', 'baseline', 'clock'] for key in KEYS}
        raw = dict(scope=[scope, generation, source, edition], spent=[start, amount],
                   baseline=baseline, clock=[times, end, cutoff, complete],
                   limits=[first_due, held_due])
        if worlds is not None:
            raw['constraint'] = [list(table(source, branch, start, end).items()) for branch in worlds]
        for index, t in enumerate(times):
            raw[f'row/{t}'] = book[t]
            deps = [f'row/{t}']
            if source in ('K23','K67') and index:
                deps.append(f'net/{times[index-1]}')
            if worlds is not None:
                deps.append('constraint')
            graph[f'net/{t}'] = deps
        for key in KEYS:
            graph[key].extend(f'net/{t}' for t in sorted(reads[key]))
        graph['joint.invest'] = [FIRST, HELD, *(f'net/{t}' for t in times)]
        graph['joint'] = ['joint.invest', RETURN]
        graph['gate'] = ['limits', 'joint.invest']
        graph['X08.b.2'] = [FIRST, HELD, 'gate']
        graph['X08.c.2'] = ['X08.b.2']
        graph['X11.b.1'] = ['X08.c.2']
        refs = {k: stamp([k, versions.get(k), value]) for k, value in raw.items()}
        def signature(name):
            if name not in refs:
                refs[name] = stamp([name, versions.get(name),
                                    [(k, signature(k)) for k in graph[name]]])
            return refs[name]
        for t in times:
            signature(f'net/{t}')
        for name in graph:
            signature(name)
        triples = sorted({s[:3] for s in possible},
                         key=lambda row: tuple(HI+1 if x is None else x for x in row))
        status = 'PARTIAL' if not complete or None in known else 'OK'
        return dict(status=status, gate=gate, first_ms=values_ms[0], held_ms=values_ms[1],
                    after_loss_ms=values_ms[2], states=dict(zip(KEYS, (s for s, _ in outcomes))),
                    joint=[list(v) for v in triples] if complete else [],
                    net=list(map(list, zip(times, known))), spent=list(spent),
                    reads=graph, refs=refs)
    except EvidenceError as exc:
        if str(exc) in ('SCENARIOS','SIZE'):
            return {'status': 'UNSUPPORTED', 'reason': str(exc), 'gate': 'PENDING'}
        return {'status': 'CONFLICT' if str(exc) in ('ORDER','INCONSISTENT') else 'INVALID',
                'reason':str(exc), 'gate':'PENDING'}


def audit(path):
    """独立反验。用集合最小值求三种时点，不调用顺扫和逆扫。"""
    above = {t for t, x in path if x >= 0}
    losses = {t for t, x in path if x < 0}
    first = min(above, default=None)
    held = min((t for t in above if not any(u > t for u in losses)), default=None)
    back = min((t for t in above if any(u < t for u in losses)), default=None)
    return first, held, back


def course():
    # 卷面支出从独立扣付记录取。为四种录入方式分别构造同一账。
    times = (0, 10000, 20000, 30000)
    hold = [-10, 0, 0, 0]
    def compare(action):
        change = [x-y for x, y in zip(action, hold)]
        totals = list(accumulate(change))
        return [('K67', list(zip(times, action, hold))), ('K23', dict(zip(times, change))),
                ('D', list(zip(times, totals))), ('B', list(zip(times, totals)))]
    receipt = {}
    for paid, want in ((11, [10000,30000,10000]), (10, [0,30000,30000]), (9, [0,30000,30000])):
        for src, book in compare([-paid,10,-15,25]):
            out = evaluate(src, book, spent=(0,paid), cutoff=30000, first_due=10000)
            assert out['joint'] == [want] and out['gate'] == 'PASS'
            assert evaluate(src, book, spent=(0,paid), cutoff=30000,
                            first_due=9999)['gate'] == ('PASS' if paid < 11 else 'FAIL')
            assert evaluate(src, book, spent=(0,paid), cutoff=30000,
                            held_due=29999)['gate'] == 'FAIL'
        receipt[str(paid)] = dict(net=out['net'], joint=out['joint'], gate=out['gate'])

    different = losses = all_positive = 0
    for trace in product((-1, 0, 1), repeat=4):
        action = [trace[0]-10] + [v-u for u, v in zip(trace, trace[1:])]
        expected = audit(list(zip(times, trace)))
        if min(trace) < 0:
            losses += 1
            different += expected[0] != expected[2]
        else:
            all_positive += 1
            assert expected == (0, 0, None)
        for src, book in compare(action):
            out = evaluate(src, book, spent=(0,10-trace[0]), cutoff=30000)
            assert out['joint'] == [list(expected)] and out['gate'] == (
                'PASS' if trace[-1] >= 0 else 'FAIL')
            assert (out['states'][RETURN] == 'NO_LOSS') == (min(trace) >= 0)
    assert (losses, different, all_positive) == (65, 38, 16)
    return dict(cases=receipt, with_loss=losses, difference=different, never_negative=all_positive)


def missing():
    # D 的空读数按所有独立符号补齐，逐条核同场可成立的联合输出与硬线。
    ledgers = paths = 0
    for n in range(1, 5):
        times = list(range(0, n*10000, 10000))
        for row in product((-1,0,1,None), repeat=n):
            actual = evaluate('D', list(zip(times, row)), spent=(0,10), cutoff=times[-1],
                              first_due=10000, held_due=20000)
            expected = set()
            for values in product(*[(-1,0) if x is None else (x,) for x in row]):
                expected.add(audit(list(zip(times, values))))
                paths += 1
            assert set(map(tuple, actual['joint'])) == expected
            allowed = {x is not None and x <= 10000 and y is not None and y <= 20000
                       for x, y, _ in expected}
            want = 'PENDING' if len(allowed) > 1 else 'PASS' if True in allowed else 'FAIL'
            assert actual['gate'] == want
            ledgers += 1
    assert (ledgers, paths) == (340,780)
    clock = [0,10000,20000,30000]
    def d(row):
        return list(zip(clock, row))
    holes = d([-60, None, None, 20])
    free = evaluate('D', holes, spent=(0,60), cutoff=30000)
    legal = [d([-60, 10, 0, 20]), d([-60, -3, -2, 20])]
    bound = evaluate('D', holes, spent=(0,60), cutoff=30000, worlds=legal)
    assert len(free['joint']) == 4 and [10000,20000,10000] not in free['joint']
    assert bound['joint'] == [[10000]*3, [30000]*3]
    bad = evaluate('D', holes, spent=(0,60), cutoff=30000, worlds=[d([-59,0,0,20])])
    assert bad['status']=='CONFLICT'
    # 增量补全另用有界整数暴力对照。这里每期已知增量至多 1，四点越过阈值
    # 的任意可达符号组合，均可在缺项取 -10…10 时重建。
    checked = 0
    for values in product((-1, 0, 1, None), repeat=4):
        if values.count(None) not in (1,2):
            continue
        rows = product(*[(range(-10,11) if v is None else [v]) for v in values])
        expected = {audit(list(zip(clock, accumulate(row)))) for row in rows}
        for kind, ledger in (('K23', d(values)), ('K67', [(t,v,0) for t,v in d(values)])):
            got = evaluate(kind, ledger, spent=(0,10), cutoff=30000)
            assert set(map(tuple, got['joint'])) == expected
            checked += 1
    return dict(D=ledgers, completions=paths, increments=checked, linked=bound['joint'])


def edges():
    # 截断试验逐个整数毫秒独算，不按程序中的分段端点取值。
    checked = 0
    for v in product((-1, 0, 1), repeat=3):
        for first_due, held_due in product((0,9,10,11,19,20,21,22), repeat=2):
            out = evaluate('D', list(zip((0,10,20), v)), spent=(0,10), cutoff=30,
                           first_due=first_due, held_due=held_due, complete=False, through=21)
            good = [i for i in range(22) if v[i//10] >= 0]
            miss = (first_due <= 21 and not any(i <= first_due for i in good)
                    or any(i not in good for i in range(held_due,22)))
            assert out['gate'] == ('FAIL' if miss else 'PENDING')
            assert out['held_ms'] is None and out['first_ms'] == min(good, default=None)
            checked += 1

    def verify(rows, **args):
        opts = dict(spent=(0,10), cutoff=30) | args
        return evaluate('D', rows, **opts)

    row = [(0,0),(10,-1),(20,1)]
    assert verify(row, complete=False, through=30)['status'] == 'CONFLICT'
    assert verify(row, complete=False)['states'][HELD] == 'PENDING'
    assert verify(row, cutoff=19)['gate'] == 'FAIL'
    assert verify(row, cutoff=20)['gate'] == 'PASS'
    assert verify([(10,0),(10,1)], spent=(10,5))['status']=='CONFLICT'
    assert verify([(0,-10),(10,0),(20,10)],spent=(10,10))['first_ms']==10
    assert verify(None, spent=False) == {'status':'NOT_APPLICABLE', 'gate':'NA'}
    assert verify(row, spent=None)['status'] == verify(row, baseline=None)['status'] == 'MISSING'
    assert verify(row, spent=(0,0))['status'] == verify([(True,1)])['status'] == 'INVALID'
    assert verify([(0,0),(30,-1),(31,3)])['held_ms'] is None
    assert verify([(0,0),(30,1),(31,-1)])['held_ms'] == 0
    assert verify([(0,-1),(30,-1),(31,2)],cutoff=31)['joint'] == [[31,31,31]]
    assert verify([(0,0),(1,-1),(2,1),(3,-1),(4,0)])['joint'] == [[0,4,2]]
    large = evaluate('K23', [(0,HI), (1,HI), (2,None)], spent=(0,1), cutoff=2)
    assert large['joint'] == [[0,0,None]]
    assert verify([(0,-1),(2,0),(4,-1)],cutoff=HI)['joint'] == [[2,None,2]]
    assert verify([(x, None) for x in range(13)])['status'] == 'UNSUPPORTED'
    assert verify([(x,x) for x in range(16385)])['status'] == 'UNSUPPORTED'
    long_book = [(i, -1 if i==0 else 1) for i in range(2000)]
    assert evaluate('K23', long_book, spent=(0,1), cutoff=2000)['joint'] == [[1,1,1]]
    for token in (False, None, 1, 0, 'yes'):
        assert verify(None, permit=token, edition='old') == {'status':'UNAVAILABLE'}
    assert verify(None, edition='old') == {'status':'STALE'}
    return checked


def affected(report, keys):
    """在旧有权读图上反查。清单、时间索引或轨迹变动先重开整次取数。"""
    consumers = {}
    for node, deps in report['reads'].items():
        for parent in deps:
            consumers.setdefault(parent, set()).add(node)
    dirty = set(keys)
    stack = list(dirty)
    while stack:
        for node in consumers.get(stack.pop(), ()):
            if node not in dirty:
                dirty.add(node)
                stack.append(node)
    return dirty


def replay():
    src = dict(source='D', values=[(0,-60),(10000,10),(20000,-5),(30000,20)],
               spent=(0,60), cutoff=30000, first_due=10000)
    base = evaluate(**src)
    assert base['joint'] == [[10000,30000,10000]]
    assert base['reads'][FIRST][-2:] == ['net/0','net/10000']
    assert base['reads'][HELD][-2:] == ['net/20000','net/30000']
    changed = {}
    for t in (0,10000,20000,30000):
        key = f'row/{t}'
        old = affected(base,[key])
        new = evaluate(**src, revisions={key:'b'})
        assert new['joint'] == base['joint']
        assert old == {k for k,v in new['refs'].items() if base['refs'][k]!=v}
        assert (FIRST in old) == (t <= 10000)
        assert (HELD in old) == (t >= 20000)
        assert 'X11.b.1' in old
        changed[key] = sorted(old)
        # 在已冻结的旧依赖中故意删掉一条边。同值换证也必须暴露差异。
        broken = json.loads(wire(base))
        broken['reads'][f'net/{t}'].remove(key)
        assert affected(broken,[key])!=old
        update = src | {'values': [(s, None if s==t else v) for s,v in src['values']]}
        rebuilt = evaluate(**update)
        # 分量级复用。对旧签未失效的读者保留实际签名和直接读边。
        for k in base['refs'].keys()-old:
            assert rebuilt['refs'][k] == base['refs'][k]
            assert rebuilt['reads'].get(k) == base['reads'].get(k)
        assert evaluate(**src) == base
    before = evaluate(**src, permit=False)
    assert before == {'status':'UNAVAILABLE'}
    assert evaluate(**(src|{'values':[]}), permit=False) == before
    after = evaluate(**src, generation=2)
    assert after['joint']==base['joint'] and after['refs'][FIRST]!=base['refs'][FIRST]
    changed_clock = evaluate(**(src | dict(cutoff=20000)))
    assert changed_clock['gate']=='FAIL' and 'row/30000' not in changed_clock['refs']
    assert evaluate(**(src | dict(first_due=9999)))['gate']=='FAIL'
    assert evaluate(**src, revisions={RETURN:'new'})['refs']['gate']==base['refs']['gate']
    return changed


def fixtures():
    # B 的实付与净额分列。其独立两条 1 秒阶梯另设首笔扣付 5。
    for final, expected in ((-1, [1000,3000,1000]), (0, [1000,1000,1000])):
        z = evaluate('B', [(0,-5),(1000,0),(2000,final),(3000,1)],
                     spent=(0,5), cutoff=3000, held_due=2000)
        assert z['joint']==[expected] and z['gate']==('FAIL' if final<0 else 'PASS')
    rebuild = {0:-40,12000:42,14000:-8,19000:10}
    assert evaluate('K23', rebuild, spent=(0,40), cutoff=20000)['joint']==[[12000,19000,12000]]
    assert evaluate('K23', rebuild, spent=(0,40), cutoff=18000)['gate']=='FAIL'
    ledger = list(zip((0,10000,20000,30000), (-3,4,-2,3), (0,0,0,0)))
    assert evaluate('K67', ledger, spent=(0,3), cutoff=30000)['joint']==[[10000,30000,10000]]
    assert evaluate('K67', ledger, spent=(0,3), cutoff=20000)['joint']==[[10000,None,10000]]
    assert evaluate('K67', ledger[:-1], spent=(0,3), cutoff=30000,
                    complete=False)['gate']=='PENDING'
    # X14 的三万毫秒以后款项不得改变先前的底线。
    times = (10000,20000,25000,30000,30001,31000)
    cases = []
    for middle in (30000,30001):
        balances = [-10,0,-1,0 if middle==30000 else -1,0,5]
        rows = list(zip(times, balances))
        cases.append(rows)
        z = evaluate('D', rows, spent=(10000,10), cutoff=31000, held_due=30000)
        assert z['joint']==[[20000,middle,20000]]
        assert z['gate']==('PASS' if middle==30000 else 'FAIL')
    unknown = list(zip(times, (-10,0,-1,None,0,5)))
    both = evaluate('D', unknown, spent=(10000,10), cutoff=31000, held_due=30000, worlds=cases)
    assert both['first_ms']==20000 and both['gate']=='PENDING'
    return both['joint']


def run():
    if not __debug__:
        raise RuntimeError('课堂复验须保留断言')
    return dict(keys=list(KEYS), review=course(), missing=missing(),
                cutoff_checks=edges(), reverse=replay(), team=fixtures())


if __name__ == '__main__':
    print(wire(run()))
