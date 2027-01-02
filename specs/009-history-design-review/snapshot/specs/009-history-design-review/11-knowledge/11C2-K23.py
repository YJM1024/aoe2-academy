"""009 r1 T068/069，K2、K3 独立教学算例。表中同键末段即函数名。

输入按每题固定的可见前缀、许可、构建、身份和目标，互不拼局。时间为
整数游戏毫秒，工作段末开，时间界闭合。None 为未证。外部端口的教学值
只做复算，实际使用须引用原值及其证据。无网络、持久化、模型和旧程序。
除 branch、probe 显式测试错形外，入参为题内核过身份、来源及量纲的教学投影。
本题时长用非负 64 位有符号整数，剩余时差与预算余额可为负，布尔及浮点
均非整数。支出正向填额，收支变化带符号。超范围只停受影响项。
"""
from collections import Counter
from csv import DictReader
from itertools import combinations, product
from pathlib import Path


MAX = 2**63 - 1
ABSENT = object()


def integer(value):
    return type(value) is int and -MAX-1 <= value <= MAX


def admissible(**checks):
    """各适用硬条件先分别取真值。证据冲突用 None。"""
    assert checks and all(v is None or type(v) is bool for v in checks.values())
    veto = {k for k, v in checks.items() if v is False}
    missing = {k for k, v in checks.items() if v is None}
    return dict(veto=veto, missing=missing,
                state='排除' if veto else '待核' if missing else '可行')


def funding(stock, locks, demand, *, net=False, receipt=0, lock_delta=0):
    """一个交易前缀。receipt 仅含已结算的新增量，未扣锁按变化量调节。"""
    assert all(integer(n) for n in (stock, locks, demand, receipt, lock_delta))
    free = stock - (0 if net else locks) + receipt - lock_delta
    short = max(0, demand - free)
    return free, short, free if short else free - demand


def parallel_line(receipt=7000, reserved=20, independent=True):
    """@line-1，独立的预测练习。只允许规定批次起点，原线优先，停后不追开。

    原线[1000,4000)已付，建造另有工人。完工与交存按同刻先于扣款。
    缺第二笔回执时 batches 为保守下界，stop 不确定，另给可取集合。
    """
    assert integer(reserved) and 0 <= reserved <= 80 and type(independent) is bool
    assert receipt is None or (integer(receipt) and receipt >= 7000)
    if receipt is None:
        cases = [parallel_line(t, reserved, independent) for t in (7000, 7001)]
        possible = {x['batches'] for x in cases}
        stops = {x['stop'] for x in cases}
        return dict(batches=min(possible), stop=stops.pop() if len(stops) == 1 else None, possible=possible,
                    unknown=True, cases=cases)
    initial = funding(80, reserved, 80)
    available, gap, free = funding(80, reserved, 80, receipt=30)
    stop = 1000 if gap else None
    reason = ('建造缺木', gap) if gap else None
    log = [(1000, available, 0 if gap else 80, free)]
    payments = [] if gap else [(1000, '建造', 80, free)]
    new, old = [], [(1000, 4000)]
    for t, incoming in [(4000, 20), (7000, 15 + 15 * (receipt == 7000))]:
        before, old_gap, free = funding(free, reserved, 15, net=True, receipt=incoming)
        # 本题约束范围内，拒绝建造亦有足够款项续原线。
        assert old_gap == 0
        old.append((t, t + 3000))
        payments.append((t, '原线', 15, free))
        paid = 15
        if stop is None:
            _, gap, after = funding(free, reserved, 15, net=True)
            if not independent or gap:
                stop, reason = t, ('共槽', 0) if not independent else ('批次缺木', gap)
            else:
                new.append((t, t + 3000))
                free, paid = after, paid + 15
                payments.append((t, '新线', 15, free))
        log.append((t, before, paid, free))
    if 7000 < receipt <= 10000:
        log.append((receipt, free + 15, 0, free + 15))
    return dict(batches=len(new), stop=stop, reason=reason, unknown=False,
                initial_gap=initial[1], ledger=log, old=old, new=new, payments=payments)


def duration_bounds(duration, tail=0):
    """整数为定值，传闭界时未知端用 None。先验各段，再验合计。"""
    endpoints = duration if type(duration) is tuple else (duration, duration)
    if len(endpoints) != 2 or not integer(tail) or tail < 0:
        return None
    lo, hi = endpoints
    if any(x is not None and (not integer(x) or x < 0 or x > MAX-tail) for x in endpoints):
        return None
    if lo is not None and hi is not None and lo > hi:
        return None
    return tuple(x+tail if x is not None else None for x in endpoints)


def branch(required, choices, *, remaining=6000, time=4000, balance=0,
           fallback=True, capacity=True, summary=ABSENT, require_guarantee=False):
    """定长题。只收已登记信号和已核资格的首选动作。区间不得代定值。

    required 由各题先冻结。六秒题可用整数0、1作支号。动作名和可行性在
    各题映射前验，不能在这里把未获有效报告改成任意动作。红方须走 probe。
    """
    bounds = (time, time) if integer(time) and time >= 0 else None
    return _branch(required, choices, remaining=remaining, bounds=bounds,
                   balance=balance, fallback=fallback, capacity=capacity,
                   summary=summary, require_guarantee=require_guarantee)


def _branch(required, choices, *, remaining, bounds, balance, fallback, capacity,
            require_guarantee, summary=ABSENT):
    """内部只消费定长或红方已验总界。余额允许负值，禁止布尔代整数。"""
    # 输入为按授权破同分后的首选集。三支两两相交且共同集为空时，
    # common 证无固定首选，switch 对具体互斥换案仍待核。
    def signal(s):
        return type(s) is int or type(s) is str and bool(s.strip())
    try:
        registered = tuple(required)
    except TypeError:
        registered = ()
    required = {x for x in registered if signal(x)}
    valid = len(required) == len(registered)
    if type(choices) is not dict:
        choices = {}
    feasible = {s: a for s, a in choices.items()
                if signal(s) and s in required and isinstance(a, (set, frozenset)) and a
                and all(isinstance(x, str) and x.strip() for x in a)}
    absent = required - feasible.keys()
    excess = {x for x in choices if not signal(x) or x not in required}
    mapped = valid and bool(required) and not absent and not excess
    witnesses = {(a, b) for a, b in combinations(sorted(feasible, key=lambda s: (type(s).__name__, s)), 2)
                 if feasible[a].isdisjoint(feasible[b])}
    same = len({frozenset(x) for x in feasible.values()}) == 1
    changes = None
    if mapped:
        if witnesses:
            changes = True
        elif same and all(len(x) == 1 for x in feasible.values()):
            changes = False
    # 只要有明确互斥见证且映射齐全便证明存在改判。仅有重叠并列不作此断言。
    common = set.intersection(*(set(x) for x in feasible.values())) if mapped else None
    # 量词不同。全体没有共同首选，任何逐支最优方案都至少换案一次。
    needs_policy_change = not common if mapped else None
    if summary is not ABSENT and (type(summary) is not bool or summary is not changes):
        changes = needs_policy_change = None
    # 六秒题按定值，红方可传已验的整条串行总耗时闭界。单向界只证单向结论。
    assert type(require_guarantee) is bool
    if bounds is None or not integer(remaining):
        a = b = None
    else:
        low, high = bounds
        a = remaining-high if high is not None and integer(remaining-high) else None
        b = remaining-low if low is not None and integer(remaining-low) else None
    slack = a if a == b else None
    timing = ('保证' if a is not None and a >= 0 else
              '必迟' if b is not None and b < 0 else
              '失保' if a is not None and a < 0 else '待核')
    checks = dict(时限={'保证': True, '必迟': False}.get(timing),
                  预算=balance >= 0 if integer(balance) else None,
                  退路=fallback if type(fallback) is bool else None,
                  负荷=capacity if type(capacity) is bool else None,
                  映射=True if changes is not None else None)
    if require_guarantee and timing == '失保':
        checks['保证策略'] = False
    parts = admissible(**checks)
    status = ('排除' if parts['veto'] else '不查' if changes is False else
              '待核' if parts['missing'] else '候选')
    # state 仅指条件是否齐备，完整决策使用 decision。
    return dict(**parts, timing=timing, slack_bounds=(a, b), decision=status, switch=changes, common=common, witnesses=witnesses,
                needs_policy_change=needs_policy_change, missing_signals=absent, extra_signals=excess, slack=slack)


def selection(scores, *, veto=(), pending=()):
    """只对过硬线、同口径、目标均为越大越好的向量取非支配集。"""
    pool = {k: v for k, v in scores.items() if k not in veto and k not in pending}
    def dominates(a, b):
        return all(x >= y for x, y in zip(a, b, strict=True)) and a != b
    frontier = {k for k, v in pool.items() if not any(dominates(w, v) for w in pool.values())}
    return frontier, bool(set(pending) - set(veto))


