"""只读核对交接表、静态报文、独立演算和指定的同版实录。"""
import csv
import hashlib
import itertools
import json
import os
import re
import runpy
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
assert __debug__, "请启用 Python 断言"
here = Path(__file__).resolve().parent
N = Path(os.environ.get("AOE13_INPUT", here)).resolve()
D = N.parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("重复字段")
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_keys)


def load(path):
    return parse(path.read_bytes())


def same_kind(left, right):
    """按本组闭合样例逐层检查字段、元素及类型。"""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (all(type(k) is str for k in left) and left.keys() == right.keys()
                and all(same_kind(left[k], right[k]) for k in left))
    if type(left) is list:
        return len(left) == len(right) and all(same_kind(a,b) for a,b in zip(left,right))
    return type(left) in (str, bool, int, float, type(None))


def same(left, right):
    return same_kind(left, right) and left == right


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(stage, name):
    # 仅用上游封存清单指定的静态输入
    version = "0001" if stage == 10 else "0002"
    key = f"outputs/design-pilot/kpx-01/{stage}/{version}/out/{name}"
    target = N.parents[2] / key
    assert digest(target) == load(D / f"proof/{stage}.json")["files"][key], key
    return target


def line(name, n):
    path = (N / name).resolve()
    assert D in path.parents and n >= 1
    return path.read_text(encoding="utf-8-sig").splitlines()[n-1]


def numbers(text):
    return list(map(int, re.findall(r"[−-]?\d+", text.replace("−", "-"))))


cases = rows(here / "13D1-qa-cases.csv")
acceptance = rows(N / "acceptance.csv")
contract = [r for r in acceptance if r["level"] == "契约"]
operations = {r["id"] for r in acceptance if r["level"] == "操作"}
assert len(operations) == 74 and len(acceptance) == 110
assert operations.isdisjoint(r["id"] for r in contract)
assert [r["验例"] for r in cases] == [r["id"] for r in contract]
assert len(set(r["id"] for r in contract)) == len(cases) == 36
for row in cases:
    assert list(row) == "验例 依据 输入与正验 反例与拒收 恢复 仍待实测".split()
    assert all(v and v.strip() for v in row.values()), row
    for anchor in row["依据"].split():
        path, n = anchor.rsplit("#", 1)
        assert line(path, int(n)).strip(), anchor
tests = {int(r["验例"][2:]): "".join(list(r.values())[2:]) for r in cases}
checked = set()


def verify(num, condition, *terms):
    assert num not in checked and condition, num
    assert all(str(term) in tests[num] for term in terms), (num, terms)
    checked.add(num)


