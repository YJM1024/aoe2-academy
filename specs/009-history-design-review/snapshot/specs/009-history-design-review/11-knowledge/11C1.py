"""009 r1 C1 · 核目录及模板投影，离线算例，不执行旧试点程序。"""
from pathlib import Path
from collections import Counter
import csv
import json
import re

K = Path(__file__).resolve().parent
P = K.parents[2] / "outputs/design-pilot/kpx-01"
W = P / "11/0002/out"
R = P / "source/docs/architecture"
U = 2**63 - 1
QUESTIONS = {
    "q.k3.netflow": "同一结算窗内，实际方案相对指定可行基线，双方各资源分别多保留多少？",
    "q.k4.execution": "可证尝试是否在本任务实启，实启与有效时窗是什么关系？",
}


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    assert records and all(None not in row and None not in row.values() for row in records)
    return records


def unique(records, key):
    index = {r[key]: r for r in records}
    assert len(index) == len(records) and all(index)
    return index


def audit():
    dims = unique(rows(W / "dimensions.csv"), "维度")
    features = unique(rows(W / "features.csv"), "键")
    assert len(dims) == len(features) == 137
    text = (K / "11C1.md").read_text("utf-8")
    for q, question in QUESTIONS.items():
        k = dims[q]["主产物"]
        assert dims[q]["判题"] == features[k]["含义"] != question
        assert question in text
        # 本轮选择器使用新问句。源文件保留首版原文。
        dims[q] = dims[q] | {"判题": question}
        features[k] = features[k] | {"含义": question}
    old = (R / "knowledge-analysis/README.md").read_text("utf-8").splitlines()
    source = {str(i): line.split("|") for i, line in enumerate(old, 1)
              if line.startswith("|") and "| `k" in line}
    anchors = {}
    for q, r in dims.items():
        key = r["主产物"]
        feat = features[key]
        assert q == "q." + key and r["层"] == key[:2].upper()
        assert (r["策略"], r["方法"]) == ("s." + key, "m." + key)
        for lhs, rhs in [("维度", "生产维度"), ("方法", "方法"), ("执行器", "执行器"),
                         ("专业入口", "专业入口"), ("知识入参", "直接特征")]:
            assert r[lhs] == feat[rhs], q
        i = r["原行"]
        if i:
            line = source[i]
            assert i not in anchors and r["原维度"] == line[1].strip()
            assert line[4].strip() == r["原输出"] and line[4].split("`")[1] == key
            anchors[i] = (r["原维度"], q)
    assert len(anchors) == len(source) == 32 and source.keys() == anchors.keys()
    candidates = unique(rows(P / "work/historical-dimensions.csv"), "复核序号")
    hist = unique(rows(W / "history.csv"), "复核序号")
    assert candidates.keys() == hist.keys() == {f"H{i:03d}" for i in range(1, 115)}
    for i, r in candidates.items():
        assert r.items() <= hist[i].items()
        anchors[i] = (r["候选项原文"], "q." + hist[i]["主产物"])
    trace = unique(rows(K / "11C1-trace.csv"), "原位")
    assert {i: (r["原问题"], r["维度"]) for i, r in trace.items()} == anchors
    assert all(r["本次复核及保留条件"] and r["维度"] in dims for r in trace.values())
    covered = {q for _, q in anchors.values()}
    assert len(covered) == 93
    a = unique(rows(K / "11C1-activation.csv"), "地址")
    original = unique(rows(W / "activation.csv"), "地址")
    p = unique([r for f in K.glob("11B1-*.csv") for r in rows(f)], "原地址")
    x = [addr for f in K.glob("11B2-X*.md") for addr in
         re.findall(r"^\|(X\d\d\.[a-z])\|", f.read_text("utf-8"), flags=re.M)]
    assert len(p) == 99 and len(set(x)) == 83
    assert a.keys() == original.keys() == p.keys() | set(x)
    for addr, r in a.items():
        assert r["全部候选"] == original[addr]["可选供给"]
        assert r["判例维度"] in dims and addr in dims[r["判例维度"]]["专业入口"].split()
        assert all(r.values())
    left = [(addr, k) for addr, r in a.items() for k in r["全部候选"].split()]
    right = [(addr, r["主产物"]) for r in dims.values() for addr in r["专业入口"].split()]
    assert Counter(left) == Counter(right) and len(left) == len(set(left)) == 720
    assert {"k0.mapframe", "k1.trend", "k1.novel"} <= {k for _, k in left}
    for addr, key in [("P04.5", "k0.mapframe"), ("P15.4", "k1.trend"),
                      ("P16.0", "k1.novel"), ("X17.d", "k1.novel")]:
        assert (addr, key) in left
    patches = []
    for levels in ("01", "23", "45", "67"):
        rows_ = rows(K / f"11C1-K{levels}.csv")
        for r in rows_:
            assert list(r) == "维度 决策与必要性 主体与属性 启用 禁用或替代 证据与判据 交付与缺口 正验 反验 旧义处置".split()
            assert all(v.strip() for v in r.values()) and r["正验"] != r["反验"]
            assert dims[r["维度"]]["层"][1] in levels
            labels = set(re.findall(r"[PX]\d\d\.[a-z0-9]", "".join(r.values())))
            assert set(dims[r["维度"]]["专业入口"].split()) <= labels, r["维度"]
        patches.extend(rows_)
    assert unique(patches, "维度").keys() == dims.keys()
    print("32+114→", len(covered), "另问", len(dims.keys()-covered), "分层",
          sorted(Counter(d["层"] for d in dims.values()).items()))
    print("专业、综合、双向候选", len(p), len(set(x)), len(left))
    return dims, features


