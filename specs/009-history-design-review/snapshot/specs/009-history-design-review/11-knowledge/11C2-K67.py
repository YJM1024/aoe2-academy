"""009 r1 11C2 · K6/K7 逐键合成练习。-IBS。表中一般规则优先。

各题只改变指定分量。预设其余必要项逐项有证且获准，时钟单位毫秒，金额同种原账整数。
本文件不签发 58、65、66。入口 rank 的 receipt 仅为下文计算的教学投影。
调用方须先按 11A 和 11B 逐条验证来源、身份、协议、作用域、可信版本、权限、
硬限制与方案全集，再从共同应答逐案求同向最坏净值。binding 为已确认的非空快照元组，
覆盖主体、用途、题版、目标、规则、视角、截止、共同景、源根与许可代次等。
不同案影响范围在调用前分区，权限不足的整次请求统一不可用。无独立证据不能拆出保留项。
此处只检两路直接实读的一致、类型、未决、否决和侧别。不会仅据自报绑定放行生产。
"""
import csv
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import median


def receipt(key, binding, rev, values, *, via=None, authorized=True):
    if authorized is not True:
        return {"authorized": False}
    return dict(key=key, binding=binding, rev=rev, values=dict(values),
                via=via, authorized=True)


def _valid(values):
    return (isinstance(values, dict) and bool(values)
            and all(isinstance(k, str) and k and isinstance(v, tuple) and v
                    and all(type(x) in (int, F) for x in v) for k, v in values.items())
            and len({len(v) for v in values.values()}) == 1)


def _front(names, values, priority):
    """只对可比精确值排序。无授权全序则按非支配层。"""
    def better(i, j):
        a, b = values[i], values[j]
        if priority is not None:
            return tuple(a[k] for k in priority) > tuple(b[k] for k in priority)
        return a != b and all(x >= y for x, y in zip(a, b, strict=True))

    rest, result = set(names), []
    while rest:
        layer = frozenset(i for i in rest if not any(better(j, i) for j in rest))
        result.append(layer)
        rest -= layer
    return tuple(result)


def rank(values, priority=None, *, state='领先', independent=(), local=False,
         selection=None, scout=False, branch=None, team=False, cooperation=None,
         cross=False, transition=None, binding=None, denied=(), pending=(),
         sides=None, authorized=True, scout_plans=None):
    """sides 传各侧获准进入比较的案名集合；省略仅表示各活动侧都已独证同一批候选。
    values 为本批次已折入所有同根成本一次的可比向量，含可量化的舍项。
    pending 可同时登记未知净值的备选。denied 与 pending 交叠时两者均留，否决优先。
    scout_plans 是按查法任务根预登记的全部涉查案，含已淘汰但有核算值的查法。
    查法口须恰好覆盖该集合，不能拿另一条同值维持线替代。选择口仍要覆盖整组。
    """
    if authorized is not True:
        return {"status": "不可用"}
    channels = [('k3.selection', local, selection), ('k3.branch', scout, branch),
                ('k6.cooperation', team, cooperation), ('k6.transition', cross, transition)]
    if any(on is True and isinstance(r, dict) and r.get('authorized') is False
           for _, on, r in channels):
        return {"status": "不可用"}
    groups = {'领先': ('兑现',), '落后': ('修复',), '相持': ('兑现', '修复'), '未知': ('独立',)}[state]
    reads = {'k6.routes', 'k6.joint', 'k6.situation'}
    reads.update({'兑现': 'k6.convert', '修复': 'k6.recover'}[g] for g in groups if g != '独立')
    denied, pending, gaps, versions = set(denied), set(pending), set(), {}
    registered = (set(scout_plans) if isinstance(scout_plans, (set, frozenset)) else set())
    if scout is True:
        if local is not True:
            gaps.add('缺局部选择')
        if not registered or not registered <= set(values):
            gaps.add('查法全集')
    elif scout_plans is not None:
        gaps.add('查法开关冲突')
    if not _valid(values):
        gaps.add('净值类型或量纲')
    for key, on, r in channels:
        if on is False:
            continue
        if on is not True or not isinstance(r, dict) or r.get('authorized') is not True:
            gaps.add(key)
            continue
        reads.add(key)
        projected = r.get('values')
        if not (isinstance(binding, tuple) and binding and r.get('key') == key
                and repr(r.get('binding')) == repr(binding)
                and type(r.get('rev')) is str and r['rev']
                and _valid(projected) and _valid(values)
                and (set(projected) == registered <= set(values) if key == 'k3.branch'
                     else set(projected) == set(values))
                and all(repr(v) == repr(values[a]) for a, v in projected.items())):
            gaps.add(key)
        else:
            versions[key] = r['rev']
    if local and isinstance(selection, dict) and (selection.get('via') != versions.get('k3.branch')):
        gaps.add('分支版本')
    if priority is not None and _valid(values):
        if (not all(type(i) is int for i in priority)
                or sorted(priority) != list(range(len(next(iter(values.values())))))):
            gaps.add('目标次序')
    if gaps:
        pending.update(values)
    fronts, cost = {}, {}
    for group in groups:
        if group == '独立':
            pool = set(independent)
        elif sides is None:
            pool = set(values)
        else:
            pool = set(sides.get(group, ()))
            if group not in sides:
                gaps.add(group)
        pending.update(pool - values.keys())
        available = (pool & values.keys()) - denied - pending
        fronts[group] = _front(available, values, priority)
        cost[group] = {a: tuple(max(values[b][k] for b in available) - v
                                for k, v in enumerate(values[a])) for a in available}
    best = frozenset().union(*(f[0] for f in fronts.values() if f))
    unique = (next(iter(best)) if len(best) == 1 and all(fronts.values()) and not gaps
              and not (pending - denied) and state != '未知' else None)
    return dict(reads=reads, versions=versions, fronts=fronts, cost=cost, best=best,
                unique=unique, denied=denied, pending=pending, gaps=gaps)


