"""009 11D 第七版 · 11D1 发现与反证。离线合成课堂，每次从封存的原始题重做，无外部读写。"""
from fractions import Fraction
from itertools import combinations_with_replacement, product
import json


def quote(role, purpose, line, allowed):
    # 身份、来源均为同一课堂绑定。拒绝时不透出内容。
    if allowed is not True or role not in ("本人", "指定教练") or purpose != "本期课堂":
        return {"state": "拒绝"}
    if line != "Recording/interview@1#4":
        return {"state": "补原件"}
    return {"state": "原述", "evidence": "Evidence/line4@1",
            "text": "我更愿意先守住家里", "matches": [], "cases": []}


# FG-01 / F1，E01 地图、E06.a～d 与 E08 原件是不同读取项。仅复演固定许可题。
# 键为题号，值为评估点、送达、已证可调点、另设拟启。单位均为游戏毫秒。
_TRIAL = {
    "F1": (1512000, 1512000, 1512000, None),
    "S":  (1512000, 1512000, 1512000, 1522000),
    "T":  (1522000, 1512000, 1522000, 1522000),
    "L":  (1522000, 1522000, 1512000, 1540000),
    "U":  (1512000, None,    1512000, None),
    "E":  (1518000, 1512000, 1518000, 1518000),
}


def fg01(case, *, onward=None, before_action=True, authorized=True, missing=()):
    """项目内已核题号，授权限本次请求的全部所需项。missing 仅模拟获准后的缺件。"""
    if authorized is not True:
        return {"state": "拒绝"}
    if type(case) is not str or case not in (*_TRIAL, "actual", "arrival", "breach", "journey"):
        return {"state": "待核题号"}
    out = dict(case=case, reads=[], gaps=[])

    def fact(key, value):
        out["reads"].append(key)
        if key in missing or value is None:
            out["gaps"].append(key)
            return None
        return value

    def delta(a, b):
        return a - b if a is not None and b is not None else None

    if case in _TRIAL:
        at, received, released, plan = _TRIAL[case]
        due = fact("E06.a", 1560000)
        estimate = fact("E06.b", 42000)
        free = fact("E06.c", released)
        signal = fact("E06.d", received)
        latest = delta(due, estimate)
        ready = max(free, signal) if None not in (free, signal) else None
        slack = delta(latest, ready)
        feasible = None if slack is None else slack >= 0
        # 仅有等时点而未证有效条件在行动前，不能认定闭点可用。
        if slack == 0 and before_action is not True:
            feasible = None
            out["gaps"].append("同刻先后")
        plan_slack = delta(latest, plan)
        projected = None
        if plan is not None and plan_slack is not None and ready is not None and ready <= plan:
            if ready == plan and before_action is not True:
                if "同刻先后" not in out["gaps"]:
                    out["gaps"].append("同刻先后")
            elif plan_slack >= 0 or onward is True:
                projected = plan + estimate
            else:
                out["gaps"].append("期限后续通且耗时不变")
        # 即使缺一个时点，另一已知时点也可独立晚过最迟界。
        if latest is not None and any(t is not None and t > latest for t in (free, signal)):
            feasible = False
        return dict(out, at_ms=at, ready_ms=ready, latest_ms=latest, slack_ms=slack,
                    opportunity=feasible, proposed_ms=plan, proposal_slack_ms=plan_slack,
                    expected_ms=projected, expected_delta_ms=delta(projected, due))

    # F411.1 的单项导出仅能读 E08.arrive。分开看交接、破口及途中证据。
    arrival = fact("E08.arrive", (1582000, "东门内侧"))
    out["arrived_ms"], out["site"] = arrival or (None, None)
    if case == "breach":
        out["breach_delta_ms"] = delta(out["arrived_ms"], fact("E09.breach", 1570000))
    if case in ("actual", "journey"):
        start = fact("E08.start", (1540000, "S"))
        out["started_ms"], out["route_at_start"] = start or (None, None)
        out["elapsed_ms"] = delta(out["arrived_ms"], out["started_ms"])
    if case == "actual":
        out["arrival_delta_ms"] = delta(out["arrived_ms"], fact("E06.a", 1560000))
    if case == "journey":
        root = fact("E08.query", "FG-01/A/1")
        uninterrupted = fact("E08.journey", True)
        out["march_ms"] = out["elapsed_ms"] if root and uninterrupted else None
    return out


def _ferry():
    f = {key: fg01(key) for key in (*_TRIAL, "actual", "arrival", "breach", "journey")}
    assert f["F1"]["slack_ms"] == 6000 and f["S"]["opportunity"] is True
    assert f["U"]["opportunity"] is None
    assert f["E"]["opportunity"] is True and f["E"]["expected_ms"] == 1560000
    assert fg01("E", before_action=None)["opportunity"] is None
    assert f["T"]["opportunity"] is f["L"]["opportunity"] is False
    for key, expected in (("S", 1564000), ("T", 1564000), ("L", 1582000)):
        assert f[key]["expected_ms"] is None
        assert fg01(key, onward=True)["expected_ms"] == expected
        assert fg01(key, onward=1)["expected_ms"] is None
    assert f["actual"]["site"] == "东门内侧" and f["actual"]["arrived_ms"] == 1582000
    assert f["arrival"]["reads"] == ["E08.arrive"]
    assert f["actual"]["arrival_delta_ms"] == 22000 and f["breach"]["breach_delta_ms"] == 12000
    assert f["actual"]["elapsed_ms"] == f["journey"]["march_ms"] == 42000
    for key in ("E08.query", "E08.journey"):
        check = fg01("journey", missing=[key])
        assert check["march_ms"] is None and check["elapsed_ms"] == 42000
    for field in ("site", "arrived_ms", "arrival_delta_ms", "elapsed_ms"):
        assert fg01("actual", missing=["E08.arrive"])[field] is None
    assert fg01("actual", missing=["E08.start"])["arrival_delta_ms"] == 22000
    assert fg01("actual", missing=["E06.a"])["arrival_delta_ms"] is None
    for key in f:
        assert fg01(key, authorized=False) == {"state":"拒绝"}
        if key in _TRIAL:
            assert set(f[key]["reads"]) == {"E06.a", "E06.b", "E06.c", "E06.d"}
    f["onward"] = {key: fg01(key, onward=True) for key in ("S", "T", "L")}
    return f