def probe(false_report=None, no_report=False, *, fee=1, budget=1,
          excluded=(), fallback=True, duration=12000, payoffs=None, unavailable=(),
          start=760000, require_guarantee=False):
    """X03 红方自 760000 可动。false_report 指该方向的报文可能为假。

    默认承诺准时准确到报，no_report 表示承诺降级，含不可用及迟报。
    本例按假报方向生成复、停和可选的无。外部原文先按题号、来源、费用
    和版本验明，再按 C1 的登记表转译。excluded 只模拟漏读本题内部信号。
    无报最晚 774000 转有效保底动作。枚举项错型、重复或未登记抛 ValueError。
    unavailable 是被硬条件排除的 (真态, 动作) 对。费用为同一放弃交存根。
    start 为拟发起查证的时刻，即时行动仍以760000为父。duration 默认固定，
    传区间则按区间作答。None 和 (None,None) 都是缺双界。duration 及
    duration_gaps 保留来源，total、slack_bounds、latest_bounds 按非负域
    和下令定长2000取界。duration_error 拒算时不推界。要求保证时，对已证
    跨界另加保证策略否决。上界未知又未证必迟时仍待核。
    查费和原始预算均限0至MAX，差额和收益可负，扣费净额再核有符号范围。
    slack 是定值，区间读 slack_bounds。conditional_floor 是完整动作表的
    条件值。floor 另须时间、预算、退路、负荷都允许。并列不抹去可证数值。
    """
    known = false_report is None or type(false_report) is str and false_report in ('复', '停', '双')
    if not known or type(no_report) is not bool:
        raise ValueError('误报方向或无报许可未登记')

    def subset(items, domain):
        if type(items) not in (set, frozenset, list, tuple):
            raise ValueError('须给出标识集合或序列')
        checked = set()
        for item in items:
            typed = type(item) is str or type(item) is tuple and all(type(k) is str for k in item)
            if not typed or item not in domain or item in checked:
                raise ValueError('未登记或重复标识')
            checked.add(item)
        return checked
    assert integer(start) and 760000 <= start <= 776000
    cost = fee if integer(fee) and fee >= 0 else None
    balance = budget-cost if integer(budget) and budget >= 0 and cost is not None else None
    if payoffs is None:
        payoffs = {'复': {'追击': 0, '发展': 4}, '停': {'追击': 6, '发展': 2}}
    states = {'复', '停'}
    unavailable = subset(unavailable, set(product(states, ('追击', '发展'))))
    assert set(payoffs) == states
    assert all(set(row) == {'追击', '发展'} for row in payoffs.values())
    assert all(integer(value) for row in payoffs.values() for value in row.values())
    def evaluate(possible, *, silent=False):
        shared = set.intersection(*({a for a in payoffs[s] if (s, a) not in unavailable}
                                    for s in possible))
        # 未获有效报告与真报可假均覆盖两态，但只有前者受固定保底动作约束。
        if silent:
            shared &= {'发展'}
        score = {a: min(payoffs[s][a] for s in possible) for a in shared}
        best = max(score.values(), default=None)
        return shared, {a for a, v in score.items() if v == best}, best
    available, direct, immediate = evaluate(states)
    # 本题外部退路凭证只对应无报转发展，没有第三条独立退路。
    # 即使另给 True，也须由每一兼容状态允许该动作。
    if '发展' not in available:
        fallback = False
    compat = {s: (states.copy() if false_report in (s, '双') else {s}) for s in states}
    if no_report:
        compat['无'] = states.copy()
    required = set(compat)
    actions, choices, values = {}, {}, {}
    for s in sorted(required - subset(excluded, required)):
        actions[s], choices[s], values[s] = evaluate(compat[s], silent=s == '无')
    # 未证的查证下界只在推理时取非负域界。命令固定2000，不受缺证影响。
    # 先验原值再合计。倒置、错型或合计越界时均不得借该域界判迟。
    source = duration_bounds(duration)
    gaps, total, error = set(), None, '查证错形'
    if source is not None:
        lo, hi = source
        gaps = {name for name, x in zip(('查证下界', '查证上界'), source) if x is None}
        total = duration_bounds((0 if lo is None else lo, hi), tail=2000)
        error = '合计越界' if total is None else None
    latest = tuple(776000-x if x is not None else None for x in reversed(total)) if total else (None, None)
    result = _branch(required, choices, remaining=776000-start, bounds=total,
                    balance=balance, fallback=fallback, capacity=2-1 >= 0,
                    require_guarantee=require_guarantee)
    complete = required == values.keys() and None not in values.values()
    conditional = min(values.values()) - cost if complete and cost is not None else None
    if conditional is not None and not integer(conditional):
        conditional = None
        result['missing'].add('净额')
        if not result['veto']:
            result['state'] = '待核'
            if result['decision'] == '候选':
                result['decision'] = '待核'
    # 并列时每个同分项在该支的最坏值相同，能算数值仍不签具体换案。
    floor = None if result['veto'] or result['missing'] - {'映射'} else conditional
    scores = {'立即': (immediate,), '等待': (immediate,)} if direct else {}
    if result['decision'] == '候选':
        scores['查'] = (floor,)
    best, _ = selection(scores)
    # 委托同值早行动。未决查法未排完时不签唯一选择。
    if result['decision'] == '待核' or not best:
        pick = None
    elif '立即' in best:
        pick = next(iter(direct)) if len(direct) == 1 else direct
    else:
        pick = '查'
    return dict(**result, floor=floor, conditional_floor=conditional, choices=choices, compatible=compat, actions=actions,
                values=values, fee=cost, select=pick, immediate=immediate,
                direct=direct, latest_report=774000,
                latest_start=latest[0] if latest[0] == latest[1] else None,
                latest_bounds=latest, duration=source, total=total,
                duration_gaps=gaps, duration_error=error)


def union(spans):
    result = []
    for a, b in sorted(spans):
        if b <= a:
            continue
        if result and result[-1][1] >= a:
            a, stop = result.pop()
            b = max(b, stop)
        result.append((a, b))
    return result


def intersect(left, right):
    return union((max(a, c), min(b, d)) for a, b in left for c, d in right)


def length(spans):
    return sum(b-a for a, b in union(spans))


def production(a, b, *, end=60000, coverage=None, paid=True, actual=2, baseline=1,
               failed=False, takeover=False, distinct=True):
    """输入为正进度半开段，coverage 同时段两处可观测，已确认同品同方。"""
    assert end > 0
    seen = [(0, end)] if coverage is None else intersect(coverage, [(0, end)])
    a, b = intersect(a, seen), intersect(b, seen)
    lower = length(intersect(a, b)) if distinct else None
    exact = lower if length(seen) == end else None
    extra = actual - baseline if None not in (actual, baseline) else None
    if not distinct:
        kind = '非双设施'
    elif lower:
        kind = '扩产' if paid is True and extra is not None and extra > 0 else '并行'
    elif exact is None:
        kind = '待核'
    else:
        kind = '补位' if failed and takeover else '未并行'
    return kind, (length(a), length(b)), lower, exact, extra, (length(seen), end)


def mechanism(edges, *, target='并开'):
    """教学作用图的与／或前提。可替代线仅在同一角色已证时允许。"""
    groups = {'并开': [{'原线'}, {'新线', '替代新线'}, {'正交段'}],
              '补位': [{'原线失能'}, {'同岗接手'}]}[target]
    def reaches(active):
        return all(g & active for g in groups)
    return (reaches(edges), {edge for edge in edges if reaches(edges)
                             and not reaches(edges - {edge})})


def terrain(pass_hi, block_lo, routes, disabled=()):
    """整队通过须严格先于封口。按互不共用失效点的可用路集求最大路数。"""
    slack = None if None in (pass_hi, block_lo) else block_lo - pass_hi
    paths = [set(p) for p in routes if not set(p).intersection(disabled)]
    independent = max(n for n in range(len(paths)+1) for group in combinations(paths, n)
                      if all(a.isdisjoint(b) for a, b in combinations(group, 2)))
    return slack, slack > 0 if slack is not None and independent else None, independent


def orders(release=6000, *, shared=False, build=4000, train=5000, due=15000):
    """X08.a 固定释放。单班无中断时最早、最迟启动和生效终点。"""
    if release is None:
        return None, None, None
    start = release if shared else 0
    last = due-build-train
    finish = max(start+build, release) + train
    return start, last if finish <= due else None, finish