def check_rank():
    values = {'A': (6, 2), 'B': (5, 7)}
    r = rank(values, (0, 1))
    assert r['unique'] == 'A' and r['cost']['兑现']['A'] == (0, 5)
    assert rank(values)['best'] == {'A', 'B'}
    assert rank(values, (1, 0))['unique'] == 'B'
    assert rank(values, state='相持', sides={'兑现': {'A'}})['unique'] is None
    assert rank(values, state='相持', sides={'兑现': {'A'}, '修复': {'B'}})['best'] == set(values)
    unknown = rank(values, state='未知', independent={'A'})
    assert unknown['best'] == {'A'} and 'k6.convert' not in unknown['reads']
    assert rank(values, (0, 1), pending={'C'})['unique'] is None
    assert rank(values, (0, 1), pending={'A'}, denied={'A'})['unique'] == 'B'
    # 单木目标，已证明可按时执行。X03 经 k3.selection 与 k3.branch 各读一次。
    bind = ('X03@1', '红', '教学', 760000, '本人', '甲', '木', '复停', '根1', 1)
    def replay(no_report, rev, *, drop=False, via=None, permit=True, scope=bind):
        # 假设回报的前两格完全区分，另有无报时走发展。税前值先按兼容状态取最坏。
        payoffs = [(4, 0), (2, 6)]
        direct = min(a for a, _ in payoffs)
        gross = [max(pair) for pair in payoffs] + ([direct] if no_report else [])
        v = {'发展': (direct,), '追击': (min(b for _, b in payoffs),), '查': (min(gross) - 1,)}
        base = bind + (no_report,)
        s = receipt('k3.selection', base, 's' + rev, v, via=via or rev)
        b = None if drop else receipt('k3.branch', scope + (no_report,), rev,
                                      {'查': v['查']}, authorized=permit)
        return rank(v, binding=base, local=True, selection=s, scout=True, branch=b, scout_plans={'查'})

    full = replay(False, 'b1')
    assert full['unique'] == '查' and full['cost']['兑现']['发展'] == (1,)
    assert {'k3.selection', 'k3.branch'} <= full['reads']
    assert replay(True, 'b2')['unique'] == '发展'
    assert replay(True, 'b2', via='b1')['unique'] is None
    assert replay(False, 'b1', drop=True)['unique'] is None
    assert replay(False, 'b1', scope=bind[:-1] + (True,))['unique'] is None
    assert replay(False, 'b1', permit=False) == {'status': '不可用'}
    restored = replay(False, 'b3')
    assert restored['best'] == full['best'] and restored['versions'] != full['versions']
    assert rank(values, branch={'authorized': False})['best'] == set(values)
    for invalid in (True, 1.0, None):
        assert not rank({'A': (invalid,), 'B': (0,)})['best']
        assert rank({'A': (1,), 'B': (0,)})['unique'] == 'A'


def subsets(items, start=0):
    items = tuple(items)
    for n in range(start, len(items) + 1):
        yield from map(frozenset, combinations(items, n))


def routes(enabled, deposit, hold, interception, breach):
    # 本题拦截止于入藏前，破门止于倒计时届满前，无同刻先手。
    if enabled is None:
        return [routes(e, deposit, hold, interception, breach) for e in (False, True)]
    return (deposit + hold, interception < deposit, breach < deposit + hold) if enabled else ()


def corridor(paths, capacity, deadline, failures):
    """单车候选逐路给出全程耗时与同窗共享路段，封路持续全窗。"""
    def run(blocked):
        valid = [i for i, (duration, edges) in enumerate(paths)
                 if duration <= deadline and not blocked.intersection(edges)]
        return max(len(group) for group in subsets(valid)
                   if all(sum(e in paths[i][1] for i in group) <= cap
                          for e, cap in capacity.items()))
    return run(set()), tuple(run(blocked) for blocked in failures)


def production(second=7000, net=False, deadline=10000, *, stock=80, hold=20,
               shared=False, detail=False):
    """@line-1 强制尝试。原线首批已付，窗口内只允许两个续转起点，不追开。
    普通返回首缺、1000 处理后余额、续转按期总件数、续转安排。
    detail=True 另给原线含已付批、实付、新增数及付款前后余额。
    deadline 只改收货点，排程用 @line-1 的固定窗口。所有现金均为可用木。
    """
    assert type(second) is int and 7000 <= second < 2**63
    assert type(hold) is type(stock) is type(deadline) is int and 0 <= hold <= 80
    assert type(shared) is type(net) is type(detail) is bool
    cash = stock if net else stock - hold
    assert 0 <= cash <= 80
    initial_gap = max(0, 80 - cash)
    events = {1000: 30, 4000: 20, 7000: 15}
    if second <= 10000:
        events[second] = events.get(second, 0) + 15
    stop = reason = None
    blockers = {}
    schedule, ledger, payments = [], [], []
    for t, incoming in sorted(events.items()):
        cash += incoming
        before = cash
        if t == 1000:
            if cash >= 80:
                payments.append(('建造', t, 80))
                cash -= 80
            else:
                stop, reason = t, ('建造缺木', 80 - cash)
                blockers['建造缺木'] = 80 - cash
        elif t in (4000, 7000):
            assert cash >= 15  # 本题即使可用净账为零，交存也足以支撑原线。
            cash -= 15
            payments.append(('原线', t, 15))
            schedule.append((0, t, t + 3000))
            if stop is None:
                if shared or cash < 15:
                    stop = t
                    if shared:
                        blockers['共槽'] = 1
                    if cash < 15:
                        blockers['批次缺木'] = 15-cash
                    # reason 与 K23 对齐为首停摘要。blockers 独立列出并存阻断。
                    reason = ('共槽', 0) if shared else ('批次缺木', 15-cash)
                else:
                    cash -= 15
                    payments.append(('新线', t, 15))
                    schedule.append((1, t, t + 3000))
        ledger.append((t, before, before - cash, cash))
    total = sum(end <= deadline for _, _, end in schedule)
    if not detail:
        return initial_gap, ledger[0][-1], total, schedule
    old = [(1000, 4000)] + [(a, b) for line, a, b in schedule if line == 0]
    new = [(a, b) for line, a, b in schedule if line == 1]
    return dict(initial_gap=initial_gap, ledger=ledger, payments=payments, old=old, new=new,
                stop=stop, reason=reason, batches=sum(end <= deadline for _, end in new),
                total=total, schedule=schedule, closing=cash, blockers=blockers, unknown=False)


def deployment(rows, deadline):
    """rows 已按作用根排重，行程含集结和生效。"""
    counts = {}
    for kind, release, ready, earliest, latest in rows:
        certain, possible = counts.get(kind, (0, 0))
        start = max(release, ready)
        counts[kind] = (certain + int(latest is not None and start + latest <= deadline),
                        possible + int(start + earliest <= deadline))
    return counts


def joint(jobs, capacity):
    """固定排程。每行是需求根、开始、结束和不可替换的实际代次集，已核先释放。"""
    ticks = sorted({t for _, a, b, _ in jobs for t in (a, b)})
    for start, end in zip(ticks, ticks[1:]):
        tasks = {}
        for root, a, b, ids in jobs:
            if a <= start < b:
                tasks.setdefault(root, set()).update(ids)
        def load(group):
            return sum(len(tasks[i]) for i in group)
        def conflict(group):
            return load(group) > min(capacity, len(set().union(*(tasks[i] for i in group))))
        bad = [group for group in subsets(tasks, 1) if conflict(group)]
        if bad:
            return (start, end, max(0, load(tasks) - capacity),
                    {g for g in bad if len(g) == len(bad[0])})
    return None


def minimal(groups):
    return {g for g in groups if not any(h < g for h in groups)}


def incompatible(choices, capacity):
    # 有限允许排程全集，各任务可选一个已核过转场的时段。
    groups = [g for g in subsets(choices, 1)
              if all(joint(p, capacity) for p in product(*(choices[k] for k in g)))]
    return minimal(groups)