def split():
    k = "Recording/interview@1#4"
    demo = quote("指定教练", "本期课堂", k, True)
    refused = [quote("指定教练", "本期课堂", k, False),
               quote("他人", "本期课堂", k, True),
               quote("本人", "推广", k, True)]
    assert all(r == {"state": "拒绝"} for r in refused)
    assert quote("本人", "本期课堂", None, True) == {"state": "补原件"}
    assert demo == quote("指定教练", "本期课堂", k, True)
    # 已独立核定句段，程序不猜语义。原 FG-01 外路资料映射仅在这道教学题成立。
    cases = _ferry()
    latest = cases["F1"]["latest_ms"]
    # 兼容表的第二列中，U、E 仍以原局实启作纯算术参照，非两分支的拟启。
    start_slack = latest - cases["actual"]["started_ms"]
    rows = [[cases[k]["slack_ms"],
             cases[k]["proposal_slack_ms"] if k in ("S", "T") else start_slack]
            for k in ("F1", "S", "T", "U", "E")]
    assert rows == [[6000, -22000], [6000, -4000], [-4000, -4000],
                    [None, -22000], [0, -22000]]
    return dict(quote=demo, denied=refused, latest=latest, windows=rows, fg01=cases,
                open=["留守成本与替代", "独立机会和守住终点"])


# 课堂协议 D-bridge@1。每原局恰一机会。X22 原题的独立两例和边界例。
# 另设未用而达标的第四例。列为根、是否满足组合前件、是否采用组合、终点差 ms。
BRIDGE = (("己", True, True, 2000), ("庚", True, True, -1000),
          ("辛", False, True, -2000), ("旁", False, False, 1))


def search(rows, domain, *, complete=True, authorized=True, scanned=True):
    if authorized is not True:
        return {"state": "拒绝"}
    if scanned is not True:
        return {"state": "未扫"}
    witnesses = {}
    if any(not k for k in domain) or len(set(domain)) != len(domain):
        return {"state": "待核名册"}
    for k, cond, used, delay in rows:
        if not k or any(x is not None and type(x) is not bool for x in (cond, used)):
            return {"state": "待核字段"}
        if delay is not None and type(delay) is not int:
            return {"state": "待核字段"}
        if k in domain:
            witnesses.setdefault(k, set()).add((cond, used, delay))
    out = {s: [] for s in ("yes", "against_if", "against_only_if", "other",
                            "gap", "dispute", "not_used")}
    for k in domain:
        group = witnesses.get(k, set())
        if not group:
            out["gap"].append(k)
            continue
        # 同一机会的同字段异值封存。未知不作反票，亦不拼跨版本记录。
        if any(len({x for x in field if x is not None}) > 1 for field in zip(*group)):
            out["dispute"].append(k)
            continue
        maximal = [r for r in group if all(all(a is None or a == b for a, b in zip(t, r))
                                           for t in group)]
        if len(maximal) != 1:
            out["gap"].append(k)
            continue
        cond, used, delay = maximal[0]
        if used is False:
            out["not_used"].append(k)
        if cond is None or delay is None or (cond and used is not True):
            out["gap"].append(k)
            continue
        branch = ("yes" if delay > 0 else "against_if") if cond else (
            "against_only_if" if delay > 0 else "other")
        out[branch].append(k)
    closed = complete is True and not out["gap"] and not out["dispute"]
    out["state"] = "全扫" if closed else "未齐"
    out["sufficient"] = ("驳回" if out["against_if"] else
                         "仅冻结全集成立" if closed and out["yes"] else "未证")
    out["necessary"] = ("驳回" if out["against_only_if"] else
                        "仅冻结全集成立" if closed and out["yes"] else "未证")
    if closed and not (out["yes"] or out["against_if"]):
        out["sufficient"] = "不适用"
    if closed and not (out["yes"] or out["against_only_if"]):
        out["necessary"] = "不适用"
    return out


def backward():
    d = tuple(r[0] for r in BRIDGE)
    base = search(BRIDGE, d)
    assert base["yes"] == ["己"] and base["against_if"] == ["庚"]
    assert base["against_only_if"] == base["not_used"] == ["旁"]
    assert search(BRIDGE + BRIDGE[:1], d) == base
    assert search(BRIDGE + (("庚", True, True, None),), d) == base
    slim = search(BRIDGE, ("己", "辛"))
    assert slim["against_if"] == [] and slim["sufficient"] == "仅冻结全集成立"
    gap = search(BRIDGE[:1], ("己", "庚"))
    assert gap["state"] == "未齐" and gap["sufficient"] == "未证"
    conflict = search(BRIDGE + (("庚", True, True, 1000),), d)
    assert conflict["dispute"] == ["庚"] and conflict["sufficient"] == "未证"
    assert search((), ())["sufficient"] == "不适用"
    assert search(BRIDGE, d, scanned=False) == {"state": "未扫"}
    assert search(BRIDGE, d, authorized=False) == {"state": "拒绝"}
    assert search(BRIDGE, d) == base
    # 反证索引以前在庚只查到缺段，补齐证据、跨毫秒、换身份。
    flips = []
    for v in (None, -1, 0, 1):
        r = search((BRIDGE[0], ("庚", True, True, v)), d[:2])
        flips.append([v, r["sufficient"]])
    assert [x[1] for x in flips] == ["未证", "驳回", "驳回", "仅冻结全集成立"]
    return dict(base=base, restricted=slim, missing=gap, conflict=conflict, flips=flips)