# 只展开本题 K3 的计划投影。不同层另查同名生产者。绑定非授权凭据。
SCOPE = {
    "decide": "visible admissible",
    "compare": "benefit alternative risk selection",
    "invest": "netflow",
    "scout": "diagnosis branch",
    "aid": "support",
    "press": "window replies",
    "site": "diagnosis",
    "response": "replies",
    "review": "deviation",
    "lesson": "lesson",
    "time": "margin",
    "recheck": "revise",
}


def plan(dims, features, goals, *, timed=True, team=False, allowed=True, remove=()):
    if allowed is not True:
        return "不可用", (), ()
    groups = dict.fromkeys(goals)
    missing = set(groups) - SCOPE.keys()
    bound = {}
    if "aid" in groups and team is not True:
        del groups["aid"]
        missing.add("团队资格" if team is None else "单挑禁援")
    if timed is True:
        groups["time"] = None
    elif timed is False and "time" in groups:
        del groups["time"]
        missing.add("时界冲突")
    elif timed is not False:
        missing.add("时界适用性")
    for group in groups:
        for suffix in SCOPE.get(group, "").split():
            key = "k3." + suffix
            if "q." + key not in dims:
                missing.add(key)
                continue
            bound.setdefault(key, []).append(group)
    for key in remove:
        if key in bound:
            missing.add("禁删:" + key)
    if not bound:
        return "无计划", (), tuple(sorted(missing))
    ordered = sorted(bound, key=lambda k: int(features[k]["拓扑序"]))
    steps = []
    for k in ordered:
        d = dims["q." + k]
        assert d["层"] == "K3"
        steps.append((d["维度"], d["策略"], d["方法"], d["执行器"], k, tuple(bound[k])))
    return ("部分" if missing else "已选题"), tuple(steps), tuple(sorted(missing))


def candidate(options, deadline):
    # 同一冻结端口的合成 53 替代。费用单位与耗时均为整数。
    valid = [(fee, ms, code) for code, fee, ms, ok in options
             if ok is True and type(fee) is int and type(ms) is int
             and fee >= 0 and 0 <= ms <= deadline]
    return min(valid)[2] if valid else None