def constraint(wood, slots, goal, additions, unit=10):
    """同一可启时点的局部放宽。默认原练习每件 10 木，@line-1 明传 15。
    先查准入和先前停线，禁止用局部资源可行性绕过已触发的停线策略。
    """
    assert type(unit) is int and unit > 0
    def available(group):
        return min((wood + sum(additions[k][0] for k in group)) // unit,
                   slots + sum(additions[k][1] for k in group))
    count = {g: available(g) for g in subsets(additions)}
    return (minimal([g for g, n in count.items() if n > available(())]),
            minimal([g for g, n in count.items() if n >= goal]))


def situation(paired, d=2, previous=None, elapsed=None):
    assert d >= 0
    diff = [ours - theirs for ours, theirs in paired]
    lo, hi = min(diff), max(diff)
    verdict = ('领先' if lo > d else '落后' if hi < -d else
               '相持' if -d <= lo and hi <= d else '未知')
    speed = None
    if previous is not None and elapsed and elapsed > 0:
        speed = (F(1000 * (lo - previous[1]), elapsed), F(1000 * (hi - previous[0]), elapsed))
    return verdict, (lo, hi), speed


def endurance(stock, drain, switch, horizon):
    """连续定流、触线即须接替。切后收支持平且无切换费。"""
    assert stock >= 0
    if drain <= 0:
        return horizon, None, None, None
    hit = F(60000 * stock, drain)
    first = int(hit) + 1
    return (min(horizon, int(hit)), hit if hit <= horizon else None,
            first if first <= horizon else None, int(hit) - switch if hit <= horizon else None)


def transition(invest, baseline):
    # 两案均为各期可用增量，初始投资已扣，第一期从投资起算。
    balance = 0
    excess = []
    for change, normal in zip(invest, baseline, strict=True):
        balance += change - normal
        excess.append(balance)
    first = next((i for i, v in enumerate(excess, 1) if v >= 0), None)
    sustained = next((i+1 for i in range(len(excess)) if min(excess[i:]) >= 0), None)
    return excess, first, sustained


def promise(receive, confirmed, leave, until=35000, task_end=35000, revoked=False, full=True):
    # 收到请求、给主守的有效确认送达。已验截止同刻次序，主守仅见确认后可撤。
    active = (confirmed is not None and confirmed <= leave and not revoked and until >= task_end)
    late = None if receive is None or not full else (
        receive + 3000 < leave and (confirmed is None or confirmed > receive + 3000))
    return active, not active if full else None, late


def relay(start, travel, stop=14000, overlap=0, committed=True):
    # 前手全程，后手持续，时间界均可闭合交接。travel 已含就绪。
    if start is None:
        return None, False
    lo, hi = travel
    margin = (None if hi is None else stop - start - hi - overlap, stop - start - lo - overlap)
    return margin, committed is True and margin[0] is not None and margin[0] >= 0


def cooperation(parts, *, paid=10, fee=1, income=(0, 7), opening=0, reserve=(0, 0),
                deadline=30000, before=True, floors=(-10, 0), baseline=(0, 0)):
    """仅一笔新款和一笔可能的期初旧款，同为甲转乙，按来源和分批号核分账。
    baseline 为独退两人各自已核可用变动。返回合作案资产变化另列，不用它放行。
    before 布尔值表示已证所有边界款共序。字典按 (原转单, 分笔号) 给出先后判断，
    缺位或 None 为各自次序未定。此处独立枚举仅适用于未定笔间无其他约束的题。
    已知共同顺序限制时调用方枚举可共存的完整次序映射，逐份调用，禁止交叉拼接。
    """
    if before is not None and type(before) not in (bool, dict):
        return None
    outstanding = {'旧': opening, '新': paid - fee}
    receipts = {}
    for ref, seq, t, amount in parts:
        if type(amount) is not int or amount < 0 or ref not in outstanding or type(t) is not int:
            return None
        if receipts.setdefault((ref, seq), (t, amount)) != (t, amount):
            return None
    order = {k: before.get(k) if type(before) is dict else before
             for k, (t, amount) in receipts.items() if t == deadline}
    if any(x is not None and type(x) is not bool for x in order.values()):
        return None
    unknown = [key for key, b in order.items() if b is None]
    if unknown:
        rows = [(ref, seq, t, amt) for (ref, seq), (t, amt) in receipts.items()]
        cases = tuple(cooperation(rows, paid=paid, fee=fee, income=income, opening=opening,
                                  reserve=reserve, deadline=deadline, floors=floors, baseline=baseline,
                                  before=order | dict(zip(unknown, flags, strict=True)))
                      for flags in product((False, True), repeat=len(unknown)))
        return None if None in cases else cases
    received = 0
    for (ref, seq), (t, amount) in receipts.items():
        if t < deadline or (t == deadline and order[ref, seq]):
            received += amount
            outstanding[ref] -= amount
    if min(outstanding.values()) < 0:
        return None
    closing = sum(outstanding.values())
    actual = (income[0] - paid - reserve[0], income[1] + received - reserve[1])
    assets = sum(income) - fee
    assert sum(actual) == assets + opening - closing - sum(reserve)
    change = tuple(a-b for a, b in zip(actual, baseline, strict=True))
    return (change, sum(change), closing, assets,
            min(a-b for a, b in zip(change, floors, strict=True)) >= 0 and sum(change) >= 0)


def response(payoffs, baseline, observable=True, *, baseline_feasible=True):
    """W 的维持线可行。X09、X11 只有计量基准时应传 False；资格未证不签唯一后悔值。"""
    if observable is not True or not payoffs or not baseline:
        return None
    rows = list(zip(baseline, *payoffs.values(), strict=True))
    def compare(v):
        loss = max(b - x for b, x in zip(baseline, v))
        regret = None if type(baseline_feasible) is not bool else max(
            max(row if baseline_feasible else row[1:]) - x for row, x in zip(rows, v))
        return loss, max(0, loss), regret
    return {key: compare(v) for key, v in payoffs.items()}


def convert(available, floor, loss, on_time=True, pressure=True):
    left = available - floor - loss
    return left, left >= 0 and on_time is True and pressure is True


def recover(gap, repairs, loss):
    return {case: max(0, gap - n + loss) for case, n in repairs.items()}


def fallback(received, move=(0, 400), prep=(0, 600), *, advance=True,
             funding=105000, build=25000, due=130000, policy=104000):
    def finish(u, v):
        return (max(funding, received+u+v) if advance else max(funding, received+u)+v) + build
    lo, hi = (due - finish(move[i], prep[i]) for i in (1, 0))
    return (lo, hi), ('保证' if lo >= 0 else '必迟' if hi < 0 else '未定'), received <= policy and lo >= 0


def k6_sequence(cash, edge, net=(25, 15), paid=20, held=35, risk=5, back=1000, retreat=0):
    free = cash - held - paid
    gain = None if net is None else min(net) - risk
    return (free, gain, edge > 0 and gain is not None and gain > 0
            and min(free, back, retreat) >= 0 and paid <= 20)


