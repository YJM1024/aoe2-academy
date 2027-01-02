"""T078 护送发现。已授权课堂原始见证上的两项有限全称核查。"""
from hashlib import sha256
from itertools import product
import json

VERSION = "D-bridge@1/implication@3"
MAX_GAME_MS = 2**63 - 1
BRIDGE = (("己", True, True, 2000), ("庚", True, True, -1000),
          ("辛", False, True, -2000), ("旁", False, False, 1))
FIELDS = ("cond", "used", "delay")
CLAIMS = {"sufficient": ("P", "Y"), "necessary": ("Y", "P")}
OK = "仅冻结全集成立"


def _game_time(t):
    return type(t) is int and 0 <= t <= MAX_GAME_MS


def _delay(d):
    # 只交两项合法非负游戏时刻之差，负号表示追兵先过。
    return type(d) is int and -MAX_GAME_MS <= d <= MAX_GAME_MS


def _body(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _signature(obj):
    return sha256(_body(obj).encode("utf-8")).hexdigest()


def _maximal(group, indexes):
    """同源投影按见证去重。只删被一份实件完全包含的残片，不填补空位。"""
    values = {tuple(row[i] for i in indexes) for row in group}
    return [list(a) for a in sorted(values, key=_body)
            if not any(a != b and all(x is None or x == y for x, y in zip(a, b))
                       for b in values)]


def _p(cond, used):
    if cond is False or used is False:
        return False
    if cond is True and used is True:
        return True
    return None


def _resolve(atom, group):
    if atom == "Y":
        values = {row[2] for row in group if row[2] is not None}
        if len(values) > 1:
            return "争议", ["delay"]
        return (next(iter(values)) > 0, []) if values else (None, ["delay"])
    # 同轴异值和证实组合却确未采用都须回源。采用本身不保证对手追离。
    conditions = {row[0] for row in group if row[0] is not None}
    choices = {row[1] for row in group if row[1] is not None}
    conflicts = []
    if len(conditions) > 1:
        conflicts.append("cond")
    if len(choices) > 1:
        conflicts.append("used")
    if True in conditions and False in choices:
        conflicts.append("cond/used")
    if conflicts:
        return "争议", conflicts
    for row in group:
        value = _p(row[0], row[1])
        if value is not None:
            return value, []
    if True in conditions and True in choices:
        return None, ["共同见证"]
    return None, [key for key, seen in (("cond", conditions), ("used", choices)) if not seen]


def _root(group, gate, result):
    """独立取资格。只有资格真才取该方向的目标，成对判词还需同件证明。"""
    if not group:
        return dict(role="gap", reads=[], evidence=[], reason=["缺根"])
    reads = []
    record = {}

    def read(atom):
        reads.extend(("cond", "used") if atom == "P" else ("delay",))
        value, why = _resolve(atom, group)
        record[atom] = value
        return value, why

    qualified, reason = read(gate)
    if qualified is False:
        role = "excluded"
    elif qualified is not True:
        role = "gap" if qualified is None else "dispute"
    else:
        passed, reason = read(result)
        if passed is None:
            role = "gap"
        elif passed == "争议":
            role = "dispute"
        elif not any(_p(c, u) is not None and d is not None for c, u, d in group):
            role, reason = "gap", ["共同见证"]
        else:
            role = "support" if passed else "counter"
    return dict(role=role, reads=reads, evidence=_maximal(group, [FIELDS.index(k) for k in reads]),
                reason=reason, **record)


def _direction(groups, frozen, name):
    gate, result = CLAIMS[name]
    roots = {k: _root(group, gate, result) for k, group in groups.items()}
    lists = {role: [k for k, row in roots.items() if row["role"] == role]
             for role in ("excluded", "support", "counter", "gap", "dispute")}
    eligible = [k for k, row in roots.items() if row.get(gate) is True]
    complete = frozen and not lists["gap"] and not lists["dispute"]
    if lists["counter"]:
        verdict = "驳回"
    elif not complete:
        verdict = "未证"
    else:
        verdict = OK if eligible else "不适用"
    key = f"{VERSION}/{name}"
    signature = _signature([key, frozen, roots])
    return dict(key=key, signature=signature, gate=gate, endpoint=result, roots=roots,
                eligible=eligible, **lists, complete=complete, verdict=verdict)


def _name(value):
    return type(value) is str and bool(value.strip()) and value == value.strip()


def search(rows, domain, *, complete=True, authorized=True, scanned=True):
    """rows 是已核的研究轨投影，非正式判读回执。完整题面及读取权限见 implication.md。"""
    if authorized is not True:
        return {"state": "拒绝"}
    if scanned is not True:
        return {"state": "未扫"}
    if (type(domain) not in (list, tuple) or not all(map(_name, domain))
            or len(set(domain)) != len(domain)):
        return {"state": "待核名册"}
    if type(rows) not in (list, tuple):
        return {"state": "待核字段"}
    groups = {k: set() for k in domain}
    for row in rows:
        if type(row) not in (list, tuple) or len(row) != 4 or not _name(row[0]):
            return {"state": "待核字段"}
        k, cond, used, delay = row
        if k not in groups:
            continue
        if (any(x is not None and type(x) is not bool for x in (cond, used))
                or (delay is not None and not _delay(delay))):
            return {"state": "待核字段"}
        groups[k].add((cond, used, delay))
    frozen = complete is True
    directions = {name: _direction(groups, frozen, name) for name in CLAIMS}
    forward = directions["sufficient"]
    reverse = directions["necessary"]
    # 总扫描另核两轴及采用。任何方向都不回读总扫描状态。
    out = {s: [] for s in ("yes", "against_if", "against_only_if", "other",
                           "gap", "dispute", "not_used")}
    witnesses = {}
    for k, group in groups.items():
        p, pwhy = _resolve("P", group)
        y, ywhy = _resolve("Y", group)
        choices = {row[1] for row in group if row[1] is not None}
        if choices == {False}:
            out["not_used"].append(k)
        why = pwhy + ywhy if group else ["缺根"]
        if "争议" in (p, y):
            bucket = "dispute"
        elif p is None or y is None:
            bucket = "gap"
        elif not any(_p(c, u) is not None and d is not None for c, u, d in group):
            bucket, why = "gap", ["共同见证"]
        else:
            bucket = {(True, True): "yes", (True, False): "against_if",
                      (False, True): "against_only_if", (False, False): "other"}[p, y]
        out[bucket].append(k)
        witnesses[k] = dict(records=_maximal(group, (0, 1, 2)), reason=why)
    return dict(version=VERSION, frozen=frozen, witnesses=witnesses, **out,
                state="全扫" if frozen and not out["gap"] and not out["dispute"] else "未齐",
                sufficient=forward["verdict"], necessary=reverse["verdict"],
                directions=directions)

# 案例七单件前缀。对应 11D1-discovery.py 的 PREFIX、prefix_detail 和 classify，另核缺证标记与发令、收报边界。
# 已归一的 B 见证与一个获准收报口。多根归并、轴与谱系由案例七另核。
PREFIX = dict(root="B", target="换防", command=105000, team=4, cost=0,
              open=True, route="外", observer="U", build="G1")


def prefix_detail(data, receipts):
    hard, gaps, reads = [], [], []
    if type(data) is not dict:
        return dict(state="待核", hard=[], gaps=["record"], reads=[])
    for key, rule in PREFIX.items():
        x = data.get(key)
        if (type(x) is not type(rule) or (key == "command" and not _game_time(x))
                or (key in ("team", "cost") and x < 0)
                or (type(x) is str and x.strip().casefold() in ("", "unknown", "未知"))):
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
        if not _game_time(t):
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
    markers = (" unknown ", "UNKNOWN", "UnKnown", " 未知 ", "\t", None)
    names = ("build", "route", "observer", "root", "target")
    for key, marker in product(names, markers):
        data = {**expected, key: marker}
        assert prefix_detail(data, {}) == dict(state="待核", hard=[], gaps=[key], reads=[])
        assert data[key] == marker
        assert prefix_detail(dict(data, cost=1), {}) == dict(
            state="排除", hard=["cost"], gaps=[key], reads=[])
    for key, value in (("build", "g1"), ("build", " G1 "), ("route", " 外 ")):
        assert classify({**expected, key: value}, {"U":102000}) == ["排除", []]
    return dict(deletions=len(expected), restored=original, mixed=7+len(expected)-1,
                missing_markers=len(markers)*len(names))


def _regression():
    # 预置真值表。* 表示辛不适用，须看有没有另外一份己支撑全称。
    table = {
        (True, 1): (OK, OK), (True, -1): ("驳回", "*"), (True, None): ("未证", "未证"),
        (False, 1): ("*", "驳回"), (False, -1): ("*", "*"), (False, None): ("*", "未证"),
        (None, 1): ("未证", "未证"), (None, -1): ("未证", "*"), (None, None): ("未证", "未证"),
    }
    cases = 0
    for good, ((p, d), pair) in product(((), BRIDGE[:1]), table.items()):
        rows = good + (("辛", p, True, d),)
        answer = search(rows, [r[0] for r in rows])
        star = OK if good else "不适用"
        for name, wanted in zip(CLAIMS, pair):
            branch = answer["directions"][name]
            assert answer[name] == branch["verdict"] == (star if wanted == "*" else wanted)
            assert branch["complete"] == (wanted != "未证")
            assert branch["roots"]["辛"]["reads"] == (
                (["cond", "used", "delay"] if p else ["cond", "used"]) if name == "sufficient"
                else (["delay", "cond", "used"] if d == 1 else ["delay"]))
            cases += 1
    return cases


def _time_limits():
    """绝对事件时刻、相对终点差与无关计数各按本题原单位验证。"""
    u = 9223372036854775807
    bad = (-1, u+1, u+2, False, 1.0, None)
    for n in bad:
        assert prefix_detail(dict(PREFIX, command=n), {"U":102000}) == dict(
            state="待核", hard=[], gaps=["command"], reads=[])
        assert prefix_detail(PREFIX, {"U":n}) == dict(
            state="待核", hard=[], gaps=["receipt"], reads=["U"])
        assert prefix_detail(dict(PREFIX, command=n, open=False), {}) == dict(
            state="排除", hard=["open"], gaps=["command"], reads=[])
    for n in (0, 1, u-1, u):
        assert prefix_detail(dict(PREFIX, command=n), {}) == dict(
            state="排除", hard=["command"], gaps=[], reads=[])
        assert prefix_detail(PREFIX, {"U":n}) == dict(
            state="排除", hard=["receipt"], gaps=[], reads=["U"])
    assert prefix_detail(dict(PREFIX, cost=u+1), {})["hard"] == ["cost"]
    assert prefix_detail(dict(PREFIX, team=u+1), {})["gaps"] == ["allocation"]
    assert classify(PREFIX, {"U":102000}) == ["候选", ["U"]]

    def single(d):
        return search([("己", True, True, d)], ["己"])

    # 相对时差可能负。−2**63 虽能存成有符号整数，却不是上述两个时刻之差。
    for d in (-u-2, -u-1, u+1, False, 1.0):
        assert single(d) == {"state": "待核字段"}
    for d in (-u, -u+1, -1, 0, 1, u-1, u):
        r = single(d)
        assert r["sufficient"] == (OK if d > 0 else "驳回")
        assert r["necessary"] == (OK if d > 0 else "不适用")
    assert single(None)["gap"] == ["己"]
    return dict(clock_bad=len(bad), clock_outside=4, delay_bad=5, delay_valid=7)


def run():
    """复演原题、缺证、反例、空域、重发、争议、权限与更正。"""
    if not __debug__:
        raise RuntimeError("请保留课堂断言")
    domain = [row[0] for row in BRIDGE]
    base = search(BRIDGE, domain)
    assert base["yes"] == ["己"] and base["against_if"] == ["庚"]
    assert base["against_only_if"] == base["not_used"] == ["旁"] and base["other"] == ["辛"]
    assert base["sufficient"] == base["necessary"] == "驳回"
    assert search(BRIDGE[::-1] + BRIDGE[:1] + (("庚", True, True, None),), domain) == base
    assert search(BRIDGE, ["己", "辛"])["sufficient"] == OK
    assert search(BRIDGE[:1], domain)["gap"] == ["庚", "辛", "旁"]
    assert search(BRIDGE[:1], domain[:1], complete=False)["sufficient"] == "未证"
    assert search(BRIDGE, domain, complete=False)["necessary"] == "驳回"
    assert search([], [])["sufficient"] == "不适用"
    assert search([], [], complete=False)["necessary"] == "未证"
    assert search(None, None, authorized=False, scanned=False) == {"state": "拒绝"}
    assert search(None, None, scanned=False) == {"state": "未扫"}
    assert search([], ["甲", "甲"]) == {"state": "待核名册"}
    assert search([("己", 1, True, 1)], ["己"]) == {"state": "待核字段"}
    assert search(BRIDGE, domain) == base

    def probe(c, u, d):
        return search([("辛", c, u, d)], ["辛"])

    assert probe(None, False, 1)["necessary"] == "驳回"
    assert probe(None, True, 1)["necessary"] == "未证"
    assert probe(True, None, 1)["necessary"] == "未证"
    assert probe(True, False, 0)["dispute"] == ["辛"]
    assert probe(False, None, 1)["not_used"] == []
    parts = [("辛", True, True, None), ("辛", None, None, 1)]
    split = search(parts, ["辛"])
    assert split["sufficient"] == split["necessary"] == "未证" and split["gap"] == ["辛"]
    assert search(parts + [("辛", True, True, 1)], ["辛"])["necessary"] == OK
    conflict = search(BRIDGE + (("庚", True, True, 1000),), domain)
    assert conflict["dispute"] == ["庚"] and conflict["sufficient"] == "未证"
    assert conflict["necessary"] == "驳回" and conflict["against_only_if"] == ["旁"]

    # 两次仅改不适用方向的终点。该方向实际读取不变，另一方向重开。
    pair = ["己", "辛"]
    original = search(BRIDGE, pair)
    examples = []
    for c, d, stable in ((False, None, "sufficient"), (None, -2000, "necessary")):
        result = search([BRIDGE[0], ("辛", c, True, d)], pair)
        for name in CLAIMS:
            same = original["directions"][name] == result["directions"][name]
            assert same == (name == stable)
            assert result[name] == (OK if same else "未证")
        examples.append([result["sufficient"], result["necessary"]])
    assert search(BRIDGE, pair) == original
    flips = [search([BRIDGE[0], ("庚", True, True, d)], domain[:2])["sufficient"]
             for d in (None, -1, 0, 1)]
    assert flips == ["未证", "驳回", "驳回", OK]
    return dict(version=VERSION, checks=_regression(), changed=examples, flips=flips,
                prefix=prefix_test(), limits=_time_limits(),
                signatures={k: original["directions"][k]["signature"] for k in CLAIMS})


if __name__ == "__main__":
    print(_body(run()))