def partition(records, exposed=()):
    # 先核整批相关关系，发现污染不把未污染的小片直接报成新留出。
    groups = []
    for key, stage, *tags in records:
        if not all([key, stage, *tags]) or len(tags) != 2:
            return {"state": "未核关联"}
        g = {("id", key), *(("link", i, tag) for i, tag in enumerate(tags))}
        retained = []
        for x in groups:
            if g & x:
                g |= x
            else:
                retained.append(x)
        groups = retained + [g]
    components = sorted(sorted(key for key, _, *_ in records if ("id", key) in g)
                        for g in groups)
    risk = [c for c in components if len({s for k, s, *_ in records if k in c}) > 1
            or any(k in exposed and s in ("验证", "留出") for k, s, *_ in records if k in c)]
    complete = {s for _, s, *_ in records} == {"发现", "校准", "验证", "留出"}
    return dict(groups=components, quarantine=risk,
                state="换组" if risk or not complete else "可送盲核")


def holdout():
    rows = [("a", "发现", "a", "I"), ("b", "校准", "b", "II"),
            ("c", "验证", "c", "III"), ("d", "留出", "d", "IV")]
    cross = [("e", "发现", "a", "V"), ("f", "发现", "d", "V")]
    clean = partition(rows)
    leak = partition(rows + cross)
    assert clean["state"] == "可送盲核"
    assert leak["quarantine"] == [["a", "d", "e", "f"]]
    assert leak == partition(list(reversed(rows + cross)))
    assert partition(rows, ("d",))["state"] == partition(rows[:-1])["state"] == "换组"
    assert partition(rows + [("j", "留出", "z", None)])["state"] == "未核关联"
    return dict(clean=clean, leak=leak, seen=partition(rows, ("d",)))


# 两个独立标注者的已封存原票，都是一条事件的候选见证。
# 元组字段为 ER05 短号、自然人、到达毫秒、封存业务序、65 修订。
VOTES = (("A", "甲", 147000, 5, "a1"), ("B", "乙", 151000, 6, "b1"))
SCOPE = ("U", "G1", "N19/arrival@1", "N20/test@1", "K4/必达@1",
         "机会x", 150000, "争议处理", 3, "研究", "轮1")


def decide(votes, registry, key, scope=SCOPE, authorized=True):
    if authorized is not True:
        return "拒绝"
    if not votes or len({v[1] for v in votes}) != len(votes) or any(
            not who or who == "作者" or type(at) is not int or type(order) is not int
            or not (0 < order < 7) or not src for _, who, at, order, src in votes):
        return "待补盲核"
    # registry 是独立签发端已鉴别记录，不接受请求方自报的“通过”。
    item = registry.get(key)
    if not item:
        return "争议"
    bound, person, full, selected = item
    if bound != scope or not person or person in {"作者", *(v[1] for v in votes)}:
        return "重审"
    if sorted(full) != sorted(votes) or len({v[0] for v in votes}) != len(votes):
        return "重审"
    picked = [v[2] for v in votes if v[0] == selected]
    return ("支持" if picked[0] <= scope[6] else "反证") if len(picked) == 1 else "重审"


def disputes():
    changed = (("A", "甲", 147001, 5, "a1-new"), VOTES[1])
    register = {"r1": (SCOPE, "丙", VOTES, "B"),
                "r2": (SCOPE, "丁", changed, "B"),
                "bad": (SCOPE, "甲", VOTES, "B")}
    answer = [decide(tickets, register, key) for tickets, key in
              [(VOTES, None), (VOTES, "r1"), (changed, "r1"), (changed, "r2"),
               (VOTES, "bad"), (VOTES[:1], "r1")]]
    assert answer == ["争议", "反证", "重审", "反证", "重审", "重审"]
    assert decide(tuple(reversed(VOTES)), register, "r1") == "反证"
    assert decide(VOTES, register, "r1", authorized=False) == "拒绝"
    assert decide((VOTES[0], ("B", "乙", 151000, 7, "b1")), register, "r1") == "待补盲核"
    for i in range(len(SCOPE)):
        other = SCOPE[:i] + ("换项",) + SCOPE[i+1:]
        assert decide(VOTES, register, "r1", other) == "重审"
    return dict(replay=answer, binding=len(SCOPE))