def series(legal, received, preparation, locked, first_change):
    if len(legal) < 2:
        return '被迫' if legal else '无可行'
    if received is None:
        return '缺暴露'
    return ('候选' if received + preparation <= min(locked, first_change) else '非该诱因')


def free(options, exhaustive=True, *, effects=None, authorized=True, detail=False):
    """先验请求权，再按已核等价关系归并。同一效果须至少一种做法可行。
    options 的 None 仅指有权知道的未证资格。整体无权不读输入。撤去单路凭据须
    在新快照据剩余原证重建，仍有权知道候选时其资格改未证，不得把撤权视作排除。
    """
    if authorized is not True:
        return {'status': '不可用'}
    by_effect = {}
    for key, status in options.items():
        root = (effects or {}).get(key, key)
        by_effect.setdefault(root, []).append(status if type(status) is bool else None)
    viable = frozenset(k for k, flags in by_effect.items() if True in flags)
    unresolved = frozenset(k for k, flags in by_effect.items() if k not in viable and None in flags)
    complete = exhaustive is True and not unresolved
    verdict = ('自主' if len(viable) >= 2 else '待核' if not complete
               else '被迫' if viable else '不可行')
    if detail:
        return dict(verdict=verdict, viable=viable, complete=complete, unresolved=unresolved,
                    full_stratum=viable if complete else None)
    return verdict, viable


def preference(records, target, base=None):
    """同一分层，已核选择时窗覆盖。None 表示未知，空选择仅在已核未选时给出。"""
    roots = {}
    for key, opts, chosen in records:
        if roots.setdefault(key, (opts, chosen)) != (opts, chosen):
            return None
    sample = [picked for (status, allowed), picked in roots.values()
              if status == '自主' and target in allowed]
    n = len(sample)
    u = sample.count(None)
    a = sum(target in pick for pick in sample if pick is not None)
    point = F(a, n-u) if n > u else None
    bounds = (F(a, n), F(a+u, n)) if n else None
    return ((a, n-u-a, u), point, bounds,
            100*(point-base) if point is not None and base is not None else None)


def k7_sequence(roots):
    """每个原局仅有一个守坡起始段。status 表阶段与自主资格，延迟以入段为零点。"""
    eligible = [(action, t) for status, action, t in roots.values() if status == '自主' and action]
    other = {}
    for status, action, t in roots.values():
        if status == '自主' and not action:
            status = '选择未知'
        if status != '自主':
            other[status] = other.get(status, 0) + 1
    timed = [F(t) for _, t in eligible if t is not None]
    n = len(eligible)
    return (F(sum(a == '攻' for a, t in eligible), n) if n else None,
            other, median(timed) if timed else None, (len(timed), n))


def stability(first, second, minimum=5, drift=4):
    """两期独立簇，教学每簇一人一系列且等样本、无缺失。
    簇内分子为采用根数，分母 100，已核同岗基准 50/100。枚举全部重抽取全范围，
    种子不适用。不以本题阈值作真实签发依据。
    """
    if min(len(first), len(second)) < 2 or set(first) & set(second):
        return None
    def bounds(period):
        trials = [F(sum(group), len(period))-50
                  for group in product(period.values(), repeat=len(period))]
        return min(trials), max(trials)
    a, b = bounds(first), bounds(second)
    shift = (b[0] - a[1], b[1] - a[0])
    return a, b, shift, min(a[0], b[0]) >= minimum and max(map(abs, shift)) <= drift


def adaptation(pairs):
    # 配对均由同层相邻赛次生成，exposed=False 需证明未暴露。
    rates = []
    for group in (True, False):
        eligible = [a != b for exposed, a, b, both in pairs
                    if exposed is group and both and a is not None and b is not None]
        rates.append(F(sum(eligible), len(eligible)) if eligible else None)
    return (*rates, None if None in rates else 100*(rates[0]-rates[1]))


def position(grant, required, sources):
    # grant 已独立验用途、有效期和授权对象，此处只计算许可代次与合格片段。
    if type(grant) is not int or grant != required:
        return None
    result = {}
    for ref, voiced, locator, text in sources:
        if voiced and locator and text:
            if result.setdefault(ref, (locator, text)) != (locator, text):
                return '归属冲突'
    return result


def tradeoff(records):
    # 档位、日期、呈现顺序、风险、是否接受。各日均为无提示可自主的首答。
    if len({row[3] for row in records}) != 1:
        return None
    latest = None
    bracket = None
    for level in sorted({row[0] for row in records}):
        rows = [r for r in records if r[0] == level]
        if (len({r[1] for r in rows}) < 2 or {r[2] for r in rows} != {1, -1}
                or len({r[4] for r in rows}) != 1):
            return None
        if rows[0][4]:
            if bracket is not None:
                return None
            latest = level
        elif latest is None:
            return None
        elif bracket is None:
            bracket = latest, level
    return bracket


def priorities(strict, equal=()):
    # 原始目标按等价类收缩，冲突节点和经过其推导的关系隔离。
    goals = {k for pair in (*strict, *equal) for k in pair}
    classes = {k: k for k in goals}
    for a, b in equal:
        left, right = classes[a], classes[b]
        classes = {k: left if v == right else v for k, v in classes.items()}
    edges = {(classes[a], classes[b]) for a, b in strict}
    def closure(e):
        while True:
            result = e | {(a, d) for a, b in e for c, d in e if b == c}
            if result == e:
                return e
            e = result
    blocked = {a for a, b in closure(edges) if a == b}
    clean = closure({e for e in edges if not blocked.intersection(e)})
    return ({k for k in goals if classes[k] in blocked},
            {(a, b) for a in goals for b in goals if (classes[a], classes[b]) in clean})


def practice(confirmed, routes, deadline=60000, ceiling=12):
    # rank 的已核可行路线集。守线须穿过含末点的承诺窗。公共题可独立传 ceiling=None。
    return {name for name, (contacts, cost, losses) in routes.items()
            if name in confirmed and contacts and min(contacts) > deadline and losses == 0
            and (ceiling is None or cost <= ceiling)}


def concordance(expected, choices, exceptions=()):
    if expected is None:
        return None
    valid = {root: action for root, (status, action) in choices.items()
             if root not in exceptions and status == '自主' and action is not None}
    contrary = {root for root, action in valid.items() if action not in expected}
    return (F(len(valid)-len(contrary), len(valid)) if valid else None, contrary)


def revision(old, new, explicit, authorized, reads, empties):
    # 已核同一说话人。私密传播清单仅供获准的内部失效作业，外部撤权统一不可用。
    if not authorized:
        return None
    domain, date, oldmax = old
    domain2, date2, newmax = new
    if domain != domain2:
        return '例外', set()
    if date2 is None or date is None or date2 <= date or not explicit:
        return '待核', set()
    if oldmax == newmax:
        return '未改额度', set()
    return '修订', set(reads) | set(empties)


