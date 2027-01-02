"""009 r1 T078 · F1 时限资格。只读、离线、先由提供方核权与同刻顺序。"""
from pathlib import Path

EDITION = "009/11/T078/timing@6"
LO, HI = -(2**63), 2**63 - 1

# W/F1/time/1 的游戏毫秒。另题也固定计划、可知、可用和通行保证末点。
PLAN, KNOWN, OPEN, THROUGH = 1488000, 1512000, 1512000, 1560000


def _millis(x, minimum=0):
    if type(x) is not int or not minimum <= x <= HI:
        raise ValueError("game ms")
    return x


def _difference(last, ready):
    if last is None or ready is None:
        return None
    value = last - ready
    return value if LO <= value <= HI else None


def time_check(*, received=1512000, released=1512000, travel=42000, goal=1560000,
               as_of=1512000, clear=True, allow_equal=True):
    """仅限正整数耗时已证的外路。返回最晚时限、数学余量和首可动时的资格。"""
    for value in (received, released, travel, goal, as_of):
        if value is not None:
            _millis(value)
    if (as_of is None or travel == 0
            or any(v is not None and type(v) is not bool for v in (clear, allow_equal))):
        raise ValueError("time parameters")
    if as_of < KNOWN:
        raise ValueError("PREFIX_UNAVAILABLE")

    seen = [t for t in (received, released) if t is not None and t <= as_of]
    lower = max(PLAN, KNOWN, OPEN, *seen)
    # 下界只作否决。有人未见不推其已就绪，不把最短一毫秒当成实耗。
    allowance = None if goal is None else goal - lower
    floor = 1 if travel is None else travel
    late = allowance is not None and (allowance < floor or
                                      (allowance == floor and allow_equal is False))
    exact = goal is not None and travel is not None
    latest = goal - travel - int(not allow_equal) if exact and allow_equal is not None else None
    slack = _difference(goal - travel, lower) if exact and len(seen) == 2 else None
    eligible = None
    if clear is False or late:
        eligible = False
    elif (slack is not None and (slack > 0 or allow_equal is True)
          and travel <= THROUGH - lower and clear is True):
        eligible = True
    return dict(latest=latest, slack=slack, eligible=eligible)


def _research(receipt, free, due, travel, extra):
    """已核外路正耗时。总量越界时，下界也不得借用本次基础段或附加段。"""
    for x, lo in ((receipt, 0), (free, 0), (due, 1), (travel, 1), (extra, 0)):
        if x is not None:
            _millis(x, lo)
    lower = max([0] + [v for v in (receipt, free) if v is not None])
    first = lower if None not in (receipt, free) else None
    floor = (travel if travel is not None else 1) + (extra if extra is not None else 0)
    fits = floor <= HI
    last = due - floor if fits and None not in (due, travel, extra) else None
    late = due is not None and due - lower < (floor if fits else 1)
    return first, last, _difference(last, first), late


def population_detail(receipt, release, deadline, travel, excluded=False):
    if type(excluded) is not bool:
        raise ValueError("否决标识错形")
    ready, latest, slack, late = _research(receipt, release, deadline, travel, 0)
    fields = dict(receipt=receipt, release=release, deadline=deadline, travel=travel)
    gaps = tuple(key for key, value in fields.items() if value is None)
    if slack is None and not gaps:
        gaps = ("slack_out_of_range",)
    status = "BLOCKED" if excluded else "TOO_LATE" if late else "PREFIX_GAP" if gaps else "ELIGIBLE"
    return dict(status=status, ready=ready, latest=latest, slack=slack, gaps=gaps)


def qualify(receipt, free, due, travel, road, extra, goal):
    """例一，未定、已证无解、已知可行分别交 U、N、Y。"""
    first, last, slack, late = _research(receipt, free, due, travel, extra)
    state = "N" if late or goal == "N" or road == "closed" else (
        "Y" if goal == "Y" and road == "open" and slack is not None else "U")
    return state, first, last, slack