def cost(spans, paid, refund, max_refund, charged=0):
    """同一人，按任务根保留冲突。实付退款已按根去重。"""
    occupied = {k: length(v) for k, v in spans.items()}
    conflicts = {(a, b): length(intersect(spans[a], spans[b])) for a, b in combinations(spans, 2)}
    net = None if refund is None else paid-refund
    return occupied, conflicts, net, charged if max_refund is not None and max_refund < paid else None


def capacity(restore, single=(9, 0, 10), dual=(6, 0, 10)):
    """分线计数按 按时、未知、全部。分数精确，单位为百分点。"""
    from fractions import Fraction
    def bounds(t):
        yes, unknown, total = t
        assert 0 <= yes <= yes+unknown <= total
        if not total:
            return None
        return (Fraction(yes, total), Fraction(yes+unknown, total))
    a, b = bounds(single), bounds(dual)
    loss = (100*(a[0]-b[1]), 100*(a[1]-b[0])) if a and b else None
    slack = 6000-3000-1000-restore if restore is not None else None
    return slack, loss


def variant(release, start, *, mechanism_ok=True, exit_ok=True, shared=True):
    clash = 0 if not shared else None if release is None else max(0, release-start)
    status = admissible(作用=mechanism_ok, 退出=exit_ok, 交接=None if clash is None else clash == 0)
    return status['state'], clash


def counter(block, *, crossing=10000, ready=True, alternative_path=False, baseline=True):
    if ready is None or block is None:
        return None
    a, b = block
    return baseline and ready and a <= crossing < b and not alternative_path


def exits(reserve, start, *, deadline=9000, withdraw=1000, switch=2, exit_fee=2):
    last = None if withdraw is None else deadline-withdraw
    return last, None if last is None else last-start, reserve-switch-exit_fee


def visible(observed, delivered, cutoff, expires, *, ordered=True, allowed=True):
    if allowed is not True:
        return '不可用', None
    if delivered is None or delivered == cutoff and type(ordered) is not bool:
        return '待核', None
    if delivered > cutoff or (delivered == cutoff and not ordered):
        return '未入', None
    if observed is None or expires is None or observed > delivered:
        return '待核', None
    return ('有效' if cutoff < expires else '记忆'), cutoff-observed


def diagnosis(guards, front, need=3):
    difference = max(0, need-guards)
    return difference, None if front is None and difference else (difference > 0 and front is True)


def margin(at, *, deadline=1560000, remaining=42000, strict=False,
           windows=None, ordered=True):
    """原方法教学复算。at 可为闭界，windows 是题设半开段并集。"""
    if not integer(deadline) or not integer(remaining) or min(deadline, remaining) < 0:
        return None, None, None
    latest = deadline-remaining-int(strict)
    if at is None:
        return latest, None, None
    if type(at) is tuple and len(at) != 2:
        return latest, None, None
    lo, hi = at if type(at) is tuple else (at, at)
    if not integer(lo) or not integer(hi) or not 0 <= lo <= hi:
        return latest, None, None
    slack = deadline-hi-remaining, deadline-lo-remaining
    if not all(map(integer, slack)):
        slack = None
    timed = [(lo, min(hi, latest)+1)]
    if ordered is not True and not strict:
        timed = [(lo, min(hi, latest-1)+1)]
    passed = length(timed if windows is None else intersect(windows, timed))
    ambiguous = (not strict and ordered is None and lo <= latest <= hi and
                 (windows is None or any(a <= latest < b for a, b in windows)))
    return latest, slack, (True if passed == hi-lo+1 else None if passed or ambiguous else False)


def support(travel, start=0, *, accepted=True, covers=True, guard=14000,
            escape=6000, overlap=0, gap=0):
    assert overlap == 0 or gap == 0
    slack = None if travel is None or start is None else guard+gap-start-travel-overlap
    result = admissible(已接=accepted, 末点=covers, 衔接=slack >= 0 if slack is not None else None)
    return slack, guard-escape, result['state']


def replies(action, our_time, *, signal=3000, delay=2000, learned=6000,
            blocked=True, first=True, reserve=4, withdraw=1000):
    """X09。第三项回查截至该刻规则要求的应答或已退出状态，非实际动作凭证。

    各游戏毫秒复核。first 表在 learned 同刻先收再决，未证则当刻不用，
    未退出才可在下一时点见报。晚于退出点的来报不能复活旧策略。
    改道是条件候选。仅在证明还能改道再退时才取它。放行另证可前进。
    """
    assert integer(our_time) and 0 <= our_time
    assert learned is None or integer(learned) and learned >= 0
    assert first is None or type(first) is bool
    assert blocked is None or type(blocked) is bool
    earliest = signal + delay
    last, _, direct_left = exits(reserve, our_time, switch=0, withdraw=withdraw)
    retreat = '撤离' if direct_left >= 0 else '无安全解'
    seen = None if learned is None else learned + int(first is not True)
    if last is None:
        move = '退路待核'
    elif seen is None or seen > min(our_time, last):
        move = retreat if our_time >= last else '等待'
    elif blocked is None:
        move = retreat if our_time >= last else '待报'
    elif not blocked:
        move = '前进'
    else:
        _, slack, left = exits(reserve, seen + 2000, withdraw=withdraw)
        move = '改道' if min(slack, left) >= 0 else retreat
    return earliest, action >= earliest, move


def window(effect, restores):
    """各链已证独立并行，同一情景，任一路恢复即达标。"""
    earliest = min(r[0] for r in restores)
    latest = min((r[1] for r in restores if r[1] is not None), default=None)
    lo = earliest-effect[1]
    hi = latest-effect[0] if latest is not None else None
    verdict = '稳有' if lo > 0 else '错过' if hi is not None and hi <= 0 else '风险'
    return (lo, hi), verdict


def benefit(events, cutoff, *, complete=True):
    """同一标尺、同窗对照后的净增流水，键是已按题意合并同刻的时点。"""
    series, total = [], 0
    for t, change in sorted(events.items()):
        if t <= cutoff:
            total += change
            series.append((t, total))
    if not any(v < 0 for t, v in series):
        return None, None, '未见负差' if complete else '截断', series
    # 首次转回非负只在首次负差后找，持续须看足整个尾窗。
    negative = [i for i, (_, v) in enumerate(series) if v < 0]
    first = next((t for t, v in series[negative[0]+1:] if v >= 0), None)
    last_loss = negative[-1]
    steady = series[last_loss+1][0] if complete and last_loss+1 < len(series) else None
    return first, steady, ('截断' if not complete else
                           '持续' if steady is not None else '窗末仍负'), series


def transfer(receipts, *, cutoff=30000, paid=10, fee=1, initial=0,
             external=7, locks=0, before=True):
    """X14.c 旧款 initial 和新款对应净收分批匹配。实付甲，外增及预约归乙。"""
    assert all(n >= 0 for n in (paid, fee, initial)) and paid >= fee
    # receipts 已按交易根和分笔号去重。before 为同一顺序已证或每笔各自的已证顺序。
    # 顺序不明时由调用方枚举可共存的各个场景，不按未到账处理。
    receipts = list(receipts)
    sequence = (before,)*len(receipts) if type(before) is bool else before
    if (not isinstance(sequence, (tuple, list)) or len(sequence) != len(receipts)
            or any(type(flag) is not bool for flag in sequence)):
        raise ValueError('请传入该情景逐笔已证的结算顺序')
    received = sum(n for (t, n), first in zip(receipts, sequence) if t < cutoff or first and t == cutoff)
    pending = initial + paid - fee - received
    assert pending >= 0
    a, b = -paid, external+received-locks
    assert a+b == external-fee+initial-pending-locks
    assets = a+b+locks+pending-initial
    assert assets == external-fee
    return a, b, a+b, pending, assets


def alternative(keep, aid, *, restored=0, replacement_cost=0):
    if keep is None:
        return None, None
    lost = keep-restored+replacement_cost
    return lost, keep-(aid+restored-replacement_cost)


def risk(base, matrix, limit):
    """同可见历史已约束的可执行策略。基线不能自动参选。"""
    if not base or not matrix:
        raise ValueError('缺可行方案或比较情景，不求极值')
    if any(len(v) != len(base) or None in v for v in matrix.values()) or None in base:
        raise ValueError('缺同景值，不判完整比较')

    best = [max(col) for col in zip(*matrix.values(), strict=True)]
    result = {}
    for name, row in matrix.items():
        losses = [x-y for x, y in zip(base, row)]
        regret = [x-y for x, y in zip(best, row)]
        worst = max(losses)
        result[name] = (worst, max(0, worst), max(regret),
                        {i for i, v in enumerate(losses) if v > limit} if limit is not None else None)
    return result