def check_strategy():
    assert routes(None, 9000, 60000, 8000, 80000) == [(), (69000, True, False)]
    assert routes(True, 9000, 60000, 9000, 68000) == (69000, False, True)
    cap = {'桥甲': 1, '桥乙': 1, '渡': 2}
    paths = [(10, {'桥甲'}), (9, {'桥乙'})]
    assert corridor(paths, cap, 10, [{'桥甲'}, {'桥乙'}]) == (2, (1, 1))
    shared = [(t, e | {'渡'}) for t, e in paths]
    assert corridor(shared, cap, 10, [{'渡'}]) == (2, (0,))
    assert corridor(shared, dict(cap, 渡=1), 10, []) == (1, ())
    assert production()[:3] == (20, 10, 4) == production(net=True, stock=60)[:3]
    assert production(net=True)[:2] == (0, 30)
    assert production(7001)[2:] == (3, [(0, 4000, 7000), (1, 4000, 7000),
                                         (0, 7000, 10000)])
    assert 7001 + 3000 > 10000 and production(shared=True)[2] == 2
    assert not any(line and start == 4000 for line, start, end in production(hold=21)[3])
    cavalry = [('骑', t, 0, 0, 0) for t in (8000, 9000)]
    for low, high, expected in [(9999, 10000, (1, 1)), (10001, 10001, (0, 0)), (9999, None, (0, 1))]:
        assert deployment(cavalry + [('弓', 0, 0, low, high)], 10000) == {'骑': (2, 2), '弓': expected}
    ids = set(range(4))
    left, right, delayed = ('西', 0, 4000, ids), ('东', 2000, 6000, ids), ('东', 4000, 8000, ids)
    pair = {frozenset(('西', '东'))}
    assert joint([left, left], 4) is None
    assert joint([left, right], 4) == (2000, 4000, 4, pair)
    assert joint([left, right], 8) == (2000, 4000, 0, pair)
    assert incompatible({'西': [left], '东': [right]}, 8) == pair
    assert not incompatible({'西': [left], '东': [right, delayed]}, 4)
    add = {'木': (10, 0), '槽': (0, 1)}
    full = {frozenset(add)}
    assert constraint(0, 0, 1, add) == (full, full)
    assert constraint(0, 0, 2, add) == (full, set())
    assert constraint(0, 0, 1, {'木': (10, 0)}) == (set(), set())
    assert situation([(10, 9), (10, 11)], 2, (-3, -1), 10000) == ('相持', (-1, 1), (0, F(2, 5)))
    for a, b, verdict in [(3, 5, '领先'), (-5, -3, '落后'), (-2, 2, '相持'), (1, 4, '未知')]:
        assert situation([(10, 10-a), (10, 10-b)])[0] == verdict
    assert situation([(10, 7), (12, 9)])[1] == (3, 3)
    assert endurance(60, 20, 60000, 190000) == (180000, 180000, 180001, 120000)
    assert endurance(60, 0, 60000, 90000) == (90000, None, None, None)
    assert transition([-3, 4, -2, 3], [0]*4) == ([-3, 1, -1, 2], 2, 4)
    assert transition([-3, 4, -2], [0]*3)[1:] == (2, None)
    assert promise(23000, None, 24000) == (False, True, False)
    assert promise(20000, None, 24000) == (False, True, True)
    assert promise(20000, 23000, 24000) == (True, False, False)
    assert not promise(20000, 23000, 24000, revoked=True)[0]
    assert relay(0, (10000, 10000)) == ((4000, 4000), True)
    assert relay(5000, (10000, 10000)) == ((-1000, -1000), False)
    assert relay(0, (24000, 29000), 30000, 5000) == ((-4000, 1000), False)
    assert relay(None, (10000, 10000)) == (None, False)
    assert not relay(0, (10000, None))[1] and not relay(0, (10000, 10000), committed=False)[1]
    due = [('新', 1, 30000, 9)]
    late = [('新', 1, 30001, 9)]
    old = [('旧', 1, 29000, 9)]
    paid = cooperation(due)
    assert paid == ((-10, 16), 6, 0, 6, True) == cooperation(due*2)
    assert cooperation(late) == ((-10, 7), -3, 9, 6, False)
    assert cooperation(due, before=None) == (cooperation(late), paid)
    assert cooperation(due, reserve=(0, 7)) == ((-10, 9), -1, 0, 6, False)
    assert cooperation(late + old, opening=9, baseline=(0, 9))[1] == -3
    assert cooperation(due + old, opening=9)[1] == 15
    assert cooperation(late, opening=9)[1:3] == (-3, 18)
    assert cooperation(due + [('新', 2, 20000, 1)]) is None
    for partial in range(10):
        for t in (29999, 30000, 30001):
            for before in (False, True):
                parts = [('新', 1, 20000, partial), ('新', 2, t, 9-partial)]
                received = 9 if t < 30000+int(before) else partial
                assert cooperation(parts, before=before) == (
                    (-10, 7+received), received-3, 9-received, 6, received >= 3)
    assert cooperation([('新', 1, 30000, 4)], paid=5, income=(12, -3), floors=(0, 0))[0] == (7, 1)
    assert not cooperation([('新', 1, 30000, 4)], paid=5, income=(12, -5), floors=(0, 0))[-1]
    payoff = {'A': (6, 1), 'B': (3, 3)}
    assert response(payoff, (2, 2)) == {'A': (1, 1, 2), 'B': (-1, 0, 3)}
    assert response({'A': (6, 1)}, (2, 2))['A'][2] == 1
    assert response(payoff, (2, 2), False) is None
    assert [convert(60, 48, x) for x in (8, 6, 18)] == [(4, True), (6, True), (-6, False)]
    assert not convert(54, 48, 8)[1]
    assert recover(5, {'正常': 3, '漏防': 6}, 1) == {'正常': 3, '漏防': 0}
    assert fallback(104000) == ((0, 0), '保证', True)
    assert fallback(104001) == ((-1, 0), '未定', False)
    assert fallback(104001, (399, 399), (600, 600)) == ((0, 0), '保证', False)
    assert fallback(104001, (400, 400), (600, 600)) == ((-1, -1), '必迟', False)
    assert fallback(104000, advance=False) == ((-600, 0), '未定', False)
    assert fallback(104000, prep=(1, 600), advance=False)[1] == '必迟'
    assert k6_sequence(55, 1) == (0, 10, True)
    assert k6_sequence(54, 1) == (-1, 10, False)
    assert not k6_sequence(55, 0)[2] and not k6_sequence(55, 1, None)[2]
    assert series('甲乙', 5000, 4000, 10000, 10000) == '候选'
    assert series('甲乙', 6001, 4000, 10000, 10000) == '非该诱因'
    assert series('甲', 5000, 4000, 10000, 10000) == '被迫'
    check_rank()