def _reference(received, released, travel, goal, as_of, clear, allow_equal):
    """独立验法。用相容的最早和越界见证配对，直接查各方抵达时刻。"""
    from itertools import product
    visible = [v if v is not None and v <= as_of else None for v in (received, released)]
    # 只用于下方有限网格。9999999 足以越过所有已给截止。
    a, b = visible
    times = lambda v: (0, 9999999) if v is None else (v,)
    choices = lambda v: (False, True) if v is None else (v,)
    durations = (1, 9999999) if travel is None else (travel,)
    cutoffs = (0, 99999999) if goal is None else (goal,)
    states = set()
    for x, y, t, d, open_now, equal in product(
            times(a), times(b), durations, cutoffs, choices(clear), choices(allow_equal)):
        end = max(1512000, x, y) + t
        if not open_now or end > d or end == d and not equal:
            states.add(False)
        elif end > 1560000:
            states.update((True, False))  # 无保证不等于已封路
        else:
            states.add(True)
    last = slack = None
    if goal is not None and travel is not None:
        if allow_equal is not None:
            last = goal - travel - (0 if allow_equal else 1)
        if None not in visible:
            slack = goal - (max(1512000, a, b) + travel)
    return dict(latest=last, slack=slack, eligible=states.pop() if len(states) == 1 else None)


def _grid():
    from collections import Counter
    from itertools import product
    counts = Counter()
    points = (None, 0, 1512000, 1518000, 1518001, 1560000)
    modes = (True, False, None)
    for s, r, t, d, cut, clear, equal in product(
            points, points, (None, 1, 2, 42000, 1560001),
            (None, 0, 1511999, 1512000, 1512001, 1512002, 1560000, 1561000),
            (1512000, 1518000, 1560000), modes, modes):
        expected = _reference(s, r, t, d, cut, clear, equal)
        inputs = dict(received=s, released=r, travel=t, goal=d, as_of=cut,
                      clear=clear, allow_equal=equal)
        value = time_check(**inputs)
        assert value == expected and value["eligible"] is expected["eligible"], (inputs, expected, value)
        counts[value["eligible"]] += 1
    assert counts.total() == 38880
    print("F1 网格", counts.total(), dict(counts))


def _cases():
    for d, decision in [(1511999, False), (1512000, False), (1512001, None)]:
        v = time_check(goal=d, travel=None)
        assert v == dict(latest=None, slack=None, eligible=decision)
        print("缺精确行程", d, v)
    assert time_check(goal=1512001, travel=None, allow_equal=False)["eligible"] is False
    assert time_check(goal=1512001, travel=None, allow_equal=None)["eligible"] is None
    assert time_check(goal=1512001, travel=1) == dict(latest=1512000, slack=0, eligible=True)
    assert time_check(goal=1512000, travel=1)["eligible"] is False
    assert time_check(received=1560000, as_of=1560000, travel=None)["eligible"] is False
    assert time_check(received=1560000, travel=None)["eligible"] is None
    assert time_check(received=None, released=None, goal=1512000, travel=None)["eligible"] is False
    assert time_check(released=None, as_of=1518000)["eligible"] is None
    assert time_check(released=1518000, as_of=1518000)["eligible"] is True
    assert time_check(released=1518000, as_of=1518000, allow_equal=False) == dict(
        latest=1517999, slack=0, eligible=False)
    assert time_check(released=1518500, as_of=1518500, goal=1561000) == dict(
        latest=1519000, slack=500, eligible=None)
    assert time_check(goal=0) == dict(latest=-42000, slack=-1554000, eligible=False)
    assert time_check(clear=False, travel=None, goal=None)["eligible"] is False
    for invalid in (dict(as_of=None), dict(goal=-1), dict(allow_equal=1), dict(clear=0),
                    dict(released=False), dict(received=1.2), dict(travel=0), dict(travel="1"),
                    dict(as_of=1511999)):
        try:
            time_check(**invalid)
        except ValueError as error:
            if invalid.get("as_of") == 1511999:
                assert str(error) == "PREFIX_UNAVAILABLE"
        else:
            raise AssertionError(invalid)


