"""009 T068/069 教学推演。每函数只复算同名行的判据切片。
默认同版、有权、同域、连续且身份已核。未决 None、空集合和有证零分开。
整数游戏毫秒，半开段，非整数率用 Fraction。独立输入，不读旧程序。
"""
from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import product
from math import floor, ceil
from pathlib import Path
from statistics import median


def ratio(n, d):
    return Q(n, d) if d else None


def length(spans):
    end, total = None, 0
    for a, b in sorted(spans):
        assert type(a) is type(b) is int and a <= b
        end = a if end is None else max(a, end)
        total += max(0, b - end)
        end = max(end, b)
    return total


def p90(values):
    return sorted(values)[ceil(Q(9, 10) * len(values)) - 1] if values else None


def sense(candidates, anchor, judges, complete=True):
    pool = sorted(set(candidates) & (set(candidates) if anchor is None else {anchor}))
    agreed = len(pool) == 1 and tuple(judges) == (pool[0], pool[0])
    return pool, pool[0] if complete and agreed else None


def facets(parents, labels, unknown, excluded_pair):
    # 简化域已核父类及子类闭包。未知组为尚无阳性且阴性不全者。
    members = set(parents)
    covered = {p for p in members if labels.get(p)}
    conflicts = {p for p in covered if excluded_pair <= set(labels[p])}
    return len(members), members - covered - unknown, conflicts


def crosswalk(old, new):
    if old is None or new is None:
        return None
    kind = ("同" if old == new else "含" if new < old else "属" if old < new
            else "交" if old & new else "异")
    return kind, old - new, new - old


def scale(raw, a, b, error, mapped=False, limit=2000):
    # mapped 是 65 变换应用凭据，非 M0 可联合时段 track.aligned。
    if mapped is None:
        return None
    if mapped:
        return raw
    if type(raw) is not int or not 0 <= raw <= limit:
        return None
    value = Q(raw) * a + b
    return floor(value - error), ceil(value + error)


def domain(right, life, visible, query, searched):
    if right is not True:
        return "UNAVAILABLE"
    lo, hi = query
    clips = [(max(lo, life[0], a), min(hi, life[1], b)) for a, b in visible]
    covered = length([(a, b) for a, b in clips if a < b])
    return covered, covered == hi - lo and searched


def signal(observed, arrivals, cut, prior_full=True):
    # arrivals 为收端或本人可见时点与同刻先序证，不能传发送点。
    valid = [t for t, prior in arrivals if t < cut or (t == cut and prior is True)]
    if not valid:
        return None
    t = min(valid)
    age = None if observed is None else cut - observed
    assert observed is None or observed <= t
    return t, t if prior_full else None, age, cut - t


def segments(end, records):
    # 单人单轴，端点切片。同标签副本折叠，互斥标签不得重复累计。
    cuts = sorted({0, end} | {t for a, b, _ in records for t in (a, b) if 0 < t < end})
    counts = Counter()
    for a, b in zip(cuts, cuts[1:]):
        states = {k for lo, hi, k in records if lo <= a and b <= hi}
        counts[next(iter(states)) if len(states) == 1 else '?'] += b - a
    assert sum(counts.values()) == end
    return counts['离'], counts['离'] + counts['?']


def base(build, rows):
    values = {v for ver, kind, v in rows if build == ver and kind == '原'}
    return values.pop() if len(values) == 1 else ('冲突' if values else None)


MAX_MS = 2**63 - 1


def clock(value):
    return value if type(value) is int and 0 <= value <= MAX_MS else None


def flag(value):
    return value if type(value) is bool else None


def trigger(at, done, delay, before, end, *, details=False):
    """持续效果 [完成＋非负延迟，独立固定终点)。before 只裁同刻先序。"""
    at, done, delay, end = map(clock, (at, done, delay, end))
    before = flag(before)
    missing = [name for name, value in zip(('询问', '完成', '延迟', '终点'), (at, done, delay, end))
               if value is None]
    failed = []
    earliest = (done or 0) + (delay or 0)  # 仅作必要下界，不签出生效点
    if earliest > MAX_MS:
        missing.append('生效时刻越界')
    effective = None if done is None or delay is None else clock(earliest)
    if end is not None and at is not None and at >= end:
        failed.append('已到右端')
    if end is not None and earliest <= MAX_MS and earliest >= end:
        failed.append('无有效段')
    if at is not None and earliest <= MAX_MS:
        if at < earliest:
            failed.append('未到起点')
        elif at == earliest and before is False:
            failed.append('同刻不在先')
        elif at == earliest and before is None:
            missing.append('同刻序')
    active = False if failed else None if missing else True
    if details:
        return dict(active=active, effective=effective, failed=tuple(failed), missing=tuple(missing))
    return active


def rule(active, edges, exclusive=()):
    # 已核无缺项的单一分支。排他对无定序先保留冲突。
    pending, live, muted = set(active), set(), set()
    while pending:
        layer = {x for x in pending if not any(y in pending and z == x for y, z in edges)}
        if not layer:
            return "环"
        winners = layer - muted
        live.update(winners)
        muted.update(z for y, z in edges if y in winners)
        pending -= layer
    return "冲突" if any(set(pair) <= live for pair in exclusive) else live


def compute(armor, building, upgraded, attack=8):
    if type(armor) is not int or type(attack) is not int:
        return None
    modes = [False, True] if flag(building) is None else [building]
    effects = [False, True] if flag(upgraded) is None else [upgraded]
    result = set()
    for target, applied in product(modes, effects):
        net = max(0, attack + 2 * int(applied) - armor)
        net += max(0, 6 - 2) if target else 0
        result.add(max(1, floor(net * Q(3, 2))))
    return result


def response(grid, attack):
    values = [None if a is None else compute(a, False, False, attack).pop() for a in grid]
    return values, [None if a is None or b is None else b - a for a, b in zip(values, values[1:])]


def version(left, right, compatible=True, right_to_read=True):
    if not right_to_read:
        return "UNAVAILABLE"
    if not compatible:
        return None
    a, law_a = left
    b, law_b = right
    return (b - a if law_a == law_b else None), law_a != law_b


def pool(turns, candidate):
    # 一项一手，之前已获准公开的禁选和生效撤回；None 表示缺该手历史。
    available = unknown = 0
    for history in turns:
        if history is None:
            unknown += 1
            continue
        active = {}
        for root, target, valid in history:
            active[root] = target if valid else None
        available += candidate not in active.values()
    return available, unknown