def line_detail(receipt=7000, reserved=20, independent=True):
    """锁定第二笔交存的单个情景。账本从 80 扣他项未扣预约，首轮原线款已付。"""
    assert type(receipt) is int and 7000 <= receipt <= U
    assert type(reserved) is int and 0 <= reserved <= 80
    assert type(independent) is bool
    free = 80 - reserved
    gap = max(0, 80-free)
    free += 30
    log, stop = [], (1000 if free < 80 else None)
    built = 80 if stop is None else 0
    ledger = [(1000, free, built, free - built)]
    payments = [(1000, "建造", built)] if built else []
    free -= built
    for t, deposit in [(4000, 20), (7000, 15+15*(receipt == 7000))]:
        free += deposit
        before = free
        assert free >= 15  # 原线在本题的预约范围和确定交存前提下可保。
        payments.append((t, "原线", 15))
        free -= 15
        extra = stop is None and independent and free >= 15
        if extra:
            free -= 15
            payments.append((t, "新增", 15))
        elif stop is None:
            stop = t
        log.append((t, t+3000, int(extra), free))
        ledger.append((t, before, before-free, free))
    if 7000 < receipt <= 10000:
        free += 15
        ledger.append((receipt, free, 0, free))
    return dict(gap=gap, batches=log, stop=stop, payments=payments, ledger=ledger, closing=free)


def line(receipt=7000, reserved=20, independent=True):
    """保留逐批旧接口。每行末项为该批付款后余额，期末余额查 line_detail。"""
    r = line_detail(receipt, reserved, independent)
    return r["gap"], r["batches"], r["stop"], "守原线"


def preference_tests(expected, best, *, dispute=False):
    """分别检验是否有互斥见证、是否存在一个能选到底的最优行动。"""
    if dispute or not expected or set(expected) != best.keys() or not all(best.values()):
        return None, None
    common = set.intersection(*best.values())
    if any(a.isdisjoint(b) for a in best.values() for b in best.values()):
        switch = True
    elif len(common) == 1 and all(s == common for s in best.values()):
        switch = False
    else:
        switch = None
    return switch, not common


def timing(delay, start=760000, *, order=2000):
    """红方查证及下令的两段闭界。保留原证，再用两段均非负的独立约束。"""
    def bounds(v):
        if type(v) is tuple:
            if len(v) != 2:
                return None
            lo, hi = v
        else:
            lo = hi = v
        if any(x is not None and (type(x) is not int or not 0 <= x <= U) for x in (lo,hi)):
            return None
        if lo is not None and hi is not None and lo > hi:
            return None
        return lo, hi

    raw, command = bounds(delay), bounds(order)
    r = dict(raw=raw, order=command, latest=None, source_slack=None, slack=None,
             state="时长待核", rejected=True)
    if raw is None or command is None:
        return r
    # 必须先验合计。错型、倒界及越界不能降格成“缺证但仍非负”。
    a, b = raw
    c, d = command
    low = (0 if a is None else a) + (0 if c is None else c)
    high = b + d if b is not None and d is not None else None
    # 已给的端点独立可达，即使另一段上界未知，也核所有已知组合。
    if (b if b is not None else (a or 0)) + (d if d is not None else (c or 0)) > U:
        return r
    r["rejected"] = False
    r["latest"] = None if high is None else 776000-high
    if type(start) is not int or not 760000 <= start <= U:
        return r | dict(state="启动待核")
    # 已过收报末限即使查时缺证也可排除，不能因此回填已测时长。
    available = 776000-start
    def remaining(t):
        if t is not None and available-t >= -U-1:
            return available-t
    worst, best = remaining(high), remaining(low)
    r["source_slack"] = (worst,best if a is not None and c is not None else None)
    r["slack"] = (worst,best)
    r["state"] = ("必晚" if best is not None and best < 0 else
                  "余量待核" if best is None else "时长待核" if worst is None else
                  "有保证" if worst >= 0 else "失保证")
    return r


REQUIRED_STATES = {"报复工": frozenset({0}), "报停工": frozenset({1}), "未获有效报告": frozenset({0,1})}
R2 = dict(REQUIRED_STATES)
REPORTS = {name: name for name in R2} | {"复":"报复工", "停":"报停工",
                                      "无":"未获有效报告", "无报":"未获有效报告", "空":"未获有效报告"}