def _load(name):
    """读同包 009 的课堂函数，不覆盖分册，旧试点只用原始材料。"""
    from hashlib import sha256
    from runpy import run_path
    pins = {
        "11A1": "0ad4c5374c3f087950e021cffea42bfa762480bf863285d9e7511caa57418ecc",
        "11A-check": "9e9a8acb59066d7d8cfd174dcef93bf42802522cc301e43a534b214ff27dc1bf",
        "11C1": "ad5cedcd7ca6a2276bb062407abca5a6e3766991815337e196d2ad57a0332dd0",
        "11C2-K23": "72b9546b331bbcbdf6a6ce6763ba4f794602e81735490eaebe3ddb36125bd56a",
        "11C2-K45": "62caadebced50a3cc21599853d7865ce47fc03f601026a28443d7d0fd4804788",
        "11D1": "dd1578e54fcf5ce20c4d0fcfdbb5c25c31dfb6346b42ffa9eb4326f1b1ac6962",
        "11D2-field": "dc724da67ee1f90b1e58436831b896a3d815ef61f1c584a54bdd9a3ba783904a",
        "11D2-change": "f470970f72ff28327ff742e1a9293c539ba04eea03fef68d89f5ea6aad554f33",
    }
    path = Path(__file__).with_name(name + ".py")
    if name == "scan":
        # 已从同包总摘要核定当前修订。基础课堂由 scan 核字节，仅用现行入口。
        module = run_path(str(path))
        if module["BASE"] != pins["11D2-change"] or module["EDITION"] != "009/11/T078/scan@3":
            raise ValueError("VERSION_CONFLICT scan")
        return module
    if sha256(path.read_bytes()).hexdigest() != pins[name]:
        raise ValueError("VERSION_CONFLICT " + name)
    return run_path(str(path))


# run_path 返回的结果是浅拷贝。改本次独立函数的命名空间，嵌套回放才会走同一规则。
c45 = _load("11C2-K45")["population"].__globals__
c45.update(millis=_millis, population_detail=population_detail)
field = _load("11D2-field")["sample"].__globals__
_field_sample = field["sample"]


def sample(facts, edits=None, additions=None, omit='', *, permit=True):
    if permit is not True:
        return {"status": "DENIED"}
    for changes in (edits, additions):
        if changes is not None and (type(changes) is not dict or not changes.keys() <= facts.keys()):
            raise ValueError("unknown window")
    return _field_sample(facts, edits, additions, omit, permit=permit)


def wiki_cut(data, facts, delta, exact=''):
    """固定原七窗相对时标。只在受影响的原 yes 窗查另获准的同次实启点。"""
    ids = field["IDS"]
    if (type(delta) is not dict or not delta.keys() <= set(ids)
            or type(exact) not in (str, set, frozenset, tuple, list)
            or any(type(k) is not str or k not in set(ids) for k in exact)
            or len(set(exact)) != len(exact)):
        raise ValueError("window selector")
    for extra in delta.values():
        _millis(extra)
    rows = field["source"]("12/0002/out/opportunities.csv",
                           "50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866")
    if data["wiki"] != rows:
        raise ValueError("VERSION_CONFLICT seven windows")
    original, revised = {}, {}
    for i, row in zip(ids, rows, strict=True):
        travel = _millis(int(row["outer_s"]) * 1000, 1)
        remaining = -int(row["ready_rel_s"]) * 1000
        extra = delta.get(i, 0)
        raw = {"yes": "Y", "no": "N", "unknown": "U"}[row["adopt"]]
        lag = row["arrive_rel_s"]
        outcome = "U" if not lag else "Y" if int(lag) <= 0 else "N"
        point = None
        if extra and raw == "Y" and i in exact:
            evidence = facts[i]
            due = _millis(evidence["deadline"], 1)
            point = _millis(evidence["start"]) - due
            if due != (1800000 if i == "c" else 1560000) or not -remaining <= point <= -travel:
                raise ValueError("incompatible V1 start")
        # 相对时标只用已证可用时长。超出总耗时上限后禁止签发新分类。
        if travel > HI - extra:
            gate = "N" if remaining < 1 else "U"
        else:
            gate = "Y" if remaining >= travel + extra else "N"
        original[i] = gate, raw, outcome
        choice = raw
        if gate != "Y":
            choice = "U"
        elif extra and raw == "Y":
            choice = "U" if point is None else "Y" if point <= -(travel + extra) else "N"
        revised[i] = gate, choice, outcome
    return field["summary"](original), field["summary"](revised)