def debit(opening, net, closing, unpriced):
    residual = opening + net - closing
    return closing - opening, residual if unpriced == 1 and residual >= 0 else None


def cash(external, paid, fee, arrival, cut, reserve, before=True):
    """一笔新转移，期初零在途、无旧预约，返回团队三项变化和期末在途。"""
    if not all(type(x) is int and x >= 0 for x in (external, paid, fee, arrival, cut, reserve)):
        return None
    assert fee <= paid
    if arrival == cut and before is None:
        return {cash(external, paid, fee, arrival, cut, reserve, order) for order in (True, False)}
    received = paid - fee if arrival < cut or arrival == cut and before else 0
    transit = paid - fee - received
    stock = external - paid + received
    return stock, stock - reserve, stock + transit, transit


def instalments(middle, payer, cut):
    """11C-trial T1～T5 的合成局。共同期初在途在两案各清一次。"""
    principal = 10 if cut >= 10000 else 0
    fee = int(principal > 0)
    reserve = int(cut >= 25000)
    carry = 5 if cut >= 20000 else 0
    baseline = carry
    outside = 7 if cut >= 20000 else 0
    received = sum(v for when, v in [(20000, 3), (middle, 1), (31000, 5)] if when <= cut)
    open_amount = principal - fee - received
    assert open_amount >= 0
    a = -principal - (reserve if payer == '甲' else 0)
    b = carry + received + outside - (reserve if payer == '乙' else 0) - baseline
    assert a + b == outside - fee - open_amount - reserve
    return a, b, a + b, open_amount, a + b + reserve + open_amount


def requires(slots, at=0, progress=0, paid=False, food=90, gold=60):
    # 12B C1 甲，两个槽都从 at 可用，单倍率，无已完成项。
    assert slots in (1, 2)
    cost = 50 if paid else 90
    if food < cost or gold < 60:
        return "缺款", max(0, cost - food), max(0, 60 - gold)
    progress_bounds = (0, min(11999, at)) if progress is None else (progress, progress)
    tail = sum((20000, 30000)) if slots == 1 else max(20000, 30000)
    return tuple(at + 12000 - p + tail for p in reversed(progress_bounds))


def footprint(origin, direction, known):
    x, y = origin
    cells = (origin, (x + direction[0], y + direction[1]))
    verdicts = [known.get(cell) for cell in cells]
    return False if False in verdicts else None if None in verdicts else True


def mapframe(heights, passable, mirror_max=4, source=(4, 2)):
    # 固定经其他锚确认的 x 轴镜像，通行由独立的有向边实测。
    a, b = mirror_max - 1, mirror_max - 3
    h = None if any(heights.get(x) is None for x in (a, b)) else heights[a] - heights[b]
    return h, None if h is None else h == source[0] - source[1], (a, b) in passable


def subject(orders, allowed):
    by_root = {}
    for root, controller, target in orders:
        by_root.setdefault(root, set()).add((controller, target))
    return {k: next(iter(v))[1] in allowed if len(v) == 1 and next(iter(v))[0] == '本人'
            else None for k, v in by_root.items()}


def opportunities(tasks, *, details=False, exhaustive=True, allow_wait=False):
    """一行一独立根。三列默认完整，第四列可逐根指定有无穷尽证明。
    原题 t 为唯一可启点。允许等待的题 t 为释放下界，另求不早于 t 的见证。
    """
    rows = []
    for index, task in enumerate(tasks):
        t, intervals, control = task[:3]
        complete = flag(task[3] if len(task) == 4 else exhaustive) is True
        t, control = clock(t), flag(control)
        failed, missing = [], []
        if t is None:
            missing.append('释放')
        if control is None:
            missing.append('控制')
        if control is False:
            failed.append('无控制')
        if intervals is None:
            complete = False
            missing.append('起点集合')
        valid = []
        for a, b in intervals or ():
            if clock(a) is None or clock(b) is None or b < a:
                missing.append('区间错形')
                complete = False
            elif b > a:
                valid.append((a, b))
        if not complete:
            missing.append('穷尽证明')
        witness = None
        if t is not None:
            witness = min((max(t, a) for a, b in valid if t < b and (allow_wait or t >= a)), default=None)
        if complete and not valid:
            failed.append('合法起点为空')
        elif complete and t is not None and witness is None:
            failed.append('释放与起点不合')
        eligible = False if failed else True if control is True and witness is not None else None
        rows.append(dict(index=index, eligible=eligible, witness=witness, failed=tuple(failed),
                         missing=tuple(missing)))
    counts = tuple(sum(row['eligible'] is status for row in rows) for status in (True, False, None))
    return dict(summary=counts, rows=rows) if details else counts


def latency(stimulus, orders, effective, same_before=None):
    # 第一项为 W 键，另两项为 P05.0 据同一合格刺激独立取的差。
    def delta(t):
        if t is None or t < stimulus or (t == stimulus and same_before is not True):
            return None
        return t - stimulus
    valid = [(t, ok) for t, ok in orders if t >= stimulus]
    return (delta(min((t for t, _ in valid), default=None)),
            delta(min((t for t, ok in valid if ok), default=None)), delta(effective))


def steps(required, observed):
    # 该题无备选组，必要前沿为所有已完成前置、但本步未证的顶点。
    frontier, violations, pending = set(), set(), set(required)
    while pending:
        layer = {x for x in pending if not required[x] & pending}
        if not layer:
            return "环"
        for x in layer:
            if x not in observed and required[x] <= observed.keys():
                frontier.add(x)
            if x in observed:
                violations.update((p, x) for p in required[x] & observed.keys()
                                  if observed[p] >= observed[x])
        pending -= layer
    return frontier, violations


def terminal(done, deadline, closed, conflict=False):
    if conflict:
        return '冲突'
    if done is None:
        return None
    lo, hi = deadline - done[1], deadline - done[0]
    threshold = 0 if closed else 1
    return (lo, hi), True if lo >= threshold else False if hi < threshold else None


def completion(eligible, results):
    # M 仅用于有完整查空和未做依据的根，F 为其他已证失败。
    roots = set(eligible)
    c = Counter(results.get(root) for root in roots)
    n = c['S'] + c['F'] + c['M']
    assert n + c[None] == len(roots)
    return c['S'], n - c['S'], c[None], c['M'], ratio(c['S'], n), ratio(n, len(roots))