def check_style():
    both = free({'攻': True, '守': True})
    forced = free({'攻': True, '守': False})
    maybe = free({'攻': True, '守': None})
    assert (both[0], forced[0], maybe[0]) == ('自主', '被迫', '待核')
    assert free({'攻': False})[0] == '不可行'
    assert free({'攻': True}, exhaustive=False)[0] == '待核'
    roots = [(root, both, action) for root, action in zip('ABCDE', ['攻', '攻', '攻', '守', None])]
    roots += [roots[0], ('F', forced, '攻'), ('G', maybe, '攻')]
    assert preference(roots, '攻', F(1, 2)) == ((3, 1, 1), F(3, 4), (F(3, 5), F(4, 5)), 25)
    assert preference(roots + [('A', both, '守')], '攻') is None
    assert preference(roots[4:5], '攻')[1:3] == (None, (0, 1))
    assert preference(roots[-2:], '攻')[1:3] == (None, None)
    seven = {'甲': ('自主', '攻', 400), '乙': ('自主', '守', 501),
             '丙': ('终局', None, None), '丁': ('截断', None, None), '戊': ('未定', None, None),
             '己': (forced[0], '攻', None), '庚': (maybe[0], '攻', None)}
    before = k7_sequence(seven)
    assert before == (F(1, 2), {k: 1 for k in ('终局', '截断', '未定', '被迫', '待核')},
                      F(901, 2), (2, 2))
    after = k7_sequence(dict(seven, 丁=('自主', '守', 500)))
    assert after[0] == F(1, 3) and '截断' not in after[1]
    assert (before[0] + 0)/2 == F(1, 4)
    seen = {'甲': 58, '乙': 60}
    assert stability(seen, {'丙': 60, '丁': 58}) == ((8, 10), (8, 10), (-2, 2), True)
    assert not stability(seen, {'丙': 42, '丁': 45})[-1]
    assert stability(seen, {'甲': 60, '丁': 58}) is None
    pairs = [(i < 3, '守', '攻' if i in (0, 1, 3) else '守', True) for i in range(6)]
    assert adaptation(pairs) == (F(2, 3), F(1, 3), F(100, 3))
    assert adaptation([(True, '守', '攻', False)] + pairs[1:])[-1] == F(100, 6)
    assert adaptation(pairs[:3])[-1] is None
    source = [('S', True, '甲@1#1', '正赛偏守')]
    assert position(1, 1, source * 2) == {'S': ('甲@1#1', '正赛偏守')}
    assert position(1, 2, None) is None and position(2, 2, []) == {}
    assert position(2, 2, source) == position(1, 1, source)
    tests = [(n, day, order, 4, n == 2) for day, order in [(1, 1), (2, -1)] for n in (2, 3)]
    assert tradeoff(tests) == (2, 3)
    assert tradeoff(tests[:2]) is None
    assert tradeoff(tests[:-1] + [(3, 2, -1, 5, False)]) is None
    edges = [('保', '练'), ('练', '观')]
    assert priorities(edges) == (set(), set(edges) | {('保', '观')})
    assert priorities(edges+[('观', '保')]) == (set('保练观'), set())
    assert priorities(edges+[('先', '保'), ('观', '末')], [('保', '观')]) == (set('保练观'), set())
    candidates = {'前压': ([65000, 61000], 8, 0), '固守': ([63000, 64000], 12, 0)}
    feasible = rank({'前压': (-8, -2), '固守': (-12, -1)})['fronts']['兑现']
    accepted = frozenset().union(*feasible)
    assert practice(accepted, candidates) == set(candidates)
    assert practice(accepted, dict(candidates, 前压=([65000, 60000], 8, 0))) == {'固守'}
    assert practice(accepted, candidates, ceiling=10) == {'前压'}
    assert practice(accepted, candidates, ceiling=None) == set(candidates)
    choices = {'甲': ('自主', '守'), '乙': ('自主', '守'), '丙': ('自主', '攻')}
    assert concordance({'守'}, choices) == (F(2, 3), {'丙'})
    assert concordance({'守'}, dict(choices, 丙=('被迫', '攻'))) == (1, set())
    assert concordance(None, choices) is None
    args = (True, True, {'实践'}, {'旧查空'})
    assert revision(('正赛', 1, 12), ('正赛', 2, 10), *args) == ('修订', {'实践', '旧查空'})
    assert revision(('正赛', 1, 12), ('训练', 2, 10), *args)[0] == '例外'
    assert revision(None, None, True, False, None, None) is None


def check_trial():
    """11C-trial.md 的 R1～4 与 T1～5。另从原始矩阵及逐次实收构造，不导入其他试件。"""
    base = ('红', '教学', '本席', '甲', 760000, 776000, '木', '根1', 1)
    pay = {'发展': (4, 2), '追击': (0, 6)}
    for i, (cases, changed, floor, choose) in enumerate((
            ([(0,), (1,)], True, 3, '查'),
            ([(0,), (1,), (0, 1)], True, 1, '发展'),
            ([(0,), (0, 1)], False, 1, '发展'),
            ([(0, 1), (1,)], True, 1, '发展')), 1):
        answers = [max((min(v[s] for s in group), a) for a, v in pay.items()) for group in cases]
        switch = len({name for amount, name in answers}) > 1
        net = min(amount for amount, name in answers) - 1
        assert (switch, net) == (changed, floor)
        # 等值等待按早做规则在局部合并，保留被排除查法的实读和理由。
        v = {a: (min(row),) for a, row in pay.items()} | {'查': (net,)}
        key = base + ('R'+str(i), tuple(cases))
        rev = '查@'+str(i)
        direct = receipt('k3.branch', key, rev, {'查': (net,)})
        select = receipt('k3.selection', key, '选@'+str(i), v, via=rev)
        ranked = rank(v, local=True, selection=select, scout=True, branch=direct,
                      binding=key, denied=() if switch else ('查',), scout_plans={'查'})
        assert ranked['unique'] == choose and ('查' in ranked['denied']) == (i == 3)

    def path(middle, reserve):
        parts = [('旧', 1, 20000, 5), ('新', 1, 20000, 3), ('新', 2, middle, 1), ('新', 3, 31000, 5)]
        ticks = [10000, 20000, 25000, 30000, 30001, 31000]
        states = [cooperation(parts, opening=5, deadline=t, reserve=reserve if t >= 25000 else (0, 0),
                              income=(0, 7 if t >= 20000 else 0), baseline=(0, 5 if t >= 20000 else 0))
                  for t in ticks]
        totals = [r[1] for r in states]
        assert totals[-1] == 5
        flow = [v-u for u, v in zip([0]+totals, totals)]
        net, first, sustained = transition(flow, [0]*len(flow))
        assert net == totals and ticks[first-1] == 20000 and ticks[sustained-1] == middle
        return states[3]

    on, late = (path(t, (0, 1)) for t in (30000, 30001))
    assert on == ((-10, 10), 0, 5, 6, True)
    assert late == ((-10, 9), -1, 6, 6, False)
    assert {on[-1], late[-1]} == {True, False}   # T4 只知两种到账可能，撤保证
    a, b = (path(t, (1, 0)) for t in (30000, 30001))
    assert a == ((-11, 11), 0, 5, 6, False)
    assert b == ((-11, 10), -1, 6, 6, False)
    assert all(r[0][0] < -10 for r in (a, b)) and {r[1] for r in (a, b)} == {-1, 0}