field.update(qualify=qualify, sample=sample, wiki_cut=wiki_cut)


def _cross():
    from itertools import product
    population = c45["population_detail"]
    change = _load("scan")
    modes = {True: "Y", False: "N", None: "U"}
    statuses = {True: "ELIGIBLE", False: "TOO_LATE", None: "PREFIX_GAP"}
    rows = seven = 0
    for (s, r), d, t in product(((KNOWN, OPEN), (None, OPEN), (KNOWN, None)),
                               (1511999, 1512000, 1512001), (None, 1, 2, 42000)):
        out = time_check(received=s, released=r, travel=t, goal=d)
        expected = _reference(s, r, t, d, KNOWN, True, True)
        assert out == expected
        ready = KNOWN if None not in (s, r) else None
        triple = ready, out["latest"], out["slack"]
        c = population(s, r, d, t)
        assert c["status"] == statuses[out["eligible"]]
        assert (c["ready"], c["latest"], c["slack"]) == triple
        assert ("travel" in c["gaps"]) == (t is None)
        q = field["qualify"](s, r, d, t, "open", 0, "Y")
        assert q == (modes[out["eligible"]], *triple)
        rows += 1
        if t in (None, 42000):  # 例七未改构建，只能核 G1 实值或缺项
            g = {"pa": (s, r, d, t, "open", "Y"), "g1.time": 42000, "exception": (0, 0)}
            assert change["qualify"](g.__getitem__, "a")[:4] == q
            seven += 1
    assert (rows, seven) == (36, 18)
    print("I-01 跨 11C2 和 11D2 例一", rows, "例七", seven)

    # 例一、七另有已知准备耗时，另作等价的不等式核对，不能把未知行程补成准备时长。
    extra_rows = 0
    for s, r, t, add, path in product((None, 1553999, 1554000), (None, 1512000),
                                       (None, 42000), (0, 6000), ("open", "blocked", None)):
        order = "closed" if path == "blocked" else path
        f = field["qualify"](s, r, THROUGH, t, order, add, "Y")
        g = {"pa": (s, r, THROUGH, t, path, "Y"), "g1.time": 42000, "exception": (1, add)}
        assert change["qualify"](g.__getitem__, "a")[:4] == f
        clear = {"open": True, "blocked": False, None: None}[path]
        sub = time_check(received=s, released=r, goal=THROUGH-add, travel=t,
                         clear=clear, as_of=1554000)
        assert f[0] == modes[sub["eligible"]]
        assert (f[2], f[3]) == (sub["latest"], sub["slack"])
        extra_rows += 1
    assert extra_rows == 72
    print("收报、释放、行程、另加准备和道路", extra_rows)

    # 合格不证明及时实启。原窗、重切后的窄窗、缺扫及确有排除证的输入分别核。
    eligible = field["qualify"](KNOWN, OPEN, THROUGH, 42000, "open", 0, "Y")
    assert field["classify"](eligible, None, "unknown", "full") == "U"
    assert field["classify"](eligible, None, "unknown", "full", empty=True) == "N"
    assert field["classify"](eligible, None, "unknown", "gap", empty=True) == "U"
    assert field["sample"](None, permit=False) == {"status": "DENIED"}
    facts = {"task.a": change["TASK"]["a"], "scan.a": change["EMPTY"],
             "C5.epoch": 1, "patch": ("bookA@1", [])}
    def read(key, selector=None):
        return facts[key]
    assert change["covered"](read, "a", KNOWN, 1518000, "full") == change["EMPTY"]
    assert change["covered"](read, "a", 1518000, 1518000, "full") is None
    facts.update({"scan.a": "point@2", "patch": ("bookB@1", [])})
    assert change["covered"](read, "a", 1518000, 1518000, "full") is None
    assert change["covered"](read, "a", KNOWN, KNOWN, "full") == "point@2"
    print("独立查空、旧签失配、另签闭点与研究拒读")