def distance(segments, truth):
    """闭区间并集到实际可行毫秒集的最近、最远偏差。"""
    l, u = truth
    probes = {l, u}
    for i, (a, b) in enumerate(segments):
        probes |= {a, b}
        if i:
            twice = segments[i - 1][1] + a
            probes |= {twice // 2, (twice + 1) // 2}
    values = [min(max(0, a - t, t - b) for a, b in segments)
              for t in probes if l <= t <= u]
    low, high = min(values), max(values)
    return ["相容" if high == 0 else "失配" if low else "待核",
            low, high, [b - a for a, b in segments]]


G4 = (((2000, 5000),), ((6000, 9000),))
OVERLAP = (((0, 6000),), ((6000, 10000),))


START, CLOSE = 100000, 111000
_ON_TIME = object()  # 合成题按最早合法时点取得原轨，显式 None 保留缺证。


def forecast(truth, pair=G4, lock=99000, visible=104000, reveal=CLOSE,
             prefix=99000, first=True, aligned=True, premise=True, access=True,
             input_first=True, *, verified=CLOSE, verified_first=True, truth_at=_ON_TIME,
             truth_first=True, disputed=False, window_first=True, event_first=True,
             premise_first=True):
    """sealed 只描述事前封存。scorable 还要求本次实际揭晓后有合法真值。"""
    if access is not True:
        return {"state": "拒绝"}
    valid = lambda t: type(t) is int and 0 <= t < 2**63
    fails = []
    # prefix 是游戏钟的最后实用输入。其余时点在本题同起点、同速的业务钟。
    if not valid(prefix):
        fails.append("缺实用前缀")
    elif prefix > 99000:
        fails.append("越过可用前缀")
    if not valid(lock):
        fails.append("缺封存时点")
    elif lock > START:
        fails.append("逾提交末限")
    if aligned is not True:
        fails.append("缺钟证")
    elif valid(prefix) and valid(lock):
        if prefix > lock:
            fails.append("实际输入晚于封存")
        elif prefix == lock and input_first is not True:
            fails.append("未证先输入后封存")
    if not valid(visible):
        fails.append("缺首可见时点")
    elif valid(lock) and lock >= visible:
        fails.append("封存未早于首可见")
    sealed = not fails

    def withheld(state="未验"):
        return dict(state=state, sealed=sealed, scorable=False, why=fails)

    # 只查验证和揭晓凭据，不用待揭晓的结果反推封存资格。
    if not valid(verified):
        fails.append("缺验完时点")
    elif aligned is True:
        if verified < CLOSE:
            fails.append("验窗尚未结束")
        elif verified == CLOSE and window_first is not True:
            fails.append("未证先闭窗后验完")
    if not valid(reveal):
        fails.append("缺揭晓时点")
    else:
        if valid(visible) and visible > reveal:
            fails.append("首可见晚于揭晓")
        if valid(lock) and lock >= reveal:
            fails.append("封存未早于揭晓")
        if aligned is True and reveal < CLOSE:
            fails.append("提前揭晓")
        if valid(verified):
            if verified > reveal:
                fails.append("验完晚于揭晓")
            elif verified == reveal and verified_first is not True:
                fails.append("未证先验完后揭晓")
    if premise is not True:
        fails.append("前件未证" if premise is None else "前件不适用")
    if first is not True or truth is None:
        fails.append("缺首次轨")
    if disputed is not False:
        fails.append("真值有争议" if disputed is True else "争议状态未证")
    if fails:
        complete = all(valid(t) for t in (prefix, lock, visible, verified, reveal))
        return withheld("未验" if complete else "补时序")

    # 核合法真值和最早可证时点。区间用上界，不得依据中点提前认证。
    if type(pair) not in (list, tuple) or len(pair) != 2:
        fails.append("竞争预测形状错误")
        return withheld("退回验窗")
    no_exit = truth == "整窗未离开"
    for segs in [*pair, *([] if no_exit else [(truth,)])]:
        if type(segs) not in (tuple, list) or not segs or any(
                type(s) not in (list, tuple) or len(s) != 2 for s in segs):
            fails.append("缺有效区间")
            return withheld("退回验窗")
        if any(type(t) is not int for s in segs for t in s) or any(
                not (0 <= a <= b < CLOSE - START) or i and segs[i-1][1] >= a
                for i, (a, b) in enumerate(segs)):
            fails.append("区间无效或越窗")
            return withheld("退回验窗")
    earliest = CLOSE if no_exit else START + truth[1]
    if not no_exit and truth[0] == 0 and premise_first is not True:
        fails.append("同刻未证先有驻留后离开")
    if truth_at is _ON_TIME:
        truth_at = earliest
    if not valid(truth_at):
        fails.append("缺真值取证时点")
        return withheld("补时序")
    if truth_at < earliest:
        fails.append("真值尚不可证")
    elif truth_at == earliest and event_first is not True:
        fails.append("未证先闭窗后取证" if no_exit else "未证先到真值上界后取证")
    if truth_at > verified:
        fails.append("真值取证晚于验完")
    elif truth_at == verified and truth_first is not True:
        fails.append("未证先取证后验完")
    if fails:
        return withheld()
    if no_exit:
        return dict(state="整窗未离开", sealed=sealed, scorable=True, exclude=[1, 2])
    scores = [distance(s, truth) for s in pair]
    return dict(state="已比", sealed=sealed, scorable=True, scores=scores,
                exclude=[i + 1 for i, s in enumerate(scores) if s[0] == "失配"])


def timing_test():
    # 独立以允许的事件表取交集，对照业务钟封存、游戏输入、首可见和揭晓。
    inputs = (98999, 99000, 99001)
    locks = (98999, 99000, 99999, 100000, 100001)
    allowed = {98999: {98999}, 99000: {98999, 99000},
               99999: {98999, 99000}, 100000: {98999, 99000}, 100001: set()}
    leaks = approved = cases = 0
    # 早见为泄漏故障注入，正式揭晓均在观察窗闭合后或闭合时。
    notices = (list(product((98998, 98999), (111000, 111001)))
               + list(product((99000, 104000), (111000, 111001, 111002))))
    for last, seal, (seen, public) in product(inputs, locks, notices):
        out = forecast((4000, 4000), prefix=last, lock=seal, visible=seen, reveal=public)
        expect = last in allowed[seal] and seen > seal
        old = last <= 99000 and seal <= 100000 and seen > seal
        leaks += int(old and not expect)
        approved += int(expect)
        cases += 1
        assert (out["state"] == "已比") == expect
        assert out.get("exclude") == ([2] if expect else None)
        assert ("scores" in out) == expect
    assert cases == 150 and leaks == 6 and approved == 24
    for changes in [dict(input_first=None), dict(input_first=False), dict(aligned=False),
                    dict(aligned=None), dict(visible=111001), dict(reveal=103999),
                    dict(lock=100000, visible=100000), dict(lock=100001),
                    dict(prefix=99001, lock=99001), dict(prefix=False), dict(visible=None)]:
        out = forecast((4000, 4000), **changes)
        assert out["state"] in ("补时序", "未验") and not {"exclude", "scores"} & out.keys()
    assert forecast((4000,4000), lock=98999, prefix=98999)["exclude"] == [2]
    assert forecast((4000,4000), visible=111000, reveal=111000)["exclude"] == [2]
    assert forecast((4000,4000), access=False, lock=0) == {"state":"拒绝"}
    late = forecast((4000,4000), lock=98999, prefix=99000)
    assert late["why"] == ["实际输入晚于封存"]
    return dict(cases=cases, old_false_positive=leaks, accepted=approved, late=late)


def validation_test():
    """第二版反例、同刻次序和可判分母。揭晓不足时不执行距离比较。"""
    checked = early = ready = 0
    for truth, seen, public in product(((4000,4000),(8000,8000),(4000,7000),"整窗未离开"),
            (104000,111000,111001), (103999,104000,107999,108000,110999,111000,111001)):
        out = forecast(truth, visible=seen, reveal=public)
        expected = public in (111000,111001) and seen <= public
        assert out["sealed"] and out["scorable"] == expected
        assert ("exclude" in out) == expected
        assert ("scores" in out) == (expected and truth != "整窗未离开")
        checked += 1
        early += int(seen <= public and not expected)
        ready += int(expected)
    assert (checked,early,ready) == (84,16,20)
    # 真值与验完、验完与揭晓同刻时需要两份独立的顺序证据。
    count = accepted = 0
    for truth, bound in [((0,0),100000), ((4000,7000),107000), ((10999,10999),110999),
                         ("整窗未离开",111000)]:
        for proof, finish, public, a, b in product(
                (bound-1,bound,111001,None), (110999,111000,111001),
                (110999,111000,111001,111002), (False,None,True), (False,None,True)):
            usable = (proof is not None and proof >= bound and finish >= 111000 and
                      (proof < finish or proof == finish and a is True) and
                      (finish < public or finish == public and b is True))
            out = forecast(truth, truth_at=proof, verified=finish, reveal=public,
                           truth_first=a, verified_first=b)
            assert out["sealed"] and out["scorable"] == usable
            assert ("exclude" in out) == usable
            count += 1
            accepted += int(usable)
    for key in ("event_first","window_first","truth_first","verified_first"):
        for bad in (False, None, 1):
            assert not forecast("整窗未离开", **{key:bad})["scorable"]
    assert not forecast((0,0), premise_first=None)["scorable"]
    assert not forecast((1000,2000), truth_at=101999)["scorable"]
    assert forecast((1000,2000), truth_at=102000)["scorable"]
    assert not forecast((1000,2000), truth_at=102000, event_first=None)["scorable"]
    assert forecast((1000,2000), truth_at=102001, event_first=None)["scorable"]
    assert forecast("整窗未离开", verified=111001, reveal=111002,
                    truth_first=None, verified_first=None)["exclude"] == [1,2]
    for changes in (dict(first=False), dict(truth=None), dict(truth=(5999,6001)),
                    dict(disputed=True), dict(verified=None), dict(reveal=110999)):
        row = pair_batch({2:changes}, missing_b=[2])
        assert row == dict(common=[0,1,3], hits=[2,2], missing=[2], omitted_b=[2])
    assert pair_batch({2:dict(access=False)}) == {"state":"拒绝"}
    empty = pair_batch({i:dict(reveal=105000) for i in range(4)})
    assert not empty["common"] and empty["missing"] == [0,1,2,3]
    dual = pair_batch({2:dict(truth="整窗未离开")})
    assert dual["common"] == [0,1,2,3] and dual["hits"] == [2,2]
    return dict(cases=checked, premature=early, compared=ready, ordering=count,
                eligible=accepted, early=pair_batch({2:dict(reveal=110999)}), dual=dual,
                restored=pair_batch())


def g4():
    examples = [forecast((4000, 4000)), forecast((4000, 7000)), forecast(None),
                forecast((6000, 6000), OVERLAP), forecast((5500, 5500)),
                forecast((6000, 6002), OVERLAP), forecast((6001, 6001), OVERLAP)]
    assert examples[0]["scores"] == [["相容", 0, 0, [3000]], ["失配", 2000, 2000, [3000]]]
    assert examples[1]["scores"] == [["待核", 0, 2000, [3000]]] * 2
    assert examples[2]["state"] == "未验"
    assert [r["exclude"] for r in examples[3:]] == [[], [1, 2], [], [1]]
    assert [r[0] for r in examples[3]["scores"]] == ["相容", "相容"]
    assert [r[0] for r in examples[5]["scores"]] == ["待核", "相容"]
    for change in [dict(lock=101000), dict(lock=100001), dict(visible=99000),
                   dict(reveal=99000), dict(first=False), dict(aligned=None),
                   dict(prefix=99001), dict(premise=None), dict(premise=False)]:
        assert forecast((4000, 4000), **change)["state"] == "未验"
    assert forecast((4000, 4000), lock=100000) == examples[0]
    assert forecast((4000, 4000), access=False) == {"state": "拒绝"}
    assert forecast((4000, 4000)) == examples[0]
    assert forecast("整窗未离开")["exclude"] == [1, 2]
    assert forecast("整窗未离开", first=False)["state"] == "未验"
    for invalid in [(), (1,), (1, True), (5, 4), (-1, 5), "未知"]:
        assert forecast(invalid)["state"] == "退回验窗"
    assert forecast((4000, 11000))["state"] == "退回验窗"
    assert len(forecast(None, lock=101000)["why"]) == 2
    # 逐毫秒穷举作独立对照，含多段中间最远点和孤点。
    intervals = list(combinations_with_replacement(range(7), 2))
    n = 0
    for s in ([(a,) for a in intervals] +
              [(a, b) for a, b in product(intervals, repeat=2) if a[1] < b[0]]):
        points = [x for a, b in s for x in range(a, b + 1)]
        for l, u in intervals:
            d = [min(abs(x - y) for y in points) for x in range(l, u + 1)]
            assert distance(s, (l, u))[1:3] == [min(d), max(d)]
            n += 1
    return dict(examples=examples, grid=n, timing=timing_test(), validation=validation_test(),
                gap=distance(G4[0] + G4[1], (4000, 7000)))


# 本轮另开九个普通研究窗，登记每窗一个机会。上游独立建窗与参考，不从检出表取全集。
# 列为合法原始片段的目标、第一事件、第二事件和是否扫完。9 原本无命中且可判空。
RAW = {
    1: ("送", "引", "封", True), 2: ("送", "引", "封", True),
    3: ("送", "引", "封", False), 4: ("杀", "引", "封", True),
    5: ("送", "引", None, True), 6: ("送", "封", "引", True),
    7: ("送", "引", "封", True), 8: ("送", "引", "封", True),
    9: ("送", "无", "无", True)}
# 已签参考由独立原轨逐项对齐。数字为同窗报告数，重复传输已清理。
LABELS = (True, True, True, False, None, False, True, True, False)
REPORTS = (1, 0, 0, 1, 1, 0, 2, 1, 0)


def tally(rows):
    tp, fn, fp, pending = (sum(r["counts"][i] for r in rows) for i in range(4))
    rate = lambda a, b: str(Fraction(a, b)) if b else None
    return dict(tp=tp, fn=fn, fp=fp, pending=pending, recall=rate(tp, tp+fn),
                false_among_known=rate(fp, fp+tp))


def audit_windows(raw, ref, pred):
    """完整九窗的已获准输入。未知用 None，确证没有该动作是“无”。"""
    if (type(raw) is not dict or any(type(k) is not int for k in raw)
            or set(raw) != set(range(1, 10)) or type(pred) not in (list, tuple)
            or type(ref) not in (list, tuple) or len(pred) != len(ref) or len(ref) != 9):
        return {"state": "缺窗"}
    rows = {}
    for k, (gold, count) in enumerate(zip(ref, pred), 1):
        obs = raw[k]
        if type(obs) not in (tuple, list) or len(obs) != 4:
            return {"state": "重审"}
        checked = obs[3]
        if (type(checked) is not bool or type(count) is not int or count < 0
                or (not checked and count)):
            return {"state": "重审"}
        # 分别核三项。必要条件之一已证为假，别项缺失不改变反证。
        hard, gaps = [], []
        for key, seen, needed, domain in zip(("目标","首动作","次动作"), obs[:3],
                ("送","引","封"), (("送","杀"),("引","封","无"),("引","封","无"))):
            if seen is None:
                gaps.append(key)
            elif type(seen) is not str or seen not in domain:
                return {"state": "重审"}
            elif seen != needed:
                hard.append(key)
        actual = False if hard else None if gaps else True
        if actual is not gold:
            return {"state": "参考冲突", "window": k}
        tp = int(gold is True and count > 0)
        fn = int(gold is True) - tp
        unknown = count if gold is None else 0
        fp = count - tp - unknown
        group = "未扫" if not checked else "命中" if count else "无命中"
        rows[str(k)] = dict(group=group, hard=hard, gaps=gaps, label=actual,
                            counts=[tp, fn, fp, unknown])
    totals = tally(rows.values())
    groups = {g: tally([r for r in rows.values() if r["group"] == g])
              for g in ("命中","无命中","未扫")}
    rates = {g: Fraction(m["recall"]) for g,m in groups.items() if m["recall"] is not None}
    weakest = [g for g, rate in rates.items() if rate == min(rates.values())]
    # 此处只核会立即阻断的误确及未判肯定。没有两项也不表示已过独立验证。
    block = bool(totals["fp"] or totals["pending"])
    return dict(**totals, rows=rows, groups=groups, weakest=weakest, block=block)


def mixed_test():
    # 独立按相容集合建参考。在第 4 窗做 48 种单窗替换，另逐项查全批分母。
    seen = {True: 0, False: 0, None: 0}
    mixed = 0
    for aim, first, second in product(("送","杀",None), ("引","封","无",None),
                                      ("引","封","无",None)):
        fields = (aim, first, second)
        if fields == ("送","引","封"):
            tag = True
        elif aim in ("送",None) and first in ("引",None) and second in ("封",None):
            tag = None
        else:
            tag = False
        seen[tag] += 1
        mixed += int(None in fields and tag is False)
        test = {**RAW, 4: (*fields, True)}
        labels = LABELS[:3] + (tag,) + LABELS[4:]
        r = audit_windows(test, labels, REPORTS)
        # 除窗 4，3 真阳、2 漏、1 误确、1 待核肯定。
        expected = {True: (4,2,1,1,"2/3","1/5"), False: (3,2,2,1,"3/5","2/5"),
                    None: (3,2,1,2,"3/5","1/4")}[tag]
        assert tuple(r[n] for n in ("tp","fn","fp","pending","recall","false_among_known")) == expected
        assert r["weakest"] == ["无命中","未扫"] and r["block"]
        assert r["groups"]["命中"]["recall"] == "1"
        assert r["groups"]["命中"]["false_among_known"] == expected[-1]
        assert r["rows"]["4"]["gaps"] == [name for name,v in zip(
            ("目标","首动作","次动作"),fields) if v is None]
        assert r["rows"]["4"]["hard"] == [name for name,v in (
            ("目标",aim=="杀"), ("首动作",first in ("封","无")),
            ("次动作",second in ("引","无"))) if v]
        for bad in (True,False,None):
            if bad is not tag:
                assert audit_windows(test, LABELS[:3]+(bad,)+LABELS[4:], REPORTS) == {
                    "state":"参考冲突", "window":4}
    assert seen == {True:1, False:40, None:7} and mixed == 23
    hard = audit_windows({**RAW,4:("杀","引",None,True)}, LABELS, REPORTS)
    assert hard["rows"]["4"]["counts"] == [0,0,1,0]
    restored = audit_windows(RAW, LABELS, REPORTS)
    assert hard["groups"] == restored["groups"]
    assert [k for k,v in hard["rows"].items() if v != restored["rows"][k]] == ["4"]
    # 只保留窗 4 一份肯定，防止其他错误掩盖本窗该有的阻断。
    single = [0,0,0,1,0,0,0,0,0]
    assert audit_windows({**RAW,4:("杀","引",None,True)}, LABELS, single)["block"]
    assert audit_windows({**RAW,4:("送","引",None,True)},
                         LABELS[:3]+(None,)+LABELS[4:],single)["block"]
    isolated = audit_windows({**RAW,4:("送","引","封",True)},
                             LABELS[:3]+(True,)+LABELS[4:],single)
    assert not isolated["block"] and isolated["fn"] == 5
    return dict(cases=sum(seen.values()), confirmed=seen[True], denied=seen[False],
                pending=seen[None], known_with_gaps=mixed, window4=hard["rows"]["4"],
                groups=hard["groups"], weakest=hard["weakest"], block=hard["block"])


def audit():
    report = audit_windows(RAW, LABELS, REPORTS)
    base = tally(report["rows"].values())
    assert base == dict(tp=3, fn=2, fp=2, pending=1, recall="3/5", false_among_known="2/5")
    # 两份表同时丢一条，或一同错用胜负/外形作为检测口径。
    missing = {k: v for k, v in RAW.items() if k != 3}
    assert audit_windows(missing, LABELS, REPORTS) == {"state": "缺窗"}
    caught = []
    for i, label in enumerate(LABELS):
        wrong, pred = list(LABELS), list(REPORTS)
        wrong[i] = not label
        pred[i] = int(wrong[i]) if RAW[i+1][-1] else 0
        result = audit_windows(RAW, wrong, pred)
        assert result == {"state": "参考冲突", "window": i+1}
        caught.append(i + 1)
    for fill, act, hit, error in [(True, "封", "2/3", "1/3"), (False, "无", "3/5", "1/2")]:
        extra = audit_windows({**RAW, 5: ("送", "引", act, True)},
                              LABELS[:4] + (fill,) + LABELS[5:], REPORTS)
        assert (extra["recall"], extra["false_among_known"]) == (hit, error)
    assert audit_windows(RAW, LABELS, [0] * 9)["false_among_known"] is None
    mixed = mixed_test()
    assert audit_windows(RAW, LABELS, REPORTS) == report
    return dict(original=base, omissions=caught, mixed=mixed)


def screen(reports, left=0, exit_ok=True, duration=4000, read=True):
    """已归一的六秒题分支。原订线格式校验在各自读入口。"""
    if read is not True:
        return {"state": "拒绝"}
    hard, gaps, invalid = [], [], []

    def miss(path, value):
        gaps.append(path)
        if value is not None:
            invalid.append(path)

    margin = None
    if type(duration) is int and 0 <= duration < 2**63:
        margin = 6000 - duration
        if margin < 0:
            hard.append("超期")
    else:
        miss("时限", duration)
    if type(left) is int and -(2**63) <= left < 2**63:
        if left < 0:
            hard.append("超预算")
    else:
        miss("成本", left)
    if type(exit_ok) is not bool:
        miss("退路", exit_ok)
    elif not exit_ok:
        hard.append("无退路")
    changed = None
    if type(reports) not in (tuple, list) or len(reports) != 2:
        miss("改判", reports)
    else:
        for i, label in enumerate(reports):
            if type(label) is not str or label not in ("外", "短", "守"):
                miss(f"改判/{i}", label)
        if not any(k.startswith("改判") for k in gaps):
            changed = reports[0] != reports[1]
    answer = ("排除" if hard else "不查" if changed is False else
              "待核" if gaps else "候选")
    return dict(answer=answer, margin=margin, changed=changed,
                hard=hard, gaps=gaps, invalid=invalid)


def scout():
    pairs = [("外", "外"), ("外", "短"), ("外", None), None, ()]
    answers = [screen(p)["answer"] for p in pairs]
    assert answers == ["不查", "候选", "待核", "待核", "待核"]
    same = screen(pairs[0], exit_ok=None)
    assert same == dict(answer="不查", margin=2000, changed=False,
                        gaps=["退路"], invalid=[], hard=[])
    for dur, safe, pair in product([None, 4000, 6001], [None, True, False], pairs):
        r = screen(pair, -1, safe, dur)
        assert r["answer"] == "排除" and "超预算" in r["hard"]
        assert len(r["hard"]) == 1 + (dur == 6001) + (safe is False)
        assert len(r["gaps"]) == (dur is None) + (safe is None) + (pair in pairs[2:])
    mistakes = [("未知", "守"), (None, None), (False, "短"), "外外",
                ("外",), ("外", "短", "守"), ([], {}), ("错", "错")]
    for m in mistakes:
        assert screen(m)["answer"] == "待核" and screen(m)["changed"] is None
        assert screen(m, left=-1)["answer"] == "排除"
    assert screen(("守", "守"), left=0.0)["answer"] == "不查"
    assert screen(("短", "守"), duration=6000)["answer"] == "候选"
    assert screen(("短", "守"), duration=6001)["answer"] == "排除"
    assert screen(("短", "守"), left=-(2**63))["answer"] == "排除"
    assert screen(("短", "守"), left=-(2**63)-1)["answer"] == "待核"
    assert screen(("短", "守"), left=False, duration=2**63, exit_ok=1)["invalid"] == [
        "时限", "成本", "退路"]
    assert screen(("短", "守"), read=False) == {"state": "拒绝"}
    return dict(outcomes=answers, crossed=45, same=same, malformed=len(mistakes))


# 已归一的 B 见证与一个获准收报口。多根归并、轴与谱系由案例七另核。
PREFIX = dict(root="B", target="换防", command=105000, team=4, cost=0,
              open=True, route="外", observer="U", build="G1")


def prefix_detail(data, receipts):
    hard, gaps, reads = [], [], []
    if type(data) is not dict:
        return dict(state="待核", hard=[], gaps=["record"], reads=[])
    for key, rule in PREFIX.items():
        x = data.get(key)
        if (type(x) is not type(rule) or (type(x) is int and x < 0)
                or (type(x) is str and (not x.strip() or x in ("unknown", "未知")))):
            gaps.append(key)
        elif key == "target" and x not in ("换防", "采集"):
            gaps.append(key)
        elif key == "command":
            if not 100000 < x <= 105000:
                hard.append(key)
        elif key == "observer":
            if x not in ("U", "V"):
                gaps.append(key)
        elif key == "root":
            if x != "B":
                gaps.append(key)
        elif key == "team" and x > 4:
            gaps.append("allocation")
        elif x != rule:
            hard.append(key)
    if not hard and not gaps:
        observer = data["observer"]
        reads.append(observer)
        t = receipts.get(observer) if receipts is not None else None
        if type(t) is not int or t < 0:
            gaps.append("receipt")
        elif not (100000 <= t < 104000 and t < data["command"]):
            hard.append("receipt")
    return dict(state="排除" if hard else "待核" if gaps else "候选",
                hard=hard, gaps=gaps, reads=reads)


def classify(data, receipts):
    detail = prefix_detail(data, receipts)
    return [detail["state"], detail["reads"]]


def prefix_test():
    expected = PREFIX
    original = classify(expected, {"U": 102000})
    assert original == ["候选", ["U"]]
    for k in expected:
        removed = {name: value for name, value in expected.items() if name != k}
        assert classify(removed, {"U": 102000, "V": 102000}) == ["待核", []]
    assert classify(dict(expected, target="采集"), {"U": 102000}) == ["排除", []]
    assert classify(dict(expected, observer="V"), {"U": 102000}) == ["待核", ["V"]]
    assert classify(dict(expected, command=105001), {}) == ["排除", []]
    assert classify(dict(expected, cost=False), {}) == ["待核", []]
    for t, verdict in [(99999, "排除"), (100000, "候选"), (103999, "候选"), (104000, "排除")]:
        assert classify(expected, {"U": t}) == [verdict, ["U"]]
    assert classify(expected, {"U": 102000}) == original
    for k, v in (("command",99999), ("command",100000), ("command",105001),
                 ("cost",1), ("team",3), ("open",False), ("build","G2")):
        check = prefix_detail({**expected, "observer":None, k:v}, {"U":102000,"V":102000})
        assert check == dict(state="排除", hard=[k], gaps=["observer"], reads=[])
    for k in set(expected) - {"build"}:
        check = prefix_detail({**expected, "build":"G2", k:None}, {})
        assert check == dict(state="排除", hard=["build"], gaps=[k], reads=[])
    assert classify(dict(expected, team=5), {}) == ["待核", []]
    for key in ("build", "route", "target"):
        for unknown in ("", "  ", None, "unknown", "未知"):
            assert classify({**expected, key:unknown}, {}) == ["待核", []]
    for key in ("command","cost","team"):
        for bad in (-1, True, 1.0):
            assert classify({**expected,key:bad},{}) == ["待核", []]
    assert classify(dict(expected, command=100001), {"U":100000}) == original
    assert classify(dict(expected, command=100001), {"U":100001}) == ["排除",["U"]]
    return dict(deletions=len(expected), restored=original, mixed=7+len(expected)-1)


def pair_batch(overrides=None, missing_b=()):
    """同一批次的四个题位，可用 overrides 改各题的证据，不跨预测协议比较。"""
    if overrides is None:
        overrides = {}
    if (type(overrides) is not dict or type(missing_b) not in (list,tuple,set) or
            any(type(i) is not int or i not in range(4) for i in (*overrides, *missing_b)) or
            any(type(v) is not dict or "pair" in v for v in overrides.values())):
        raise ValueError("四题固定版本或题位不符")
    if any(patch.get("access",True) is not True for patch in overrides.values()):
        return {"state":"拒绝"}
    common, missing, hits = [], [], [0,0]
    omitted = sorted(set(missing_b))
    for i, t in enumerate((6000,6000,5999,10500)):
        params = {"truth":(t,t), **overrides.get(i,{})}
        row = forecast(pair=OVERLAP, **params)
        if not row["scorable"] or any(s[0] == "待核" for s in row.get("scores",[])):
            missing.append(i)
        elif i not in omitted:
            common.append(i)
            # 已验整窗无事件时两项均失配，仍属共同可判。
            for j, score in enumerate(row.get("scores",[])):
                hits[j] += int(score[0] == "相容")
    return dict(common=common, hits=hits, missing=missing, omitted_b=omitted)


def paired():
    def evaluate(missing_b):
        result = pair_batch(missing_b=missing_b)
        return [len(result["common"]), *result["hits"], len(result["omitted_b"])]
    full, partial = evaluate([]), evaluate([2])
    assert full == [4, 3, 2, 0] and partial == [3, 2, 2, 1]
    return dict(full=full, partial=partial)


def run():
    return dict(split=split(), search=backward(), holdout=holdout(), disputes=disputes(),
                g4=g4(), paired=paired(), prefix=prefix_test(), audit=audit(), scout=scout())


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, sort_keys=True))