def line_effects(second, hold, shared, goal):
    """@line-1 的下游敏感性。仅看守住原线后能否多交 goal 件。
    另假设新单位在目标区即时可用，无其他生效滞后。只按强制尝试的排程算，
    放宽预约、槽、打款时点只作反事实，不表示允许挪走预约或预支迟款。
    """
    detail = production(second, hold=hold, shared=shared, detail=True)
    jobs = [(('原', t), t, end, {0}) for t, end in detail['old']]
    jobs.extend((('新', t), t, end, {1}) for t, end in detail['new'])
    conflict = joint(jobs, 1 if shared else 2)
    # 全槽、全时段均已核，空时可证为零。旧线那批不能计作新增部署。
    bolts = [('弓', t, end, 0, 0) for t, end in detail['new']]
    delivered = deployment(bolts, 10000).get('弓', (0, 0))
    unresolved = recover(goal, {'按期': delivered[0]}, 0)['按期']
    feasible = conflict is None and not unresolved
    # 守住原线优先，同达不到目标时不作无效投资；独立演算已核维持可行。
    values = {'扩产': (int(feasible),), '维持': (0,)}
    ranked = rank(values, denied=() if feasible else ('扩产',))
    # constraint 允许按单项或联合放宽。每种干预都需按相同的停线规则重排。
    counts = {}
    for group in subsets(('释放预约', '独立槽', '按期实收')):
        revised = production(7000 if '按期实收' in group else second,
                             hold=0 if '释放预约' in group else hold,
                             shared=shared and '独立槽' not in group, detail=True)
        counts[group] = revised['batches']
    needed = minimal([s for s, count in counts.items() if count >= goal])
    return conflict, delivered, unresolved, ranked['unique'], needed


def check_production():
    """不用逐步调度产生预期。由 1000、4000、7000 三个累计付款前缀反求阈值。"""
    histogram = [0, 0, 0]
    for at, h, shared in product((7000, 7001), range(81), (False, True)):
        d = production(at, hold=h, shared=shared, detail=True)
        build = h <= 30
        first = not shared and h <= 20
        second = first and h <= (20 if at == 7000 else 5)
        n = int(first) + int(second)
        histogram[n] += 1
        first_paid = 80 * build
        spent4 = 15 * (1 + first)
        spent7 = 15 * (1 + second)
        b1 = 110 - h
        b4 = 130 - h - first_paid
        b7 = 145 - h + 15 * (at == 7000) - first_paid - spent4
        trace = [(1000, b1, first_paid, b1-first_paid), (4000, b4, spent4, b4-spent4),
                 (7000, b7, spent7, b7-spent7)]
        if at > 7000:
            trace.append((at, b7-spent7+15, 0, b7-spent7+15))
        closure = 130 - h - first_paid - 15*n
        assert d['ledger'] == trace and d['closing'] == closure
        pay = ([('建造', 1000, 80)] if build else []) + [('原线', 4000, 15)]
        if first:
            pay.append(('新线', 4000, 15))
        pay.append(('原线', 7000, 15))
        if second:
            pay.append(('新线', 7000, 15))
        assert d['payments'] == pay
        for tick, balance, can_continue, paid_extra in (
                (4000, b4-15, build, first), (7000, b7-15, first, second)):
            # 只在本轮开始前尚有资格时查需要放宽的资源与槽。已停时不能补开。
            if not can_continue:
                assert ('新线', tick, 15) not in pay
                continue
            additions = {'木': (15, 0), '槽': (0, 1)}
            _, enough = constraint(balance, int(not shared), 1, additions, unit=15)
            required = set()
            if balance < 15:
                required.add('木')
            if shared:
                required.add('槽')
            assert enough == {frozenset(required)} and (not required) == paid_extra
        assert d['old'] == [(1000, 4000), (4000, 7000), (7000, 10000)]
        assert d['new'] == [(4000, 7000), (7000, 10000)][:n]
        stop = 1000 if not build else 4000 if not first else 7000 if not second else None
        assert d['stop'] == stop and d['total'] == 2+n and d['batches'] == n
        assert production(at, hold=h, shared=shared) == (h, b1-first_paid, 2+n, d['schedule'])
        for goal in (1, 2):
            hit = n >= goal
            # 以最小可达方案独立构造达标的极小组合。
            minimum = {'独立槽'} if shared else set()
            if h > 20:
                minimum.add('释放预约')
            expect = {frozenset(minimum)}
            if goal == 2 and at > 7000 and 5 < h <= 20:
                expect = {frozenset(minimum | {change}) for change in ('释放预约', '按期实收')}
            assert line_effects(at, h, shared, goal) == (
                None, (n, n), max(0, goal-n), '扩产' if hit else '维持', expect)
    assert histogram == [282, 15, 27]
    assert production(hold=21, detail=True)['closing'] == 29
    for h in range(21, 31):
        assert production(hold=h, shared=True, detail=True)['blockers'] == {
            '共槽': 1, '批次缺木': h-20}
    assert production(hold=31, detail=True)['reason'] == ('建造缺木', 1)
    assert production(hold=80, detail=True)['closing'] == 50
    assert production(7001, hold=5, detail=True)['stop'] is None
    assert production(7001, hold=6, detail=True)['stop'] == 7000
    return histogram