def _adjacent():
    c1 = _load("11C1")["timing"]
    assert c1(None, 774001, order=2000)["state"] == "必晚"
    assert c1(None, 774000, order=2000)["state"] == "时长待核"
    assert c1(0, 774000, order=2000)["state"] == "有保证"
    assert c1((1000, 0), 774001, order=2000)["rejected"]
    margin = _load("11C2-K23")["margin"]
    for launch in (1517999, 1518000, 1518001):
        for strict in (False, True):
            last, (a, b), verdict = margin(launch, strict=strict)
            own = time_check(released=launch, as_of=launch, allow_equal=not strict)
            assert own == dict(latest=last, slack=a, eligible=verdict) and a == b
    assert margin(1518000, ordered=None)[2] is None
    assert margin(1518000, ordered=False)[2] is False
    assert margin(None, remaining=None) == (None, None, None)
    print("C1 独立定长下界与可零段，C2 闭点前后、严格与无序")


def _purposes(d):
    """受托复验台才可作交叉核对。讲解与原观察审计各用自己的读取器。"""
    from itertools import product

    report = d["prefix_check"]()
    assert report == dict(time=dict(state="OK", latest=1518000, initial=6000),
                          text=33, removed=13, denied=3, scopes=64, mismatch=22, research=3)
    source = d["locked"]("09C-vectors.json")
    c, = [row["cells"] for row in source["responses"] if row["id"] == "C1"]
    msg, = c["msg"]
    assert c["cost"]["route_known_ms"] == KNOWN and c["cost"]["route_ready_ms"] == OPEN
    assert c["plan"]["formed_ms"] == PLAN and c["cost"]["through_ms"] == THROUGH
    assert c["route"] == [42000, 42000] and c["cost"]["includes_start"] is True
    selected = {"route_ms": c["route"][0], "open": c["open"]}
    for name, keys in (("plan", "formed_ms arrive_by_ms inclusive"),
                       ("cost", "route_known_ms route_ready_ms through_deadline"),
                       ("free", "unlocked release_ms"), ("msg", "delivered_ms valid earliest_verified")):
        record = msg if name == "msg" else c[name]
        for key in keys.split():
            selected[name+"."+key] = record[key]
    n = 0
    for ask, received, audit, seen, delivery in product((False, True), repeat=5):
        # received 指共同的有效送达凭据仍在。delivery 只管受托核时人是否获准取它。
        fields = selected.copy()
        if not received:
            for name in ("msg.delivered_ms", "msg.valid", "msg.earliest_verified"):
                fields[name] = None
        log = []
        def lesson(name):
            log.append(name)
            return fields[name]
        answer = d["time_only"](lesson, allowed=ask)
        if not ask:
            assert answer == dict(state="UNAVAILABLE") and not log
        else:
            assert set(log) == fields.keys() and len(log) == 13
            ours = time_check(received=fields["msg.delivered_ms"], released=fields["free.release_ms"],
                              travel=fields["route_ms"], goal=fields["plan.arrive_by_ms"],
                              allow_equal=fields["plan.inclusive"], clear=fields["open"])
            assert answer == (report["time"] if received else dict(state="PARTIAL", latest=1518000))
            assert answer.get("initial") == ours["slack"] and answer["latest"] == ours["latest"]
            assert ours["eligible"] is (True if received else None)

        rights = set()
        if seen:
            rights.add("audit-seen")
        if delivery:
            rights.add("observed-prefix")
        calls = []
        def check(name):
            calls.append(name)
            assert audit and seen and name in ("E06.seen", "E06.d")
            if name == "E06.d":
                assert delivery
                if not received:
                    return None
            t = c["seen"] if name == "E06.seen" else msg["delivered_ms"]
            return dict(d["AUDIT_BINDING"], source=name, at_ms=t)
        proof = d["evidence_clock"](check, rights=rights, audit=audit)
        if not (audit and seen):
            assert proof == dict(state="UNAVAILABLE") and not calls
        else:
            assert calls == (["E06.seen", "E06.d"] if delivery else ["E06.seen"])
            if delivery and received:
                assert proof == dict(state="OK", seen_ms=c["seen"], delivered_ms=msg["delivered_ms"],
                                     gap_ms=msg["delivered_ms"]-c["seen"])
            else:
                assert proof == dict(state="PARTIAL", seen_ms=c["seen"])
        n += 1
    assert n == 32
    # 同刻与逆序不能由这个没有独立先序字段的投影签出时差。
    both = {"audit-seen", "observed-prefix"}
    for offset in (-1, 0, 1):
        t = msg["delivered_ms"]
        rows = {name:dict(d["AUDIT_BINDING"], source=name, at_ms=at)
                for name, at in (("E06.seen", t-1+offset), ("E06.d", t-1))}
        check_pair = d["evidence_clock"](rows.get, rights=both, audit=True)
        expected = dict(state="PARTIAL", seen_ms=t-1+offset)
        if offset < 0:
            expected.update(state="OK", delivered_ms=t-1, gap_ms=1)
        assert check_pair == expected
    print("11D1 讲解与审计分权、送达有无", n, "受托核时范围", report["scopes"])