def revise(at, *, receipt=True, first=True, fresh=True, allowed=True, duplicate=False,
           reads=(), work=None, coverage=None, end_order=True):
    """红方在收报同刻重新判断。first 是收报先于决策，end_order 是终点判等。

    direct 不假定可见，只给直接下令的时间条件。report_path 再合取可读性。
    撤回或过期时 current 改问重查整条链。原时点快照不回填。
    """
    if allowed is not True:
        return {'state': '不可用'}
    if duplicate:
        return {'state': '已处理'}
    if not integer(at) or not 760000 <= at <= 776000:
        raise ValueError('重评时点超出本题')
    assert all(v is None or type(v) is bool for v in (first, end_order))
    assert type(receipt) is bool and type(fresh) is bool
    direct = margin(at, deadline=776000, remaining=2000, ordered=end_order)
    again = margin(at, deadline=776000, remaining=14000, ordered=end_order)
    # 本题时效从该刻起有效，另有撤回与过期变参。原证据需独立核实际有效区间。
    acquired, _ = visible(at, at, at, 776001, ordered=first)
    usable = {'有效': True, '未入': False, '待核': None}[acquired] if receipt and fresh else False
    state = ('撤回' if not receipt else '过期' if not fresh else
             {'有效': '已获报', '未入': '尚未收报', '待核': '次序待核'}[acquired])
    verdict = admissible(时限=direct[2], 可知=usable)
    path = (*direct[:2], {'排除': False, '待核': None, '可行': True}[verdict['state']])
    # 只有同人同代、用途授权、在本时点可用的覆盖段允许作为新增证据。
    overlap = intersect(work, coverage) if work and coverage else []
    return dict(state=state, direct=direct, again=again, report_path=path, verdict=verdict,
                current=path if receipt and fresh else again,
                changed_work=overlap if usable is True else [],
                revoke_work=overlap if not receipt else [],
                consumers=set(reads) & {'X04.d', 'k3.selection', 'k6.rank', 'X03.b.3'})