def report_map(signals, expected):
    """同一题、修订、来源和费用下已核过身份的投影。清单可进一步锁定可达真态。"""
    gaps, frozen, actual, labels = set(), {}, {}, {}

    def read(pairs, into):
        for pair in pairs:
            if type(pair) not in (list,tuple) or len(pair) != 2:
                gaps.add("信号结构")
                continue
            label, worlds = pair
            if type(label) is not str or label not in REPORTS:
                gaps.add("未登记信号")
                continue
            key = REPORTS[label]
            labels.setdefault(key,set()).add(label)
            if (type(worlds) not in (set,frozenset,list,tuple) or not worlds or
                    any(type(i) is not int or i not in (0,1) for i in worlds) or
                    not REQUIRED_STATES[key] <= set(worlds)):
                gaps.add("真态")
                continue
            if into.setdefault(key,set(worlds)) != set(worlds):
                gaps.add("同报异值")

    if type(expected) is dict:
        read(expected.items(), frozen)
        required = set(frozen)
    else:
        required = set()
        if type(expected) not in (set,frozenset,list,tuple):
            gaps.add("信号清单")
        else:
            for name in expected:
                if type(name) is not str or name not in REPORTS:
                    gaps.add("未登记信号")
                    continue
                key = REPORTS[name]
                labels.setdefault(key,set()).add(name)
                required.add(key)
    if not {"报复工","报停工"} <= required:
        gaps.add("缺必报分支")
    if type(signals) is dict:
        read(signals.items(), actual)
    elif type(signals) in (list, tuple):
        read(signals, actual)
    else:
        gaps.add("信号结构")
    if actual.keys()-required:
        gaps.add("清单外信号")
    for key in required-actual.keys():
        gaps.add(key if len(labels[key])>1 else next(iter(labels[key])))
    if any(frozen[k] != actual[k] for k in frozen.keys() & actual.keys()):
        gaps.add("真态冲突")
    if gaps:
        return {}, gaps
    # 名称无歧义则保持输入名。同义混输统一回课堂长名，一格只计一次。
    return {k if len(labels[k])>1 else next(iter(labels[k])): (worlds, k=="未获有效报告")
            for k,worlds in actual.items()}, gaps


def scout(signals, expected, *, cost=1, budget=1, retreat=True, delay=12000,
          start=760000, guarantee=False, gain=None, order=2000):
    """X03 红方题。0 复工，1 停工。无报只能转发展。先判时间、成本和退路，再核映射。"""
    denied, gaps, best, floors = set(), set(), {}, {}
    if type(cost) is not int or not 0 <= cost <= U or type(budget) is not int or not 0 <= budget <= U:
        gaps.add("成本")
    elif cost > budget:
        denied.add("预算")
    bound = timing(delay, start, order=order)["state"]
    if type(start) is not int or not 760000 <= start <= 776000:
        gaps.add("启动")
        if bound != "时长待核":
            bound = "启动待核"
    if type(guarantee) is not bool:
        gaps.add("策略要求")
    if bound == "必晚":
        denied.add("超时")
    elif bound == "失保证":
        if guarantee is True:
            denied.add("策略要求保证")
        else:
            gaps.add("未保及时")
    elif bound != "有保证":
        gaps.add(bound.removesuffix("待核"))
    if retreat is False:
        denied.add("无退路")
    elif retreat is not True:
        gaps.add("退路")
    mapped, issues = report_map(signals, expected)
    if gain is None:
        gain = {"追": (0, 6), "发": (4, 2)}
    if (type(gain) is not dict or set(gain) != {"追","发"} or
            any(type(g) not in (tuple,list) or len(g)!=2 or
                any(type(x) is not int or not -U-1 <= x <= U for x in g) for g in gain.values())):
        issues.add("收益表")
    if issues:
        return {}, None, None, denied, gaps | issues
    for label,(worlds,silent) in mapped.items():
        actions = ("发",) if silent else gain.keys()
        value = {act: min(gain[act][i] for i in worlds) for act in actions}
        floors[label] = max(value.values())
        best[label] = {act for act, x in value.items() if x == floors[label]}
    different, _ = preference_tests(set(mapped), best)
    if type(cost) is int and 0 <= cost <= U and min(floors.values())-cost < -U-1:
        gaps.add("净额")
    net = None if denied or gaps else min(floors.values()) - cost
    return best, different, net, denied, gaps