def _consumers():
    a = _load("11A1")
    root, project = a["f1"](), a["project"]
    consumer = {"time_check": time_check}
    _load("11A-check")["windows"](consumer, project(root))
    for denied in (dict(now=10), dict(revoked=["claim"]), dict(revoked=["query"])):
        assert project(root, **denied) == {"state": "UNAVAILABLE"}
    for item, param in (("received", "received"), ("released", "released"),
                        ("goal", "goal"), ("route", "travel"), ("passage", "clear")):
        missing = project(root, revoked=[item])
        out = time_check(**{param: None})
        assert missing["state"] == "PARTIAL" and out["eligible"] is None
        assert missing.get("latest") == out["latest"] and missing.get("conditional") == out["slack"]
        fresh = project(root, revoked=[item], alternatives=[item])
        assert fresh["state"] == "OK" and fresh["initial"] == time_check()["slack"] == 6000
        assert "Evidence/fresh-" + item + "@1" in fresh["supports"]
    d = _load("11D1")
    _purposes(d)
    played = d["timing"](consumer, d["locked"]("12D.py"))
    grade = d["assessment"](consumer)
    assert played["only_veto"]["eligible"] is False
    assert played["only_unknown"]["eligible"] is None
    assert grade["dual_omission"] == 9 and grade["regression_only"] == "停止/blind"
    print("A1 拒读三种、逐项撤补五种。D1 时限、九格和盲测限制复核")