def accuracy(inputs):
    # 每行已按实际发生去副本，目标合规与题目要求的反馈两项各可未知。
    codes = ['W' if correct is False else 'U' if None in (correct, received)
             else 'C' if received else 'I' for correct, received in inputs]
    n = len(inputs) - codes.count('U')
    return tuple(ratio(codes.count(i), n) for i in 'WIC') + (ratio(n, len(inputs)),)


def efficiency(first, end, active, repeat_changed):
    # 首令出现必要迁移，第二令新增队列时计入别项。
    spans = [(max(first, a), min(end, b)) for a, b in active if b > first and a < end]
    return 1, None if repeat_changed is None else int(not repeat_changed), end-first, length(spans)


def stability(starts, finishes, latencies, bounds, limit):
    def stats(points):
        gaps = [b - a for a, b in zip(points, points[1:])]
        if not gaps:
            return None
        m = median(list(map(Q, gaps)))
        return m, median([abs(gap - m) for gap in gaps])
    padded = [bounds[0], *starts, bounds[1]]
    longest = max(b - a for a, b in zip(padded, padded[1:]))
    slow = p90(latencies)
    # 仅在其余覆盖和质量门槛已核且至少三次时给本例慢端判定。
    gate = slow <= limit if min(map(len, [starts, finishes, latencies])) >= 3 else None
    return stats(starts), stats(finishes), longest, slow, gate


def parallel(windows, passed, *, resources=True):
    # 本例每根一窗。资格不明或无共同资源均保留需求重叠，不签联合成绩。
    points = sorted({p for span in windows for p in span})
    peak = max(sum(a <= p < b for a, b in windows) for p in points)
    common = max(0, min(b for _, b in windows) - max(a for a, _ in windows))
    known = resources is True and common > 0 and (False in passed or None not in passed)
    return peak, common, int(known and all(passed)), int(known)


def switch(events, valid):
    # 每连续段内的有效动作，列任务、首输入、离开本任务的可离点。各段独立扫描。
    observed, delays = 0, []
    for seq in events:
        for (prev, _, release), (task, t, _) in zip(seq, seq[1:]):
            if prev != task:
                observed += 1
                if release is not None and release <= t:
                    delays.append(t - release)
    return observed, delays, ratio(len(delays) * 60000, length(valid)), observed == len(delays)


def visit(stimulus, intervals, gaps=(), before_exit=False):
    # 送达与离区同刻，先送达可取该点，但不延长区间。无序时两支分别重跑。
    def continuous(a, b):
        return not any(x < b and y > a for x, y in gaps)
    first = delay = None
    if stimulus is not None:
        first = min((max(stimulus, a) for a, b in intervals
                     if b > stimulus or (b == stimulus and before_exit)), default=None)
        delay = None if first is None or not continuous(stimulus, first) else first - stimulus
    ends = []
    for a, b in sorted(intervals):
        if ends and a <= ends[-1][1]:
            ends[-1][1] = max(ends[-1][1], b)
        else:
            ends.append([a, b])
    returns = [a - b if continuous(b, a) else None for (_, b), (a, _) in zip(ends, ends[1:])]
    return first, delay, length(intervals), returns


def recognition(samples):
    # 真值、独立可判资格和无提示首答。超时仅按已锁题规编码。
    classified = [(truth, answer) for truth, eligible, answer in samples
                  if eligible is True and None not in (truth, answer)]
    rates = []
    for label in (True, False):
        group = [a for truth, a in classified if truth == label]
        rates.append((len(group), ratio(group.count(not label), len(group))))
    return rates


def repair(start, end, same_order=None, observed_until=None, same_root=True, source='action.pauses'):
    if start is None or not same_root or source not in ('action.pauses', '65.interruption'):
        return None
    if end is None:
        if observed_until is None or observed_until < start:
            return None
        return "至少", observed_until - start
    if end < start or (end == start and same_order is False):
        return "拒配"
    if end == start and same_order is not True:
        return None
    return end - start


def recovery(episodes, limit, later):
    needed = [r for r, required in episodes if required is True]
    times = [r for r in needed if type(r) is int]
    n = len(times) + sum(type(r) is tuple and r[0] == "至少" and r[1] > limit for r in needed)
    return (ratio(sum(t <= limit for t in times), n), ratio(n, len(needed)), p90(times),
            ratio(later.count(True), len(later) - later.count(None)))


def loss(single, dual, comparable=True):
    a, n, u = single
    b, m, v = dual
    if not comparable or not n or not m:
        return None
    return (100 * (Q(a, n) - Q(b, m)), 100 * (Q(a, n+u) - Q(b+v, m+v)),
            100 * (Q(a+u, n+u) - Q(b, m+v)))


def load(levels, threshold, repeats):
    # 该试题其余底线均已核过，各轮为最弱线损失百分点。固定次数的顺序试验。
    high, first, continuous = None, None, True
    for level, rounds in levels:
        if sum(d is not None and d > threshold for d in rounds) >= repeats and first is None:
            first = level
        continuous &= len(rounds) >= repeats and all(d is not None and d <= threshold for d in rounds)
        if continuous:
            high = level
    return high, first


def novel(seen, group, received, locked, complete=True, same_before=None):
    if group in seen:
        return '已见'
    if not complete or (received == locked and same_before is None):
        return None
    if received is not None and (received < locked or received == locked and same_before):
        return '辅助'
    return '未见'


def mark_components(values, require_complete):
    """保留分项，不以条件短路丢失任一缺项。布尔 0/1 数字不算判据。"""
    failed = tuple(k for k, v in values.items() if v is False)
    missing = tuple(k for k, v in values.items() if flag(v) is None)
    if failed and not (require_complete and missing):
        status = 'F'
    else:
        status = 'U' if missing else 'S'
    return dict(status=status, failed=failed, missing=missing)


def historical_mark(correct, done, restored, *, eligible=True, feedback=True, approved=True):
    """T42～T44 单位投影。approved 是成绩使用资格，外层复核者另有位置索引读权。"""
    if approved is not True or eligible is not True:
        reason = ('成绩权未证' if approved is not True else '无机会' if eligible is False else '机会待核')
        return dict(status='-', failed=(), missing=(), reason=reason)
    inputs = {'判分': correct, '实操': done, '恢复': restored}
    if feedback is not True:
        inputs['反馈'] = None
    return mark_components(inputs, require_complete=True)