def check_autonomy():
    """C-06。资格、可选集完整性、特定目标可做、是否实选分别取证。"""
    assert free(None, authorized=False) == {'status': '不可用'}
    count = 0
    for a, b, c, full in product((True, False, None), (True, False, None), (True, False, None),
                                  (True, False)):
        options = {'攻': a, '守': b, '转': c}
        status, viable = free(options, full)
        detail = free(options, full, detail=True)
        upper = sum(x is not False for x in (a, b, c)) + (0 if full else 2)
        lower = sum(x is True for x in (a, b, c))
        expected = '自主' if lower >= 2 else (
            '待核' if upper > lower else '被迫' if lower == 1 else '不可行')
        assert status == expected == detail['verdict']
        assert len(viable) == lower
        assert (detail['full_stratum'] is not None) == (full and lower == upper)
        count += 1
    aliases = {'守坡': True, '保坡': True}
    merged = {'守坡': '守', '保坡': '守'}
    assert free(aliases, effects=merged) == ('被迫', frozenset({'守'}))
    assert free(aliases, False, effects=merged)[0] == '待核'
    assert free(dict(aliases, 攻=True), False, effects=merged)[0] == '自主'
    assert free({'攻': 1, '守': True})[0] == '待核'
    assert free({}, False)[0] == '待核' and free({})[0] == '不可行'
    # 甲乙是同一岗位、同一题域下的两次独立机会。起始打法均为守。
    other = free({'攻': True, '守': True})
    def examine(options, scanned, *, quoted=True):
        actor = free(options, scanned)
        status = actor[0]
        rate = preference([('甲', actor, {'攻'}), ('乙', other, {'守'})], '攻')
        movement = k7_sequence({'甲': (status, '攻', 1000), '乙': (other[0], '守', 800)})
        parity = concordance({'守'} if quoted else None,
                              {'甲': (status, '攻'), '乙': (other[0], '守')})
        paired = adaptation([(True, '守', '攻', status == '自主'),
                             (False, '守', '守', True)])
        return rate[0], rate[1], movement[0], parity, paired
    open_pair = {'攻': True, '守': True}
    before = examine(open_pair, False)
    assert before == ((1, 1, 0), F(1, 2), F(1, 2), (F(1, 2), {'甲'}), (1, 0, 100))
    assert free(open_pair, False, detail=True)['full_stratum'] is None
    assert examine(dict(open_pair, 转=None), True) == before
    assert examine(dict(open_pair, 转=True), True) == before
    assert free(dict(open_pair, 转=True), True, detail=True)['full_stratum'] == {'攻','守','转'}
    assert preference([('甲', free(open_pair, False), '攻')], '转')[1] is None
    # 撤甲守路唯一资格凭据，独立攻记录不撤。另撤原述而分工独立时只撤对照。
    withdrawn = examine({'攻': True, '守': None}, False)
    assert withdrawn == ((0, 1, 0), 0, 0, (1, set()), (None, 0, None))
    assert examine(open_pair, False, quoted=False) == before[:3] + (None, before[4])
    assert examine(open_pair, True) == before
    return count


def check_readers():
    """对退回报告里的同值错案、漏项、先后次序及计量基线逐项变参。"""
    scope = ('教学', '甲', '本席', '两路探查', '木', '规则甲', 760000, 1)
    costs = {'先探': (4,), '备探': (3,), '维持': (3,)}
    signed = receipt('k3.selection', scope, 's1', costs, via='p1')
    names = {'先探', '备探'}
    for subset in subsets(costs):
        provided = receipt('k3.branch', scope, 'p1', {a: costs[a] for a in subset})
        for local, identified in product((True, False), (True, False)):
            result = rank(costs, binding=scope, local=local, selection=signed,
                          scout=True, branch=provided, scout_plans=names if identified else None)
            valid = subset == names and local and identified
            assert result['unique'] == ('先探' if valid else None)
            if not valid:
                assert result['gaps'] and not result['best']
    # 复工态追击增至 3。即做可追击，无报强制发展。两者相容状态相同，许可不同。
    matrix = {'发展': (4, 2), '追击': (3, 6)}
    reported = [max(col) for col in zip(*matrix.values(), strict=True)]
    no_report = min(matrix['发展'])
    floor = min(*reported, no_report)-1
    assert floor == 1
    net = {a: (min(v),) for a, v in matrix.items()} | {'查': (floor,)}
    scope2 = ('红', '教学', '本席', '无报仅发展', '木', '规则甲', 760000, 1)
    choice = receipt('k3.selection', scope2, 's2', net, via='p2')
    probe = receipt('k3.branch', scope2, 'p2', {'查': (1,)})
    assert rank(net, local=True, binding=scope2, selection=choice, scout=True,
                branch=probe, scout_plans={'查'})['unique'] == '追击'
    # X09 与 X11 的共同计量基准都不能直接参选。
    plan = {'甲': (90, 104), '乙': (85, 109)}
    assert response(plan, (100, 110), baseline_feasible=False) == {
        '甲': (10, 10, 5), '乙': (15, 15, 5)}
    assert response({'甲': plan['甲']}, (100, 110), baseline_feasible=False)['甲'][2] == 0
    assert response(plan, (100, 110), baseline_feasible=None)['甲'] == (10, 10, None)
    result = response({'续压': (60, 42), '稳进': (59, 52), '简化': (55, 54)},
                      (60, 60), baseline_feasible=False)
    assert result == {'续压': (18, 18, 12), '稳进': (8, 8, 2), '简化': (6, 6, 5)}
    # X14 各分笔独立未知，实际合计分四档。已知先后按分笔号固定，重复不增加独立根。
    parts = [('新', 1, 30000, 4), ('新', 2, 30000, 5)]
    split = cooperation(parts*2, before=None)
    assert len(split) == 4 and {r[1] for r in split} == {-3, 1, 2, 6}
    assert {r[1] for r in cooperation(parts, before={('新', 1): True})} == {1, 6}
    assert {cooperation(parts, before=x)[1] for x in (False, True)} == {-3, 6}
    assert {r[1] for r in cooperation([('新', 1, 29000, 3), ('新', 2, 30000, 2)],
                                      before=None, reserve=(0, 1))} == {-1, 1}
    for a, b, left, right in product((True, False), (True, False), (0, 1), (0, 1)):
        r = cooperation(parts, before={('新', 1): a, ('新', 2): b}, reserve=(left, right))
        arrived = 4*int(a) + 5*int(b)
        change = arrived-3-left-right
        assert r == ((-10-left, 7+arrived-right), change, 9-arrived, 6,
                     left == 0 and change >= 0)


def check_index():
    """复查每个入口和定义列。graph、sources 的逐条原位核查另见组级桥表。"""
    script = Path(__file__).resolve()
    w = script.parents[3] / 'outputs/design-pilot/kpx-01/11/0002/out'
    def read(path):
        with path.open(encoding='utf-8', newline='') as stream:
            return list(csv.DictReader(stream))
    rows = read(script.with_suffix('.csv'))
    assert tuple(rows[0]) == tuple('键 供给与边界 取证与实读 分量与量纲 推演与仲裁 缺口与失效 正例 反例'.split())
    assert all(len(r) == 8 and all(r.values()) for r in rows)
    entries = {r['键'] for r in rows}
    old = {r['键']: r for r in read(w/'features.csv') if r['键'].startswith(('k6.', 'k7.'))}
    assert entries == old.keys() and len(entries) == len(rows) == 30
    edges = [(r['输入'], r['输出']) for r in read(w/'graph.csv') if r['输出'] in entries]
    sources = [r for r in read(w/'sources.csv') if r['消费特征'] in entries]
    for key, row in old.items():
        assert len(row) == 17 and row['生产维度'] == 'q.'+key and row['方法'] == 'm.'+key
        assert set(row['直接特征'].split()) == {a for a, b in edges if b == key}
        name = key.replace('.', '_') if key.endswith('.sequence') else key.split('.')[1]
        assert callable(globals()[name])
    return len(entries), len(edges), len(sources)


if __name__ == '__main__':
    counts = check_index()
    check_strategy()
    check_style()
    check_trial()
    print('C-07 324 格新增 0、1、2 件分布', check_production())
    print('C-06 可选资格枚举', check_autonomy())
    check_readers()
    print('11C2-K67 合成正反与重算通过。键、入边、M/L 消费行', counts)