def _limits():
    from itertools import product
    k23 = _load("11C2-K23")["margin"]
    change = _load("scan")
    n = 0
    # 候选首可动在路线生效后，各次采用原含等规则。用抵达与截止直接比较。
    for ready, due, t in product((KNOWN, HI-1, HI),
                                 (1, KNOWN-2, KNOWN-1, KNOWN, THROUGH, HI-1, HI),
                                 (1, 2, 42000, HI-1, HI)):
        last = due-t
        value = due-(ready+t)
        slack = value if value >= LO else None
        flag = ready+t <= due
        actual = time_check(received=ready, released=ready, as_of=ready, travel=t, goal=due)
        # 只有 F1 的通行保证限定在 1560000。
        answer = None if flag and ready+t > THROUGH else flag
        assert actual == dict(latest=last, slack=slack, eligible=answer)
        interval = None if slack is None else (value, value)
        assert k23(ready, deadline=due, remaining=t) == (last, interval, flag)
        row = c45["population_detail"](ready, ready, due, t)
        assert c45["population"](ready, ready, due, t) is flag
        assert row["latest"] == last and row["slack"] == slack
        assert row["gaps"] == (() if slack is not None else ("slack_out_of_range",))
        expected = ("Y" if flag else "N", ready, last, slack)
        assert field["qualify"](ready, ready, due, t, "open", 0, "Y") == expected
        case = {"pa": (ready, ready, due, t, "open", "Y"), "g1.time": t, "exception": (0, 0)}
        assert change["qualify"](case.__getitem__, "a")[:4] == expected
        n += 1
    assert n == 105
    assert time_check(goal=0, travel=HI, allow_equal=False) == dict(
        latest=LO, slack=None, eligible=False)
    assert c45["population_detail"](0, 0, HI, 1)["slack"] == HI-1
    print("A、C2、D2 合法耗时与逐项终值", n)
    # 排除来自另一条件或最低 1ms。不能仅因旧基础行程或准备量已超时就断言失格。
    for seen, road, goal in product((None, 1512000, 1559999, 1560000), ("open", "closed", None),
                                    ("Y", "N", "U")):
        reason = "N" if seen == 1560000 or road == "closed" or goal == "N" else "U"
        for t, extra in ((42000, HI-41999), (HI, 1), (None, HI)):
            expected = (reason, seen, None, None)
            assert field["qualify"](seen, seen, THROUGH, t, road, extra, goal) == expected
            path = "blocked" if road == "closed" else road
            case = {"pa": (seen, seen, THROUGH, t, path, goal),
                    "g1.time": t or 42000, "exception": (1, extra)}
            assert change["qualify"](case.__getitem__, "a")[:4] == expected
    print("总耗时超界后核独立否决", 108)