def substitute(people, slots, *, protected=8000, arrival=4000, job=3000, travel=1000,
               stock=20, yield_per_person=5, route=True, reserved=0):
    """独立单轮，开工至交付均需保护，给已证可开人数及窗内保证交付。"""
    if route is False:
        return 0, None, 0
    if route is None or stock is None or protected is None or arrival is None:
        return None, None, None
    count = min(len(set(people)), max(0, slots-reserved), stock//yield_per_person)
    if not count or arrival > protected:
        return 0, None, 0
    first = arrival + job + travel
    return count, first, count*yield_per_person if first <= protected else 0


def netflow(actual, baseline, cutoff, *, reverse=False, inclusive=True):
    """同方同池，支出为负。默认实际减对照，reverse 显式换两方案次序。
    截止默认含等且同刻先结算，X02 原题末开须传 inclusive=False。
    """
    assert type(reverse) is bool and type(inclusive) is bool
    def posted(events):
        balance, roots = Counter(), {}
        for root, t, resource, n in events:
            if root in roots:
                if roots[root] != (t, resource, n):
                    raise ValueError('流水冲突')
                continue
            roots[root] = t, resource, n
            balance[resource] += n if t < cutoff or inclusive and t == cutoff else 0
        return balance
    a, b = posted(actual), posted(baseline)
    result, other = (b, a) if reverse else (a, b)
    result.subtract(other)
    return dict(result)


def deviation(stock, actual=2000, *, funded=2000, release=0, due=1000):
    """旧例单个排队动作，观察到的 actual 均合法。只解除指令迟发。"""
    earliest = max(release, 0 if stock >= 50 else funded)
    assert actual >= earliest
    return earliest, actual-earliest, earliest <= due < actual


def lesson(evidence, drills, *, goal='辨识', cap=3, stop=False, authorized=True):
    """X18 的同难诊断课。三个待分原因的反馈码按辨识、选择、执行排列。

    首答依据来自已授权同题同人的无提示原件。本例先核教学任务与基线，
    再选能区分更多原因对的诊断题，不代替晋级或毕业。
    """
    if authorized is not True:
        return '不可用'
    if stop:
        return '停练'
    # 此处使用窄域试题的已核合法输入目录，不能只测字段非空。
    expected = dict(skill='追停', level=2, base='同档对照A', response='首答A',
                    first_gap='误追', support='反馈A')
    if type(evidence) is not dict:
        return '补诊'
    if any(type(evidence.get(k)) is not type(v) or evidence[k] != v for k, v in expected.items()):
        return '补诊'
    candidates = []
    for key, skill, feedback, load, fresh, ready in drills:
        if fresh is not True or ready is not True or load > cap:
            continue
        assert len(feedback) == 3
        pairs = sum(a != b for a, b in combinations(feedback, 2))
        candidates.append((-pairs, skill != goal, load, key))
    return min(candidates)[-1] if candidates else '待补题'


def verify_k2():
    # field E1。重复段不增量，窗口外不计，移除覆盖只留已见下界。
    a = [(0, 20000), (15000, 30000), (40000, 50000)]
    b = [(20000, 40000), (50000, 55000)]
    late = [(50000, 65000)]
    assert production(a+a, b) == ('扩产', (40000, 25000), 10000, 10000, 1, (60000, 60000))
    assert production(a, late)[:4] == ('未并行', (40000, 10000), 0, 0)
    assert production(a, late, failed=True, takeover=True, actual=1)[0] == '补位'
    assert production(a, late, coverage=[(0, 50000)])[:4] == ('待核', (40000, 0), 0, None)
    assert production(a, b, paid=None)[0] == '并行'
    assert production(a, b, distinct=False)[0] == '非双设施'
    assert production([(0, 9000)], [(6000, 12000)])[3] == 3000
    assert mechanism({'原线', '新线', '正交段'}) == (True, {'原线', '新线', '正交段'})
    assert mechanism({'原线', '新线', '替代新线', '正交段'}) == (True, {'原线', '正交段'})
    assert not mechanism({'原线失能', '同岗接手'})[0]
    assert mechanism({'原线失能', '同岗接手'}, target='补位')[0]

    assert funding(80, 20, 80) == (60, 20, 60)
    assert funding(80, 20, 80, net=True) == (80, 0, 0)
    assert funding(140, 30, 140) == (110, 30, 110)
    assert funding(140, 30, 140, receipt=30) == (140, 0, 0)
    # 预约兑现，实扣20同时解除未扣锁20，不再亏一次。
    assert funding(60, 20, 0, net=True, receipt=-20, lock_delta=-20) == (60, 0, 60)
    normal = parallel_line()
    # 目标须两批各按时交一件，原线独立保证。时窗为10000含等，净追加只有建造和两批。
    def invest(scenarios, ceiling):
        results = [parallel_line(t) for t in scenarios]
        eligible = all(out['batches'] >= 2 and 80+15*out['batches'] <= ceiling for out in results)
        return selection({'维持': (0,), '加开': (2,)}, veto=() if eligible else ('加开',))[0]
    assert invest([7000], 110) == {'加开'}
    assert invest([7000], 109) == invest([7000, 7001], 110) == {'维持'}
    assert normal['initial_gap'] == 20 and normal['ledger'] == [
        (1000, 90, 80, 10), (4000, 30, 30, 0), (7000, 30, 30, 0)]
    assert parallel_line(7001)['reason'] == ('批次缺木', 15)
    assert parallel_line(reserved=21)['reason'] == ('批次缺木', 1)
    assert parallel_line(receipt=None)['possible'] == {1, 2}
    assert parallel_line(receipt=None, independent=False)['stop'] == 4000
    for t, n, free in product((7000, 7001), (20, 21), (False, True)):
        out = parallel_line(t, n, free)
        # 从逐期累计净额而非循环余额复算每批的必要条件。
        one = free and 80+30+20-n >= 80+2*15
        two = one and 80+30+20+15+(15 if t == 7000 else 0)-n >= 80+4*15
        assert out['batches'] == int(one)+int(two)
        assert out['stop'] == (None if two else 7000 if one else 4000)
        assert len(out['old']) == 3
        assert all(incoming-debit == left >= 0 for _, incoming, debit, left in out['ledger'])
    assert terrain(9000, 11000, [{'桥'}, {'桥','坡'}]) == (2000, True, 1)
    assert terrain(9000, 7000, [{'桥'}]) == (-2000, False, 1)
    assert terrain(9000, 11000, [{'桥'}, {'桥','坡'}], {'桥'})[2] == 0
    assert terrain(9000, None, [{'桥'}])[1] is None
    assert orders() == (0, 6000, 11000)
    assert orders(shared=True) == (6000, 6000, 15000)
    assert orders(11000) == (0, None, 16000)
    assert orders(None) == (None, None, None)
    assert cost({'甲': [(0, 5000), (3000, 7000)]}, 80, 60, 60) == (
        {'甲': 7000}, {}, 20, 0)
    assert cost({'甲': [(0, 5000)], '乙': [(3000, 7000)]}, 80, None, None)[1:] == (
        {('甲', '乙'): 2000}, None, None)
    assert capacity(1000) == (1000, (30, 30))
    assert capacity(3000, dual=(6, 4, 10)) == (-1000, (-10, 30))
    assert capacity(None, dual=(0, 0, 0)) == (None, None)
    assert variant(10000, 10000) == ('可行', 0)
    assert variant(12000, 10000) == ('排除', 2000)
    assert variant(None, 10000, exit_ok=False)[0] == '排除'
    assert counter((8000, 12000)) and not counter((11000, 12000))
    assert not counter((8000, 12000), alternative_path=True)
    assert exits(4, 8000) == (8000, 0, 0)
    assert exits(3, 8001) == (8000, -1, -1)
    assert substitute('甲乙丙', 2) == (2, 8000, 10)
    assert substitute('甲乙丙', 2, protected=7999) == (2, 8000, 0)
    assert substitute('甲甲', 2) == (1, 8000, 5)
    assert substitute('甲乙丙', 2, route=False) == (0, None, 0)
    assert substitute('甲乙丙', 2, stock=None) == (None, None, None)


def verify_k3():
    assert visible(110000, 118000, 120000, 121000) == ('有效', 10000)
    assert visible(110000, 118000, 120000, 120000) == ('记忆', 10000)
    assert visible(110000, 120001, 120000, 121000) == ('未入', None)
    assert visible(110000, 120000, 120000, 121000, ordered=None) == ('待核', None)
    assert visible(110000, 118000, 120000, 121000, allowed=False) == ('不可用', None)
    assert diagnosis(2, True) == (1, True) and diagnosis(2, None) == (1, None)
    assert diagnosis(3, True) == (0, False)
    # F1 五项可动下界已经同版核定。本例只变本项，实到另证。
    assert margin(1512000) == (1518000, (6000, 6000), True)
    assert margin(1522000) == (1518000, (-4000, -4000), False)
    assert margin(1540000) == (1518000, (-22000, -22000), False)
    assert margin(None) == (1518000, None, None)
    assert margin(1518000)[2] and not margin(1518000, strict=True)[2]
    assert margin(1518000, ordered=None)[2] is None
    assert margin(1512000, remaining=MAX+1) == (None, None, None)
    spans = [(0, 4000), (8000, 10000)]
    assert margin(6000, windows=spans)[2] is False
    assert margin((3000, 4000), windows=spans)[2] is None
    assert margin((8000, 9999), windows=spans)[2] is True
    assert support(10000) == (4000, 8000, '可行')
    assert support(18000) == (-4000, 8000, '排除')
    assert support(10000, 5000) == (-1000, 8000, '排除')
    assert support(10000, accepted=None) == (4000, 8000, '待核')
    assert support(28000, guard=30000, overlap=2000)[0] == 0
    assert support(10000, covers=False)[2] == '排除'
    assert admissible(时限=True, 留守=True)['state'] == '可行'
    assert admissible(时限=None, 留守=False) == dict(veto={'留守'}, missing={'时限'}, state='排除')
    assert admissible(时限=None, 留守=True)['state'] == '待核'
    assert replies(5000, 5999) == (5000, True, '等待')
    assert replies(4000, 5999, blocked=False) == (5000, False, '等待')
    assert replies(5000, 6000)[2] == '改道'
    assert replies(5000, 8000, blocked=None)[2] == '撤离'
    effect, main = (1222000, 1226000), (1228000, 1235000)
    assert window(effect, [main]) == ((2000, 13000), '稳有')
    assert window(effect, [main, (1218000, 1225000)]) == ((-8000, 3000), '风险')
    assert window(effect, [(1226000, 1235000)]) == ((0, 13000), '风险')
    assert window(effect, [(1218000, 1222000)]) == ((-8000, 0), '错过')
    events = {0: -40, 12000: 42, 14000: -8, 19000: 10}
    assert benefit(events, 20000) == (12000, 19000, '持续', [
        (0, -40), (12000, 2), (14000, -6), (19000, 4)])
    assert benefit(events, 18000)[:3] == (12000, None, '窗末仍负')
    assert benefit(events, 18000, complete=False)[:3] == (12000, None, '截断')
    assert benefit({}, 20000)[:2] == (None, None)
    assert cost({}, 40, 20, 20)[2] == 20 > 15
    assert transfer([(30000, 9)]) == (-10, 16, 6, 0, 6)
    assert transfer([(30001, 9)]) == transfer([(30000, 9)], before=False) == (-10, 7, -3, 9, 6)
    assert transfer([(29999, 4), (30001, 5)]) == (-10, 11, 1, 5, 6)
    assert transfer([(30000, 9)], locks=7)[2:] == (-1, 0, 6)
    assert transfer([(30000, 9), (30001, 9)], initial=9)[2] - transfer(
        [(30000, 9)], initial=9, paid=0, external=0, fee=0)[2] == -3
    assert alternative(50, 30) == (50, 20)
    assert alternative(50, 30, restored=50, replacement_cost=4) == (4, -26)
    assert alternative(50, 30, restored=40) == (10, -20)
    base = (100, 110)
    a, b, c = (90, 104), (85, 109), (94, 109)
    assert risk(base, {'甲': a, '乙': b}, 12) == {
        '甲': (10, 10, 5, set()), '乙': (15, 15, 5, {0})}
    assert risk(base, {'甲': a}, 12)['甲'][2] == 0
    assert [r[2] for r in risk(base, {'甲': a, '乙': b, '丙': c}, 12).values()] == [5, 9, 0]
    assert risk(base, {'新': (102, 111)}, 12)['新'][:2] == (-1, 0)
    assert selection({'甲': (-1,), '查丁': (min(3, -1),), '维持': (0,)}) == ({'维持'}, False)
    assert selection({'甲': (-1,), '丁': (4,), '维持': (0,)}) == ({'丁'}, False)
    assert selection({'留': (0,), '援': (4,)}, veto={'援'}) == ({'留'}, False)
    assert selection({'留': (0,), '援': (4,)}, pending={'援'}) == ({'留'}, True)
    assert selection({'甲': (1, 3), '乙': (2, 1)}) == ({'甲', '乙'}, False)
    updated = revise(772000, reads={'X03.b.3', 'k3.selection', '交存'},
                     work=[(770000, 773000)], coverage=[(771900, 772000)])
    assert updated['current'][1] == (2000, 2000) and updated['changed_work'] == [(771900, 772000)]
    assert updated['consumers'] == {'X03.b.3', 'k3.selection'}
    assert revise(772000, receipt=False)['current'][1] == (-10000, -10000)
    assert revise(775000)['current'][1] == (-1000, -1000)
    assert revise(774000, first=None)['current'][2] is None
    assert revise(774001)['current'][1] == (-1, -1)
    assert revise(772000, duplicate=True) == {'state': '已处理'}
    assert revise(772000, duplicate=True, allowed=False) == {'state': '不可用'}
    assert revise(772000, allowed=True, fresh=False)['current'][2] is False
    assert revise(772000)['current'] == updated['current']
    gold = [('A', 4000, '金', 20)]
    old = [('B', 4000, '金', 40)]
    assert netflow(gold+gold+[('C', 5000, '木', 30)], old, 5000) == {'金': -20, '木': 30}
    assert netflow(gold+[('C', 5001, '木', 30)], old, 5000) == {'金': -20, '木': 0}
    assert [netflow([('A', 1, '金', 6)], [('B', 1, '金', n)], 1)['金'] for n in (8, 5)] == [-2, 1]
    assert deviation(50) == (0, 2000, True)
    assert deviation(49) == (2000, 0, False)
    proof = dict(skill='追停', level=2, base='同档对照A', response='首答A',
                 first_gap='误追', support='反馈A')
    drills = [('甲', '选择', 'abc', 2, True, True), ('乙', '辨识', 'aab', 1, True, True)]
    assert lesson(proof, drills) == '甲'
    assert lesson(proof, [('甲', '选择', 'abc', 2, False, True), drills[1]]) == '乙'
    for malformed in (None, [(None, None, None)], dict.fromkeys(proof, ''),
                      {'通过': True}, dict(proof, level=True)):
        assert lesson(malformed, drills) == '补诊'
        assert lesson(malformed, drills, authorized=1) == '不可用'
    assert lesson(dict(proof, response=None), drills) == '补诊'
    assert lesson(proof, drills, stop=True) == '停练'
    assert lesson(proof, drills, authorized=False) == '不可用'


def verify_probe():
    """独立真值表以枚举的逻辑状态为预期，不向映射函数取答案。"""
    counts = Counter()
    for (time, t_ok), (balance, b_ok), (fallback, f_ok), (mapping, flip) in product(
        [(4000, True), (6000, True), (6001, False), (MAX, False),
         (-1, None), (False, None), (1.0, None), (MAX+1, None), (None, None)],
        [(1, True), (0, True), (-1, False), (False, None), (1.0, None),
         (MAX+1, None), (None, None)],
        [(True, True), (False, False), (1, None), (None, None)],
        [({'a': {'外'}, 'b': {'短'}}, True), ({'a': {'外'}, 'b': {'外'}}, False),
         ({'a': {'外'}, 'b': {'短', '外'}}, None), ({'a': {'外'}}, None),
         ({'a': None, 'b': None}, None), ({}, None)]):
        expected = {'时限': t_ok, '预算': b_ok, '退路': f_ok,
                    '映射': True if flip is not None else None}
        veto = {k for k, x in expected.items() if x is False}
        gaps = {k for k, x in expected.items() if x is None}
        if veto:
            answer = '排除'
        elif flip is False:
            answer = '不查'
        elif gaps:
            answer = '待核'
        else:
            answer = '候选'
        out = branch('ab', mapping, time=time, balance=balance, fallback=fallback)
        assert out['decision'] == answer and out['switch'] is flip
        assert out['veto'] == veto and out['missing'] == gaps
        assert out['slack'] == (6000-time if t_ok is not None else None)
        counts[answer] += 1
    assert sum(counts.values()) == 9*7*4*6
    assert branch('ab', {'a': {'外'}, 'b': {'短'}}, summary=False)['decision'] == '待核'
    tri = branch('abc', {'a': {'甲', '乙'}, 'b': {'乙', '丙'}, 'c': {'甲', '丙'}})
    assert tri['common'] == set() and tri['needs_policy_change'] is True
    assert tri['switch'] is None and tri['decision'] == '待核' and tri['witnesses'] == set()
    fixed = branch('abc', {'a': {'甲'}, 'b': {'乙'}, 'c': {'甲'}})
    assert fixed['switch'] and fixed['needs_policy_change'] and fixed['decision'] == '候选'
    same = branch('ab', {'a': {'甲'}, 'b': {'甲'}}, fallback=None)
    assert not same['needs_policy_change'] and same['decision'] == '不查' and same['missing'] == {'退路'}
    for wrong, lost in product((None, '停', '复', '双'), (False, True)):
        r = probe(wrong, lost)
        assert r['immediate'] == 2 and r['fee'] == 1
        assert r['latest_start'] == 762000 and r['latest_report'] == 774000 and r['slack'] == 2000
        assert r['compatible']['复'] == ({'复', '停'} if wrong in ('复', '双') else {'复'})
        assert r['compatible']['停'] == ({'复', '停'} if wrong in ('停', '双') else {'停'})
        assert r['choices']['复'] == {'发展'}
        assert r['choices']['停'] == ({'追击'} if wrong in (None, '复') else {'发展'})
        if lost:
            assert r['choices']['无'] == {'发展'}
        assert r['switch'] is (wrong in (None, '复'))
        assert r['floor'] == (1 if wrong or lost else 3)
        assert r['select'] == ('发展' if wrong or lost else '查')
        no_common = probe(wrong, lost, unavailable={('复', '追击'), ('停', '发展')})
        assert not no_common['direct'] and no_common['decision'] == '排除'
        assert no_common['veto'] == {'退路'} and no_common['select'] is None
    lost = probe(no_report=True, excluded={'无'}, fee=2, fallback=None)
    assert lost['veto'] == {'预算'} and lost['missing'] == {'退路', '映射'}
    assert lost['missing_signals'] == {'无'} and lost['floor'] is None
    assert probe(duration=15000)['veto'] == {'时限'}
    assert probe(duration=MAX+1)['decision'] == '待核'
    assert probe(fallback=None)['decision'] == '待核'
    assert probe(fallback=None)['floor'] is None
    assert probe(fallback=False)['decision'] == '排除'
    assert probe(duration=MAX+1, budget=0, fallback=False)['veto'] == {'预算', '退路'}
    assert branch('ab', {'a': {'外'}, 'b': {'短'}}, time=0, balance=False)['missing'] == {'预算'}
    return dict(counts)


def verify_second_probe():
    """首版 C-02。逐支先独立列真态收益与许可集，查费只扣一次。"""
    for pursuit, wrong, late in product(range(7), (None, '停', '复', '双'), (False, True)):
        payoff = {'复': {'追击': pursuit, '发展': 4}, '停': {'追击': 6, '发展': 2}}
        got = probe(wrong, late, payoffs=payoff)
        # 使用真实状态到报告的正向映射独立求每支最低值。
        actual_reports = {'复': {'复'}, '停': {'停'}}
        if wrong in ('停', '双'):
            actual_reports['复'].add('停')
        if wrong in ('复', '双'):
            actual_reports['停'].add('复')
        if late:
            for outcomes in actual_reports.values():
                outcomes.add('无')
        assert set(got['choices']) == set.union(*actual_reports.values())
        guarantees = []
        for signal in got['choices']:
            possible = {s for s, reports in actual_reports.items() if signal in reports}
            offers = {'发展': min(payoff[s]['发展'] for s in possible)}
            if signal != '无':
                offers['追击'] = min(payoff[s]['追击'] for s in possible)
            best = max(offers.values())
            assert got['compatible'][signal] == possible
            assert got['actions'][signal] == set(offers)
            assert got['choices'][signal] == {k for k, v in offers.items() if v == best}
            assert got['values'][signal] == best
            guarantees.append(best)
        assert got['immediate'] == max(2, min(pursuit, 6))
        assert got['floor'] == got['conditional_floor'] == min(guarantees)-1
        if pursuit in (3, 5) and late:
            assert got['choices']['无'] == {'发展'} and got['values']['无'] == 2
            assert got['floor'] == 1 and got['select'] == '追击'
        if pursuit == 3 and wrong is None and late:
            assert got['values'] == {'复': 4, '停': 6, '无': 2}
    assert probe(payoffs={'复': {'追击': 0, '发展': 4},
                          '停': {'追击': 1, '发展': 2}})['decision'] == '不查'
    for delta, budget, fallback in product((0, 1), (0, 1), (True, False, None)):
        d = MAX-2000+delta
        result = probe(duration=d, budget=budget, fallback=fallback)
        hard = ({'预算'} if not budget else set()) | ({'退路'} if fallback is False else set())
        gap = {'退路'} if fallback is None else set()
        if delta:
            gap.add('时限')
            assert result['total'] is result['slack'] is result['latest_start'] is None
            assert result['timing'] == '待核'
            if not hard:
                assert result['select'] is None and result['decision'] == '待核'
        else:
            hard.add('时限')
            assert result['total'] == (MAX, MAX)
            assert result['slack'] == 16000-MAX and result['latest_start'] == 776000-MAX
            assert result['timing'] == '必迟'
        assert result['duration'] == (d, d) and result['latest_report'] == 774000
        assert result['floor'] is None and result['conditional_floor'] == 3
        assert result['veto'] == hard and result['missing'] == gap
    for start, expected, label in ((762000, 1001, '保证'), (762001, 1000, '失保'),
                                   (763000, 1, '失保'), (763001, 0, '必迟')):
        # 行程从7000逐毫秒加至8000，其余均定长。
        slacks = [776000-(start+walk+3000+1000+2000) for walk in range(7000, 8001)]
        assert sum(t >= 0 for t in slacks) == expected
        for policy in (False, True):
            r = probe(duration=(11000, 12000), start=start, require_guarantee=policy)
            assert r['timing'] == label and r['slack_bounds'] == (min(slacks), max(slacks))
            assert r['latest_bounds'] == (762000, 763000)
            assert r['veto'] == ({'时限'} if expected == 0 else
                                 {'保证策略'} if policy and expected != 1001 else set())
            if 0 < expected < 1001:
                assert '时限' in r['missing']
                assert r['decision'] == ('排除' if policy else '待核')
    assert probe(start=763000, duration=11000)['slack'] == 0
    assert probe(start=763000, duration=12000)['slack'] == -1000
    assert probe(start=763000, duration=(None, 12000))['timing'] == '失保'
    assert probe(start=763000, duration=(12000, None))['timing'] == '必迟'
    assert probe(start=763000, duration=(12000, MAX))['timing'] == '待核'
    print('C-02 红方逐报56，合计时长及独立否决12，4个起点各1001条路径')


def verify_third_clock():
    """C-09。从可收报区间反推，区分缺证、原值错误与合计越界。"""
    starts = (760000, 762000, 762001, 763000, 763001, 773999, 774000, 774001, 775999, 776000)
    intervals = ((None, 0), (None, 1), (None, 12000), (0, 12000), (11000, 12000),
                 (12000, 12000), (None, MAX-2000), (0, None), (12000, None), (None, 16001), (None, None))
    for t, (lo, hi), strict in product(starts, intervals, (False, True)):
        window = 774000-t
        phase = ('必迟' if window < (lo or 0) else '待核' if hi is None else
                 '保证' if hi <= window else '失保')
        r = probe(start=t, duration=(lo, hi), require_guarantee=strict)
        assert r['duration'] == (lo, hi) and r['duration_error'] is None
        assert r['duration_gaps'] == ({'查证下界'} if lo is None else set()) | (
                                      {'查证上界'} if hi is None else set())
        assert r['timing'] == phase
        assert r['slack_bounds'] == (None if hi is None else window-hi, window-(lo or 0))
        assert r['latest_bounds'] == (None if hi is None else 774000-hi, 774000-(lo or 0))
        assert r['missing'] == ({'时限'} if phase in ('失保', '待核') else set())
        hard = {'时限'} if phase == '必迟' else {'保证策略'} if strict and phase == '失保' else set()
        assert r['veto'] == hard
        assert r['select'] == ('发展' if hard else '查' if phase == '保证' else None)
        if lo is hi is None:
            assert r == probe(start=t, duration=None, require_guarantee=strict)
        if hi == 0:
            assert r['slack'] == window and r['latest_start'] == 774000
    counts = Counter()
    for t in range(760000, 776001):
        expected = '保证' if t <= 762000 else '失保' if t <= 774000 else '必迟'
        r = probe(start=t, duration=(None, 12000))
        assert r['timing'] == expected and r['select'] == {'保证': '查', '必迟': '发展'}.get(expected)
        counts[expected] += 1
    assert counts == {'保证': 2001, '失保': 12000, '必迟': 2000}
    wrong = [False, 0.0, '0', [], (0,), (0, 0, 0), (-1, None), (False, 0),
             (None, 1.0), (12001, 12000), (0, MAX+1)]
    excess = [(None, MAX-1999), (MAX-1999, None), (0, MAX), MAX]
    for d, deny in product(wrong+excess, (False, True)):
        r = probe(start=774001, duration=d, budget=0 if deny else 1, fallback=not deny,
                  require_guarantee=True)
        assert r['duration_error'] == ('查证错形' if d in wrong else '合计越界')
        assert r['total'] is r['latest_start'] is r['slack'] is None
        assert r['timing'] == '待核' and r['missing'] == {'时限'}
        assert r['slack_bounds'] == r['latest_bounds'] == (None, None)
        assert r['veto'] == ({'预算', '退路'} if deny else set())
        assert r['decision'] == ('排除' if deny else '待核')
    assert probe(start=774001, duration=None, budget=0, fallback=False)['veto'] == {'时限', '预算', '退路'}
    # 另题仅证下令上界2000。即使只余1999，路径下界仍是0，不能借本题定长作否决。
    other = _branch('ab', {'a': {'外'}, 'b': {'短'}}, remaining=1999, bounds=(0, 14000),
                    balance=0, capacity=True, fallback=True, require_guarantee=False)
    assert other['timing'] == '失保' and not other['veto'] and other['slack_bounds'] == (-12001, 1999)
    for wrong_at in ((), (0,), (0, 1, 2), (1, 0), (False, 1)):
        assert margin(wrong_at) == (1518000, None, None)
    print('C-09 110组各两种保证策略，拒算30组，逐毫秒', dict(counts))


def verify_third_inputs():
    """C-10、11。报告用内部规范键，定长题和原始金额分别查值域。"""
    for kwargs in (dict(false_report='无'), dict(false_report=True), dict(no_report=1),
                   dict(excluded=['空']), dict(excluded={'无'}), dict(excluded='复'),
                   dict(excluded=['复', '复']), dict(excluded=[False]),
                   dict(unavailable={('复', '退')}), dict(unavailable=[('报停工', '发展')])):
        try:
            probe(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(kwargs)
    for wrong, state in product((None, '停', '复', '双'), ('复', '停')):
        blocked = probe(wrong, True, unavailable={(state, '发展')})
        assert blocked['actions']['无'] == set() and blocked['values']['无'] is None
        assert blocked['veto'] == {'退路'} and blocked['select'] == '追击'
        safe = probe(wrong, True, unavailable={(state, '追击')})
        assert safe['actions']['无'] == {'发展'} and safe['select'] == '发展'
    for mapping in ({0: {'外'}, True: {'短'}}, {0: {'外'}, 1: {'短'}, 2: {'短'}}):
        assert branch([0, 1], mapping)['missing'] == {'映射'}
    minimum = -MAX-1
    amounts = [(minimum-1, None), (minimum, False), (-1, False), (0, True),
               (MAX, True), (MAX+1, None), (True, None), (None, None)]
    times = [(4000, True), (6000, True), (6001, False), (MAX, False),
             (MAX+1, None), (True, None), (None, None), ((0, 4000), None)]
    counts = Counter()
    for (budget, b), (d, t), safe, alt in product(amounts, times, (True, False, None), ('外', '短', None)):
        possible = {0: {'外'}, 1: {alt}} if alt else {0: {'外'}}
        r = branch([0, 1], possible, balance=budget, time=d, fallback=safe)
        expected = {'预算': b, '时限': t, '退路': safe, '映射': True if alt else None}
        deny = {k for k, v in expected.items() if v is False}
        gap = {k for k, v in expected.items() if v is None}
        answer = '排除' if deny else '不查' if alt == '外' else '待核' if gap else '候选'
        assert r['veto'] == deny and r['missing'] == gap and r['decision'] == answer
        assert r['slack'] == (6000-d if t is not None else None)
        counts[answer] += 1
    for field, bad, late in product(('fee', 'budget'), (minimum, -1, MAX+1, False, 1.0, None), (False, True)):
        r = probe(**{field: bad}, start=774001 if late else 760000)
        assert r['missing'] == {'预算'} and r['veto'] == ({'时限'} if late else set())
        assert r['conditional_floor'] == (3 if field == 'budget' else None)
        assert r['floor'] is None and r['select'] == ('发展' if late else None)
    for value, cost, net in ((minimum, 0, minimum), (minimum, 1, None),
                             (-1, MAX, minimum), (-2, MAX, None), (MAX, 0, MAX)):
        for late in (False, True):
            payoff = {'复': {'追击': value, '发展': value}, '停': {'追击': MAX, '发展': 2}}
            r = probe(payoffs=payoff, fee=cost, budget=MAX, start=774001 if late else 760000)
            assert r['values']['复'] == value and r['conditional_floor'] == net
            assert r['floor'] == (None if late else net)
            assert ('净额' in r['missing']) is (net is None)
            assert r['veto'] == ({'时限'} if late else set())
    # 主方原反例，另构两个互斥首选且净值越界，不得以候选身份进入排序。
    for value, gain in ((minimum, 6), (minimum+1, 6)):
        r = probe(payoffs={'复': {'追击': minimum, '发展': value}, '停': {'追击': gain, '发展': 2}})
        assert r['conditional_floor'] == (None if value == minimum else minimum)
        if value == minimum:
            assert r['decision'] == '待核' and r['floor'] is r['select'] is None
    r = probe(payoffs={'复': {'追击': minimum, '发展': minimum+1},
                       '停': {'追击': 6, '发展': 2}}, fee=2, budget=2)
    assert r['switch'] and r['missing'] == {'净额'} and r['decision'] == '待核'
    assert r['conditional_floor'] is r['floor'] is r['select'] is None
    print('C-10 拒收10组、撤动作16组。C-11 预算错型24组、净额13组，定长504+72组', dict(counts))


def verify_second_window():
    """首版 C-03。逐毫秒回放至退出线，核8000已退后不准因新报复活。"""
    count = 0
    for learned, now, first, blocked in product((5999, 6000, 6001, 7999, 8000, 8001, None),
                                                (5999, 6000, 6001, 7999, 8000, 8001),
                                                (True, False, None), (True, False, None)):
        for t in range(5999, now+1):
            read = learned is not None and (learned < t or learned == t and first is True)
            if read and blocked is False:
                answer = '前进'
                break
            if read and blocked is True:
                answer = '改道' if t+2000+1000 <= 9000 else '撤离'
                break
            if t == 8000:
                answer = '撤离'
                break
            answer = '待报' if read else '等待'
        got = replies(5000, now, learned=learned, blocked=blocked, first=first)
        assert got == (5000, True, answer), (learned, now, first, blocked, answer, got)
        count += 1
    assert replies(5000, 6000, reserve=3)[2] == '撤离'
    assert replies(5000, 8000, reserve=1, learned=None)[2] == '无安全解'
    assert replies(5000, 7999, withdraw=1001, learned=None)[2] == '撤离'
    assert replies(5000, 8001, blocked=False, learned=8001)[2] == '撤离'
    for at, first in product((760000, 772000, 773999, 774000, 774001, 775000, 776000),
                             (True, False, None)):
        seg = [(at, at + 1)]
        changed = revise(at, first=first, work=seg, coverage=seg)
        eligible = first if at <= 774000 else False
        assert changed['state'] == {None:'次序待核', False:'尚未收报', True:'已获报'}[first]
        assert changed['current'] == (774000, (774000-at,)*2, eligible)
        assert changed['direct'][2] is (at <= 774000)
        assert changed['again'] == (762000, (762000-at,)*2, at <= 762000)
        assert changed['changed_work'] == (seg if first else [])
        # 主试题在此仅核送达先后。实际持续有效期另核。
        state, _ = visible(at, at, at, 776001, ordered=first)
        assert state == {None: '待核', False: '未入', True: '有效'}[first]
        withdrawn = revise(at, first=first, receipt=False, work=seg, coverage=seg)
        assert withdrawn['report_path'][2] is False
        assert not withdrawn['changed_work'] and withdrawn['revoke_work'] == seg
    assert revise(774000, first=True, end_order=None)['current'][2] is None
    assert revise(774000, first=False, end_order=None)['current'][2] is False
    assert revise(774000, first=None, end_order=False)['current'][2] is False
    assert revise(772000, first=None, allowed=False) == {'state': '不可用'}
    for base, table in (([], {'甲': []}), ([1], {}), ([1], {'乙': [None]})):
        try:
            risk(base, table, 9)
        except ValueError:
            pass
        else:
            raise AssertionError('空比较或缺格不得排行')
    print('C-03 可辨及撤离', count, '组，收报先序21组及独立终点先序')


def verify_second_ledger():
    """C-04 的原交存根，C-07 另按累计成本和到款界独算，禁止跨题拼账。"""
    mine = [('甲矿', 3000, '金', 6), ('甲伐', 9999, '木', 5), ('甲费', 4000, '木', -1)]
    idle_a = [('基矿', 9999, '金', 20), ('无木', 0, '木', 0)]
    idle_b = [('基矿', 2999, '金', 6)]
    rival = [('乙金', 0, '金', 0), ('乙费', 4000, '木', -2)]
    keep = [('乙守', 9999, '木', 3)]
    for actual, control, expected in [
        (mine, idle_a, {'金': -14, '木': 4}),
        (mine, idle_b, {'金': 0, '木': 4}),
        (idle_a, idle_a, {'金': 0, '木': 0}),
        (rival, keep, {'金': 0, '木': -5})]:
        assert netflow(actual, control, 10000, inclusive=False) == expected
        assert netflow(actual, control, 10000, reverse=True, inclusive=False) == {
            resource: -delta for resource, delta in expected.items()}
    # 同一组可能基线，若本就要付1木则木差界4至5，反向上下界倒置。
    for reverse, bounds in [(False, (4, 5)), (True, (-5, -4))]:
        possible = [netflow(mine, idle_a + other, 10000, reverse=reverse, inclusive=False)['木']
                    for other in ([], [('独立费', 4000, '木', -1)])]
        assert (min(possible), max(possible)) == bounds
    assert netflow(mine + [('确在窗外', 10000, '木', 90)], idle_a, 10000,
                   inclusive=False) == {'金': -14, '木': 4}
    assert substitute(['二号'], 1, arrival=4000+3000, protected=6500)[0] == 0
    # 同刻两款分别取证。四种独立顺序，不能以共用一项真假缩成两种。
    split = [(30000, 4), (30000, 5)]
    outcomes = [transfer(split, before=seq) for seq in product((True, False), repeat=2)]
    assert {r[2] for r in outcomes} == {-3, 1, 2, 6} and {r[4] for r in outcomes} == {6}
    try:
        transfer(split, before=None)
    except ValueError:
        pass
    else:
        raise AssertionError('未知次序不能直接当作未收')
    result = Counter()
    for arrival, held, free in product((7000, 7001), range(81), (True, False)):
        got = parallel_line(arrival, held, free)
        built = held <= 30
        posted = 80+30-held
        reserve = 80 if built else 0
        first = (built and free and 80+30+20-held >= reserve+30)
        second = first and 80+30+20+15+15*(arrival == 7000)-held >= reserve+60
        after1 = 80+30+20-held-reserve-15*(1+first)
        after2 = 80+30+20+15+15*(arrival == 7000)-held-reserve-15*(2+first+second)
        planned = [(4000, 7000), (7000, 10000)]
        assert got['initial_gap'] == held and got['batches'] == first+second
        assert got['old'] == [(1000, 4000)] + planned
        assert got['new'] == planned[:first+second]
        assert got['stop'] == (1000 if not built else 4000 if not first else 7000 if not second else None)
        ledger = [(1000, posted, reserve, posted-reserve),
                  (4000, posted-reserve+20, 15*(1+first), after1),
                  (7000, after1+15+15*(arrival == 7000), 15*(1+second), after2)]
        if arrival == 7001:
            ledger.append((7001, after2+15, 0, after2+15))
        assert got['ledger'] == ledger
        payments = [(1000, '建造', 80, posted-80)] if built else []
        for time, ok, left in ((4000, first, after1), (7000, second, after2)):
            payments.append((time, '原线', 15, left+15*ok))
            if ok:
                payments.append((time, '新线', 15, left))
        assert got['payments'] == payments
        assert min(balance for _, _, _, balance in payments) >= 0
        assert ledger[-1][-1] == 80-held+30+20+30-sum(p[2] for p in payments)
        result[got['batches']] += 1
    assert result == {0: 282, 1: 15, 2: 27}
    print('C-04 双方双向、基线和同刻分账。C-07 续转、支付及余额324组', dict(result))


def verify_table():
    k = Path(__file__).resolve().parent
    w = k.parents[2] / 'outputs/design-pilot/kpx-01/11/0002/out'

    def rows(p):
        with p.open(encoding='utf-8-sig', newline='') as f:
            return list(DictReader(f))

    overlay = rows(k/'11C2-K23.csv')
    orig = [r for r in rows(w/'features.csv') if r['键'].startswith(('k2.', 'k3.'))]
    assert list(overlay[0]) == '键 供给与边界 取证与实读 分量与量纲 推演与仲裁 缺口与失效 正例 反例'.split()
    assert len(overlay) == len(orig) == len({r['键'] for r in orig}) == 27
    for r, o in zip(overlay, orig, strict=True):
        key = r['键']
        assert key == o['键'] and 'q.'+key == o['生产维度'] and 'm.'+key == o['方法']
        assert len(r) == 8 and all(v and v.strip() for v in r.values()) and r['正例'] != r['反例']
        assert callable(globals()[key.split('.')[1]])
    keys = {r['键'] for r in orig}
    incoming = {(r['输入'], r['输出']) for r in rows(w/'graph.csv') if r['输出'] in keys}
    outgoing = {(r['输入'], r['输出']) for r in rows(w/'graph.csv') if r['输入'] in keys}
    assert incoming == {(x, r['键']) for r in orig for x in r['直接特征'].split() if x != '-'}
    assert outgoing == {(r['键'], x) for r in orig for x in r['下游特征'].split() if x != '仅维度直接消费'}
    indexed = {(r['地址'], x) for r in rows(w/'activation.csv')
               for x in r['可选供给'].split() if x in keys}
    assert indexed == {(x, r['键']) for r in orig for x in r['专业入口'].split()}
    assert (len(incoming), len(outgoing), len(incoming | outgoing), len(indexed)) == (70, 68, 82, 185)
    extern = [r for r in rows(w/'sources.csv') if r['消费特征'] in keys]
    assert Counter(r['模块'] for r in extern) == {'match-analysis': 51, 'tactical-analysis': 56}
    return Counter(r['键'][:2] for r in orig)


if __name__ == '__main__':
    print('K23 原键与修订表', dict(verify_table()))
    verify_k2()
    verify_k3()
    print('六秒题及错形变参', verify_probe())
    verify_second_probe()
    verify_second_window()
    verify_second_ledger()
    verify_third_clock()
    verify_third_inputs()
    print('K23 教学正反例、@line-1 与 X03 双向误报复算完成')