def score(rows):
    c = Counter(row['status'] for row in rows)
    s, f, u = c['S'], c['F'], c['U']
    n = s + f
    return dict(S=s, F=f, U=u, excluded=c['-'], rate=ratio(s, n), coverage=ratio(n, n + u),
                bounds=(ratio(s, n + u), ratio(s + u, n + u)))


def historical_slot(row):
    """T42 末位缺值复算。其余三位完整且已核。固定甲期、第4位、独立图3。
    输入为审查者依法取得的位级投影。曝光索引不借成绩授权，不处理别题或申诉。
    """
    if row.get('approved') is not True:
        return historical_mark(None, None, None, approved=False)
    identity = dict(slot=4, order=4, attempt_key='答4', learner='甲', period='甲期',
                    phase='延迟', skill='双线恢复', series='组3', match='图3',
                    known=True, exposure_ok=True, shown=True, mode='未见迁移',
                    locked_first=True, live=True, hint=False, matched=True, equivalent=True,
                    absent=False)
    day = row.get('day')
    if type(day) not in (int, Q) or not 7 <= day <= 14:
        return dict(status='-', reason='时距不符或待核', failed=(), missing=())
    for name, expected in identity.items():
        if type(row.get(name)) is not type(expected) or row[name] != expected:
            return dict(status='-', reason=name, failed=(), missing=())
    return historical_mark(row.get('correct'), row.get('done'), row.get('restored'),
                           eligible=row.get('opportunity'), feedback=row.get('feedback'))


def transfer(trials, *, details=False, approved=True, requires_repair=True):
    """仅合并同一修订、同一时距、同一要求下去重后的任务。每根身份取清单位置。
    默认必需完成且恢复，无恢复义务另起一批。资格含跨库、间隔、匹配及锁后至反馈期间无辅助。
    """
    if approved is not True:
        return 'UNAVAILABLE'
    rows = []
    for index, (strength, eligibility, completed, recovered) in enumerate(trials):
        if eligibility == '未见' and strength in ('轻', '重'):
            values = {'实操': completed}
            if requires_repair is True:
                values['恢复'] = recovered
            elif requires_repair is not False:
                values['恢复要求'] = None
            mark = mark_components(values, require_complete=False)
        else:
            reason = eligibility if eligibility != '未见' else '档位待核'
            mark = dict(status='-', failed=(), missing=(), reason=reason or '资格待核')
        rows.append(dict(index=index, strength=strength, **mark))
    groups = {s: score(r for r in rows if r['strength'] == s) for s in ('轻', '重')}
    weak, strong = (groups[k]['rate'] for k in ('轻', '重'))
    delta = 100 * (strong - weak) if None not in (strong, weak) else None
    total = score(rows)
    summary = len(rows), total['S'] + total['F'], total['rate'], delta
    return dict(summary=summary, rows=rows, groups=groups, total=total) if details else summary


def notice(receipt, report, personal, same_clock=True):
    if personal and same_clock and None not in (receipt, report) and report > receipt:
        return report - receipt
    return None


def trend(early, late, minimum, matched=True, censored=False):
    valid = matched and not censored and min(len(early), len(late)) >= minimum
    return p90(late) - p90(early) if valid else None