def _reject(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError((args, kwargs))


def _inputs():
    data = field["exercise"]()
    facts = field["ingest"](data)
    for value in (-1, HI+1, True, 2.0, "1"):
        for key in ("received", "released", "goal", "as_of", "travel"):
            _reject(time_check, **{key: value})
        for key in ("receipt", "release", "deadline", "travel"):
            params = dict(receipt=0, release=KNOWN, deadline=THROUGH, travel=42000)
            params[key] = value
            _reject(c45["population_detail"], **params)
            _reject(c45["population"], **params)
        for key in ("c_receipt", "c_free", "c_start", "c_arrival"):
            _reject(c45["ferry_replay"], **{key: value})
        for key in ("receipt", "free", "deadline", "travel", "start", "arrival"):
            _reject(field["sample"], facts, {"a": {key: value}})
        _reject(field["sample"], facts, additions={"a": value})
        _reject(field["wiki_cut"], data, facts, {"a": value})

    _reject(c45["population"], 0, 0, 0, 1)
    _reject(c45["population"], 0, 0, 1, 0)
    _reject(field["sample"], facts, {"a": {"deadline": 0}})
    _reject(field["sample"], facts, {"a": {"travel": 0}})
    _reject(field["sample"], facts, additions={"z": 1})
    _reject(field["wiki_cut"], data, facts, {"z": 1})
    assert field["sample"](None, edits=1, permit=False) == {"status": "DENIED"}
    assert "a" not in field["sample"](facts, {"a": {"deadline": HI+1}}, omit="a")["rows"]
    c45["ferry_replay"](c_arrival=HI+1, result_enabled=False)
    print("越界错型 125，零截止零行程、错窗、拒读及未取结果")


def _cuts():
    data = field["exercise"]()
    facts = field["ingest"](data)
    cut = field["wiki_cut"]
    base = field["sample"](facts)
    calls = []
    class Probe:
        def __getitem__(self, key):
            calls.append(key)
            return facts[key]
    for i in field["IDS"]:
        source = facts[i]
        span = source["deadline"] - max(source["receipt"], source["free"])
        assert source["travel"] == 42000
        for extra in (0, 1, 5999, 6000, 6001, HI-42001, HI-42000, HI-41999, HI):
            change = {i: extra}
            calls.clear()
            a, b = cut(data, Probe(), change, field["IDS"])
            full = field["sample"](facts, additions=change)
            assert calls == ([i] if i in "bcde" and extra else [])
            gate = "U" if extra+42000 > HI else "N" if extra+42000 > span else "Y"
            assert a["rows"][i] == (gate, *base["rows"][i][1:])
            assert b["rows"][i][0] == gate and b["rows"] == full["rows"], (i, extra, b, full)
            assert b["rates"] == full["rates"]
    for group, rates in (("a", ["4/5", "3/4"]), ("c", ["3/5", "3/5"]), ("abcdefg", [None, None])):
        _, b = cut(data, None, dict.fromkeys(group, HI-41999))
        assert b["rates"][:2] == rates
    for x in (HI+1, 0, True, 1560000):
        changed = {"b": facts["b"] | {"start": x}}
        _reject(cut, data, changed, {"b": 1}, "b")
    print("七窗 63 次重切与实读，合局分母及错证")


def _downstream():
    from hashlib import sha256
    from runpy import run_path
    src = Path(__file__).resolve().parents[1]/"12-wiki-data/downstream.py"
    if sha256(src.read_bytes()).hexdigest() != "27a9d7761ee81ecc5e047dc11a1d563bd742100783844d9f405cc6bce5b1dde8":
        raise ValueError("VERSION_CONFLICT downstream")
    other = run_path(str(src))
    data = field["exercise"]()
    facts, rows = field["ingest"](data), data["wiki"]
    names = {i: row["match"]+"/"+row["opportunity"] for i, row in zip(field["IDS"], rows, strict=True)}
    labels = {"Y": "yes", "N": "no", "U": "unknown"}
    count = 0
    def rate(item):
        return f"{item[0]}/{item[1]}" if item[1] else None
    for mask in range(128):
        windows = {i: key for n, (i, key) in enumerate(names.items()) if mask & (1 << n)}
        targets = set(windows.values())
        for extra in (0, 1, 5999, 6000, 6001, HI-42001, HI-42000, HI-41999, HI):
            ds = dict.fromkeys(windows, extra)
            a, b = wiki_cut(data, facts, ds)
            margins, by_window, by_game = other["scope"](rows, extra, targets)
            assert a["rates"][:2] == [rate(by_window), rate(by_game)]
            for i, key in names.items():
                m = margins[key]
                assert a["rows"][i][0] == ("U" if m is None else "N" if m < 0 else "Y")
            fixed = wiki_cut(data, facts, ds, field["IDS"])[1]
            exact = {names[i]: facts[i]["start"]-facts[i]["deadline"]
                     for i in windows if extra and i in "bcde"}
            for result, points in ((b, {}), (fixed, exact)):
                valid = other["reslice"](rows, extra, targets, exact=points)
                assert valid["choice"] == {names[i]: labels[x] for i, (q, x, _)
                                          in result["rows"].items() if q == "Y"}
                assert valid.get("unknown_eligibility", []) == [names[i] for i, (q, _, _)
                                                               in result["rows"].items() if q == "U"]
                assert result["rates"][:2] == [rate(valid["windows"]), rate(valid["games"])]
                count += 1
    assert count == 2304
    print("第 12 阶段七窗 128 目标子集，原标签 1152 次，补点与不补重切", count)


if __name__ == "__main__":
    _downstream()
    _limits()
    _inputs()
    _cuts()
    _cases()
    _grid()
    _cross()
    _adjacent()
    _consumers()