state = load(N / "13A-state.json")
fixture = load(source(12, "fixture.json"))
case = load(D / "09-ai-review/09F-input.json")["case"]
claims = {r["claim"]: r["support"].split() for r in rows(D / "09-ai-review/09F-claims.csv")}
speed = fixture["rules"]["speed_u_per_s"]
travel = {k: (r["outer_u"] * 1000 + speed - 1) // speed for k, r in fixture["layouts"].items()}
verify(7, claims["F404.2"] == ["E06.b"] and travel["G1"] == case["travel_ms"]
       and travel["G2"] - travel["G1"] == 8000, "F404.2", "8000", "E06.b")

body = state["write"]["body"]
assert same(body, parse(line("13A2-S.md", 87)))
assert all(type(v) is int for v in (body["expect"], body["chapter"], body["target"]["revision"]))
slots = {body["folder"]: body["expect"] + 1}
slots["slot-2"] = 1
verify(9, slots["slot-1"] == 2 and body["target"]["kind"] == "Report", "ER06", "slot-2", "N30")


def access(person, seconds, link, grants, closed=()):
    return (person == "乙" and type(seconds) is int and 0 <= seconds < 180
            and all(type(g) is int for g in grants) and link not in closed
            and link in {"2a", "2b", "3a"} and int(link[0]) in grants)


verify(10, access("乙", 179, "2b", {2}, {"2a"})
       and not any(access(p, t, k, {2}, {"2a"}) for p, t, k in
                   [("乙", 180, "2b"), ("丙", 179, "2b"), ("乙", 179, "2a")])
       and [access("乙", 179, k, {3}) for k in ("2a", "2b", "3a")] == [False, False, True],
       "19:02:59", "19:03", "第 3 代")
copies = {"缓存", "临时包", "索引"}
pending = copies - {"缓存", "临时包"}
verify(11, pending == {"索引"} and len(copies - pending) == 2, "2/3", "3/3", "阻断")


def cut(current, step, signed_source, new_source, author, reviewer, complete=True, active=True):
    if (all(type(k) is int for k in (current, step, author, reviewer))
            and same(signed_source, new_source) and author != reviewer
            and complete is True and active is True):
        return step
    return current


assert cut(1, 2, "a", "a", 1, 2, False) == cut(1, 3, "a", "b", 1, 2) == 1
assert cut(1, 4, "b", "b", 1, 2) == 4 and cut(1, 4, "b", "b", 1, 1) == 1
verify(13, cut(8, 9, "a", "a", 1, 2, active=False) == 8, "N26", "N27", "保留 8")
def account(values):
    a, b, c, d = [int(re.search(k + r" (\d+)", values).group(1))
                  for k in ("预留", "实结", "释放", "冲正")]
    return a - b - c, b - d


assert account(tests[14].replace("冲正 2", "冲正 1")) == (0, 6)
assert account(tests[14].replace("释放 3", "释放 2")) == (1, 5)
positives, detected = numbers(tests[14].split("阳性")[1])[:2]
verify(14, account(tests[14]) == (0, 5)
       and F(positives-detected, positives) == F(1, 10), "2/20", "18/20", "3 未决")

def replay(key, data, allowed=True):
    # 本例只覆盖同一教甲空间、已有的两个槽和已登记的报告位置。
    if allowed is not True:
        return "UNAVAILABLE"
    if (type(key) is not str or not key.strip() or not same_kind(data, body)
            or data["purpose"] != body["purpose"] or data["folder"] not in slots
            or data["target"]["kind"] != "Report" or not data["target"]["id"].strip()
            or data["expect"] < 1
            or data["chapter"] not in range(1, 7) or data["target"]["revision"] < 1):
        return "INVALID"
    if key == state["write"]["key"]:
        return "receipt" if same(data, body) else "KEY_CONFLICT"
    return "STALE" if data["expect"] != slots[data["folder"]] else "new"


U = 2**63 - 1
registered = load(D / "11-knowledge/11A1.json")["request"]["budget"]
assert same(registered, [{"value": sum((20, 30, 10)), "unit": "ms"}, {"value": 0, "unit": "token"}])


def budget_items(items, used):
    # 仅改获权、同版、同号时限题的预算。先核两项结构和值域，再比对已受理内容。
    if type(used) is not bool or not same_kind(items, registered):
        return "INVALID"
    for item, unit in zip(items, ("ms", "token")):
        if item["unit"] != unit or not 0 <= item["value"] <= U:
            return "INVALID"
    if not same(items, registered):
        return "KEY_CONFLICT" if used else "INVALID"
    return "receipt" if used else "accept"


def budget(ms, used):
    return budget_items([dict(registered[0], value=ms), registered[1]], used)


ref = body["target"]
malformed = [None, [], dict(body, extra=True), dict(body, folder=""),
             dict(body, folder="slot-3"), dict(body, purpose="分享"), dict(body, chapter=7)]
malformed.extend({k: v for k, v in body.items() if k != missing} for missing in body)
bad_refs = [None, [], {}, dict(ref, extra=True), dict(ref, kind="Plan"), dict(ref, kind=""),
            dict(ref, id=""), dict(ref, id="  "), dict(ref, id=1)]
bad_refs.extend({k: v for k, v in ref.items() if k != missing} for missing in ref)
malformed.extend(dict(body, target=bad) for bad in bad_refs)
for bad_value in (True, False, 1.0, "1", None, 0, -1):
    malformed.extend((dict(body, expect=bad_value), dict(body, chapter=bad_value),
                      dict(body, target=dict(ref, revision=bad_value))))
for changed in malformed:
    for key in ("q", "q2"):
        assert replay(key, changed) == "INVALID"
        assert replay(key, changed, False) == "UNAVAILABLE"
for key in ("", " ", None, 1):
    assert replay(key, body) == "INVALID" and replay(key, body, False) == "UNAVAILABLE"
assert replay("q", body, 1) == "UNAVAILABLE"
assert replay("q", dict(reversed(list(body.items())))) == "receipt"
assert replay("q", dict(body, target=dict(reversed(list(ref.items()))))) == "receipt"
for changed in (dict(body, chapter=1), dict(body, chapter=6),
                dict(body, target=dict(ref, id="R2")), dict(body, target=dict(ref, revision=2))):
    assert replay("q", changed) == "KEY_CONFLICT"
    assert replay("q2", changed) == "STALE"
    assert replay("q", changed, False) == "UNAVAILABLE"
assert replay("q2", dict(body, expect=2)) == "new"
assert replay("q2", dict(body, folder="slot-2")) == "new"
assert budget(True, True) == budget(60, 1) == "INVALID"
assert [budget(60, used) for used in (False, True)] == ["accept", "receipt"]
for other_ms in (0, 1, 59, 61, U):
    assert [budget(other_ms, used) for used in (False, True)] == ["INVALID", "KEY_CONFLICT"]
for tokens in (1, U):
    changed = [registered[0], dict(registered[1], value=tokens)]
    assert [budget_items(changed, used) for used in (False, True)] == ["INVALID", "KEY_CONFLICT"]
for used in (False, True):
    for invalid in (-1, U+1, True, False, "0", 0.0, 60.0, None):
        assert budget(invalid, used) == "INVALID"
        assert budget_items([registered[0], dict(registered[1], value=invalid)], used) == "INVALID"
    for items in ([], None, registered[:1], registered[::-1], registered + registered,
                  [dict(registered[0], unit="s"), registered[1]],
                  [registered[0], dict(registered[1], extra=True)],
                  [registered[0], {"unit":"token"}]):
        assert budget_items(items, used) == "INVALID"
assert not access("乙", True, "2a", {2}) and not access("乙", 1, "2a", {2.0})
assert cut(1, 4, "b", "b", 1, 2, active=1) == 1
assert [replay("q", body), replay("q", dict(body, chapter=4)), replay("q2", body),
        replay("q", body, False)] == ["receipt", "KEY_CONFLICT", "STALE", "UNAVAILABLE"]
verify(16, [budget(ms, used) for ms, used in [(60, False), (61, False), (61, True), (None, False)]]
       == ["accept", "INVALID", "KEY_CONFLICT", "INVALID"], "61 ms", "2⁶³−1", "KEY_CONFLICT", "INVALID", "STALE")
ten = D / "10-cross-match"
pages = [b["data"]["matches"] for a, b in load(ten / "10A-wire.json")["base"] if a["op"] == "search"]
units = [x for page in pages for x in page]
verify(19, list(map(len, pages)) == [4, 4, 1] and sum(x["copies"] for x in units) == 10
       and len({x["match"] for x in units}) == 9, "十件九局", "坏行")
fields = {r["原子"]: numbers(r["原字段及游戏时界"]) for r in rows(N / "13B1-fields.csv")}
a3_start, stop, busy, blocked = fields["E03.a3"]
a4_start, a4_end, busy2 = fields["E03.a4"]
pause = fields["E02.reply"]
coverage_seconds = stop-a3_start + a4_end-a4_start
verify(22, 2*(pause[3]-pause[2]) == 60 and pause[3] < a3_start
       and (busy-a3_start + busy2-a4_start, coverage_seconds, coverage_seconds-(blocked-busy)) == (240, 300, 290),
       "240/300", "290", "60 人秒")

ready = max(case[k+"_ms"] for k in ("goal", "route_known", "route_ready", "delivered", "release"))
latest = case["deadline_ms"] - travel["G1"]
questions = "".join(line("13B1.md", i) for i in range(107, 114))
window = set(range(ready, latest+1))


def ferry_adoption(scan, starts):
    if window & starts:
        return [1, 1]
    return [0, int(window <= scan)]


assert ferry_adoption(window, {case["started_ms"]}) == [0,1]
assert ferry_adoption(set(), set()) == [0,0]
assert ferry_adoption(window-{latest}, {latest}) == [1,1]
verify(31, len(window) == 6001 and ferry_adoption(window-{latest}, {case["started_ms"]}) == [0,0] and
       re.findall(r"(?<!\d)(0[1-9]|1[0-4]) ", questions) == [f"{i:02d}" for i in range(1, 15)],
       "0/1", "0/0", "十四问")
early = case["started_ms"] - case["delivered_ms"]
verify(32, [(early-p)*len(case["actors"])//1000 for p in [0, 5000]] == [112, 92]
       and "E06.d" in claims["F416.2"] and "E06.d" not in claims["F404.2"], "112", "92", "F416.2")

def last_block(valid):
    return next(i-1 for i in itertools.count(1) if i not in valid)


verify(33, [last_block(x) for x in ({1, 3}, {1, 2, 3})] == [1, 3] and
       state["A"]["at"] == case["arrived_ms"] and state["A"]["coordinate"] == "渡口教学图@1",
       "1582000", "不插帧")
verify(43, ready+1 > 1512000 and ready+1 <= 1512001 < ready+2, "正整数", "必迟", "待核")

# 只读授权的七窗样例。三个指标各保留实际分母成员。
research = load(ten / "research.json")["cases"]


by_source = {s: r["key"] for s,r in load(ten / "10A-data.json")["task_windows"].items()}


def inputs(key):
    data = deepcopy(research[key]["response"]["data"]["rows"])
    result = {r["source"]: r for r in data}
    assert len(data) == len(result)
    for s,r in result.items():
        original = by_source[s]
        assert same([r[k] for k in ("match","actor","slot","source","window")], original)
        assert all(type(r[k]) is int for k in ("slot","window","goal_ms","receipt_ms","free_ms",
                                                "ready_ms","deadline_ms","travel_ms"))
        assert all(r[k] is None or type(r[k]) is int for k in ("start_ms","arrival_ms"))
    return result


def score(data):
    use, result, groups = {}, {}, {}
    for k, r in data.items():
        lower = max(r[s+"_ms"] for s in ("receipt", "goal", "free"))
        groups.setdefault(r["match"], []).append(k)
        upper = r["deadline_ms"] - r["travel_ms"]
        if lower > upper:
            continue
        if r["arrival_ms"] is not None:
            result[k] = r["arrival_ms"] <= r["deadline_ms"]
        if r["start_ms"] is None:
            continue
        if lower <= r["start_ms"] <= upper and r["route"] == "outer":
            use[k] = True
        elif r["scan"] == "full" and (r["start_ms"] > upper or r["route"] == "short"):
            use[k] = False
    shown = {}
    for match, members in groups.items():
        if any(use.get(k) for k in members):
            shown[match] = True
        elif all(k in use for k in members):
            shown[match] = False
    rates = [[sum(d.values()), len(d)] for d in (use, shown, result)]
    both = set(use) & set(result)
    arms = [[result[k] for k in both if use[k] == yes] for yes in [True, False]]
    diff = F(sum(arms[0]), len(arms[0])) - F(sum(arms[1]), len(arms[1])) if all(arms) else None
    return rates, diff, "".join(sorted(result))


base = inputs("baseline")
assert set(base) == set("abcdefg") and score(base)[0] == [[4, 6], [3, 5], [3, 6]]


def eligibility(extra):
    if type(extra) is not int or not 0 <= extra <= U:
        return "invalid"
    cost = base["a"]["travel_ms"] + extra
    return None if cost > U else ready <= case["deadline_ms"] - cost


assert eligibility(0) is True and eligibility(U) is None
assert all(eligibility(v) == "invalid" for v in (-1, U+1, True, False, "0", 0.0, None))
verify(47, [eligibility(v) for v in [U-42000, U-41999, U+1]] == [False, None, "invalid"]
       and score({k: r for k, r in base.items() if k != "a"})[0] == [[4, 5], [3, 4], [3, 5]],
       "U−41999", "资格未定", "3/5")

for key in ("baseline", "late", "omit5", "gap"):
    rates, delta, _ = score(inputs(key))
    packet = research[key]["response"]["data"]["score"]
    assert same(rates, [packet[n] for n in ("adoption", "appearance", "arrival")])
    assert all(type(v) is int for v in packet["delta"]) and delta == F(*packet["delta"])
assert re.findall(r"(?<![a-g])[a-g]{5,6}(?![a-g])", tests[52]) == [
    score(inputs(k))[2] for k in ("late", "omit5", "gap")]
verify(52, [score(inputs(key))[1:] for key in ("late", "omit5", "gap")] ==
       [(F(-1,3), "bcdfg"), (F(2,3), "abcdg"), (F(-1,3), "abcdfg")], "bcdfg", "abcdg", "abcdfg")
masked = dict(base, c=dict(base["c"], start_ms=None))
verify(53, score(masked)[0] == [[3, 5], [3, 5], [3, 6]] and
       [score(dict(base, c=dict(base["c"], start_ms=t)))[0][0]
        for t in (1758000, 1758001)] == [[4, 6], [3, 6]], "1758001", "3/5")


def narrowed(extra):
    kept = {k: r for k, r in base.items() if r["deadline_ms"]-r["travel_ms"]-r["ready_ms"] >= extra}
    names = "".join(sorted(kept))
    # 旧窗完整否定可限制到子窗，旧窗肯定不能证明新窗肯定。
    old = [r["adopt"] for r in kept.values()]
    full = {k: dict(r, travel_ms=r["travel_ms"]+extra) for k, r in kept.items()}
    return names, old.count("yes"), old.count("no"), score(full)[0][0]


verify(54, narrowed(6001) == ("bdef", 3, 1, [1, 4]) and narrowed(7001)[:3] == ("bde", 3, 0),
       "0/1", "3/3", "无分母", "1/4")
terrain = rows(source(10, "cross.csv"))
assert {r["match"] for r in terrain} == {f"C{i:03d}" for i in range(1, 201)} and len(terrain) == 200
terrain_comparison = []
for arm in "XY":
    samples = [[int(r["on_time"]) for r in terrain if r["arm"] == arm and r["terrain"] == t]
               for t in ("open", "closed")]
    pooled = sum(samples, [])
    terrain_comparison.append((sum(pooled), sum(F(sum(z), len(z)) for z in samples)*50))
verify(55, terrain_comparison == [(44, 60), (66, 50)], "44%", "66%", "60%", "50%")

early_set = load(ten / "10C.json")
reg = early_set["registration"]
pair = early_set["rows"][:2]
assert [z["match"] for z in pair] == ["EY-01", "EY-02"]
assert [z["c2"]["result"] for z in pair] == ["delivered", "intercepted"]
assert all(z["c1"]["whole"] is True and z["c1"]["outer"] is True for z in pair)


def mean_gap(u, v):
    assert len(u) == len(v) == 4
    return sum(abs(x-y) for x,y in zip(u,v)) / F(len(u))


def aligned(xy):
    x,y,w,h,*view = xy
    return (1-F(x,w) if view == ["W"] else F(x,w), F(y,h))


def spatial(points):
    # 两个隔离样例在两轴的绝对差相同，欧氏距离除以根号二即单轴差。
    u, v = map(aligned, points)
    horizontal, vertical = (abs(a-b) for a,b in zip(u,v))
    assert horizontal == vertical
    return horizontal


def weighted(weights, gaps):
    assert len(weights) == len(gaps) == 4
    return sum(F(w)*d for w,d in zip(weights,gaps))


starts = [z["c1"]["start"][0] for z in pair]
ends = [z["c2"]["at"] for z in pair]
assert same(starts, [12000,13000]) and same(ends, [35000,30000])
assert same(reg["samples"], [11000,14000,17000,20000])
phase = F(abs(starts[0]-starts[1]), reg["cuts"][1]-reg["cuts"][0])
space = spatial(z["c1"]["xy"] for z in pair)


def movement(curves):
    return weighted(reg["weights"], (0,phase,space,mean_gap(*curves)))


def execution(stops):
    return [[int(begin <= t < stop) for t in reg["samples"]] for begin,stop in zip(starts, stops)]


# 选择前缀不得读终态。另算原终态和只改乙截停时刻的执行段作负例。
cumulative = [[int(begin <= t) for t in reg["samples"]] for begin in starts]
assert cumulative == execution(ends) == [[0,1,1,1]]*2
truncated = execution([ends[0],13500])
assert truncated[1] == [0]*4
assert movement(cumulative) == movement(execution(ends)) == F(1,25)
assert movement(truncated) == F(19,100) > F(reg["tau"])

# 驻入题按每个读点取现时同席、同类、在场的代次，不借用上面的固定四骑。
scenario = load(source(10, "scenarios.json"))
near = scenario["near"]
frames = scenario["garrison"]
assert len(frames) == 4
u,v = near["orders"]
assert len(u) == len(v) == 4 and sum(x != y for x,y in zip(u,v)) == 1
# 等长且恰一处替换，此题最小编辑距离为 1。
p1,p2 = [F(*p) for p in near["phases"]]
fixed = (F(1,len(u)),abs(p1-p2),spatial(near["xy"]))


def ratio(eligible, inside):
    if not eligible or inside is None:
        return None
    people = set(eligible)
    return F(len(people.intersection(inside)),len(people))


def garrison(frame2):
    windows = [frames[0], frame2, *frame2.get("following", frames[2:])]
    values = [ratio(r["eligible"],r["inside"]) for r in windows]
    if None in values:
        return values, None
    diff = mean_gap(values, list(map(F,near["other"])))
    return values, weighted(near["weights"], (*fixed,diff))


def second(events, inside):
    # 只改变 b 的归属或生灭。换出期间该对象不属于甲席。
    generation, owner = 1, "甲"
    for event in events:
        if event == "销毁":
            assert owner is not None
            owner = None
        elif event == "重建":
            assert owner is None
            generation += 1
            owner = "甲"
        else:
            assert event in ("甲","乙") and owner is not None and event != owner
            owner = event
    # 变更发生在第一、二点之间。以第二点确定的归属和代次更新全部后续名册。
    def project(frame):
        persons = set(frame["eligible"]) - {"b1"}
        if owner == "甲":
            persons.add(f"b{generation}")
        return dict(eligible=persons, inside=list(frame["inside"]))

    return dict(project(frames[1]), inside=None if inside is None else list(inside),
                following=[project(r) for r in frames[2:]])


inside = frames[1]["inside"]
original = garrison(frames[1])
assert original == ([F(1,4),F(2,4),F(2,5),F(0)], F(near["tau"]))
assert garrison(second(["乙","甲"], inside)) == original
transferred = second(["乙"],inside)
assert [len(r["eligible"]) for r in [transferred,*transferred["following"]]] == [3,4,3]
assert garrison(transferred) == ([F(1,4),F(1,3),F(2,4),F(0,3)],F(29,150))
assert garrison(second(["乙","甲"],None))[1] is None
rebuilt = second(["销毁","重建"], inside)
assert garrison(rebuilt)[0][1] == F(1,4)
assert garrison(rebuilt)[1] == F(77,400) > F(near["tau"])
assert garrison(dict(rebuilt, inside=["a1","b2"])) == original
assert all(garrison(dict(frames[1], eligible=missing))[1] is None for missing in ([],None))

# 独立命名发布题。已核同版同域，只保留本例用于配对的题和锚点。
published = [("p1","A",100), ("p2","B",110), ("p3","A",100),
             ("p4","C",115), ("p5","D",117)]
confirmed = {("A",100), ("B",110)}
pending_ref = {("D",117)}


def publication(entries, pending, positive):
    by_id = {}
    for key, question, anchor in entries:
        value = (question,anchor)
        if type(anchor) is not int or by_id.setdefault(key, value) != value:
            return None
    if not by_id:
        return None
    matched, duplicate, other, unresolved = set(),0,0,0
    for key in sorted(by_id):
        name = by_id[key]
        if name in pending:
            unresolved += 1
        elif name not in positive:
            other += 1
        elif name in matched:
            duplicate += 1
        else:
            matched.add(name)
    n = len(by_id)
    assert n == len(matched)+duplicate+other+unresolved
    return len(matched),duplicate,other,unresolved,n,n-unresolved


total = publication(published, pending_ref, confirmed)
assert total == (2,1,1,1,5,4)
assert publication(published[:4],pending_ref,confirmed) == (2,1,1,0,4,4)
assert publication(published+[published[-1]],pending_ref,confirmed) == total
assert publication(published+[("p5","C",117)],pending_ref,confirmed) is None
assert publication([],pending_ref,confirmed) is None
assert publication(published,set(),confirmed | pending_ref) == (3,1,1,0,5,5)
assert publication(published,set(),confirmed) == (2,1,2,0,5,5)
assert publication(published[-1:],pending_ref,confirmed) == (0,0,0,1,1,0)

# 另验 Audit-1 全五窗，不能将抽样权重或待核剔除规则移到发布题。
audit = early_set["audit"]
audit_pi = {"W1": F(1,2), "W2": F(1,4), "W3": F(1,2), "W4": F(1), "W5": F(1,4)}
assert [w["id"] for w in audit] == list(audit_pi)


def registered_pi(name, text):
    if type(text) is not str or not re.fullmatch(r"[1-9][0-9]*(/[1-9][0-9]*)?", text):
        return None
    value = F(text)
    return value if value == audit_pi.get(name) else None


assert registered_pi("W1", "2/4") == F(1,2)
assert registered_pi("W4", "1/1") == 1
assert all(registered_pi("W4", x) is None for x in (True, 1, " 1", "01", "0", "1/0", "2/1", "1/2"))
weighted_counts = [F(0)]*3
for w in audit:
    # 参考未判仍要先验该窗是否在原登记内，概率和类型也不能跳过。
    probability = registered_pi(w["id"], w["pi"])
    assert probability is not None
    if w["ref"] is None:
        assert w["id"] == "W4" and len(w["pred"]) == 1
        continue
    match_edges = [(a,b,abs(t-s)) for a,q,t in w["ref"] for b,r,s in w["pred"]
             if q == r and abs(t-s) <= 1]
    options = [pairs for size in range(len(match_edges)+1) for pairs in itertools.combinations(match_edges,size)
               if len({a for a,b,c in pairs}) == len({b for a,b,c in pairs}) == size]
    best = min(options,key=lambda pairs:(-len(pairs),sum(d for a,b,d in pairs),sorted(pairs)))
    n = len(best)
    if w["id"] == "W1":
        assert {(a,b) for a,b,d in best} == {("a","j"),("b","i")}
    for i,count in enumerate([n,len(w["ref"])-n,len(w["pred"])-n]):
        weighted_counts[i] += count / probability
assert weighted_counts == [4,8,4]
assert re.search(r"EY-02 在 30000 ms 被截.*?距离均 1/25", tests[56])
assert re.search(r"仅改乙在 13500 ms 被截.*?误用执行段 0000 才得 19/100", tests[56])
assert f"唯一真命中率 {total[0]}/{total[4]}、重复率 {total[1]}/{total[4]}" in tests[56]
assert f"可判子集 {total[0]}/{total[5]} 与 {total[1]}/{total[5]}" in tests[56]
verify(56, F(reg["tau"]) == original[1], "29/150", "30000", "13500", "1/25", "19/100", "不命名",
       "换主", "9/50", "77/400", "2/5", "1/5", "2/4", "1/4")

new, old = line("13B3-method.md", 76).split("新线四期增量 ")[1].split("|")[0].split("，原线 ")
diff = list(itertools.accumulate(x-y for x,y in zip(numbers(new), numbers(old))))
first = next(i for i,v in enumerate(diff) if v >= 0)
held = next(i for i in range(len(diff)) if min(diff[i:]) >= 0)
bounce = next(i for i,v in enumerate(diff) if v >= 0 and any(x < 0 for x in diff[:i]))
verify(62, (first,held,bounce) == (0,3,3) and 29999 < held*10000 <= 30000,
       "29999", "30000", "亏后回正")
gross = numbers(line("13B3-method.md", 132).split("才能画 ")[1].split("。")[0])
marginal = [y-x for x,y in zip(gross, gross[1:])]
verify(64, marginal == [25, -5] and [(x>0 and floor>=0) for x in marginal for floor in (0,-1)]
       == [True, False, False, False], "−5", "−1")
maps = load(source(12, "vectors.json"))["map"]
observed = maps["distances"]
full = [d for d in observed.values() if None not in d]
seats = [v for d in observed.values() for v in d if v is not None]
verify(67, sum(F(sum(type(v) == int for v in d), len(d)) for d in full)/len(full) == F(3,4)
       and (sum(type(v) == int for v in seats), len(seats)) == (4,5)
       and maps["seeds"]["s4"] == maps["seeds"]["s1"], "75%", "4/5")

work, worker, building = re.findall(r"\[(\d+),(\d+)\)", line("13B2.md",85))
covered = lambda span: int(span[0]) <= int(work[0]) and int(span[1]) >= int(work[1])
verify(68, all(map(covered,[worker,building,(1000,1500)])) and not covered((1000,1499)), "1499", "1500")
ctx = load(D / "12-wiki-data/resume.json")["request"]["query"]["context"]
job = ctx["state"]
assert all(type(v) is int for v in (job["running"]["generation"],job["running"]["slot"],
           job["running"]["technology"]["revision"],ctx["at_ms"],job["deadline_ms"]))
finish = lambda p, slots: ctx["at_ms"] + 12000 - p + (30000 if slots == 2 else 50000)
assert [finish(p, 2)-job["deadline_ms"] for p in (1999,2000)] == [1,0]
assert job["running"]["paid"]["food"] == 40 and job["food"] - 49 == 1
verify(71, [finish(p, s) for s in (2,1) for p in (ctx["at_ms"],0)] == [42000,47000,62000,67000],
       "45001", "45000", "缺 1")
ports = {r["request"]["request"]:r for r in load(source(12,"ports.json"))}
def facts(code):
    return deepcopy(ports[code]["expect"]["data"]["facts"])


assert all(same(r["revision"],1) for r in facts("s1")["candidates"])
assert [r["id"] for r in facts("s1")["candidates"]] == ["t1", "u2"]
assert same(facts("s2")["candidates"], [r for r in facts("s1")["candidates"]
                                    if r["kind"] == ports["s2"]["request"]["query"]["type"]])
changes = facts("d7")["changes"]
verify(74, ports["d7"]["request"]["query"]["focus"] is None and len(changes) == 3
       and not any(x["id"] == "b2" for r in changes for x in r["right"]), "b2", "invalid_request")
party = fixture["rules"]["party"]
verify(75, [(p != party, v is None) for p,v in ((3,None),(3,speed),(4,None),(4,speed))]
       == [(True,True),(True,False),(False,True),(False,False)], "84", "42000")
activation = {r["地址"] for r in rows(D / "11-knowledge/11C1-activation.csv")}
p, x = [{a for a in activation if a.startswith(prefix)} for prefix in "PX"]
assert [(len(a),len({k.split(".")[0] for k in a})) for a in (p,x)] == [(99,19),(83,24)]
dependency_ports = rows(source(11,"dependencies.csv"))
bindings = {(r["端口"], r["输入"]) for f in (D/"11-knowledge").glob("11C3-X*.csv") for r in rows(f)}
assert bindings == {(r["消费节点"]+"."+r["序"],r["输入"]) for r in dependency_ports}
verify(78, len(bindings) == 252 and p - {b for a,b in bindings} == {"P08.0"} and
       sum(r["来源"] == "原" for r in dependency_ports) == 230, "252", "P08.0", "230")

lesson = load(D / "12-wiki-data/transfer.json")
roster = {(room,pupil) for room,pupils in lesson["rooms"].items() for pupil in pupils}
signed = {(room,pupil):ans for school,room,pupil,test,rev,status,ans in lesson["assignments"]
          if school == "乙校" and same([test,rev,status], ["c-17",1,"locked"])}
assert all(type(r[4]) is int for r in lesson["assignments"])
assert all(type(r[2]) is int for r in lesson["answers"])
assert roster - signed.keys() == {("R1","乙")}
receipt = lambda n: parse(line("13B3-class.md", n))
assert all(type(receipt(154)[k]) is int for k in ("confirmations","required","locked_rooms"))
assert receipt(154)["confirmations"] == len(signed) and receipt(154)["required"] == len(roster)
assert re.findall(r"\d/\d", tests[84])[:4] == [
    f"{len(signed)}/{len(roster)}", f"{receipt(154)['locked_rooms']}/{len(lesson['rooms'])}", "3/3", "2/2"]
signed["R1","乙"] = receipt(156)["confirmed"]
verify(84, signed.keys() == roster and len(set(signed.values())) == len(lesson["answers"]) == 2
       and receipt(158)["decision"] == receipt(160)["decision"], "2/3", "3/3", "2/2")
seen = {name: set().union(*(lesson["seen"][a] for a in aliases))
        for name,aliases in lesson["aliases"].items()}
day = 86400000
verify(85, {k for k, items in seen.items() if "FG-01" in items} == {"甲"}
       and [7*day <= t <= 14*day for t in (day,7*day,14*day,14*day+1)] == [False,True,True,False],
       "同系列", "14 天", "1 ms")
votes = dict([("评一",True), ("评二",False), ("评一",True)])
assert len(votes) == 2 and len(set(votes.values())) == 2
verify(86, [F(1+tie,2) for tie in (False,True)] == [F(1,2),F(1)],
       "1/1", "1/2", "2/2", "第三人")
pool, common, a, b = numbers(line("13B4.md",149).split("期初")[1])[:4]
verify(89, [pool-common-v for v in (a,0,b)] == [50,70,60], "余 50", "70", "60", "两支都停")
payment, fee, received, extra, reserve = numbers(line("13B4-team.md",44).split("取 P=")[1])[:5]
left, right = -payment-reserve, received+extra-reserve
verify(92, payment-fee-received == 0 and (left,right,left+right) == (-10,16,6)
       and -10 <= left < -8 and left+right < 7, "−10", "+16", "+6", "待核")

matrix = [line("13B4-team.md", n).strip("|").split("|") for n in range(140,144)]
assert all(len(r) == 5 and r[0].startswith(f"{i} 对 {i}") for i,r in enumerate(matrix,1))
assert "跳过 B03" in matrix[0][0] and "戊替丁" in matrix[3][3]
corners = [60*int(m)+int(s) for m,s in re.findall(r"(\d+):(\d+)", line("13B4-team.md",145))[:4]]
x1,x2,y1,y2 = corners
verify(95, len({s for r in matrix for s in r[1:] if s}) == 16
       and [min(x2,y2)-max(x1,y1+late) for late in (0,1,2)] == [5,4,3], "16 格", "余 3")
hits = {}
for n in (83,84,85):
    entry = line("13B4-series.md", n)
    for match in re.findall(r"v\d", entry.split("|")[1]):
        hits[match] = None if "资格未知" in entry else match+" 另一侧" not in entry
known = {k for k,v in hits.items() if v is not None}
yes = {k for k in known if hits[k]}
verify(96, len(hits) == 7 and known-yes == {"v3"} and len(yes) == 3
       and F(len(yes-{"v1"}),len(known-{"v1"})) == F(2,3), "3/4", "2/3", "v3")

tree = rows(N / "ownership.csv")
p3 = rows(N / "ownership-p3.csv")
points = {r["点编号"] for r in p3}
assert len({r["点编号"] for r in tree}) == len(tree) == 816
entities = {r["实体ID"] for r in rows(N / "ownership-entities.csv")}
primary_ids = {r["主对象ID"] for r in tree}
context_ids = {k for r in tree for k in r["关联上下文ID"].split()}
assert len(entities) == 110 and len(primary_ids) == 98 and primary_ids < entities
assert entities - primary_ids == set("01 03 04 16 53 54 55 60 ER01 N02 N11 N14".split()) <= context_ids
for r in p3:
    assert tree[int(r["总表行"])-2]["点编号"] == r["点编号"]
edges = {(r["功能"], r["技术"]) for r in rows(N / "ownership-edges.csv")}
within = {e for e in edges if set(e) <= points}
touching = {e for e in edges if set(e) & points}
assert (len(edges),len(within),len(touching-within)) == (905,95,52)
assert {"F58.02","F51.02","F66.03"} <= points

# AC061 操作旁证。调用本包 10 的列投影、完整观察校验和单局前缀，禁止借前缀读工作轨。
ec_native = runpy.run_path(str(ten / "research.py"))
ec_errors = (KeyError, ValueError, IndexError, TypeError, OverflowError)


def inspect_ec(doc, allowed=True, *, prefix=None):
    if allowed is not True:
        return 403
    try:
        if prefix is not None:
            return deepcopy(ec_native["qualify_prefix"](doc, prefix))
        # verified_economy 在任何跨局汇总前对全六局执行 economics.one 的工作轨校验。
        return ec_native["verified_economy"](doc)[0]
    except OSError:
        return 403
    except ec_errors:
        return 409


# 先验完整观察，再另算原件和 ER2 试案的表格，试案不写回。
economy = load(D / "09-ai-review/economy.json")
verified = inspect_ec(economy)
assert isinstance(verified, dict) and verified["rule"] == "ER1"
assert [economy[k] for k in ("build","fact","rules")] == ["EC1","EF1","ER1"]
plan = economy["plan"]
begin, deadline = plan["decision"], plan["deadline"]
last = deadline - plan["train_ms"] - plan["build_ms"]
assert (begin,last,deadline) == (100000,110000,145000) and last == plan["latest_start"]
members = {}
snapshot = []
comparison = []
for i, row in enumerate(economy["rows"],1):
    game = row["game"]
    assert game == f"EC-{i:02d}"
    balance = plan["wood"] - plan["held"] - plan["price"]
    balance += plan["deposit"] if row["deposit_ms"] < begin else 0
    unknown = row["deposit_ms"] == begin
    amount = f"{balance:+d}".replace("-", "−")
    if unknown:
        amount += f" 或 {balance+plan['deposit']:+d}"
    combine = max if row["slots"] == 2 else sum
    durations = plan["research_ms"]
    base_ms, new_ms = [begin + max(combine(pair), plan["build_ms"]) + plan["train_ms"]
                       for pair in (durations,[durations[0],36000])]
    status = ("时间否决" if base_ms > deadline else "同刻缺序" if unknown
              else "资金不足" if balance < 0 else "合格")
    if status == "合格":
        members[game] = row
    timestamps = [str(row[k]) if row[k] is not None else "未证" for k in ("start","delivered")]
    snapshot.append([game, amount, str(base_ms), status, *timestamps])
    assert new_ms > deadline
    comparison.append(snapshot[-1] + [f"{new_ms} · 时间否决"])
assert len(snapshot) == 6 and list(members) == ["EC-01","EC-05","EC-06"]
six = members["EC-06"]
assert same([six["start"],six["work_closed"],six["delivered"]],[111000,True,146000])


def rescore(start, closed, allowed=True, *, doc=None):
    """只替换 06 的实启和扫描标志。任一局冲突，整题拒绝，不给部分率。"""
    if allowed is not True:
        return 403
    source_doc = economy if doc is None else doc
    try:
        if type(source_doc["rows"]) is not list:
            return 409
        altered = [dict(row, start=start, work_closed=closed) if row["game"] == "EC-06" else row
                   for row in source_doc["rows"]]
        result = inspect_ec(dict(source_doc, rows=altered), allowed)
    except OSError:
        return 403
    except ec_errors:
        return 409
    if type(result) is int:
        return result

    admitted = {row["match"] for row in result["rows"] if row["eligible"] is True}
    votes, on_time = [], []
    label = "不适用"
    for row in altered:
        if row["game"] not in admitted:
            continue
        point, done = row["start"], row["delivered"]
        if point is not None and begin <= point <= last:
            verdict = "及时"
        elif not row["work_closed"]:
            verdict = "未知"
        else:
            verdict = "未采用" if point is None else "超窗"
        if row["game"] == "EC-06":
            label = verdict
        if verdict != "未知":
            votes.append(verdict == "及时")
        if done is not None:
            on_time.append(done <= deadline)
    counts = [(sum(group),len(group)) for group in (votes,on_time)]
    for k, pair in zip(("adoption","arrival"), counts):
        assert same(list(pair), result["score"][k])
    return label, *counts


def adoption(start, closed, allowed=True, *, doc=None):
    result = rescore(start, closed, allowed, doc=doc)
    return result if type(result) is int else result[0]


for start in (100000,110000,110001,111000,None):
    for closed in (False,True):
        if start in (100000,110000):
            wanted = ("及时",(2,2))
        elif closed:
            wanted = ("未采用" if start is None else "超窗",(1,2))
        else:
            wanted = ("未知",(1,1))
        assert rescore(start,closed) == (*wanted,(2,3))

# R4。场景与时点不能填实到地点，直接拆开核 C1 的计划与 C3 的到场证明。
vectors = {r["id"]:r for r in load(D / "09-ai-review/09C-vectors.json")["responses"]}
mission = vectors["C1"]["cells"]["plan"]
proof_key, = vectors["C3"]["cells"]["arrival"]
arrival = vectors["C3"]["proofs"][proof_key]
assert proof_key == "proof-arrival" and same(arrival, dict(
    kind="arrival", target="G/inside", task_root="FG-01/A/1", units=["a9","a10","a11","a12"],
    locator="E08/arrival",at_ms=1582000))
c2_motion = vectors["C2"]["cells"]
assert same([c2_motion[k] for k in ("order","accept","start")],
            [case[k] for k in ("ordered_ms","accepted_ms","started_ms")])
assert same(c2_motion["move"],dict(start_route="S",whole_start=True,
                                  units=arrival["units"],task_root=arrival["task_root"]))
assert mission["target"] == arrival["target"] and mission["inclusive"] is mission["team"] is True
assert type(mission["arrive_by_ms"]) is int and mission["arrive_by_ms"] == case["deadline_ms"]
assert same(state["A"]["selection"], [k+"@1" for k in arrival["units"]])
assert state["A"]["field"] == "arrived" and state["A"]["scene"] == "渡口"
assert arrival["at_ms"] == state["A"]["at"]
breach = load(D / "09-ai-review/bridge.json")["after"]["breach_ms"]
assert breach == case["breach_ms"]
assert [arrival["at_ms"]-t for t in (mission["arrive_by_ms"],breach,case["started_ms"])] == [22000,12000,42000]
assert "26:22 实到东门内侧" in line("../11-knowledge/11D1.md",5)
assert case["delivered_ms"] - case["seen_ms"] == 2000 and latest-ready == 6000

# AC101、AC105 和 AC002。按同份实录的连续位置推演，mark 不增比较数。
def check_returns(data, initial_width, details):
    start = [initial_width, 844 if initial_width == 390 else 900]
    portrait, landscape, low = [390,844], [844,390], [320,180]
    # 同一底页和字号内先激活知识，再切报告。两种 B01 分开，题三另核揭晓。
    targets = {
        "knowledge": ("外路启动窗口","继续读外路启动窗口","#K01",["外路启动窗口","25:18"],2),
        "report": ("双汊渡口 · 第 03 章","续读报告","#M06",["F303","6 秒"],2),
        "plan": ("来访队 · 首图阿拉伯","重开赛前计划","#B01",["P@1","SER-3@1","SET@1"],4),
        "branch": ("渡口回援 · 预置分支","重开渡口分支","#B01",["预置版 1","25:22","西坡 2 倍"],1),
        "exercise": ("双线任务 · 题三","继续复习","#K04",["题三 · 已见，只复习","149 秒"],2),
    }
    button = lambda key: ["BUTTON","","svContinue",targets[key][1]]
    access = ["BUTTON","","access","资料范围与设置"]
    note = ["INPUT","svNote",None,""]
    lost = ["H1","",None,"当前内容不可用"]
    wiki = ["#W01","G2","斥候",True]
    match = ["#M04","E08.start","W","a11",1,"post"]
    at = dict(owner=233,common=794,shell=568)
    records = set()

    def take(label, view, route, value=None, focus=None, ac=101, mark=False):
        n = at[role]
        at[role] += 1
        item = data[role][n-1]
        assert [item["id"],item["label"],item["route"]] == [f"AC{ac:03d}",label,route], (role,n,label)
        assert same(item["viewport"],view), (role,n,"视口")
        if focus:
            assert same(item["focus"],focus), (role,n,"焦点")
            if focus[2] == "svContinue" or focus[0] == "SUMMARY":
                assert item["heading"] == "我的学院"
        if mark:
            assert item["kind"] == "mark"
            return item.get("actual")
        assert item["kind"] == "check" and same(item["actual"],value) and same(item["expected"],value), (role,n,value)
        records.add((role,initial_width,n))

    def numeric(values):
        return all(type(v) in (int,float) and float("-inf") < v < float("inf") for v in values)

    def geometry(view, area, row_box, lines, control):
        # 按原小数核四边。可容整行时不得只查字框，不能容时仍逐行检查。
        x,y,right,end = area
        a,b,c,d = row_box
        left,top,r,bottom = control
        assert numeric(area + row_box + control)
        assert 0 <= x < right <= view[0] and 0 <= y < end <= view[1]
        assert x <= a < c <= right and b < d
        full = d-b <= end-y
        assert not full or y <= b < d <= end
        assert r-left >= 44 and bottom-top >= 44
        assert x <= left-4 and r+4 <= right and y <= top-4 and bottom+4 <= end
        assert a <= left and r <= c and b <= top and bottom <= d
        assert lines
        last = max(y,b)
        for line_box in lines:
            u,v,w,z = line_box
            assert numeric(line_box) and a <= u < w <= c and last <= v < z <= top-4
            last = z
        return full

    role = "owner"
    view = start
    positions = []
    for key in list(targets)[:4]:
        for stage_name in ("初次返回","844","390"):
            if stage_name == "844":
                view = landscape
            elif stage_name == "390":
                view = portrait
            facts_at_return = [key] + [True]*7 + ["17.5px",""]
            take(f"R7 横竖屏大字 {key} {stage_name}",view,"#W01",[key,view,facts_at_return],button(key))
            positions.append((key,view))
    take("R7 横竖屏大字 保留底页",portrait,"#W01",wiki,access)
    raw = take("R7 本人四行十二次排版边界原数",portrait,"#W01",focus=access,mark=True)
    assert len(raw) == len(positions)
    for (key,view),(recorded,size,limits) in zip(positions,raw):
        assert key == recorded and same(size,view)
        y,end,*ink,ring_top,ring_end,height = limits
        assert numeric([y,end,ring_top,ring_end,height]) and ink
        assert 0 <= y <= ring_top < ring_end <= end <= view[1] and ring_end-ring_top >= 52
        last = y
        for line_box in ink:
            lo,hi = line_box
            assert numeric(line_box) and last <= lo < hi <= ring_top
            last = hi
        assert height >= ring_end-ink[0][0]
    assert raw[4][2] == [97.40625,389.40625,[97.40625,118.40625],318.171875,370.171875,312.765625]

    role = "common"
    parts = ("K3 · 外路启动窗口","第 03 章 F303","赛前计划 P@1","个人分支 west@3","本人的 X06-AB · 题三")
    for scale,font in (("常规","14px"),("大字","17.5px")):
        tag = "C9 R7 M04 "+scale
        take(tag+" · 打开资料范围与本人记录",start,"#M04",mark=True)
        opened = []
        for i,(key,(title,action,page,content,_)) in enumerate(targets.items()):
            mode = "键盘" if (i%2 == 0) == (initial_width == 390) else "指针"
            trip = f"{tag} · {key} {mode}"
            take(trip+" · 出发前原行与已开项",start,"#M04",[action,sorted(opened),"第八版短记"],note)
            opened.append(key)
            take(trip+" · 核目标与资料值",start,page,[page,content,0])
            if key == "branch":
                take(trip+" · 原支原时刻",start,"#B02",["#B02","25:22"])
                take(trip+" · 先到本人的 B01 入口",start,page,[0,"重开渡口预存分支"])
            if key == "exercise":
                exercise = trip+" 独立复习"
                take(exercise+" 提交前核本人内容",start,page,[exercise,"信心 81%"])
                take(exercise+" 首次锁答的确切回执",start,page,["个人 / a-1@1","等待揭晓"])
                take(exercise+" 锁后移除表单",start,page,0)
                take(trip+" · 锁后未揭不能返回本人层",start,page,[0,0,0])
                take(trip+" · 揭晓后仍见本人原答",start,page,["本人原答","独立复习","162 秒确认"])
            focus = button(key)
            place = [key,"svAt-"+key,action]
            first = take(trip+" · 本趟原行、滚区及焦点环",start,"#M04",focus=focus,mark=True)
            assert first["location"] == place and first["note"] == "" and parts[i] in first["text"]
            assert same(first["ring"],4)
            assert all(first[k] is True for k in ("open","readable","active","hit","shown","whole"))
            take(trip+" · 详情并集、焦点和底页同次成立",start,"#M04",[[1,"我的学院"],place,True,True,True,
                 sorted(opened),True,True,True,True,"","#M04","双汊渡口",True],focus)
            for step,view in enumerate((start,landscape,portrait,[320,280],[960,220],low,low,start)):
                w,h = view
                label = trip + (" 初次" if not step else f" {w}×{h}") + (" 滚读后退一键" if step == 6 else "")
                g = take(label+" · 当前面板、字框及焦点环",view,"#M04",focus=focus,mark=True)
                expected = [key,place[1],title,action,font,True,True,True,4,True,True,True,True,True,"",w>=960]
                assert same(g["view"],view) and same(g["facts"],expected)
                assert g["text"] == first["text"] and g["details"]
                assert g["header"] == ("static" if h <= 220 else "sticky")
                if step == 0:
                    assert same(first["bounds"],g["button"]) and same(first["port"],g["port"])
                geometry(view,g["port"],g["row"],g["headline"],g["button"])
                if key == "report" and scale == "大字" and view == landscape:
                    assert g["headline"][0][1] == 116.40625 and g["port"][3]-g["button"][3]-4 == 0.234375
                take(label+" · 同趟标题字框、环四边与正文资格",view,"#M04",
                     [view,expected,True,sorted(opened),"#M04",[1,"我的学院"]],focus)
                if step == 5:
                    # Tab 进入同一行详情。End 后 Shift+Tab 的下一份原数仍须合格。
                    summary = ["SUMMARY","",None,details[key]]
                    take(label+" · 键盘按视觉顺序到详情标题",view,"#M04",True,summary)
                    samples = take(label+" · 滚读可见字行序号",view,"#M04",focus=summary,mark=True)
                    assert len(samples) >= 2 and numeric([s[0] for s in samples])
                    assert all(y[0] > x[0] for x,y in zip(samples,samples[1:])) and samples[1][0]-samples[0][0] == 65
                    read_lines = [j for _,seen in samples for j in seen]
                    assert all(type(j) is int for j in read_lines)
                    ids = list(range(len(g["details"])))
                    assert sorted(set(read_lines)) == ids
                    take(label+" · 详情从首行到末行均完整命中过，未被旧动作抢焦",view,"#M04",
                         [ids,True,g["text"],65],summary)
                    take(label+" · End 可到面板末尾且焦点留在本行",view,"#M04",True,summary)
        take(tag+" · 极矮屏可滚回首屏命中关闭",low,"#M04",True,button("exercise"))
        take(tag+" · 关闭复位到原底页与资料按钮",start,"#M04",["#M04","双汊渡口","E06.d",1,""],access)
    tag = "C9 R7 M04 原复习已结束"
    take(tag+" · 打开资料范围与本人记录",start,"#M04",mark=True)
    for view in (low,[960,220],start):
        take(tag+f" · {view[0]}×{view[1]} 只回合法分区及终态",view,"#M04",[0,0,True,True,""],
             ["H3","svLearning",None,"学习记录"])
    take("C9 R7 M04 缩放中撤权与旧定位失效 · 标题、辅助语义和可见面",start,"#M04",[[],[],[]],lost)
    take("C9 R7 撤权后不再还焦旧行",start,"#M04",[0,"",0],lost)

    role = "shell"
    full_rows = []
    def box(prefix, key, view, opened):
        caption = f"{prefix} {view[0]}×{view[1]}"
        focus = button(key)
        g = take(caption+" · 面板内界、整行、逐行标题、按钮与命中",view,route,focus=focus,ac=105,mark=True)
        full_rows.append(geometry(view,g["area"],g["row"],g["ink"],g["button"]))
        wraps = view == [156,240] and scale == "大字" and key in ("report","plan","branch")
        assert len(g["ink"]) == (2 if wraps else 1)
        flags = dict(view=view,modal=view[0]<960,title=targets[key][0],font=font,
                     inkInside=True,inkClear=True,fit=True,rowKey=key,details="svAt-"+key,
                     open=True,readable=True,focus=True,action=["svContinue",key],
                     visible=True,hit=True,outline=["solid","2px","2px"])
        assert same(g["checks"],flags)
        take(caption+" · 原行和焦点同时入界",view,route,flags,focus,105)
        take(caption+" · 展开并集与私注",view,route,[sorted(opened),""],focus)
        return g["area"]

    for scale,font in (("大字","17.5px"),("常规","14px")):
        for route,base_state,base_label in (("#W01",wiki,"底页仍为 G2 斥候"),("#M04",match,"底页保持西坡和 11 号成员")):
            tag = f"C9 {route[1:]} {scale}"
            take("前·"+tag+" 连续改项与横竖屏",start,route,mark=True)
            take(tag+" 起点 · "+base_label,start,route,base_state,ac=2)
            opened = []
            short = [320,190]
            for key,(_,_,page,_,count) in targets.items():
                prefix = tag+" "+key
                focus = button(key)
                view = portrait if opened else start
                take(prefix+" · 激活前核本人展开项和私注",view,route,[sorted(opened),"本次仅临时输入"],note)
                opened.append(key)
                take(prefix+" · 目标与个人层清退",view,page,[page]+[True]*count+[False,0])
                if key == "exercise":
                    take(prefix+" · 先锁答再揭晓",view,page,[0,1,False])
                    take(prefix+" · 接受本人复习",view,page,True)
                take(prefix+" · "+base_label,view,route,base_state,focus,2)
                take(prefix+" · 本人原行详情",view,route,True,focus)
                box(prefix+" 初退",key,view,opened)
                box(prefix+" 旋转",key,landscape,opened)
                box(prefix+" 旋转",key,portrait,opened)
                take(prefix+" · 原目标前进只读",portrait,page,[page,False,0])
                box(prefix+" 再退",key,portrait,opened)
                for view in ([320,261],[960,230],[1440,900],short,[156,240],portrait):
                    area = box(prefix+" 再排版",key,view,opened)
                    if view == short:
                        take(prefix+" · 短屏须可滚读到详情末行",view,route,[True,False],focus,105)
                        before,after = take(prefix+" · 详情末行滚动前后",view,route,focus=focus,ac=105,mark=True)
                        assert before[2] is False and after[2] is True and numeric(before[:2]+after[:2])
                        assert before[0] < before[1] and before[1] > area[3]
                        assert area[1] <= after[0] < after[1] <= area[3]
                        take(prefix+" · 滚读未被旧焦点拉回",view,route,[True,True,True,"svContinue/"+key],focus,105)
                    if view[0] == 156 and scale == "大字" and key == "report":
                        take(prefix+" · 实际出现分行标题",view,route,True,focus,105)
            box(tag+" 短屏点按复习","exercise",short,opened)
            take(tag+" · 矮屏命中已阅复习，不能重复交卷",short,"#K04",["#K04",True,0])
            box(tag+" 短屏返回","exercise",short,opened)
            take(tag+" · 旧回位不抢新焦点",portrait,route,["svNote","改选私注，焦点不能跳回",True],note,105)
            take("R5-S02 "+tag+" 关闭 · 返回原入口",portrait,route,[route,"access",True,""],access)
            take(tag+" 关闭 · "+base_label,portrait,route,base_state,access,2)
            take(tag+" · 重开已清笔记和展开集",portrait,route,["",[]])
            box(tag+" 重开","report",landscape,["report"])
            take(tag+" · 撤权跨断点再退进只见合法标题",portrait,"#M04",[False,0,0,"当前内容不可用",False],lost,105)
    assert len(full_rows) == 212 and sum(full_rows) == 118
    assert len(records) == 13 + 163 + 602 and all(len(data[k])+1 == n for k,n in at.items())
    return records


def reject_bad_returns(data, initial_width, details):
    # 只改副本。改 actual 时连同 expected 一起改，防止同错互证。
    defects = (
        ("owner",246,("actual",4,2,2,0),90.40625),    # 旧版标题高出 7 px
        ("owner",246,("actual",4,2,2,0),97.390625),
        ("owner",237,("actual",2,1),1),
        ("owner",237,("actual",2,-2),"14px"),
        ("owner",237,("viewport",),[390,844]),
        ("owner",237,("focus",3),"继续读外路启动窗口"),
        ("owner",245,("actual",1),"G1"),
        ("common",955,("actual","button",3),385.421875),  # 环越下界 1/64 px
        ("common",956,("actual",3),["report"]),
        ("common",963,("actual","header"),"sticky"),
        ("common",965,("focus",3),"核对知识条目"),
        ("common",966,("actual",1,1),[0,1]),
        ("common",966,("actual",1,0),364),
        ("common",968,("actual",),False),
        ("common",969,("focus",2),None),
        ("common",1052,("actual",),False),
        ("common",1053,("actual",4),"残留"),
        ("common",1055,("actual",0),1),
        ("common",1059,("actual",2),1),
        ("shell",577,("actual","row",3),389.421875),
        ("shell",578,("actual","hit"),False),
        ("shell",600,("actual",1,2),False),
        ("shell",640,("actual","ink",1,2),156),
        ("shell",640,("actual","ink",1,1),90),
        ("shell",766,("actual",2),1),
        ("shell",770,("focus",1),""),
        ("shell",777,("actual",4),True),
    )
    for role,n,path,wrong in defects:
        copy = data.copy()
        copy[role] = data[role][:]
        item = deepcopy(copy[role][n-1])
        copy[role][n-1] = item
        field = item
        for key in path[:-1]:
            field = field[key]
        assert not same(field[path[-1]],wrong)
        field[path[-1]] = wrong
        if item["kind"] == "check":
            item["expected"] = deepcopy(item["actual"])
        try:
            check_returns(copy,initial_width,details)
        except AssertionError:
            continue
        raise AssertionError(("错件漏收",initial_width,role,n,path))


version = digest(N / "index.html")
assert version == "f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14"
index = rows(N / "13C1-index.csv")
retests = [r for r in rows(N / "13C1-retest.csv") if r["历史版次"] in ("2cf47a2562c18cf6","26caddf5f64ad373")]
assert len(retests) == 20
calls = set()
for width in (390, 1440):
    indexed = [r for r in index if r["宽度"] == str(width)]
    assert {r["验例"] for r in indexed} == operations
    assert all(r["HTML摘要"] == version and int(r["逐值核对数"]) > 0 for r in indexed)
    logs = {}

    def read(role, n, ac):
        if role not in logs:
            packet = load(N / f"visits/{role}-{width}.json")
            assert packet["version"] == version and packet["offline"] is True and packet["errors"] == []
            assert same([packet["width"],packet["role"],packet["status"]], [width,role,0])
            assert packet["runner"] == digest(N / "checks/run.cjs")
            assert packet["suite"] == digest(N / f"checks/{role}.cjs")
            logs[role] = packet["results"]
        item = logs[role][n-1]
        assert item["id"] in operations and item["kind"] == "check"
        if ac is not None:
            assert item["id"] == f"AC{ac:03d}"
        assert same(item["viewport"][0],width)
        assert same(item["actual"], item["expected"])
        calls.add((role, width, n))
        return deepcopy(item["actual"])

    missing_d = dict(base, d=dict(base["d"], route="unknown"))
    for n, ac, group in [(242,50,missing_d), (249,50,base), (282,51,inputs("omit5")), (289,51,base)]:
        ratios = [f"{a}/{b}" for a,b in score(group)[0]]
        assert read("study", n, ac) == read("study", n+1, ac) == ratios
    wiki = [read("wiki", n, 73) for n in (158,161,162,163,164,165)]
    assert [x[0] for x in (wiki[0],wiki[1],wiki[4])] == ["适用甲版","适用乙版","适用乙版"]
    assert "不退回甲" in wiki[2] and not wiki[3] and "启用回执" in wiki[5]
    lesson_steps = [read("lesson", n, 82) for n in (127,138,139,140)]
    assert not any(r["leaks"] for r in lesson_steps)
    assert [r["actual"][-1] for r in lesson_steps[:3]] == ["已锁 1/2 房","已锁 2/2 房","全员和主持许可已核"]
    assert lesson_steps[3]["actual"][0] == "本轮已统一揭晓"

    assert read("plan", 131, 35)["seen"] == ["25:12","25:18","+6 秒"]
    assert read("plan", 189, 39)["seen"] == ["26:22"]
    assert read("plan", 192, 39) == ["G1","+6 秒",1]
    assert read("report",206,26) == read("report",216,26)[0] == "第 04 章 · 04c · F404.4"
    assert "实得 13 hp · 预期 16 hp" in read("wiki",121,12)
    assert not read("wiki",123,12) and "旧图仍保留" in read("wiki",125,12)
    assert read("series",313,99) == ["19:02:30 起停止局间辅助"]
    ec_rates = ["采用1/2·按期2/3","合格01、05、06","01/01、06","01、05/01、05、06"]
    assert read("economy",170,61) == ["M07",ec_rates,[]]
    assert read("economy",172,61) == read("economy",197,61) == snapshot
    assert read("economy",189,61) == comparison
    assert read("economy",191,61) == ["K02",[*ec_rates,"采用—·按期—","同刻先后仍待核"],[]]
    assert read("economy",195,61) == ["W04",[*ec_rates,"EC-05·X席原件"],[]]
    assert read("economy",208,61) == ["M04",["EC-06","原字段start",str(six["start"]),str(last)],[]]
    assert read("economy",211,61) == ["M04",["EC-06","首件迟交","不能由此推断"],[]]

    # 序号包含 mark 所占位置。逐条读两轮十组退件记录，另用独立判据核实关键结果。
    additions = set()
    groups = sorted((r for r in retests if r["宽度"] == str(width)), key=lambda r:(r["历史版次"]=="26caddf5f64ad373",r["原意见序号"]))
    for number, (role, count) in enumerate((("common",73),("common",53),("shell",75),
                                            ("owner",11),("lesson",70),("trial",65),
                                            ("report",61),("owner",78),("owner",14),("lesson",39)), 1):
        group = groups[number-1]
        assert group["原意见序号"] == str((number-1)%5+1) and group["复核组"] == role
        assert group["日志"] == f"visits/{role}-{width}.json"
        seen_cases = set()
        before = set()
        for block in group["比较序号"].split():
            bounds = block.split("..")
            for n in range(int(bounds[0]), int(bounds[-1])+1):
                read(role,n,None)
                seen_cases.add(logs[role][n-1]["id"])
                before.add((role,n))
                additions.add((role,n))
        assert seen_cases == set(group["验例"].split()) and len(before) == count
    assert len(groups) == 10 and len(additions) == 528

    def expect(role, n, ac, value):
        assert (role,n) in additions and same(read(role,n,ac), value), (role,width,n)

    expect("owner",138,101,True)
    for n, route, target, title, slot in (
            (140,"#W01","#K01","继续读外路启动窗口","knowledge"),
            (146,"#W04","#M06","续读报告","report"),
            (151,"#B01","#M06","续读报告","report")):
        keyboard = logs["owner"][n-1:n+3]
        prefix = f"R5 {route[1:]} → {slot} "
        assert [r["label"] for r in keyboard] == [prefix + suffix for suffix in
                ("目标原文","重返本人原行并聚焦","键盘返回同槽展开且详情可读","再关闭才回底页及工具按钮")]
        assert [r["route"] for r in keyboard] == [target,route,route,route]
        expect("owner",n,101,True)
        expect("owner",n+1,101,["我的学院",title,slot,""])
        expect("owner",n+2,101,["svAt-"+slot,True,True,True])
        expect("owner",n+3,101,[route,True])
        back, detail, leave = logs["owner"][n:n+3]
        assert back["focus"] == detail["focus"] == ["BUTTON","","svContinue",title]
        assert detail["route"] == leave["route"] == route and leave["focus"][2] == "access"
    expect("owner",144,101,["G2","斥候"])

    # 在一个原件的连续序号内核对每趟的进入、退回、关闭。不可借另一趟证明展开。
    expanded_title = dict(knowledge="核对知识条目",report="核对章节",exercise="核对曝光",
                          plan="核对计划修订",branch="核对预存位置")
    cursor = 155
    base_view = ["G2","斥候",True]
    for slot, title, page, content in (
            ("knowledge","继续读外路启动窗口","#K01",["外路启动窗口","25:18"]),
            ("report","续读报告","#M06",["F303","续投令"]),
            ("exercise","继续复习","#K04",["题三 · 已见，只复习","149 秒"]),
            ("plan","重开赛前计划","#B01",["计划 P@1","SER-3@1","SET@1"]),
            ("branch","重开渡口分支","#B01",["预置版 1","25:22","西坡 2 倍"])):
        other = "knowledge" if slot == "report" else "report"
        for prior, opened in (("直达",[]),("只开本人",[slot]),("只开他行",[other])):
            restored = dict(desk="我的学院",action=title,row=slot,slot="svAt-"+slot,
                            expanded=True,detail=True,active=True,inside=True,
                            hit=True,ring=True,frame=True,note="")
            phases = [("原资料","#W01",base_view),("前态","#W01",[title,opened,True]),
                      ("目标",page,[page,content])]
            if slot == "exercise":
                phases.append(("揭晓",page,True))
            expanded = sorted(set(opened) | {slot})
            phases.extend([("本行展开及焦点","#W01",[restored,expanded,base_view]),
                           ("关闭仍在底页","#W01",["#W01",True,base_view])])
            for step_name, route, value in phases:
                item = logs["owner"][cursor-1]
                assert item["label"] == f"S02 单次 {slot} {prior} {step_name}" and item["route"] == route
                assert same(item["viewport"],[width,844 if width == 390 else 900])
                expect("owner",cursor,101,value)
                if step_name == "前态":
                    trigger = (["SUMMARY","",None,expanded_title[opened[0]]] if opened
                               else ["INPUT","svNote",None,""])
                    assert item["focus"] == trigger
                if step_name == "本行展开及焦点":
                    assert item["heading"] == "我的学院"
                    assert item["focus"] == ["BUTTON","","svContinue",title]
                if step_name == "关闭仍在底页":
                    assert item["focus"] == ["BUTTON","","access","资料范围与设置"]
                cursor += 1
    assert cursor == 233
    assert [i for i,r in enumerate(logs["owner"],1) if r["label"].startswith("S02 单次 ")] == list(range(155,233))

    def trial(n, contents):
        # 正文和可访问性树分别核文本及无旧值。
        expect("trial",n,45,[[contents,[]],[contents,[]]])

    arrived = ["26:22","东门内侧 G/inside","晚交接 22 秒","晚破口 12 秒","实隔 42 秒"]
    trial(564,arrived+["C3.arrival",arrival["task_root"],"渡口 · 仅为手选场景"])
    trial(565,["E08.order","E08.accept","E08.start","E08.arrive","1540000","1582000"])
    trial(566,["未取地点","晚交接 22 秒","晚破口 12 秒"])
    trial(567,["26:22","晚破口 12 秒","实隔 42 秒"])
    trial(569,["F411.1","F413.1","22 秒"])
    trial(572,["25:10","25:12","时龄 2000 毫秒"])
    trial(573,["有效首报","25:12","时龄停用"])
    trial(574,["最迟 25:18","余 6 秒"])
    trial(575,["原时限讲解暂停"])
    trial(578,["四项登记缺件"])
    faults = ("误标渡口","误标门外","只写东门","换任务","少一骑","晚一毫秒","换席","换构建")
    for n, fault in zip((581,590,596,602,608,614,620,626),faults):
        assert logs["trial"][n-1]["label"] == f"R4 原件{fault} 隔离原件"
        trial(n,["25:40","26:00"])
        trial(n+1,["25:40"])
        trial(n+(5 if n == 581 else 3),["25:40"])
        trial(n+(7 if n == 581 else 4),arrived)
    trial(634,["F411.1","四骑于 26:22 抵达东门内侧。"])
    expect("trial",635,45,["E08.arrive","true"])
    assert [r["route"] for r in logs["report"][9497:9499]] == ["#M04","#M06"]
    assert logs["trial"][563]["route"] == "#M04"
    expect("report",9498,27,[["C1.plan",arrival["task_root"],"首代 a9～a12","东门内侧 G/inside",
                            "1560000 毫秒含等"],"E06.a","四骑比计划交接时刻晚到 22 秒。"])
    expect("report",9499,27,["第 04 章 · 04e · F413.1",["mrAtom","E06.a"]])

    expect("lesson",828,80,[["svAt-knowledge"],True,"本次私注"])
    expect("lesson",833,80,["101",1])
    expect("lesson",838,80,dict(actual=["本轮尚未结束","留在本轮"],leaks=[]))
    for n in (841,845,863,867):
        expect("lesson",n,80,["#K01","我的学院","",["svAt-exercise","svAt-knowledge"]])
        expect("lesson",n+1,80,dict(actual=["本人的 X06-AB · 题三","149 秒冻结","只复习"],leaks=[]))
        expect("lesson",n+2,80,dict(slot="svAt-exercise",open=True,detail=True,focused=True,hit=True,ring=True,row=True))
    expect("lesson",849,80,[False,"#K01","access"])
    expect("lesson",851,83,["svAt-exercise"])
    expect("lesson",852,83,[0,0,1,"","原位置已变化，请在当前列表重新选择。"])
    expect("lesson",853,83,dict(actual=["学习记录","个人练习 · 第 1 轮 · 本轮已结束 · 已交回执 0 份"],leaks=[]))
    expect("lesson",854,83,dict(actual=["第 1 轮","本轮已结束","已交回执 0 份","不可续交或揭晓"],leaks=[]))
    expect("lesson",856,80,["svAt-knowledge"])
    expect("lesson",870,80,["#K01",1])
    expect("lesson",871,80,["#M01",False,True])
    assert [r["route"] for r in logs["lesson"][869:871]] == ["#K01","#M01"]

    expect("common",72,2,["外路启动窗口","25:18"])
    expect("common",75,2,[1,""])
    expect("common",76,2,["K3 · 外路启动窗口"])
    for n, ac, end, build in ((73,2,77,"G2"),(651,101,653,"G1"),
                              (658,101,660,"G1"),(674,101,676,"G1")):
        expect("common",n,ac,[1,"我的学院"])
        expect("common",n+1,ac,[True]*4)
        closed = read("common",end,ac)
        assert closed["route"] == "#W01" and closed["focus"] == "access"
        assert closed["context"].split(" · ")[1] == build
    assert ["INPUT","q","斥候",""] in read("common",77,2)["fields"]
    for n in (17,20):
        expect("shell",n,101,["#W01",True,"我的学院","svContinue/knowledge",1,True])
        expect("shell",n+1,101,"")
    expect("shell",22,101,["#W01","access",True,""])
    expect("shell",52,101,["退出本轮练习？",0])
    expect("shell",53,101,["我的学院","svLearning",True,0,True,True])
    expect("common",668,101,[[1,"我的学院"],1,0,"原位置已变化，请在当前列表重新选择。"])
    expect("common",669,101,["本轮已结束","已交回执 0 份"])
    for n in (190,197):
        expect("common",n,101,["本轮已结束","不可续交"])
    for n in (201,205,209):
        expect("common",n,15,["F303","续投令"])
        expect("common",n+1,15,[[],[],[]])
        expect("common",n+2,15,[0,"",0])
    for n in (58,59,60,62,63,64):
        expect("shell",n,101,[False,"",False,True])

    for n in (69,74):
        expect("shell",n,2,["#M02",True,True])
        expect("shell",n+1,2,["赛制出处","查看赛制出处",True,True])
    expect("shell",71,2,["异议与复核","svRead/B",True])
    expect("shell",72,2,[False,"access",True])
    expect("shell",76,2,[False,"svRead/B",True])
    expect("common",213,2,[[1,"异议与复核"],1,0,True])
    expect("common",215,8,["t1","u2","旧称"])
    expect("common",216,8,[1,"词条原码与构建"])
    expect("common",217,8,[True]*4)
    expect("common",218,8,["t1",None,None])

    confidence = "请填写 0 至 100 之间的整数信心"
    def first_error(n, ac, message):
        expect("lesson",n,ac,dict(focus=True,invalid=True,linked=True,alert="alert",
                                  live="assertive",visible=message,pending=0))

    visible = [[True,True,"true"],1,False,False]
    for n in (755,*range(758,765),770,809):
        first_error(n,80,confidence)
    expect("lesson",756,80,visible)
    expect("lesson",757,80,[True,"101"])
    expect("lesson",765,80,["先保两线","101","true",1])
    expect("lesson",766,80,1)
    first_error(767,80,"请填写选择理由或缺失依据")
    expect("lesson",768,80,visible)
    for n in (775,779):
        first_error(n,81,"先写下你的订正")
    expect("lesson",778,81,dict(actual=["先保两线","信心 100%","已另存 · 区分下令和确认"],leaks=[]))
    expect("lesson",780,81,dict(actual=["空工作区"],leaks=[]))
    expect("lesson",781,81,"区分下令和确认")
    messages = ["请勾选可见依据","请勾选待办","请选择行动次序","请填写选择理由或缺失依据",
                "请填写如何复查，何时切回","请填写可延后的任务","请填写撤销方案的条件与保底动作",confidence]
    for n, message in zip(range(784,808,3),messages):
        first_error(n,80,message)
        expect("lesson",n+1,80,visible)
        expect("lesson",n+2,80,[0,0])
    expect("lesson",810,80,dict(actual=["当前内容不可用"],leaks=[]))
    expect("lesson",811,80,[0,0,0])
    expect("lesson",813,80,["","",0])
    for n in (815,819):
        first_error(n,82,confidence)
    for n in (818,826):
        expect("lesson",n,82,["",""])
    for ac, cleared in ((80,(769,771,812)),(81,(777,782)),(82,(817,820,825))):
        for n in cleared:
            expect("lesson",n,ac,[0,0])
    for n, ac, rate in ((772,80,"信心 100%"),(821,82,"信心 0%")):
        preview = read("lesson",n,ac)
        assert rate in preview["actual"] and preview["leaks"] == []
        expect("lesson",n+1,ac,dict(actual=["已锁答","交卷回执","等待揭晓"],leaks=[]))
        expect("lesson",n+2,ac,0)
    expect("lesson",824,82,dict(actual=["已锁 1/2 房","原答 1/2 份"],leaks=[]))

    # 起始宽度以实录包为准。切换后逐条按当次真实视口检查。
    recent = [r for r in rows(N / "13C1-retest.csv")
              if r["历史版次"] == "ce90db59bdd579b7" and r["宽度"] == str(width)]
    assert len(recent) == 1
    assert [recent[0][k] for k in ("复核组","验例","日志","比较序号","首个观察点")] == [
        "owner","AC101",f"visits/owner-{width}.json","233..245",logs["owner"][232]["label"]]
    return_checks = check_returns(logs,width,expanded_title)
    reject_bad_returns(logs,width,expanded_title)
    assert return_checks == check_returns(logs,width,expanded_title)
    assert calls.isdisjoint(return_checks)
    calls.update(return_checks)
    # 比较与几何均独立核完后，再锁两宽原件，防止同栏位用别趟的合法数据替换。
    frozen = {
        "owner": ("7b7686df856c86ff815c72a7c78d0003b37bab37d9a3d4b6806f58547d4764c4",
                  "9a22f90b3e01570180525be1c1bbb74dfff6b18742dee2e7c76e2639c30f9f59"),
        "common": ("e6cb7c8050136b580f3e86a2f25148e4fcc86e709e09c59c998ef605bc87be58",
                   "321a01f62c129daf80717f3e997c7612128afe29dfc95523669244a3c2e56c7c"),
        "shell": ("fddeef50c0addfe2d6bd99bb2b73a2e76b4434569fcf33fb4491f8834f7ae496",
                  "36ff51264e5c8bbd8aea97aa5649187c4d4cc497da771149618499b7581aba76"),
    }
    assert all(digest(N / f"visits/{k}-{width}.json") == hashes[(390,1440).index(width)]
               for k,hashes in frozen.items())

verify(109, [sum(r["树"] == k for r in p3) for k in ("功能","技术")] == [60,48]
       and len(points) == 108, "F58.02", "F51.02", "F66.03")
origin = state["A"]
assert {r["页"] for r in rows(N / "13A1-pages.csv")} >= set(contract[-1]["pages"].split())
assert origin["at"] == case["arrived_ms"] and origin["at"]-case["deadline_ms"] == 22000
assert latest-ready == 6000
wrong = dict(origin, item="别的子项")
verify(110, wrong["at"] == origin["at"] and wrong["item"] != origin["item"]
       and origin["field"] == state["intent"]["field"], "五岗", "查账", "重做接手", "东门内侧", "晚交接 22 秒", "晚破口 12 秒", "横置标题受遮", "键序")
def can_return(target, guards):
    return (type(guards) is dict and all(guards.get(k) is True for k in state["guards"])
            and same(target, origin))


allowed = dict.fromkeys(state["guards"], True)
assert type(origin["ref"]["revision"]) is int and same(origin["ref"], state["intent"]["focusRef"])
assert can_return(origin, allowed) and not can_return(wrong, allowed)
for bad_value in (True, False, 1.0, "1", None):
    assert not can_return(dict(origin, ref=dict(origin["ref"], revision=bad_value)), allowed)
assert not can_return(dict(origin, at=float(origin["at"])), allowed)
assert not can_return(dict(origin, selection=origin["selection"][::-1]), allowed)
assert not can_return(dict(origin, extra=True), allowed)
assert not can_return({k:v for k,v in origin.items() if k!="item"}, allowed)
assert not any(can_return(origin, {**allowed, k: 1}) for k in allowed)
assert not any(can_return(origin, {**allowed, k: None}) for k in allowed)
# D08 同一问题先核访问范围，再观察字段。无权时连输入结构也不得访问。
class Unreadable:
    def __getitem__(self, key):
        raise AssertionError("未授权就取了 " + str(key))

    def __iter__(self):
        raise AssertionError("未授权就开始遍历")


for permit in (False, None, 1):
    denied = Unreadable()
    assert inspect_ec(denied, permit) == inspect_ec(denied, permit, prefix="EC-05") == 403
    assert rescore(99999, True, permit, doc=denied) == adoption(99999, False, permit, doc=denied) == 403

ec_baseline = ("超窗",(1,2),(2,3))
assert rescore(111000,True) == ec_baseline
selection = tuple((game,ec_native["EC_FIELDS"]) for game in ec_native["EC_GAMES"])
bound_ec = ec_native["ec_revision"](economy, selection)
ec_checks = []


def check_ec(game, patch, expected):
    """每题复原六局，只替换指定原件。比对无后效的决定前缀及已绑定回执的复核。"""
    changed = [dict(r, **patch) if r["game"] == game else r for r in economy["rows"]]
    doc = dict(economy, rows=changed)
    prefix = inspect_ec(economy, prefix=game)
    facts = [{k:r[k] for k in ("game","slots","deposit_ms")} for r in changed if r["game"] == game]
    assert prefix["view"] == "prefix" and same(inspect_ec(doc, prefix=game), prefix)
    assert same(inspect_ec(dict(doc, rows=facts), prefix=game), prefix)
    assert inspect_ec(doc, False) == 403
    target = changed[-1]
    result = rescore(target["start"],target["work_closed"],doc=doc)
    assert result == expected, (game,patch,result)
    if expected == 409:
        assert inspect_ec(doc) == 409
        assert adoption(target["start"],target["work_closed"],doc=doc) == 409
        rebound = 409
    else:
        score_ec = inspect_ec(doc)["score"]
        assert tuple(score_ec["adoption"]) == expected[1] and tuple(score_ec["arrival"]) == expected[2]
        rebound = 200 if same(doc,economy) else 410
    assert ec_native["confirm_ec"](doc,selection,bound_ec) == rebound
    assert ec_native["confirm_ec"](economy,selection,bound_ec) == 200
    assert rescore(111000,True) == ec_baseline
    return rebound


for closed in (False,True):
    # 决定与下令均在 100000。实启更早，即使未扫全也绝非可判轨道。
    for start in (99999,99998):
        ec_checks.append(check_ec("EC-06",dict(start=start,work_closed=closed),409))
    for ec_delta in (dict(order=100002,start=100001),dict(order=None,start=99999),
                  dict(start=146001),dict(building_done=110999),dict(first_work=146001),
                  dict(tech_done=99999,first_work=None,delivered=None),
                  dict(tech_done=146001,first_work=None)):
        ec_checks.append(check_ec("EC-06",dict(ec_delta,work_closed=closed),409))
    # 空扫与同线里程碑的冲突限闭窗内，独立研究不证明扩线已启动。
    for field in ("building_done","first_work","delivered","tech_done"):
        for at in (109999,110000,110001):
            conflict = closed and field != "tech_done" and at <= 110000
            expected = 409 if conflict else ("超窗",(1,3 if closed else 2),(2,3))
            ec_checks.append(check_ec("EC-05",{field:at,"work_closed":closed},expected))

for fault in (dict(order=True),dict(start=101000.0),dict(start=-1),dict(work_closed=1),
              dict(order=101001),dict(building_done=100500),dict(building_done=130001),
              dict(tech_done=130001),dict(first_work=129999),dict(delivered=129999),
              dict(first_work=None,delivered=129999),dict(delivered=True)):
    ec_checks.append(check_ec("EC-01",fault,409))
ec_checks.append(check_ec("EC-02",dict(order=99999),409))  # 资金不足的行也要先验
ec_checks.append(check_ec("EC-01",dict(tech_done=125999),ec_baseline))  # 研究可先于或晚于建筑完成
ec_checks.append(check_ec("EC-06",dict(order=None,start=100000,work_closed=False),("及时",(2,2),(2,3))))
ec_checks.append(check_ec("EC-06",dict(delivered=None),("超窗",(1,2),(2,2))))
ec_checks.append(check_ec("EC-06",dict(delivered=145000),("超窗",(1,2),(3,3))))
ec_checks.append(check_ec("EC-06",dict(delivered=145001),ec_baseline))
assert rescore(109999,False) == ("及时",(2,2),(2,3))
assert rescore(110002,False) == ("未知",(1,1),(2,3))
assert rescore(110002,True) == ec_baseline
assert same(economy,load(D / "09-ai-review/economy.json"))
assert len(ec_checks) == 60 and ec_checks.count(409) == 37
print("另验 AC061 完整观察",len(ec_checks),"组，拒收",ec_checks.count(409),"组，逐题核前缀与恢复。")

# AC061 固定版 80 木以外，另开上、下界变体，交替回测 AC056，检测跨题改写。
for repeat in range(2):
    for wood, counts, uses, deliveries in (
            (69,[0,6,0],[0,0],[0,0]),(70,[3,2,1],[1,2],[2,3]),
            (99,[3,2,1],[1,2],[2,3]),(100,[5,1,0],[1,3],[2,3])):
        varying = dict(economy,plan=dict(economy["plan"],wood=wood))
        result_ec = inspect_ec(varying)
        stats = result_ec["score"]
        assert same([stats[k] for k in ("eligible","ineligible","pending")],counts)
        assert same([stats["adoption"],stats["arrival"]],[uses,deliveries])
        low = wood - plan["price"] - plan["held"]
        high = low + plan["deposit"]
        fourth = result_ec["rows"][3]
        assert fourth["match"] == "EC-04"
        assert fourth["eligible"] is (False if high < 0 else True if low >= 0 else None)
        assert (low,high) == {69:(-31,-1),70:(-30,0),99:(-1,29),100:(0,30)}[wood]
        assert rescore(111000,True,doc=varying)[1:] == (tuple(uses),tuple(deliveries))
        for owner_events, distance in (([],F(9,50)),(["乙","甲"],F(9,50)),(["乙"],F(29,150)),
                                  (["销毁","重建"],F(77,400))):
            assert garrison(second(owner_events,inside))[1] == distance
            assert rescore(99999,True) == 409 and rescore(111000,True) == ec_baseline
        assert garrison(frames[1]) == original
    assert same(scenario,load(source(10,"scenarios.json")))
    assert same(economy,load(D / "09-ai-review/economy.json"))

# D10 所有题运行完再交替重算。每次只改本题副本，不能借用前一题的状态。
def check_reentry():
    def baseline():
        return (reg,starts,ends,phase,space,ports,frames,near,research,base,economy,ec_checks)

    saved = deepcopy(baseline())

    def move_trial():
        assert same(ends,[35000,30000]) and phase == F(1,10)
        assert movement(execution([ends[0],13500])) == F(19,100)
        assert movement(execution(ends)) == F(1,25)

    def wiki_trial():
        selected = facts("s1")["candidates"]
        assert [r["id"] for r in selected] == ["t1","u2"]
        selected[0]["revision"] = False
        assert [r["id"] for r in facts("s2")["candidates"]] == ["t1"]
        assert same(facts("s1")["candidates"][0]["revision"],1)
        assert same(facts("d7")["changes"],changes)

    def roster_trial():
        assert garrison(second(["乙"],inside))[1] == F(29,150)
        assert garrison(second(["乙","甲"],inside)) == garrison(frames[1]) == original

    def research_trial():
        edited = inputs("baseline")
        edited["a"]["ready_ms"] = None
        assert same(inputs("baseline"),base)
        view = inspect_ec(economy,prefix="EC-05")
        view["plan"]["research_ms"][1] = 36000
        assert inspect_ec(economy,prefix="EC-05")["plan"]["research_ms"][1] == 30000
        assert check_ec("EC-06",dict(start=99999),409) == 409
        assert rescore(111000,True) == ec_baseline

    for order in ((move_trial,wiki_trial,roster_trial,research_trial),
                  (roster_trial,research_trial,wiki_trial,move_trial),
                  (wiki_trial,move_trial,research_trial,roster_trial)):
        for repeat_trial in order:
            repeat_trial()
            assert baseline() == saved


check_reentry()
assert checked == tests.keys()
assert len(calls) == 54 + 1056 + 16 + 1556
print("核验", len(checked), "组契约的指定条件。另核",len(operations),"组操作的双宽索引，复读",len(calls),"条同版比较。")
print("三种改动的按期分母成员", *(score(inputs(k))[2] for k in ("late","omit5","gap")))
print("P3 相关边", len(touching), "其中跨界", len(touching-within), "。整体接手、逐点分级与真服务另验。")