def team(arrival, *, accepted=True):
    # 仅算已确认甲方承受至 14 秒、乙一到即可战这条接力，乙时间写游戏毫秒。
    return 14000-arrival if accepted is True and type(arrival) is int and arrival >= 0 else None


def funds(t, order=True, hold=0):
    assert t is None or type(t) is int and t >= 0
    assert type(hold) is int and hold >= 0
    possibilities = (0, 9) if t is None or (t == 30000 and type(order) is not bool) else (
        9 if t < 30000 or (t == 30000 and order) else 0,)
    return {(-10 + 7 + r - hold, 9 - r, -10 + 7 + r + (9-r)) for r in possibilities}


def examples(dims, features):
    def ask(*names, **flags):
        return plan(dims, features, names, **flags)
    choose = ("decide", "compare")
    for case in ("invest", "scout", "aid", "press", "site"):
        state, steps, gaps = ask(*choose, case, team=case == "aid")
        assert state == "已选题" and not gaps
        detail = [s[4][3:] for s in steps]
        assert set(detail) == set(("visible admissible margin benefit alternative risk selection "
                                  + SCOPE[case]).split())
        print(case, *detail)
    assert ask(*choose, "aid")[2] == ("单挑禁援",)
    assert ask(*choose, allowed=False) == ("不可用", (), ())
    assert ask("time", timed=None)[2] == ("时界适用性",)
    assert ask("decide", "new", remove=("k3.visible",))[0] == "部分"
    assert ask("new", timed=False)[0] == "无计划"
    assert not ask(*choose, "site", "scout")[2]
    assert sum(s[4] == "k3.diagnosis" for s in ask(*choose, "site", "scout")[1]) == 1
    assert any(s[4] == "k3.replies" for s in ask(*choose, "invest", "response")[1])
    assert {s[4] for s in ask("time")[1]} == {"k3.margin"}
    assert ask("time",timed=False) == ("无计划", (), ("时界冲突",))
    fast = ("快", 3, 100, True)
    cheap = ("省", 1, 200, True)
    assert [candidate([fast, cheap, ("错口", 0, 1, False)], t)
            for t in (250, 150, 99)] == ["省", "快", None]
    for t, lock, own, count, stop in [(7000,20,True,2,None), (7001,20,True,1,7000),
                                      (7000,21,True,0,4000), (7000,20,False,0,4000),
                                      (7000,31,True,0,1000)]:
        gap, log, end, state = line(t, lock, own)
        assert (gap, sum(r[2] for r in log), end, state) == (lock, count, stop, "守原线")
        print("@line-1", t, lock, own, log, end)
    clean = {"复": {0}, "停": {1}}
    either = {0, 1}
    reports = set(clean)
    assert scout(clean, reports) == ({"复": {"发"}, "停": {"追"}}, True, 3, set(), set())
    for label, change in [("停", False), ("复", True), ("无报", True)]:
        item = clean | {label: either}
        actual = scout(item, set(item))
        print("兼容两态", label, actual[:3])
        assert actual[1:3] == (change, 1)
    assert scout(clean, reports | {"无报"}, cost=2, retreat=None)[2:] == (
        None, {"预算"}, {"退路", "无报"})
    assert scout({"复": {0}}, reports)[1:3] == (None, None)
    assert scout(clean, reports, cost=2, retreat=False, delay=15000)[3] == {
        "预算", "无退路", "超时"}
    assert scout(clean, reports, delay=True)[4] == {"时长"}
    assert scout(clean, reports, delay=14000)[2] == 3
    triangle = {"报1": {"甲", "乙"}, "报2": {"乙", "丙"}, "报3": {"甲", "丙"}}
    assert preference_tests(set(triangle), triangle) == (None, True)
    assert preference_tests(set(triangle) | {"无报"}, triangle) == (None, None)
    assert preference_tests(set(triangle), triangle, dispute=True) == (None, None)
    assert preference_tests(set(triangle), triangle | {"报3": {"乙"}}) == (None, False)
    assert [team(t) for t in [18000,10000,15000]] == [-4000,4000,-1000]
    assert team(10000, accepted=None) is None
    on, late = (6,0,6), (-3,9,6)
    assert funds(30000) == {on} and funds(30001) == funds(30000,False) == {late}
    assert funds(30000,None) == funds(None) == {on, late} and funds(30000,hold=7) == {(-1,0,6)}
    # X05 主线/备用点两种恢复区间，起效要严格早于恢复。
    ready = 1200000 + max(6000, 2000+6000)
    for lo, hi, lag, expect in [(1228000,1235000,0,(2000,13000)),
                                 (1218000,1225000,0,(-8000,3000)),
                                 (1228000,1235000,2000,(0,11000))]:
        assert (lo-ready-18000-lag, hi-ready-14000-lag) == expect
    # X04 甲乙两路共同失效。按最差净增比较，只有免费确认丁空才改选。
    roads = [{"北", "渡口"}, {"南", "渡口"}]
    assert sum("渡口" not in path for path in roads) == 0
    for known, result in [(False, "维持"), (True, "丁")]:
        scores = {"甲乙": 5-6, "丙": min(4,0)-6, "维持": 0}
        scores.update({"丁": 10-6} if known else {"查丁": min(10-6-1, -1)})
        assert max(scores, key=scores.get) == result
    print("触发、去重、退路、付款、严格界与换点复算完成")