def check_c01():
    """第二版按所有可行补值、逐点交集和独立题规核对三个入口。"""
    T, F, U = True, False, None
    states = (T, F, U)

    def variants(x, universe):
        return (x,) if x is not None else universe

    def fixed(possible):
        choices = set(possible)
        return next(iter(choices)) if len(choices) == 1 else U

    # 单独已知的硬右端不随延迟平移。小域中未知取 0～5，覆盖早、同刻、晚三侧。
    n_trigger = 0
    for t, done, delay, before, end in product(range(5), (U, 0, 1, 3), (U, 0, 2), states, range(5)):
        expected = fixed(t < end and (d + lag < t or d + lag == t and prior)
                         for d, lag, prior in product(variants(done, range(6)),
                                                      variants(delay, range(6)), variants(before, (T, F))))
        record = trigger(t, done, delay, before, end, details=T)
        assert trigger(t, done, delay, before, end) is expected is record['active']
        assert ('延迟' in record['missing']) == (delay is U)
        n_trigger += 1
    for t in (7999, 8000, 8001):
        record = trigger(t, 5000, U, T, 8000, details=T)
        assert record['active'] is (None if t < 8000 else False)
        assert compute(3, T, record['active']) == ({13, 16} if t < 8000 else {13})
        assert record['missing'] == ('延迟',)
        if t >= 8000:
            assert record['failed'] == ('已到右端',)
            # 该项到期不再压制独立的基础项。缺失的延迟仍留在规则反查中。
            assert rule({'基础'}, [('升级', '基础')]) == {'基础'}
    assert trigger(5000, 5000, False, T, 8000) is U
    assert trigger(8000, 5000, U, T, U) is U
    assert trigger(8000, 5000, 0, T, 8001) is T
    assert trigger(8000, 5000, 0, T, 8000) is F

    # 点集穷尽与否不影响已经存在的见证。不能用未命中代替已排除。
    n_tasks = 0
    for spans, t, control, full, wait in product(
            ([], [(2, 2)], [(0, 2), (4, 6)]), (U, 0, 1, 2, 3, 4, 5, 6), states, (T, F), (T, F)):
        points = {p for a, b in spans for p in range(a, b)}
        allowed = None if t is U else (set(range(t, 7)) if wait else {t})
        hit = set() if allowed is None else points & allowed
        if control is F or (full and (not points or allowed is not None and not hit)):
            expected = F
        elif hit and control is T:
            expected = T
        else:
            expected = U
        tasks = [(t, spans, control, full)]
        audit = opportunities(tasks, allow_wait=wait, details=T)
        assert audit['rows'][0]['eligible'] is expected
        assert ('释放' in audit['rows'][0]['missing']) == (t is U)
        assert audit['rows'][0]['witness'] == min(hit, default=None)
        assert audit['summary'] == tuple(int(expected is v) for v in states)
        n_tasks += 1
    assert opportunities([(U, [], T)]) == (0, 1, 0)
    assert opportunities([(U, [], T)], exhaustive=F) == (0, 0, 1)
    assert opportunities([(U, U, T)]) == (0, 0, 1)
    assert opportunities([(U, [], F)], details=T)['rows'][0]['failed'] == ('无控制', '合法起点为空')
    # 10A 外路仅可在收报、可调均具备后启动，路程非零。缺耗时仍可用 1ms 下限
    # 证明无解，不把下限误作保证。把外路的含等末点转为整数半开段。
    readings = (U, 0, 1518000, 1518001, 1560000)
    n_outer = 0
    for receipt, release, deadline, duration in product(
            readings, readings, (U, 1560000), (U, 42000, 1560001)):
        earliest_bound = max(receipt or 0, release or 0)
        spans = None
        if deadline is not U:
            upper = deadline - (duration if duration is not U else 1)
            if upper < earliest_bound:
                spans = []
            elif duration is not U:
                spans = [(earliest_bound, upper + 1)]
        available = max(receipt, release) if None not in (receipt, release) else None
        case = opportunities([(available, spans, T)], allow_wait=T, details=T)['rows'][0]
        excluded = deadline is not U and (
            duration is not U and duration > deadline or
            any(x is not U and x + (duration or 1) > deadline for x in (receipt, release)))
        complete = None not in (receipt, release, duration, deadline)
        assert case['eligible'] is (F if excluded else T if complete else U)
        n_outer += 1
    # 同一分派，只重建已核适格根。旧无槽和待核均不能记个人漏做。
    for t, slots, full, n in [(U, [], T, 1), (U, [], F, 1), (2, [(2, 3)], T, 2)]:
        tasks = [(1, [(1, 2)], T), (t, slots, T, full)]
        eligible = [r['index'] for r in opportunities(tasks, details=T)['rows'] if r['eligible'] is T]
        assert completion(eligible, {0: 'S', 1: 'M'})[4] == Q(1, n)

    # 逐格用未知的所有布尔补值复核双项合取。独立三项题先验齐备，再合判。
    for done, restored in product(states, repeat=2):
        expected = fixed(all(v) for v in product(variants(done, (T, F)), variants(restored, (T, F))))
        item = [('重', '未见', done, restored)]
        result = transfer(item, details=T)
        assert transfer(item) == result['summary'] == (
            1, int(expected is not U), Q(int(expected)) if expected is not U else U, U)
        mark = result['rows'][0]
        assert mark['status'] == {True: 'S', False: 'F', None: 'U'}[expected]
        for correct in states:
            values = (correct, done, restored)
            historical = historical_mark(*values)
            assert historical['status'] == ('U' if U in values else 'S' if all(values) else 'F')
            for test, fields, checks in [(mark, ('实操', '恢复'), values[1:]),
                                         (historical, ('判分', '实操', '恢复'), values)]:
                for key, v in (('missing', U), ('failed', F)):
                    assert test[key] == tuple(k for k, x in zip(fields, checks) if x is v)
    assert transfer([('重', '未见', T, U)], requires_repair=F)[2] == 1
    assert transfer([('重', '未见', T, 0)])[1] == 0
    assert transfer([('重', '未见', 1, T)])[1] == 0
    assert transfer([('重', U, F, F)])[1] == 0
    # 历史 T43 的五种条件，以及缺证后恢复。三项中任意一项缺失不能放行。
    checks = [dict(eligible=F), dict(eligible=U), dict(feedback=F), dict(restored=F), dict()]
    marks = [historical_mark(**dict(dict(correct=T, done=T, restored=T), **v)) for v in checks]
    assert [m['status'] for m in marks] == ['-', '-', 'U', 'F', 'S']
    assert score(marks) == dict(S=1, F=1, U=1, excluded=2, rate=Q(1, 2), coverage=Q(2, 3),
                                bounds=(Q(1, 3), Q(2, 3)))
    assert historical_mark(T, U, F)['status'] == 'U'
    assert historical_mark(T, T, F)['status'] == 'F'
    assert historical_mark(T, T, T, approved=F)['status'] == '-'
    old = dict(slot=4, order=4, attempt_key='答4', learner='甲', period='甲期', phase='延迟',
               day=9, skill='双线恢复', series='组3', match='图3', known=T, exposure_ok=T,
               shown=T, approved=T, mode='未见迁移', locked_first=T, live=T, opportunity=T,
               hint=F, matched=T, equivalent=T, absent=F, feedback=T, correct=T, done=T, restored=T)
    original = old.copy()
    assert len(old) == 26 and historical_slot(old)['status'] == 'S'
    for key in old:
        expected = 'U' if key in ('feedback', 'correct', 'done', 'restored') else '-'
        assert historical_slot(dict(old, **{key: None}))['status'] == expected
        assert historical_slot({k: v for k, v in old.items() if k != key})['status'] == expected
    assert historical_slot(dict(old, day=Q(14001, 1000)))['status'] == '-'
    # T44 相邻条件：未证资源、倒序反馈、判据不明、未获权，不改变旧答。
    assert parallel([(140000, 160000), (144000, 155000)], [F, T], resources=U) == (2, 11000, 0, 0)
    assert repair(163000, 162000) == '拒配'
    assert historical_slot(dict(old, correct='待裁决'))['status'] == 'U'
    assert transfer([], approved=None) == 'UNAVAILABLE' and old == original
    # 实操终点被撤，但恢复慢 1 ms 独立成立。删失下界也可证明超期。
    assert completion([1], {})[4] is U
    for duration in (repair(10000, 15001), repair(10000, U, observed_until=15001)):
        rate, coverage, *_ = recovery([(duration, T)], 5000, [])
        assert (rate, coverage) == (0, 1)
        assert transfer([('重', '未见', U, rate == 1)]) == (1, 1, Q(0), U)
    trials = [('轻', '未见', T, T)] * 2 + [('重', '未见', T, T)]
    for done, restored, expected in [
            (T, F, (4, 4, Q(3, 4), Q(-50))), (U, F, (4, 4, Q(3, 4), Q(-50))),
            (U, U, (4, 3, Q(1), Q(0))), (F, U, (4, 4, Q(3, 4), Q(-50))),
            (T, T, (4, 4, Q(1), Q(0)))]:
        batch = trials + [('重', '未见', done, restored)]
        assert transfer(batch) == transfer(batch[::-1]) == expected
        if done is restored is U:
            assert transfer(batch, details=T)['groups']['重']['bounds'] == (Q(1, 2), Q(1))
    # X18.d 只核迁移对取用的影响。资格、普通排课各自已有必要的身份和独立授权。
    # 排课的受控诊断有独立根，不把诊断题位和真实新局任务合并。
    def use_cases(promotion, planning, attempts):
        result = {}
        if promotion is True:
            result['X18.d.1'] = transfer(attempts)
        if planning is True:
            result['X18.d.4'] = completion([1, 2], {1: 'F', 2: 'S'})
            result['X18.d.5'] = load([(2, [10, 10])], 15, 2)
        return result or 'UNAVAILABLE'

    for promotion, planning in product((T, F), repeat=2):
        before = use_cases(promotion, planning, trials + [('重', '未见', U, F)])
        after = use_cases(promotion, planning, trials + [('重', '未见', U, U)])
        if not promotion and not planning:
            assert before == after == 'UNAVAILABLE'
            continue
        assert ('X18.d.1' in before) == promotion
        assert ('X18.d.4' in before) == ('X18.d.5' in before) == planning
        if planning:
            assert before['X18.d.4'] == after['X18.d.4'] and before['X18.d.4'][4] == Q(1, 2)
            assert before['X18.d.5'] == after['X18.d.5'] == (2, U)
        if promotion:
            assert before['X18.d.1'][1:3] == (4, Q(3, 4))
            assert after['X18.d.1'][1:3] == (3, Q(1))
    print(f'C-01 | trigger {n_trigger} | opportunities {n_tasks} + 10A {n_outer} | dual 9 | historical 27 | T42 26x2 | rights 4')


def check():
    # 每个函数至少有两种输入。每案预期为独立手算，正序及反序重取均须相符。
    cases = {}

    def verify(f, *pairs):
        assert len(pairs) >= 2 and f.__name__ not in cases
        assert len(set(repr(args) for args, _ in pairs)) == len(pairs)
        cases[f.__name__] = f, pairs

    T, F, U = True, False, None
    names, judges = ['手', '风', '手'], ['手', '手']
    verify(sense, ((names, '手', judges), (['手'], '手')),
           ((names, U, judges), (['手', '风'], U)),
           ((names, '手', ['手', '风']), (['手'], U)))
    pair = {'采', '闲'}
    verify(facets, ((['甲', '甲', '乙'], {'甲': {'采', '扰'}}, set(), pair), (2, {'乙'}, set())),
           ((['甲', '乙'], {'甲': pair}, {'乙'}, pair), (2, set(), {'甲'})))
    old = {'无工', '等待'}
    verify(crosswalk, ((old, old), ('同', set(), set())),
           ((old, {'无工'}), ('含', {'等待'}, set())), ((old, U), U))
    verify(scale, ((1000, 2, 100, 5), (2095, 2105)),
           (((2095, 2105), 2, 100, 5, T), (2095, 2105)),
           ((1000, 2, 100, 5, U), U), ((2001, 2, 100, 5), U), ((1, Q(1, 3), 0, 0), (0, 1)),
           ((100, 0, 300, 0), (300, 300)), ((150, 0, 300, 0), (300, 300)))
    life = (400000, 460000)
    win = (400000, 410000)
    verify(domain, ((T, life, [(405000, 410000)], win, T), (5000, F)),
           ((F, life, [win], win, T), "UNAVAILABLE"),
           ((T, life, [win], win, T), (10000, T)), ((T, life, [win], win, F), (10000, F)))
    verify(signal, ((110000, [(118000, T)], 120000), (118000, 118000, 10000, 2000)),
           ((110000, [(120000, U)], 120000), U), ((110000, [], 120000), U),
           ((U, [(118000, T)], 120000, F), (118000, U, U, 2000)),
           ((760000, [(772000, T)], 760000), U),
           ((760000, [(772000, T)], 774000), (772000, 772000, 14000, 2000)))
    records = [(0, 6000, '原')] * 2 + [(6000, 9000, '离')]
    verify(segments, ((10000, records), (3000, 4000)),
           ((10000, records + [(9000, 10000, '原')]), (3000, 3000)),
           ((10000, records + [(9000, 10000, s) for s in ['原', '离']]), (3000, 4000)))
    observed = [('G1', '测', 15000), ('G2', '原', 12000)]
    verify(base, (('G1', observed + [('G1', '原', 30000)]), 30000), (('G1', observed), U),
           (('G1', [('G1', '原', 30000), ('G1', '原', 31000)]), '冲突'))
    verify(trigger, ((5000, 5000, 0, T, 8000), T), ((5000, 5000, U, T, 8000), U),
           ((8000, 5000, 0, T, 8000), F), ((5000, 5000, 0, U, 8000), U))
    edges = [('甲', '乙'), ('乙', '丙')]
    verify(rule, (('甲乙丙', edges), {'甲', '丙'}), (('乙丙', edges), {'乙'}),
           (({8, 10}, [], [(8, 10)]), '冲突'), (('甲乙丙', edges + [('丙', '甲')]), '环'))
    verify(compute, ((3, T, F), {13}), ((3, T, T), {16}), ((3, U, F), {7, 13}),
           ((3, F, F), {7}), ((3, F, T), {10}))
    verify(response, ((range(3, 10), 8), ([7, 6, 4, 3, 1, 1, 1], [-1, -2, -1, -2, 0, 0])),
           (([5, U, 7], 8), ([4, U, 1], [U, U])))
    left = (42000, '畅')
    verify(version, ((left, (50000, '畅')), (8000, F)), ((left, (42000, '限')), (U, T)),
           ((left, left, F), U), ((left, left, T, F), "UNAVAILABLE"))
    ban = [('a', '甲', T)]
    verify(pool, (([ban] * 3 + [[], []], '甲'), (2, 0)), (([[]] * 5, '甲'), (5, 0)),
           (([ban + [('a', '甲', F)], U], '甲'), (1, 1)))
    verify(debit, ((100, 10, 80, 1), (-20, 30)), ((100, 10, 80, 2), (-20, U)))
    on, late = (6, 6, 6, 0), (-3, -3, 6, 9)
    verify(cash, ((7, 10, 1, 100, 100, 0), on), ((7, 10, 1, 101, 100, 0), late),
           ((7, 10, 1, 101, 100, 2), (-3, -5, 6, 9)),
           ((7, 10, 1, 100, 100, 0, U), {on, late}),
           ((7, 10, 1, 100, 100, F), U), ((7, 10, 1, 100.0, 100, 0), U))
    verify(requires, ((2,), (42000, 42000)), ((1,), (62000, 62000)),
           ((2, 5000, U, T, 50), (42000, 47000)), ((2, 5000, 2000, T, 50), (45000, 45000)),
           ((2, 5000, 2000, T, 49), ('缺款', 1, 0)))
    known = {(1, 1): T, (1, 2): T, (2, 1): F}
    verify(footprint, (((1, 1), (0, 1), known), T), (((1, 1), (1, 0), known), F),
           (((1, 1), (1, 0), {(1, 1): T}), U))
    road = {(3, 1)}
    verify(mapframe, (({3: 4, 1: 2}, road), (2, T, T)), (({3: 2, 1: 4}, road), (-2, F, T)),
           (({3: 4}, road), (U, U, T)), (({3: 4, 1: 2}, set()), (2, T, F)))
    k0 = set(cases)
    target = (7, 1)
    verify(subject, (([(1, '本人', target)] * 2, {target}), {1: T}),
           (([(1, '本人', (7, 2))], {target}), {1: F}), (([(1, U, (7, 2))], {target}), {1: U}))
    openings = [(0, 4000), (8000, 10000)]
    verify(opportunities, (([(1, openings, T), (2, openings, T), (0, [], T), (3, openings, U)],),
                            (2, 1, 1)),
           (([(6000, openings, T)],), (0, 1, 0)), (([(8000, openings, T)],), (1, 0, 0)))
    verify(latency, ((144000, [(146000, F), (147000, T)], 152000), (2000, 3000, 8000)),
           ((144000, [], 152000), (U, U, 8000)),
           ((1512000, [], U), (U, U, U)), ((1, [(1, T)], U), (U, U, U)))
    required = {'甲': set(), '乙': set(), '丙': {'甲', '乙'}}
    verify(steps, ((required, {'甲': 2, '乙': 1, '丙': 3}), (set(), set())),
           ((required, {'乙': 1, '丙': 3}), ({'甲'}, set())),
           ((required, {'甲': 4, '乙': 1, '丙': 3}), (set(), {('甲', '丙')})))
    verify(terminal, (((162000, 162000), 160000, F), ((-2000, -2000), F)),
           (((159500, 159500), 160000, F), ((500, 500), T)),
           (((160000, 160000), 160000, F), ((0, 0), F)),
           (((160000, 160000), 160000, T), ((0, 0), T)),
           (((159999, 160001), 160000, F), ((-1, 1), U)), ((U, 160000, F), U),
           ((U, 160000, F, T), '冲突'))
    verify(completion, ((range(5), dict(enumerate('SSSM'))), (3, 1, 1, 1, Q(3, 4), Q(4, 5))),
           (([1], {}), (0, 0, 1, 0, U, Q(0))), (([], {}), (0, 0, 0, 0, U, U)))
    inputs = [(T, T), (T, T), (F, U)]
    verify(accuracy, ((inputs + [(T, F)],), (Q(1, 4), Q(1, 4), Q(1, 2), Q(1))),
           ((inputs + [(T, U)],), (Q(1, 3), Q(0), Q(2, 3), Q(3, 4))))
    work = [(11000, 13000), (12000, 14000)]
    verify(efficiency, ((10000, 14000, work, F), (1, 1, 4000, 3000)),
           ((10000, 14000, work, T), (1, 0, 4000, 3000)))
    verify(stability, (([0, 100, 400], [50, 150, 450], [100, 200, 900], [0, 500], 500),
                       ((Q(200), Q(100)), (Q(200), Q(100)), 300, 900, F)),
           (([0], [50], [100], [0, 500], 500), (U, U, 500, 100, U)))
    lines = [(140000, 160000), (144000, 155000)]
    verify(parallel, ((lines, [F, T]), (2, 11000, 0, 1)),
           (([(155000, 160000), lines[1]], [T, T]), (1, 0, 0, 0)),
           ((lines, [U, T]), (2, 11000, 0, 0)), ((lines, [F, U]), (2, 11000, 0, 1)))
    seq = [('A', 135000, 140000), ('B', 146000, 153000), ('A', 156000, U)]
    valid = [(130000, 160000)]
    verify(switch, (([seq], valid), (2, [6000, 3000], Q(4), T)),
           (([[('A', 135000, U), *seq[1:]]], valid), (2, [3000], Q(2), F)),
           (([seq[:1], seq[1:]], [(130000, 141000), (142000, 160000)]),
            (1, [3000], Q(60, 29), T)))
    verify(visit, ((144000, [(149000, 150000)]), (149000, 5000, 1000, [])),
           ((U, [(149000, 150000)]), (U, U, 1000, [])),
           ((144000, [(143000, 150000)]), (144000, 0, 7000, [])),
           ((144000, [(149000, 150000)], [(145000, 148000)]), (149000, U, 1000, [])),
           ((144000, [(143000, 145000), (144000, 146000), (149000, 150000)]),
            (144000, 0, 4000, [3000])))
    trials = [(T, T, T), (T, T, T), (F, T, F), (F, T, T)]
    verify(recognition, ((trials + [(T, T, F)],), [(3, Q(1, 3)), (2, Q(1, 2))]),
           ((trials + [(T, F, F)],), [(2, Q(0)), (2, Q(1, 2))]))
    verify(repair, ((148000, 162000), 14000), ((U, 162000), U),
           ((148000, 162000, U, U, T, 'act.holes'), U),
           ((148000, U, U, 160000), ("至少", 12000)),
           ((1, 1, T), 0), ((1, 1, U), U), ((1, 1, F), "拒配"), ((2, 1), "拒配"),
           ((1, 2, U, U, F), U))
    verify(recovery, (([(1, T), (3, T), (U, T)], 2, [T, F]), (Q(1, 2), Q(2, 3), 3, Q(1, 2))),
           (([(1, T), (3, F), (U, T)], 2, []), (Q(1), Q(1, 2), 1, U)))
    verify(loss, (((19, 20, 0), (15, 20, 0)), (Q(20), Q(20), Q(20))),
           (((8, 10, 0), (9, 10, 0)), (Q(-10), Q(-10), Q(-10))),
           (((9, 10, 0), (6, 6, 4)), (Q(-10), Q(-10), Q(30))),
           (((9, 10, 0), (0, 0, 4)), U))
    verify(load, (([(2, [10, 10]), (3, [20, 20])], 15, 2), (2, 3)),
           (([(2, [0])], 15, 2), (U, U)))
    verify(novel, ((set(), '甲', 15000, 14000), '未见'), ((set(), '甲', 14000, 14000), U),
           ((set(), '甲', 13000, 14000), '辅助'), (({'甲'}, '甲', U, 14000), '已见'),
           ((set(), '甲', U, 14000, F), U))
    first = [('轻', '未见', T, T)] * 2 + [('重', '未见', T, T), ('重', '未见', T, F)]
    verify(transfer, ((first,), (4, 4, Q(3, 4), Q(-50))),
           (([('重', '已见', T, T)],), (1, 0, U, U)))
    verify(notice, ((100000, 103000, T), 3000), ((100000, 103000, F), U))
    early = [2000] * 8 + [4000, 60000]
    late = [2000] * 8 + [8000, 60000]
    verify(trend, ((early, late, 10), 4000), ((early, late, 10, F), U),
           ((early, late[:-1], 10), U), ((early, late, 10, T, T), U))

    with Path(__file__).with_suffix(".csv").open(encoding="utf-8", newline="") as stream:
        table = list(csv.reader(stream))
    assert table[0] == '键,供给与边界,取证与实读,分量与量纲,推演与仲裁,缺口与失效,正例,反例'.split(',')
    assert len(table) == len(cases) + 1 == 41 and len(k0) == 19
    assert all(len(r) == 8 and all(r) and r[-2] != r[-1] for r in table[1:])
    assert {r[0] for r in table[1:]} == {('k0.' if name in k0 else 'k1.') + name for name in cases}

    def same(x, y):
        if type(x) is not type(y):
            return False
        if isinstance(x, (tuple, list)):
            return len(x) == len(y) and all(same(a, b) for a, b in zip(x, y))
        if isinstance(x, dict):
            return x.keys() == y.keys() and all(same(x[i], y[i]) for i in x)
        return x == y

    vectors = [(f, args, expected) for f, pairs in cases.values() for args, expected in pairs]
    for batch in (vectors, reversed(vectors)):
        for f, args, expected in batch:
            got = f(*args)
            assert same(got, expected), (f.__name__, args, got, expected)

    def replay(a_feedback, b_feedback, eye, gap=False):
        # X06.b：取同一批实际反馈，计组资格与镜头证据分别重取。
        prompt = signal(144000, [(144000, T)], 144000)[0]
        delay = latency(prompt, [(146000, T)], b_feedback)
        b_view = visit(prompt, [(149000, 150000)], [(145000, 148000)] if gap else []) if eye else U
        results = []
        for t, d in ((a_feedback, 160000), (b_feedback, 155000)):
            endpoint = terminal((t, t) if t is not None else U, d, F)
            results.append(endpoint[1] if endpoint is not None else U)
        return delay[0], b_view and b_view[1], parallel(lines, results)[2:], repair(148000, a_feedback)

    assert replay(162000, 152000, T) == (2000, 5000, (0, 1), 14000)
    assert replay(162000, 152000, T, T) == replay(162000, 152000, F) == (2000, U, (0, 1), 14000)
    assert replay(162000, U, F)[2] == (0, 1)
    assert replay(U, 152000, F)[2] == replay(U, U, F)[2] == (0, 0)
    assert replay(159500, 152000, F) == (2000, U, (1, 1), 11500)
    eye = [(149000, 151000), (154000, 156000)]
    assert {visit(151000, eye, (), order)[1] for order in (T, F)} == {0, 3000}
    assert visit(150000, eye, [(152000, 153000)]) == (150000, 0, 4000, [U])
    # 两个到款时点未能区分时，团队可用差未明，甲承担预约则两支均违反甲的底线。
    for owner, expected in [
        ('乙', [(-10, 10, 0, 5, 6), (-10, 9, -1, 6, 6)]),
        ('甲', [(-11, 11, 0, 5, 6), (-11, 10, -1, 6, 6)]),
    ]:
        outcomes = [instalments(t, owner, 30000) for t in (30000, 30001)]
        assert outcomes == expected and all(r[0] < -10 for r in outcomes) == (owner == '甲')
        for middle in (30000, 30001):
            points = sorted({10000, 20000, 25000, 30000, middle, 31000})
            usable = [instalments(middle, owner, t)[2] for t in points]
            assert usable[-1] == 5
            assert min(t for t, v in zip(points, usable) if v >= 0) == 20000
            assert min(t for i, t in enumerate(points) if min(usable[i:]) >= 0) == middle
    # EDT3 只证前缀所见。不得借位置、人数附加战术意图。
    for seen, allowed in ((87000, T), (97000, F), (90000, F)):
        prefix = signal(seen, [(seen, U)], 90000)
        assert (prefix is not U) == allowed
    # F1 教学对照。实际决定、推演和真实终点分别计算。无权不进入候选。
    def ferry(receipt, release, planned, watch):
        if watch is not True:
            return 'UNAVAILABLE'
        latest = 1560000 - ceil(Q(84000, 2))
        free = max(receipt, release) if None not in (receipt, release) else U
        return latest, latest - free if free is not U else U, latest - planned
    assert ferry(1512000, 1512000, 1522000, T) == (1518000, 6000, -4000)
    assert ferry(1522000, 1512000, 1540000, T) == (1518000, -4000, -22000)
    assert ferry(1512000, U, 1540000, T) == (1518000, U, -22000)
    assert ferry(1512000, 1512000, 1540000, F) == 'UNAVAILABLE'
    actual = ferry(1512000, 1512000, 1540000, T)
    assert actual == (1518000, 6000, -22000)
    for stay_required, relief, may_leave in [(T, F, F), (T, T, T), (F, F, T)]:
        assert (actual[1] >= 0 and (not stay_required or relief)) == may_leave
    assert terminal((1582000, 1582000), 1560000, T) == ((-22000, -22000), F)
    check_c01()
    print(f'11C2-K01 | 19+21 keys | {len(vectors)} vectors x 2 | X06.b + T1-T5 + F1 OK')


if __name__ == "__main__":
    check()