def revisions():
    clean = {"复": {0}, "停": {1}}
    def probe(**kwargs):
        return scout(clean, set(clean), **kwargs)
    assert probe(delay=U-2000)[2:] == (None, {"超时"}, set())
    for delay in (U-1999, U, U+1, (U-1999, None), (0, U), (2, 1), (None, None), -1, True):
        assert probe(delay=delay, cost=2, retreat=None)[2:] == (None, {"预算"}, {"时长", "退路"})
    for delay, slack, state in [
            (11000, (0,0), "有保证"), (12000, (-1000,-1000), "必晚"),
            ((None,11000), (0,11000), "有保证"), ((11000,None), (None,0), "时长待核"),
            ((None,12000), (-1000,11000), "失保证"), ((12000,None), (None,-1000), "必晚"),
            ((11000,12000), (-1000,0), "失保证")]:
        r = timing(delay,763000)
        assert (r["slack"],r["state"]) == (slack,state)
    for strict in (True,False):
        assert probe(delay=(11000,12000),start=763000,guarantee=strict)[3:] == (
            ({"策略要求保证"},set()) if strict else (set(),{"未保及时"}))
    assert probe(delay=(12000,None),start=763000)[3] == {"超时"}
    assert probe(delay=(11000,None),start=763000)[4] == {"时长"}
    for gold in (3,5):
        gain = {"追": (gold,6), "发": (4,2)}
        both = {"复": {0,1}, "停": {0,1}, "无": {0,1}}
        assert scout(both, set(both), gain=gain)[:3] == (
            {"复":{"追"}, "停":{"追"}, "无":{"发"}}, True, 1)
        assert scout(both | {"无": {0}},set(both),gain=gain)[1:3] == (None,None)
    # 另从每个截止点的累计可用额推交件数与停点。
    counts = Counter()
    for hold in range(81):
        for t in (7000,7001):
            for separate in (False,True):
                r = line_detail(t,hold,separate)
                stop = (1000 if hold>30 else 4000 if not separate or hold>20
                        else 7000 if t>7000 and hold>5 else None)
                n = {1000:0,4000:0,7000:1,None:2}[stop]
                counts[stop] += 1
                assert r["stop"] == stop and [row[2] for row in r["batches"]] == [int(n>0),int(n>1)]
                assert r["closing"] == 80-hold+30+20+30-80*(hold<=30)-30-15*n
                assert [p for p in r["payments"] if p[1]=="原线"] == [(4000,"原线",15),(7000,"原线",15)]
                assert all(pre-paid==post for _,pre,paid,post in r["ledger"])
    assert counts == {1000:200,4000:82,7000:15,None:27}
    # 逐方金木，按问题的两案顺序作差。
    def flow(a,b):
        return tuple(x-y for x,y in zip(a,b,strict=True))
    for actual,base,delta in [((6,4),(20,0),(-14,4)), ((0,-2),(0,3),(0,-5)), ((6,4),(6,0),(0,4))]:
        assert flow(actual,base) == delta and flow(base,actual) == tuple(-n for n in delta)
        assert flow(base,base) == (0,0)
    print("补侦界、无报与误报、停线四组",counts,"双向账复算完成")


def phase(start, task, segments):
    """已证尝试中的非空实启闭界、任务半开界和已核完整及时段。单位为整数毫秒。"""
    lo,hi = start if type(start) is tuple else (start,start)
    first,end = task
    if hi < first or end is not None and lo >= end:
        return "OUTSIDE_TASK"
    if lo < first or end is not None and hi >= end:
        return "归属未定"
    # 谓词只可能在段首和段末后一毫秒改变。
    ticks = {lo} | {t for a,b in segments for t in (a,b+1) if lo < t <= hi}
    hits = {any(a <= t <= b for a,b in segments) for t in ticks}
    if hits == {True}:
        return "及时"
    if not segments or True in hits:
        return "时界未定"
    if hi < min(a for a,_ in segments):
        return "早启"
    if lo > max(b for _,b in segments):
        return "迟发"
    return "窗洞"


def ferry():
    root = K.parent / "10-cross-match"
    reg = json.loads((root / "10A-data.json").read_text("utf-8"))
    bridge = json.loads((K.parent / "09-ai-review/bridge.json").read_text("utf-8"))
    windows = reg["task_windows"]
    prior,alias = bridge["prior"],bridge["research_alias"]
    assert bridge["task_root"] == reg["route_binding"]["task_root"]
    assert windows["a"]["key"] == [bridge["match"],alias["actor"],alias["slot"],alias["source"],alias["window"]]
    prefix = unique(rows(root / "10A-prefix.csv"), "source")
    acts = unique(rows(root / "10A-action.csv"), "source")
    assert acts.keys() == prefix.keys() == set("bcdefg")
    timely = {"a": (max(prior["delivered_ms"],prior["release_ms"]),prior["deadline_ms"]-prior["travel_ms"])}
    for s,r in prefix.items():
        assert windows[s]["key"] == [r["match"],r["actor"],int(r["slot"]),s,int(r["window"])]
        assert r["path"] == "open"
        ready = max(int(r["receipt"]),int(r["free"]))
        latest = int(r["deadline"])-int(r["travel"])
        assert ready <= latest
        timely[s] = (ready*1000,latest*1000)
    assert timely["c"] == (1754000,1758000)
    starts = {"a":bridge["after"]["started_ms"]}
    for s,r in acts.items():
        assert windows[s]["key"] == [r["match"],r["actor"],int(r["slot"]),s,int(r["window"])]
        roots = {reg["order_parent"].get(k,k) for k in r["orders"].split("+") if k}
        if s=="g":
            assert not roots and r["order_covered"]=="gap"
        elif s=="f":
            assert r["route"]=="short" and r["order_covered"]=="full"
        else:
            assert len(roots)==1 and r["route"]==alias["route"]=="outer" and r["order_covered"]=="full"
            starts[s] = int(r["start"])*1000
    assert starts["c"] == 1758000 and set(starts)==set("abcde")
    for t,want in [(1758000,"及时"),(1753000,"早启"),(1758001,"迟发"),(1748999,"OUTSIDE_TASK")]:
        vals = {s:phase(v,(windows[s]["open_ms"],windows[s]["next_ms"]),[timely[s]])
                for s,v in (starts|{"c":t}).items()}
        assert vals == dict(a="迟发",b="及时",c=want,d="及时",e="及时")
        print("渡口 m3",t,want,"启动可判",5-(want=="OUTSIDE_TASK"),"及时",3+(want=="及时"))
    windows = [(0,3999),(8000,9999)]
    assert [phase(t,(0,None),windows) for t in (6000,(3000,4000),8000)] == ["窗洞","时界未定","及时"]


def red_checks():
    # 与脚本中的点算独立，按达到整条时间预算所需的查时分段。
    counts = Counter()
    for t in range(760000,776001):
        r = timing((None,12000),t)
        status = "有保证" if t <= 762000 else "失保证" if t <= 774000 else "必晚"
        assert r["state"] == status
        assert r["raw"] == (None,12000) and r["source_slack"] == (762000-t,None)
        assert r["slack"] == (762000-t,774000-t)
        counts[status] += 1
    assert counts == {"有保证":2001, "失保证":12000, "必晚":2000}
    for t in (773999,774000,774001):
        for d in (None,(None,None),(0,None),(None,0),(None,12000),(1,None)):
            due = 774000-(1 if d==(1,None) else 0)
            assert (timing(d,t)["state"] == "必晚") == (t>due)
            for strict in (False,True):
                r = scout(R2,R2,delay=d,start=t,budget=0,retreat=False,guarantee=strict)
                assert {"预算","无退路"} <= r[3] and ("超时" in r[3]) == (t>due)
    assert timing((None,0),774000)["state"] == "有保证"
    assert timing((None,12000),774001,order=(None,2000))["slack"] == (-12001,1999)
    assert timing((None,12000),774001,order=(None,2000))["state"] == "失保证"
    assert timing((2000,None),774001,order=None)["state"] == "必晚"
    for q in ((2,1),(-1,None),True,(0,True),(0,),(0,U-1999),U):
        r = timing(q,774001)
        assert r["rejected"] and r["latest"] is r["slack"] is None
        assert scout(R2,R2,delay=q,start=774001)[3:] == (set(),{"时长"})
    for t in (False,None,759999,776001,U+1):
        assert scout(R2,R2,start=t)[3:] == (set(),{"启动"})
    assert timing((774001,774002),U)["slack"] == (None,-U-1)
    for v in (1,2000):
        for other in (U-v,U-v+1):
            for ab,cd in [((None,other),(v,None)),((v,None),(0,other))]:
                for delay,order in ((ab,cd),(cd,ab)):
                    r = timing(delay,774001,order=order)
                    assert r["rejected"] == (other>U-v)
    # 直接核课堂长名，包含各支的并列条件。
    for g in range(7):
        for resume in ({0},{0,1}):
            for stop in ({1},{0,1}):
                s = R2 | {"报复工":resume, "报停工":stop}
                winners,change,net,denied,gaps = scout(s,set(R2),gain={"发":(4,2),"追":(g,6)})
                correct = {"未获有效报告":{"发"}}
                for k in ("报复工","报停工"):
                    a,b = (2 if 1 in s[k] else 4),(g if 0 in s[k] else 6)
                    correct[k] = {"发","追"} if a==b else {"追"} if b>a else {"发"}
                assert winners == correct and net == 1 and not denied and not gaps
                assert change is (True if {"追"} in correct.values() else
                                  False if all(x=={"发"} for x in correct.values()) else None)
    reference = scout(R2,R2)
    pairs = list(R2.items())
    for name,canonical in REPORTS.items():
        twice = pairs + [(name,R2[canonical])]
        assert scout(twice,R2) == scout(twice[::-1],R2) == reference
    for r in (pairs+[("复",{0,1})],pairs+[("报复工",{0,1})],pairs+[("无",{1})],
              pairs+[("迟报",{0,1})],pairs+[("无有效报",{0,1})],pairs+[(None,{0})],
              pairs+[("复",{False,True})],pairs+["错形"],pairs[:-1],pairs[1:],
              R2|{"报复工":{0,1}},R2|{"报停工":{0}},None):
        best,change,net,d,gaps = scout(r,R2,retreat=False,budget=0)
        assert not best and change is net is None and gaps and d=={"无退路","预算"}
    assert scout(R2,R2) == reference
    assert scout({"复":{0,1}},{"复"})[:3] == ({},None,None)
    assert scout(R2,R2,budget=U+1,start=774001)[3:] == ({"超时"},{"成本"})
    bad = {"发":(-U-1,-U-1),"追":(0,6)}
    assert scout(R2,R2,gain=bad,start=774001)[3:] == ({"超时"},{"净额"})
    print("第三版时限",counts,"课堂三报 28 组、同义重送、冲突和撤证复算完成")


if __name__ == "__main__":
    examples(*audit())
    revisions()
    ferry()
    red_checks()

