"""13D1 · 交接演算，仅读取同版合成材料与既有实走。不能作为服务实现。"""
from collections import Counter
import csv
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import permutations, product
import json
import os
from pathlib import Path
import runpy

N = Path(os.environ.get("AOE13_INPUT", Path(__file__).resolve().parent)).resolve()
D = N.parent
F = D / "09-ai-review"
R = D / "10-cross-match"


def js(path):
    return json.loads(path.read_bytes())


def table(path):
    with path.open(encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


html = digest(N / "index.html")
assert html == "f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14"
checks = Counter()


@lru_cache(None)
def log(role, width):
    data = js(N / "visits" / f"{role}-{width}.json")
    assert data["offline"] and data["status"] == 0 and not data["errors"]
    assert (data["role"], data["width"], data["version"]) == (role, width, html)
    return data["results"]


def same_value(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def seen(role, no, ac, page, exact=None, contains=(), focus=None):
    for width in (390, 1440):
        item = log(role, width)[no - 1]
        assert (item["kind"], item["id"], item["route"]) == ("check", f"AC{ac:03}", "#" + page), (role, no)
        assert item["viewport"][0] == width and same_value(item["actual"], item["expected"])
        if focus is not None:
            assert item["focus"][2] == focus, (role, no, width, item["focus"])
        value = item["actual"]
        if exact is not None:
            assert same_value(value, exact), (role, no, value, exact)
        for phrase in contains:
            assert phrase in str(value), (role, no, value, phrase)
        checks[width] += 1


# S02 回本人原行，关闭后才回到底页。终态不恢复旧答题权。
for pos, source, target, text, slot in (
    (141, "W01", "K01", "继续读外路启动窗口", "knowledge"),
    (147, "W04", "M06", "续读报告", "report"),
    (152, "B01", "M06", "续读报告", "report"),
):
    seen("owner", pos-1, 101, target, True)
    seen("owner", pos, 101, source, ["我的学院", text, slot, ""], focus="svContinue")
    seen("owner", pos+1, 101, source, ["svAt-"+slot, True, True, True], focus="svContinue")
    seen("owner", pos+2, 101, source, ["#"+source, True], focus="access")
seen("owner", 144, 101, "W01", ["G2", "斥候"])
seen("common", 74, 2, "W01", [True]*4, focus="svContinue")
seen("common", 75, 2, "W01", [1, ""])
seen("common", 76, 2, "W01", ["K3 · 外路启动窗口"])
for pos, target in ((201, "M01"), (205, "M01"), (209, "M04")):
    seen("common", pos, 15, "M06", ["F303", "续投令"])
    seen("common", pos+1, 15, target, [[], [], []])
    seen("common", pos+2, 15, target, [0, "", 0])
seen("common", 666, 101, "K04", ["本轮已结束", "已交回执 0 份"])
seen("common", 667, 101, "K04", 0)
seen("common", 668, 101, "W01", contains=("我的学院", "原位置已变化"))
seen("common", 669, 101, "W01", ["本轮已结束", "已交回执 0 份"])

# S04 定位字段、退回真实来处、撤证重取。
for pos in (70, 75):
    seen("shell", pos, 2, "B01", ["赛制出处", "查看赛制出处", True, True])
seen("shell", 71, 2, "B01", ["异议与复核", "svRead/B", True])
seen("shell", 72, 2, "B01", [False, "access", True])
seen("shell", 76, 2, "B01", [False, "svRead/B", True])
seen("common", 215, 8, "W01", ["t1", "u2", "旧称"])
seen("common", 216, 8, "W01", [1, "词条原码与构建"])
seen("common", 218, 8, "W01", ["t1", None, None])

# F1 · 子句按原子反查。此集合只计直接登记，未含间接消费者。
facts = js(F / "09F-input.json")
claims = table(F / "09F-claims.csv")
atoms = {r["原子"] for r in table(N / "13B1-fields.csv")}
assert atoms == set(facts["atoms"])
assert (len(atoms), len(claims), len({r["sentence"] for r in claims})) == (64, 349, 109)
edges = [(r["claim"], atom) for r in claims for atom in r["support"].split()]
assert len(edges) == 795 and all(atom in atoms for _, atom in edges)
affected = {key for key, atom in edges if atom == "E06.d"}
assert len(affected) == 43 and len({k.split(".")[0] for k in affected}) == 21
assert {"F404.4", "F410.1"} <= affected and not {"F404.3", "F410.2"} & affected
print("F1 撤 E06.d 直接子句", len(affected), "保留独立复核 F404.3、F410.2")

seen("report", 223, 26, "M04", contains=("E06.d", "A决策端"))
seen("report", 224, 26, "M04", contains=("71 行", "有效收报1512"))
seen("report", 226, 26, "M06", contains=("F404.4", "E06.d"))
for no in (14, 17):
    seen("plan", no, 37, "B02", contains=("最早可动 25:22", "初始余量 −4 秒"))
c = facts["case"]
model = js(F / "09E-v1.json")
raw = model["fixture"]["base"]
meta = js(R / "10A-data.json")
binding = meta["route_binding"]
assert binding["members"] == c["actors"] and binding["task_root"] == c["task_root"]
assert binding["route"] == raw["start_route"] == "S"
assert raw["whole_start"] and raw["scan_reason"] == "EMPTY_COMPLETE"
first = max(c[k] for k in ("goal_ms", "delivered_ms", "release_ms", "route_known_ms", "route_ready_ms"))
latest = c["deadline_ms"] - c["travel_ms"]
assert [first, latest] == raw["scan_closed_ms"]
assert (latest-first, c["arrived_ms"]-c["deadline_ms"], c["arrived_ms"]-c["breach_ms"]) == (6000, 22000, 12000)
assert [latest-v for v in (1518000, 1518001, 1522000)] == [0, -1, -4000]
assert [len(c["actors"])*(c["started_ms"]-first-extra)//1000 for extra in (0, 5000)] == [112, 92]

# 跨件复核 q1、q2、q8 的投影、动作查空与 11 现行讲解。
bridge = js(F / "bridge.json")
outbound = js(F / "outbound.json")
for part, ref, field in (("response", "q1", "prior"), ("action", "q2", "after"), ("result", "q8", "after")):
    answer = outbound[part]
    assert answer["key"] == ref and answer["code"] == "OK"
    row = answer["row"]
    assert (row["subject"], row["task_root"], row["members"]) == ("A", c["task_root"], c["actors"])
    assert row["clock"] == "game-ms"
    for key, value in row[field].items():
        if key in c:
            assert value == c[key]
scan = js(F / "09C-vectors.json")["search"]
assert scan["id"] == "C5" and scan["closed_ms"] == [first, latest]
assert scan["complete"] and scan["scanned"] == scan["shards"] and scan["unresolved"] == 0
assert scan["proofs"][binding["start"]]["at_ms"] == c["started_ms"] > latest
knowledge = js(D / "11-knowledge" / "exchange.json")["expect"]
assert knowledge["latest"] == latest and knowledge["interval"] == [latest-first]*2
assert knowledge["ports"] == ["P03.2", "P04.1", "P02.3"] and len(set(knowledge["evidence"])) == 4

# F6 · 离线审题可查整套材料，逐窗先判资格，再判选择和到齐。生产须按三阶段隔离读取。
keys = "match actor slot source window".split()


def join_index(rows):
    index = {tuple(str(r[k]) for k in keys): r for r in rows}
    assert len(index) == len(rows)
    return index


def millis(value):
    return int(value)*1000 if value else None


prefix, actions, results = [join_index(table(R / f"10A-{part}.csv")) for part in ("prefix", "action", "result")]
assert prefix.keys() == actions.keys() == results.keys()
alias = bridge["research_alias"]
assert alias["orders"] == binding["order"] and alias["protocol"] == meta["protocol"]["study"]
rows = {"a": dict(match=binding["match"], actor=alias["actor"], slot=alias["slot"],
                  source=alias["source"], window=alias["window"],
                  goal_ms=c["goal_ms"], receipt_ms=c["delivered_ms"], free_ms=c["release_ms"],
                  deadline_ms=c["deadline_ms"], travel_ms=c["travel_ms"], route=alias["route"],
                  start_ms=c["started_ms"], arrival_ms=c["arrived_ms"], scan="full")}
for key, p in prefix.items():
    goal = meta["window_goals"][p["source"]]
    assert tuple(map(str, goal["key"])) == key and p["path"] == "open"
    assert goal["deadline_ms"] == millis(p["deadline"])
    a = actions[key]
    rows[p["source"]] = dict(zip(keys, goal["key"]), goal_ms=goal["formed_ms"],
                            receipt_ms=millis(p["receipt"]), free_ms=millis(p["free"]),
                            travel_ms=millis(p["travel"]), deadline_ms=goal["deadline_ms"],
                            route=a["route"], start_ms=millis(a["start"]), scan=a["order_covered"],
                            arrival_ms=millis(results[key]["arrival"]))
cases = js(R / "research.json")["cases"]


def evaluate(row):
    # 限定七窗原资料与下列变体。已知同刻先序、通行和硬条件，无额外任务。
    ready = [row[n] for n in ("goal_ms", "receipt_ms", "free_ms")]
    last = row["deadline_ms"] - row["travel_ms"]
    lo = max(v for v in ready if v is not None)
    ok = False if lo > last else None if None in ready else True
    start, route = row["start_ms"], row["route"]
    if not ok:
        adopt = "na"
    elif start is None:
        adopt = "unknown"  # 此题缺启动点时无另签及时查空证
    elif start < lo:
        raise ValueError("实启先于本次机会")
    elif start <= last and route == "outer":
        adopt = "yes"
    elif (start > last or route == "short") and row["scan"] == "full":
        adopt = "no"  # 本题只在相同窗且已证无另一次及时启动时作此否定
    else:
        adopt = "unknown"
    arrival = row["arrival_ms"]
    return dict(row, eligible=ok, adopt=adopt, latest_ms=last,
                ready_ms=None if None in ready else lo, slack_ms=None if None in ready else last-lo,
                scan=row["scan"] if ok else "na",
                on_time=None if arrival is None else arrival <= row["deadline_ms"])


def ratio(yes, known):
    return [len(yes), len(known)] if known else None


def delta(x, y):
    return Fraction(*x) - Fraction(*y) if x and y else None


def measure(data):
    admitted = {k for k, v in data.items() if v["eligible"]}
    yes = {k for k in admitted if data[k]["adopt"] == "yes"}
    no = {k for k in admitted if data[k]["adopt"] == "no"}
    timely = {k for k in admitted if data[k]["on_time"]}
    observed = {k for k in admitted if data[k]["on_time"] is not None}
    def games(keep):
        return {data[k]["match"] for k in keep}

    unresolved = (admitted - yes - no) | {k for k in data if data[k]["eligible"] is None}
    bygame = (games(no) - games(unresolved)) | games(yes)
    pair = ratio(timely & yes, observed & yes), ratio(timely & no, observed & no)
    ratios = (ratio(yes, yes | no), ratio(games(yes), bygame), ratio(timely, observed))
    return ratios, delta(*pair), (yes, no, timely, observed, bygame)


trials = {
    "baseline": {}, "whatif": meta["variants"]["whatif"], "late": meta["variants"]["late"],
    "withdraw": {"a": {"receipt_ms": None}}, "gap": {"a": {"scan": "gap"}},
    "omit5": {"f": None}, "mask": {"d": {"route": "unknown"}},
    "short": {"d": {"route": "short"}}, "maskC": {"c": {"start_ms": None}},
    "positive": {"d": {"scan": "gap"}},
}
visits = {
    "baseline": (48, 211, 212, 214), "mask": (50, 242, 243, 245),
    "short": (50, 256, 257, 259), "omit5": (51, 282, 283, 285)
}
tally = {}
for name, changes in trials.items():
    original = {k: row | changes.get(k, {}) for k, row in rows.items() if changes.get(k, {}) is not None}
    full = {k: evaluate(row) for k, row in original.items()}
    if name == "baseline":
        fixed = full
    local = {k: evaluate(original[k]) if k in changes else fixed[k] for k in original}
    assert local == full and measure(local) == measure(full)
    scores, diff, groups = tally[name] = measure(full)
    rates = [f"{p}/{q}" for p, q in scores]
    print("F6", name, rates, diff, "纳入采用", sorted(groups[0] | groups[1]))
    if name in cases:
        reply = cases[name]["response"]["data"]
        observed = join_index(reply["rows"])
        actual = join_index(full.values())
        assert actual.keys() == observed.keys()
        for k in actual:
            assert all(observed[k][f] == v for f, v in actual[k].items()), (name, k)
        expected = reply["score"]
        assert scores == tuple(expected[n] for n in ("adoption", "appearance", "arrival"))
        assert diff == Fraction(*expected["delta"])
    if name in visits:
        ac, m, k, back = visits[name]
        for no, page in ((m, "M07"), (k, "K02"), (back, "M07")):
            seen("study", no, ac, page, rates)
for no, page in ((289, "M07"), (290, "K02")):
    seen("study", no, 51, page, [f"{p}/{q}" for p, q in tally["baseline"][0]])
assert knowledge["afterReceipt"]["adoption"] == tally["withdraw"][0][0]
assert tally["whatif"] == tally["positive"] == tally["baseline"]
assert tally["maskC"][0] == ([3, 5], [3, 5], [3, 6])
assert tally["late"] == tally["withdraw"] and tally["gap"][0][-1] == [3, 6]
assert tally["late"][0][:2] == tally["omit5"][0][:2] and tally["late"][2] != tally["omit5"][2]
assert measure({})[0] == (None, None, None)
assert fixed["a"]["slack_ms"] == 6000
assert latest - trials["whatif"]["a"]["proposed_ms"] == -4000
possible = []
for arrived, attempted in product((True, False), ("yes", "no")):
    filled = dict(fixed, e=fixed["e"] | {"on_time": arrived}, g=fixed["g"] | {"adopt": attempted})
    possible.append(measure(filled)[1])
assert [min(possible), max(possible)] == [Fraction(*b) for b in cases["baseline"]["response"]["data"]["score"]["bounds"]]

# AC054 独立全域补丁。只有原标签时及时的旧正例须重验，旧否定须有覆盖新窗之证。
affected_windows = {k: evaluate(r | {"travel_ms": r["travel_ms"] + 6001}) for k, r in rows.items()}
eligible = {k for k, row in affected_windows.items() if row["eligible"]}
assert eligible == set("bdef")
assert {k for k in eligible if fixed[k]["adopt"] == "yes"} == set("bde")
assert measure(affected_windows)[0][0] == [1, 4]
new_arms = []
for selected in ("f", "bf", "df"):
    # 交接演算只解开 selected 所含的同次凭据，其余留未知
    subset = {k: row if k in selected else row | {"adopt": "unknown"}
              for k, row in affected_windows.items() if k in eligible}
    rate, _, members = measure(subset)
    assert rate[0] == [0, len(selected)] and members[1] == set(selected)
    new_arms.append(members[1])
assert new_arms[1] != new_arms[2]
print("F6 补丁已核未及时采用窗", [sorted(s) for s in new_arms])

# AC056 · Early-1。仅核两支同令、整队实启、单段执行的题例。
early = js(R / "10C.json")
reg = early["registration"]
assert (reg["method"], reg["mask"], reg["unit"]) == ("move@1", "1111", "game_ms")
roster = set(reg["roster"])
assert len(roster) == len(reg["roster"]) == 4
anchor, cut, end = reg["cuts"]
samples = reg["samples"]
assert samples == [11000, 14000, 17000, 20000] and samples[-1] == cut
left, right = early["rows"][:2]
assert (left["match"], right["match"]) == ("EY-01", "EY-02")


def choice(c0, c1):
    assert c0["ready"] and c0["outer"] and c1["whole"] and c1["outer"]
    assert c1["scan"] == "FULL" and c1["start"][0] == c1["start"][1]
    start = c1["start"][0]
    assert type(start) is int and anchor <= start <= cut
    x, y, w, h, facing = c1["xy"]
    assert facing in ("E", "W") and w > 0 and h > 0
    pos = (Fraction(x if facing == "E" else w-x, w), Fraction(y, h))
    # 题设整队同刻实启，故四个成员的实启时刻相同。
    launched = dict.fromkeys(roster, start)
    points = [Fraction(sum(t <= now for t in launched.values()), len(roster)) for now in samples]
    return start, pos, points


sa, pa, launched_a = choice(left["c0"], left["c1"])
sb, pb, launched_b = choice(right["c0"], right["c1"])
assert left["c1"]["order"] == right["c1"]["order"] and (sa, sb) == (12000, 13000)
assert launched_a == launched_b == [0, 1, 1, 1]
phase = abs(Fraction(sa-anchor, cut-anchor) - Fraction(sb-anchor, cut-anchor))
dx, dy = [abs(x-y) for x, y in zip(pa, pb)]
assert dx == dy == Fraction(1, 10)  # 仅此例两轴差相等，欧氏距离除以根号二恰为 dx


def distance(a, b):
    effort = Fraction(sum(abs(x-y) for x, y in zip(a, b)), len(samples))
    return sum(Fraction(w) * component
               for w, component in zip(reg["weights"], (0, phase, dx, effort)))


actual_distance = distance(launched_a, launched_b)
threshold = Fraction(reg["tau"])
assert actual_distance == Fraction(1, 25) <= threshold


def execution(start, stop):
    assert type(stop) is int and start < stop <= end
    return [int(start <= t < stop) for t in samples]


assert right["c2"] == {"result": "intercepted", "at": 30000}
live_a = execution(sa, left["c2"]["at"])
for stop, predicted in ((right["c2"]["at"], Fraction(1, 25)), (13500, Fraction(19, 100))):
    live_b = execution(sb, stop)
    assert live_b == ([0, 0, 0, 0] if stop == 13500 else [0, 1, 1, 1])
    wrong = distance(live_a, live_b)
    assert wrong == predicted and (wrong > threshold) == (stop == 13500)
    assert choice(right["c0"], right["c1"])[2] == launched_b
    print("F6 EY-02 截停", stop, "累计实启距离", actual_distance, "误取执行轨", wrong)

# F3 · 交存和槽位各有独立证据。先核全批资格再比实绩。
economy = js(F / "economy.json")
p = economy["plan"]
ec_cohort = runpy.run_path(str(R / "economics.py"))["cohort"]


def qualify(row, research, *, inventory=None):
    t = p["decision"]
    base = (p["wood"] if inventory is None else inventory) - p["held"] - p["price"]
    paid = row["deposit_ms"]
    unordered = paid in (None, t)
    low = base + (p["deposit"] if not unordered and paid < t else 0)
    high = low + (p["deposit"] if unordered else 0)
    net = low if low == high else None
    work = (sum if row["slots"] == 1 else max)(research)
    end = t + max(work, p["build_ms"]) + p["train_ms"]
    if end > p["deadline"] or high < 0:
        ok = False
    else:
        ok = True if low >= 0 else None
    return dict(eligible=ok, free_wood_less_price=net, earliest_ms=end)


def ec_observation(research, records):
    # 固定题设，研究工期允许另案试算。只取完整观察列，不纳入另题回收账。
    if type(records) is not list or not isinstance(research, (list, tuple)):
        raise ValueError("409")
    terms = dict(decision=100000, deadline=145000, price=80, research_ms=[20000, 30000],
                 build_ms=25000, train_ms=10000)
    if any(not same_value(p[k], v) for k, v in terms.items()):
        raise ValueError("409")
    doc = {k: economy[k] for k in ("origin", "build", "fact", "rules", "clock")}
    plan = {k: p[k] for k in ("decision", "deadline", "wood", "held", "deposit", "price", "build_ms", "train_ms")}
    rows = []
    required = ("game", "slots", "deposit_ms", "order", "start", "work_closed", "delivered")
    optional = ("building_done", "tech_done", "first_work")
    for row in records:
        if type(row) is not dict or set(row).difference(required, optional, {"net_delta_wood"}):
            raise ValueError("409")
        v = {k: row[k] for k in required}
        v.update({k: row[k] for k in optional if k in row})
        rows.append(v)
    return dict(doc, plan=dict(plan, research_ms=list(research)), rows=sorted(rows, key=lambda r: r["game"]))


def ec(research, records):
    return ec_inventory(research, records, p["wood"])


def ec_inventory(research, records, inventory):
    # 仅供已获权完整观察。原局矛盾或名册缺损整批退回，不留局部结果。
    try:
        doc = ec_observation(research, records)
        doc["plan"]["wood"] = inventory
        verified = ec_cohort(doc)
    except (KeyError, ValueError, IndexError, TypeError, OverflowError):
        raise ValueError("409") from None
    records, research = doc["rows"], doc["plan"]["research_ms"]
    latest = p["deadline"] - p["build_ms"] - p["train_ms"]
    group = {r["game"]: qualify(r, research, inventory=inventory) for r in records}
    assert len(group) == len(records)
    for r in records:
        x = group[r["game"]]
        started = r["start"]
        assert started is None or type(started) is int
        assert type(r["work_closed"]) is bool
        if not x["eligible"]:
            use = "na"
        elif started is not None and p["decision"] <= started <= latest:
            use = "yes"
        else:
            # 本题 work_closed 是同局、同任务、整个实启闭窗的完整证明。
            use = "no" if r["work_closed"] else "unknown"
        x.update(match=r["game"], adopt=use,
                 on_time=None if r["delivered"] is None else r["delivered"] <= p["deadline"])
    for row in verified["rows"]:
        if any(not same_value(row[k], v) for k, v in group[row["match"]].items()):
            raise ValueError("409")
    for key, result in zip(("adoption", "appearance", "arrival"), measure(group)[0]):
        if not same_value(verified["score"][key], result if result is not None else [0, 0]):
            raise ValueError("409")
    return group


ledger = economy["rows"]
assert p["deadline"] - p["build_ms"] - p["train_ms"] == 110000
er1 = ec(p["research_ms"], ledger)
er2 = ec([p["research_ms"][0], 36000], ledger)
for r in cases["expansion"]["response"]["data"]["rows"]:
    assert all(r[k] == v for k, v in er1[r["match"]].items()), r["match"]
assert measure(er1)[0] == ([1, 2], [1, 2], [2, 3])
assert measure(er2)[0] == (None, None, None)
assert all(x["eligible"] is False for x in er2.values())
assert er2["EC-04"]["free_wood_less_price"] is None
assert {r["earliest_ms"] for r in er2.values()} == {146000, 166000}
assert qualify(dict(economy["rows"][0], deposit_ms=100001), p["research_ms"])["free_wood_less_price"] == -20
seen("economy", 170, 61, "M07", contains=("采用1/2·按期2/3", "合格01、05、06"))
seen("economy", 191, 61, "K02", contains=("采用—·按期—", "同刻先后仍待核"))
seen("economy", 199, 61, "M04", contains=("EC-05", "实启覆盖不全", "原字段start"))
seen("economy", 203, 61, "M04", contains=("EC-05", "143000", "首件按期"))
seen("economy", 208, 61, "M04", contains=("EC-06", "原字段start", "111000", "110000"))
seen("economy", 211, 61, "M04", contains=("EC-06", "首件迟交", "不能由此推断"))
print("F3 ER1", measure(er1)[0], "ER2", measure(er2)[0])

# C9 独立假设。与 checks/economy.cjs 的十项业务输入对读，不计新增页面操作。
for start, expected in ((111000, "late"), (100000, "inside"), (110000, "inside"),
                        (110001, "late"), (None, "absent")):
    for closed in (False, True):
        trial = [dict(r, start=start, work_closed=closed) if r["game"] == "EC-06" else r for r in ledger]
        calculated = ec(p["research_ms"], trial)
        ratios, _, (yes, no, timely, observed, matches) = measure(calculated)
        verdict = "yes" if expected == "inside" else "no" if closed else "unknown"
        count = {"yes": [2, 2], "no": [1, 2], "unknown": [1, 1]}[verdict]
        assert calculated["EC-06"]["adopt"] == verdict and calculated["EC-06"]["on_time"] is False
        assert ratios == (count, count, [2, 3])
        assert timely == {"EC-01", "EC-05"} and observed == timely | {"EC-06"}
        assert matches == yes | no == ({"EC-01"} if verdict == "unknown" else {"EC-01", "EC-06"})
        assert all(calculated[k] == er1[k] for k in er1 if k != "EC-06")
        print("F3 EC-06 另案", start, closed, verdict, ratios)
assert ledger == js(F / "economy.json")["rows"]


def recovery(values):
    # 独立题。首投和分段常值覆盖已证，每隔 10000 ms 一点，含末点。
    first = stable = after = None
    for i, v in enumerate(values):
        if v >= 0:
            if first is None:
                first = i * 10000
            if stable is None:
                stable = i * 10000
            if after is None and any(w < 0 for w in values[:i]):
                after = i * 10000
        else:
            stable = None
    return first, stable, after


e3 = [-60, 10, -5, 20]
assert recovery(e3) == (10000, 30000, 10000)
assert recovery(e3[:3]) == (10000, None, 10000)
assert recovery([0, 10, -5, 20]) == (0, 30000, 30000)
seen("economy", 43, 59, "M05", contains=("首次非负10秒", "持续非负30秒"))
seen("economy", 46, 59, "M05", contains=("持续非负期内无",))

# 以下独立输入按 13B3-class、13B2、13B3-method、13B4-team 和 13B4-series 复建
def intersection(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def feedback(event):
    return None if event is None else event < 160000


assert intersection((140000, 160000), (144000, 155000)) == 11000
assert [feedback(x) for x in (159500, 160000, 162000, None)] == [True, False, False, None]
seen("lesson", 644, 81, "K04", contains=("162 秒确认 · 晚 2 秒", "152 秒脱险 · 提前 3 秒"))
seen("lesson", 650, 81, "M04", contains=("确认待核", "152 秒脱险 · 提前 3 秒"))


def hit(t, building):
    if t is None:
        return None
    channels = [(8 + 2*(t >= 5000), 3)] + ([(6, 2)] if building else [])
    return max(1, 3 * sum(max(a-b, 0) for a, b in channels) // 2)


for target, pos in ((True, 107), (False, 109)):
    for i, t in enumerate((4999, 5000)):
        seen("wiki", pos+i, 72, "W03", [f"{t} 毫秒", f"＝{hit(t, target)} hp"])
assert hit(None, True) is None
for aggregate, no in ((max, 87), (sum, 89)):
    ms = 12000 + aggregate([20000, 30000])
    seen("wiki", no, 69, "W03", contains=(f"{ms//1000} 秒", f"{abs(45000-ms)} 毫秒"))
assert [5000+12000-done+30000 for done in (1999, 2000)] == [45001, 45000]


def pressure(restore, costs):
    lo, hi = restore[0]-26, restore[1]-22
    net = 70 - sum(costs) if costs else None
    verdict = ("停" if hi <= 0 or (net is not None and net <= 0) else
               "待核" if lo <= 0 or net is None else "候选")
    return lo, hi, net, verdict


a, b = (20, 15, 10), (35, 20, 20)
assert pressure((28, 35), a) == (2, 13, 25, "候选")
assert pressure((18, 25), a) == (-8, 3, 25, "待核")
assert pressure((18, 25), b) == (-8, 3, -5, "停")
assert pressure((28, 35), None) == (2, 13, None, "待核")
seen("economy", 421, 63, "M05", contains=("2～13秒", "净增+25"))
seen("economy", 439, 63, "M05", contains=("−8～3秒", "净增−5", "停此线"))

assert intersection((20,32), (28,36)) == 4 and intersection((20,32), (32,36)) == 0
assert [30000 - 4000 - max(20000, t) for t in (26000,26001)] == [0, -1]
seen("team", 144, 93, "B03", contains=("余 0 秒",))
seen("team", 147, 93, "B03", contains=("晚 1 毫秒",))
seen("team", 148, 93, "B03", contains=("停止承诺",))


def deviation(first_paid, repeated, second_paid):
    delays = (second_paid-730000, 751000-750000)
    if first_paid is None or not repeated:
        return None, delays
    due = [("P1", first_paid-720000), ("P2", delays[0]), ("Arr", delays[1])]
    return next((key for key, v in due if v > 0), None), delays


assert deviation(720000, True, 732000) == ("P2", (2000, 1000))
assert deviation(None, True, 732000) == (None, (2000, 1000))
assert deviation(720000, True, 730000)[0] == "Arr"
assert deviation(720000, True, 730001)[0] == "P2"
seen("series", 320, 100, "B04", contains=("首差 · 第二笔晚 2 秒", "缺 20 木"))
seen("series", 349, 100, "B04", contains=("首差待核", "晚 2 秒", "晚 1 秒"))
seen("series", 354, 100, "B04", contains=("首差待核", "晚 2 秒", "晚 1 秒"))
for start in (402, 432):
    seen("lesson", start, 82, "K05", contains=("不得提前揭晓", "已锁 1/2 房"))
    seen("lesson", start+11, 82, "K05", contains=("尚缺全员许可",))
    seen("lesson", start+12, 82, "K05", contains=("已锁 2/2 房",))
    seen("lesson", start+13, 82, "K05", contains=("全员和主持许可已核",))
    seen("lesson", start+14, 82, "K05", contains=("本轮已统一揭晓", "162 秒确认"))

# C9 信心错误在提交前拦截。纠正、另存、换席与失权都不改写原答。
confidence_error = dict(focus=True, invalid=True, linked=True, alert="alert", live="assertive",
                        visible="请填写 0 至 100 之间的整数信心", pending=0)
for no in (755, 758, 759, 760, 761, 762, 763, 764, 770):
    seen("lesson", no, 80, "K04", confidence_error)
seen("lesson", 757, 80, "K04", [True, "101"])
seen("lesson", 767, 80, "K04", dict(confidence_error, visible="请填写选择理由或缺失依据"))
seen("lesson", 771, 80, "K04", [0, 0])
seen("lesson", 772, 80, "K04", contains=("信心 100%", "先保两线"))
seen("lesson", 773, 80, "K04", contains=("已锁答", "等待揭晓"))
seen("lesson", 778, 81, "K04", contains=("信心 100%", "已另存", "区分下令和确认"))
seen("lesson", 780, 81, "K01", {"actual": ["空工作区"], "leaks": []})
seen("lesson", 810, 80, "M04", {"actual": ["当前内容不可用"], "leaks": []})
seen("lesson", 813, 80, "K04", ["", "", 0])
for no in (815, 819):
    seen("lesson", no, 82, "K05", confidence_error)
for no in (818, 826):
    seen("lesson", no, 82, "K05", ["", ""])
seen("lesson", 820, 82, "K05", [0, 0])
seen("lesson", 821, 82, "K05", contains=("乙原答", "信心 0%"))
seen("lesson", 824, 82, "K05", contains=("已锁 1/2 房", "原答 1/2 份"))

# 09E 的拟发投影、模拟重试与费用按三例单独验
def fingerprint(v):
    b = json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(b).hexdigest()


sample = model["model_example"]
packet = sample["packet"]
assert sample["adapter"]["simulation"] and sample["adapter"]["send_key"] is None
assert fingerprint(sample["reply"]) == sample["adapter"]["raw_sha256"]
evidence = packet["evidence"]
head = packet["head"]
assert head["cut_ms"] == first and head["observer"] == "A"
assert [r["id"] for r in evidence] == list("abcd")
assert head["evidence_sha256"] == fingerprint(evidence)
assert evidence[-1]["delivered_ms"] == first and evidence[1]["travel_ms"] == c["travel_ms"]
assert set(sample["reply"]["answers"][0]["support"]) == set(packet["items"][0]["refs"])
assert "1510000" not in str(packet) and "1582000" not in str(packet)
assert fingerprint(evidence + [{"id": "e", "seen_ms": c["seen_ms"]}]) != head["evidence_sha256"]

sim = model["attempt_example"]


def dispatch(events):
    issued = []
    unknown = False
    for e in events:
        if e["elapsed_ms"] >= sim["deadline_elapsed_ms"]:
            break
        if e["event"] == "mock_dispatch" and not unknown and len(issued) < sim["attempt_limit"]:
            issued.append(e["elapsed_ms"])
            unknown = True
        elif e["event"] == "confirmed_not_accepted":
            unknown = False
    return issued


assert dispatch(sim["events"]) == [50, 2850]
assert dispatch([e for e in sim["events"] if e["event"] != "confirmed_not_accepted"]) == [50]
b = model["account_example"]
free = b["cap"] - b["settled_net"] - b["held"]
assert b["deny"] > free >= b["reserve"]
estimate = sum(x * y for x, y in zip(b["usage_k"], b["rate_per_k"])) + b["extras"]
balance = free - b["actual"] + b["reversal"]
assert (free, free-b["reserve"], estimate, balance) == (50, 10, 14, 37)
lat = sorted(b["latency_fixture_ms"])
assert [lat[(q*len(lat)+99)//100-1] for q in (50, 95)] == [50, 90]

# D08 · 固定 ER1 的合成观察，另验回执复核顺序。digest 只比较获准观察列。
def ec_recheck(allowed, records, previous):
    if allowed is not True:
        return 403
    try:
        ec(p["research_ms"], records)
    except ValueError as error:
        assert str(error) == "409"
        return 409
    revision = fingerprint(ec_observation(p["research_ms"], records))
    return 200 if revision == previous else 410


def ec_trial(game, **changes):
    return [dict(r, **changes) if r["game"] == game else r for r in ledger]


def pay_prefix(row):
    # 单局已获权，仅读决定时可知的题设、槽位与交存。后效不能进入摘要。
    t, paid = p["decision"], row["deposit_ms"]
    visible = {k: p[k] for k in ("decision", "deadline", "wood", "held", "price", "research_ms", "build_ms", "train_ms")}
    credit = "pending" if paid in (None, t) else "credited" if paid < t else "not_credited"
    if credit == "credited":
        visible.update(credited_at=paid, deposit=p["deposit"])
    return dict(match=row["game"], slots=row["slots"], credit=credit, plan=visible)


bound = fingerprint(ec_observation(p["research_ms"], ledger))
assert ec_recheck(True, ledger, bound) == 200
assert ec_recheck(True, ledger[::-1], bound) == 200
assert ec_recheck(True, ec_trial("EC-01", net_delta_wood=[]), bound) == 200
prefix = pay_prefix(ledger[0])
assert all(same_value(v, cases["pay_early"]["response"]["data"][k]) for k, v in prefix.items())
assert pay_prefix({k: ledger[0][k] for k in ("game", "slots", "deposit_ms")}) == prefix
for paid in (None, 100000, 100001):
    hidden = pay_prefix(dict(ledger[0], deposit_ms=paid))
    assert hidden != prefix and hidden["credit"] == ("not_credited" if paid == 100001 else "pending")
    assert "credited_at" not in hidden["plan"] and "deposit" not in hidden["plan"]
assert pay_prefix(dict(ledger[0], deposit_ms=100002)) == hidden
for start, closed in product((99999, 99998), (False, True)):
    bad = ec_trial("EC-06", start=start, work_closed=closed)
    assert ec_recheck(False, bad, bound) == 403
    assert ec_recheck(True, bad, bound) == 409
    assert ec_recheck(True, bad, None) == 409
    try:
        ec([20000, 36000], bad)
    except ValueError as error:
        assert str(error) == "409"
    else:
        raise AssertionError("ER2 不合格也须先验原轨")
    print("F3 EC-06 倒序", start, closed, "409")

faults = (dict(order=True), dict(order=101001), dict(start=-1), dict(start=99999),
          dict(start=126001), dict(work_closed=1), dict(building_done=100500),
          dict(building_done=130001), dict(tech_done=True), dict(tech_done=130001),
          dict(first_work=129999), dict(first_work=140001), dict(delivered=True), dict(delivered=120000))
for change in faults:
    bad = ec_trial("EC-01", **change)
    assert ec_recheck(True, bad, bound) == 409
    assert pay_prefix(bad[0]) == prefix
assert ec_recheck(True, ledger[:-1], bound) == 409
assert ec_recheck(True, ledger[:-1] + [ledger[0]], bound) == 409
assert ec_recheck(True, ec_trial("EC-02", tech_done=99999), bound) == 409
assert ec_recheck(True, ec_trial("EC-01", first_work=None, tech_done=140001), bound) == 409
assert ec_recheck(True, ec_trial("EC-01", delivered=None, tech_done=130001), bound) == 409
for at in (100000, 126001):
    assert ec_recheck(True, ec_trial("EC-01", tech_done=at), bound) == 410
assert ec_recheck(True, ec_trial("EC-05", work_closed=True, tech_done=110000), bound) == 410
for field, at, closed in product(("delivered", "building_done", "first_work"), (110000, 110001), (False, True)):
    trial = ec_trial("EC-05", work_closed=closed, **{field: at})
    if closed and at == 110000:
        assert ec_recheck(True, trial, bound) == 409
        print("F3 EC-05 闭窗查空冲突", field, at, "409")
    else:
        test05 = ec(p["research_ms"], trial)
        assert test05["EC-05"]["adopt"] == ("no" if closed else "unknown")
        adoption = [1, 3] if closed else [1, 2]
        assert measure(test05)[0] == (adoption, adoption, [2, 3])
        print("F3 EC-05 另案", field, at, closed, measure(test05)[0])

# 撤的是单列证据，仍有权读合法新修订。另案撤整个授权，先停止读取。
def revise_ec(changed):
    assert ec_recheck(False, changed, bound) == 403
    assert ec_recheck(True, changed, bound) == 410
    current = fingerprint(ec_observation(p["research_ms"], changed))
    assert ec_recheck(True, changed, current) == 200
    return measure(ec(p["research_ms"], changed))[0]


assert revise_ec(ec_trial("EC-06", work_closed=False)) == ([1, 1], [1, 1], [2, 3])
assert revise_ec(ec_trial("EC-05", delivered=None)) == ([1, 2], [1, 2], [1, 2])
assert revise_ec(ec_trial("EC-06", deposit_ms=None)) == ([1, 1], [1, 1], [2, 2])
assert revise_ec(ec_trial("EC-06", delivered=146001)) == measure(er1)[0]
assert revise_ec(ec_trial("EC-06", start=100000)) == ([2, 2], [2, 2], [2, 3])
assert ledger == js(F / "economy.json")["rows"] and ec(p["research_ms"], ledger) == er1

# 09E p1 合成包只查重判前的证据依赖，不模拟授权签发或模型回答。
answer = sample["reply"]["answers"][0]
required = set(answer["support"] + answer["contrary"])
reduced = [v for v in evidence if v["id"] != "d"]
assert required - {v["id"] for v in reduced} == {"d"}
assert fingerprint(reduced) != head["evidence_sha256"]
assert fingerprint(evidence) == head["evidence_sha256"] and sample["adapter"]["send_key"] is None
print("F3 旧键、补证、隔离前缀通过。09E 撤 d 不再支持原答")


# C9 · 五个本人行的直达、先开本行、先开他行分别核，不能靠返回焦点代替展开。
base_filters = ["G2", "斥候", True]
for pos, slot, action, target, details in (
    (155, "knowledge", "继续读外路启动窗口", "K01", ["外路启动窗口", "25:18"]),
    (170, "report", "续读报告", "M06", ["F303", "续投令"]),
    (185, "exercise", "继续复习", "K04", ["题三 · 已见，只复习", "149 秒"]),
    (203, "plan", "重开赛前计划", "B01", ["计划 P@1", "SER-3@1", "SET@1"]),
    (218, "branch", "重开渡口分支", "B01", ["预置版 1", "25:22", "西坡 2 倍"]),
):
    for prior in ([], [slot], ["knowledge" if slot == "report" else "report"]):
        seen("owner", pos, 101, "W01", base_filters)
        seen("owner", pos+1, 101, "W01", [action, prior, True])
        seen("owner", pos+2, 101, target, ["#"+target, details])
        if slot == "exercise":
            seen("owner", pos+3, 101, target, True)
            pos += 1
        restored = dict(desk="我的学院", action=action, row=slot, slot="svAt-"+slot,
                        expanded=True, detail=True, active=True, inside=True, hit=True, ring=True, frame=True, note="")
        seen("owner", pos+3, 101, "W01",
             [restored, sorted(set(prior + [slot])), base_filters], focus="svContinue")
        seen("owner", pos+4, 101, "W01", ["#W01", True, base_filters], focus="access")
        pos += 5
seen("lesson", 870, 80, "K01", ["#K01", 1], focus="access")
seen("lesson", 871, 80, "M01", ["#M01", False, True], focus="home")


# R4 · q8 只登记到齐时刻。单独核同版同任务的 C1 计划和 C3 到场原件。
vectors = js(F / "09C-vectors.json")
common = vectors["common"]
cells = {r["id"]: r for r in vectors["responses"] if r["status"] == "OK"}
receipt = cells["C1"]["cells"]
plan = receipt["plan"]
arrival_ref, = cells["C3"]["cells"]["arrival"]
arrival_proof = cells["C3"]["proofs"][arrival_ref]
q8 = outbound["result"]["row"]["after"]
assert q8 == dict(arrived_ms=c["arrived_ms"], evidence=["E08.arrive"])
assert "target" not in q8 and plan["target"] == "G/inside"
assert plan["arrive_by_ms"] == c["deadline_ms"] and plan["inclusive"] is True
assert receipt["seen"] == c["seen_ms"] and receipt["msg"][0]["delivered_ms"] == c["delivered_ms"]
assert c["delivered_ms"] - c["seen_ms"] == 2000
assert "seen" not in vectors["support"]["cue"] and vectors["support"]["cue"] == ["msg"]
assert common["clock"] == "game-ms" and receipt["free"]["units"] == common["units"] == c["actors"]
assert cells["C3"]["cells"]["gate"] == c["breach_ms"]


def same_arrival(source, proof):
    return all(same_value(source[k], v) for k, v in dict(
        game="FG-01", build="G1", fact="F1", side=c["seat"], task_root=c["task_root"],
        units=c["actors"], clock="game-ms").items()) and same_value(proof, dict(
            kind="arrival", target=plan["target"], units=c["actors"], task_root=c["task_root"],
            at_ms=q8["arrived_ms"], locator="E08/arrival"))


assert same_arrival(common, arrival_proof)
for mismatch in (dict(target="F"), dict(target="G/outside"), dict(target="G"),
                 dict(task_root="FG-01/B/1"), dict(units=c["actors"][:-1]), dict(at_ms=1582001)):
    assert not same_arrival(common, arrival_proof | mismatch)
for mismatch in (dict(side="B"), dict(build="G2")):
    assert not same_arrival(common | mismatch, arrival_proof)
assert "四骑于 26:22 实到东门内侧" in (D / "11-knowledge" / "11D1.md").read_text(encoding="utf8")
seen("report", 9498, 27, "M04", [["C1.plan", c["task_root"], "首代 a9～a12", "东门内侧 G/inside",
                                  "1560000 毫秒含等"], "E06.a", "四骑比计划交接时刻晚到 22 秒。"])


def trial_both(no, actual, route="M04"):
    # 正文和可访问性树分别有匹配项及禁止项检查。
    seen("trial", no, 45, route, [[actual, []], [actual, []]])


on_site = ["26:22", "东门内侧 G/inside", "晚交接 22 秒", "晚破口 12 秒", "实隔 42 秒"]
trial_both(564, on_site + ["C3.arrival", c["task_root"], "渡口 · 仅为手选场景"])
trial_both(565, ["E08.order", "E08.accept", "E08.start", "E08.arrive", "1540000", "1582000"])
trial_both(566, ["未取地点"] + on_site[2:4])
trial_both(567, ["26:22", "晚破口 12 秒", "实隔 42 秒"])
trial_both(568, ["F411.1", "F412.2", "12 秒"], "M06")
trial_both(569, ["F411.1", "F413.1", "22 秒"], "M06")
for no in (570, 574):
    trial_both(no, ["最迟 25:18", "余 6 秒"], "K02")
    trial_both(no+1, ["原时限讲解暂停"], "K02")
trial_both(572, ["25:10", "25:12", "时龄 2000 毫秒"])
trial_both(573, ["有效首报", "25:12", "时龄停用"])
trial_both(576, ["25:10", "时龄停用"])
trial_both(577, ["25:40", "26:00"])
trial_both(578, ["四项登记缺件"])
trial_both(583, ["命令根 m1", "25:40"], "M07")
trial_both(584, ["F409.4"], "M06")
trial_both(587, ["晚交接 22 秒", "实隔 42 秒"])
for no in (588, 594, 600, 606, 612, 618, 624, 630):
    first_bad = 581 if no == 588 else no-4
    trial_both(first_bad, ["25:40", "26:00"])
    trial_both(first_bad+1, ["25:40"])
    seen("trial", no-3 if no == 588 else no-2, 45, "M04", True)
    trial_both(no-2 if no == 588 else no-1, ["25:40"])
    trial_both(no, on_site)
trial_both(579, on_site)
trial_both(632, on_site)
trial_both(633, ["旧引文已停用", "F413.1"], "M06")
trial_both(634, ["F411.1", "四骑于 26:22 抵达东门内侧。"], "M06")
seen("trial", 635, 45, "M04", ["E08.arrive", "true"])
seen("trial", 636, 45, "M07", ["Ferry-1-withdraw", "4/5", "3/4", "3/5", "−1/3"])
seen("trial", 637, 45, "K02", [True, False])


# C9 扩展题。改变库存另取副本，不能用固定 80 木的单一假设回答。
for game, patch in (
    ("EC-05", dict(tech_done=99999, delivered=None)), ("EC-05", dict(tech_done=143001)),
    ("EC-05", dict(tech_done=142001, first_work=142000)), ("EC-05", dict(order=143001)),
    ("EC-06", dict(start=True)), ("EC-06", dict(work_closed=1)), ("EC-06", dict(surplus=12)),
    ("EC-03", dict(order=102000, start=101000)),
):
    assert ec_recheck(True, ec_trial(game, **patch), bound) == 409
for game, patch in (("EC-05", dict(tech_done=143000)), ("EC-05", dict(building_done=143000, first_work=143000)),
                    ("EC-04", dict(deposit_ms=None))):
    assert measure(ec(p["research_ms"], ec_trial(game, **patch)))[0] == measure(er1)[0]
for closed in (False, True):
    for tech in (None, 110000, 110001):
        t05 = ec_trial("EC-05", work_closed=closed, tech_done=tech)
        assert measure(ec(p["research_ms"], t05))[0][0] == [1, 3 if closed else 2]

expected_stock = {
    69: ((0, 6, 0), None, None),
    70: ((3, 2, 1), [1, 2], [2, 3]),
    99: ((3, 2, 1), [1, 2], [2, 3]),
    100: ((5, 1, 0), [1, 3], [2, 3]),
    80: ((3, 2, 1), [1, 2], [2, 3]),
}
for wood, (counts, adopted, ontime) in expected_stock.items():
    variant = ec_inventory(p["research_ms"], ledger, wood)
    states = [v["eligible"] for v in variant.values()]
    assert tuple(states.count(s) for s in (True, False, None)) == counts
    assert measure(variant)[0] == (adopted, adopted, ontime)
    print("F3 库存", wood, "合格、不合格、待核", counts, "三率", measure(variant)[0])


# D03、D09 · 独立驻入原题。只读取冻结的四个快照，转属或重建只改第二点起的副本。
station_case = js(D.parents[1] / "outputs/design-pilot/kpx-01/10/0001/out/scenarios.json")
station = station_case["garrison"]
nearby = station_case["near"]


def garrison(events=(), *, add_entry=False, records=station):
    owner, generation, alive = "A", 1, True
    for step in events:  # 事件顺序只覆盖第一与第二次读点之间
        if step in ("A", "B") and step != owner and alive:
            owner = step
        elif step == "destroy" and alive:
            alive = False
        elif step == "rebuild" and not alive:
            generation, owner, alive = generation+1, "A", True
        else:
            raise ValueError("转属或生灭先后无据")
    if add_entry and not (alive and owner == "A" and generation == 2):
        raise ValueError("b2 未证在场")
    if len(records) != 4:
        return None
    counts = []
    for index, sample in enumerate(records):
        if not sample or not sample.get("eligible") or sample.get("inside") is None:
            return None
        active = set(sample["eligible"])
        inside = set(sample["inside"])
        if index > 0:
            if "b1" not in active:
                return None  # 只支持以原 b1 为基准的改题
            active.remove("b1")
            if owner == "A" and alive:
                active.add(f"b{generation}")
            if index == 1 and add_entry:
                inside.add("b2")
        if not active:
            return None
        counts.append((len(inside & active), len(active)))
    # 此题两条令序等长，只有一个替换。归一化后两轴等差，距离恰等于单轴差。
    one, two = nearby["orders"]
    assert len(one) == len(two) == 4 and sum(x != y for x, y in zip(one, two)) == 1
    u, v = (Fraction(x, duration) for x, duration in nearby["phases"])
    xy1, xy2 = ((Fraction(x, w), Fraction(y, h)) for x, y, w, h in nearby["xy"])
    sx, sy = [abs(a-b) for a, b in zip(xy1, xy2)]
    assert sx == sy and len(nearby["other"]) == len(nearby["weights"]) == 4
    gap = sum(abs(Fraction(*q)-Fraction(r)) for q, r in zip(counts, nearby["other"])) / 4
    parts = (Fraction(1, len(one)), abs(u-v), sx, gap)
    return counts, parts, sum(Fraction(w)*d for w, d in zip(nearby["weights"], parts))


def replay_garrison():
    before_events = fingerprint([station, nearby])
    base = garrison()
    assert base[0] == [(1, 4), (2, 4), (2, 5), (0, 4)]
    assert base[1] == (Fraction(1, 4), Fraction(1, 10), Fraction(1, 5), Fraction(1, 10))
    assert base[2] == Fraction(nearby["tau"]) == Fraction(9, 50)
    assert garrison(["B", "A"]) == base
    away = garrison(["B"])
    assert away[0] == [(1, 4), (1, 3), (2, 4), (0, 3)] and away[2] == Fraction(29, 150)
    reborn = garrison(["destroy", "rebuild"])
    assert reborn[0][1] == (1, 4) and reborn[2] == Fraction(77, 400)
    assert garrison(["destroy", "rebuild"], add_entry=True) == base
    assert garrison(records=[station[0], dict(station[1], eligible=[]), *station[2:]]) is None
    assert garrison(records=station[:3]) is None
    assert fingerprint([station, nearby]) == before_events and garrison() == base


# D09 · 同一进程里重复取七窗、动作、库存、错件和原件，不准把试算写回任一原场景。
assert set(rows) == set("abcdefg")
before = fingerprint([rows, trials, early, economy, vectors])
for cycle in range(2):
    for name, changes in trials.items():
        after_change = {k: evaluate(r | changes.get(k, {})) for k, r in rows.items() if changes.get(k, {}) is not None}
        assert measure(after_change) == tally[name]
        replay_garrison()
        assert distance(choice(left["c0"], left["c1"])[2], choice(right["c0"], right["c1"])[2]) == Fraction(1, 25)
        assert ec_recheck(True, ec_trial("EC-06", start=99999), bound) == 409
        assert measure(ec_inventory(p["research_ms"], ledger, 100))[0][0] == [1, 3]
        assert ec(p["research_ms"], ledger) == er1 and same_arrival(common, arrival_proof)
        assert before == fingerprint([rows, trials, early, economy, vectors])
assert p["wood"] == 80 and economy == js(F / "economy.json") and early == js(R / "10C.json")

# C9 · 同一宽度组内换向，实际视口按每一条复核。mark 是原数，不重计 check。
def at_view(role, width, no, page, view, *, ac=101, mark=False, focus=None):
    rec = log(role, width)[no-1]
    assert (rec["kind"], rec["id"], rec["route"]) == (
        "mark" if mark else "check", f"AC{ac:03}", "#"+page), (role, width, no)
    assert same_value(rec["viewport"], view), (role, width, no, rec["viewport"])
    if focus is not None:
        assert rec["focus"][2] == focus, (role, width, no, rec["focus"])
    if not mark:
        assert same_value(rec["actual"], rec["expected"])
        checks[width] += 1
    return rec["actual"]


def visible_y(raw, height):
    top, bottom, *lines, y0, y1, row_height = raw
    return (all(type(x) in (int, float) for x in (top, bottom, y0, y1, row_height)) and
            0 <= top <= y0 < y1 <= bottom <= height and row_height > 0 and bool(lines)
            and all(type(a) in (int, float) and type(b) in (int, float) and top <= a < b <= bottom
                    for a, b in lines))


def visible_box(port, rect, pad=0):
    left, upper, right, lower = port
    a, b, c, d = rect
    return (all(type(x) in (int, float) for x in port + rect) and
            left <= a-pad and a < c and c+pad <= right and upper <= b-pad and b < d and d+pad <= lower)


# 第 03 章 B 的已发生时差独立于第 04 章 A 的计划余量。先锁句和原证，再核返回。
f303, = [x for x in claims if x["claim"] == "F303.1"]
assert (f303["sentence"], f303["subject"], f303["unit"], f303["phase"]) == ("F303", "B", "03b", "process")
assert f303["support"].split() == ["E04.order", "E05.destroy"]
source = D.parents[1] / facts["source"]
assert digest(source) == facts["sha256"]
source_lines = source.read_text(encoding="utf8").splitlines()
ordered, destroyed = [source_lines[facts["atoms"][atom]["line"]-1] for atom in f303["support"].split()]
assert "24:18 对后续器械下达独立生产指令 p2" in ordered
assert "24:08 与 24:24 的两条摧毁记录分别指向 r1、r2" in destroyed
assert ordered.index("24:18") < ordered.index("24:54 新车 r4 交付")


def order_lead(order_ms, destruction_ms):
    if order_ms is None or len(destruction_ms) != 2 or None in destruction_ms:
        return None
    return max(destruction_ms)-order_ms


def game_ms(stamp):
    minutes, seconds = map(int, stamp.split(":"))
    return (60*minutes+seconds)*1000


p2_order = game_ms(ordered.split("玩家二在 ")[1][:5])
wrecks = [game_ms(stamp) for stamp in ("24:08", "24:24")]
assert order_lead(p2_order, wrecks) == latest-first == 6000
assert order_lead(p2_order, wrecks[:1]) is None
assert order_lead(None, wrecks) is None
assert order_lead(game_ms("24:54"), wrecks) == -30000
for withdrawn, stopped, independent in (("E04.order", "F303.1", "F404.4"), ("E05.destroy", "F303.1", "F404.4"),
                                        ("E06.d", "F404.4", "F303.1")):
    users = {claim for claim, source_key in edges if source_key == withdrawn}
    assert stopped in users and independent not in users


for width in (390, 1440):
    narrow, landscape = [390, 844], [844, 390]
    startup = narrow if width == 390 else [1440, 900]
    points = at_view("owner", width, 246, "W01", narrow, mark=True, focus="access")
    assert len(points) == 12
    for offset, (slot, view, geom) in enumerate(points):
        wanted = ("knowledge", "report", "plan", "branch")[offset//3]
        actual_view = startup if offset == 0 else landscape if offset%3 == 1 else narrow
        assert slot == wanted and same_value(view, actual_view) and visible_y(geom, view[1])
        proof = at_view("owner", width, 233+offset, "W01", actual_view, focus="svContinue")
        action_name = ("继续读外路启动窗口", "续读报告", "重开赛前计划", "重开渡口分支")[offset//3]
        assert log("owner", width)[232+offset]["focus"][3] == action_name
        assert same_value(proof, [wanted, actual_view, [wanted, *([True]*7), "17.5px", ""]])
    assert same_value(at_view("owner", width, 245, "W01", narrow, focus="access"), ["#W01", "G2", "斥候", True])
    report_geom = points[4][2]
    assert report_geom[0] == report_geom[2][0] == 97.40625
    assert report_geom[1] == 389.40625 and report_geom[-2] == 370.171875
    assert not visible_y(report_geom[:2] + [[90.40625, 111.40625]] + report_geom[3:], 390)
    assert not visible_y(report_geom[:2] + [[97.390625, 118.390625]] + report_geom[3:], 390)

    # M04 的另一趟。只配同一组同一动作的原始位置及紧跟的判读。
    assert at_view("common", width, 949, "M04", startup) == ["续读报告", ["knowledge"], "第八版短记"]
    assert same_value(at_view("common", width, 950, "M06", startup), ["#M06", ["F303", "6 秒"], 0])
    home_row = at_view("common", width, 951, "M04", startup, mark=True, focus="svContinue")
    assert home_row["location"] == ["report", "svAt-report", "续读报告"] and home_row["note"] == ""
    assert all(home_row[k] is True for k in ("open", "readable", "active", "hit", "shown", "whole"))
    assert home_row["ring"] == 4 and visible_box(home_row["port"], home_row["bounds"], home_row["ring"])
    assert same_value(at_view("common", width, 952, "M04", startup, focus="svContinue"), [
        [1, "我的学院"], home_row["location"], True, True, True, ["knowledge", "report"],
        True, True, True, True, "", "#M04", "双汊渡口", True])
    display = at_view("common", width, 955, "M04", landscape, mark=True, focus="svContinue")
    returned = at_view("common", width, 956, "M04", landscape, focus="svContinue")
    details = ["report", "svAt-report", "双汊渡口 · 第 03 章", "续读报告", "17.5px",
               True, True, True, 4, True, True, True, True, True, "", False]
    assert same_value(display["facts"], details) and display["view"] == landscape
    assert display["header"] == "sticky" and display["visible"] == [0, 1]
    assert len(display["details"]) == 2 and all(visible_box(display["port"], r) for r in display["details"])
    assert same_value(returned, [landscape, details, True, ["knowledge", "report"], "#M04", [1, "我的学院"]])
    assert display["text"] == home_row["text"] == "按 G1 / F1 / T1 / V1 / R1 从第 03 章 F303 续读。" + f303["segment"]
    port = display["port"]
    assert visible_box([0, 0, *landscape], port)
    assert display["headline"] and all(visible_box(port, box) for box in display["headline"])
    assert visible_box(port, display["button"], 4)
    assert display["headline"][0][1] == 116.40625 and port[3] - display["button"][3] - 4 == 0.234375
    assert not visible_box(port, display["button"][:3] + [display["button"][3]+0.25], 4)
    short_view = [320, 180]
    assert at_view("common", width, 965, "M04", short_view) is True
    assert same_value(at_view("common", width, 967, "M04", short_view), [[0, 1, 2], True, display["text"], 65])
    assert at_view("common", width, 968, "M04", short_view) is True
    assert at_view("common", width, 1058, "M04", startup) == [[], [], []]
    assert same_value(at_view("common", width, 1059, "M04", startup), [0, "", 0])

    folded_view = [156, 240]
    folded = at_view("shell", width, 640, "W01", folded_view, ac=105, mark=True, focus="svContinue")
    state = at_view("shell", width, 641, "W01", folded_view, ac=105, focus="svContinue")
    assert same_value(state, folded["checks"]) and state["rowKey"] == "report" and state["title"] == details[2]
    assert state["font"] == "17.5px" and state["action"] == ["svContinue", "report"]
    assert all(state[k] is True for k in ("open", "focus", "readable", "visible", "hit", "inkClear", "inkInside"))
    assert len(folded["ink"]) == 2 and all(visible_box(folded["area"], box) for box in folded["ink"])
    assert visible_box(folded["area"], folded["button"], 4)
    assert at_view("shell", width, 642, "W01", folded_view, focus="svContinue") == [["knowledge", "report"], ""]
    assert at_view("shell", width, 643, "W01", folded_view, ac=105) is True
    assert same_value(at_view("shell", width, 770, "W01", narrow, ac=105), ["svNote", "改选私注，焦点不能跳回", True])
    assert same_value(at_view("shell", width, 777, "M04", narrow, ac=105), [False, 0, 0, "当前内容不可用", False])


# D10 · 静态读既有 G2 契约样例，不调用旧程序。调用方改自己的返回值不回写输入。
wiki_ports = {x["request"]["request"]: x for x in js(
    D.parents[1] / "outputs/design-pilot/kpx-01/12/0002/out/ports.json") if x["request"]["request"] in ("s1", "s2")}


def wiki_hits(key):
    port = wiki_ports[key]
    q = port["request"]
    assert same_value(q["scopes"][0]["build"], dict(kind="GameBuild", id="G2", revision=1))
    assert q["query"] == dict(mode="search", term="斥候", type=None if key == "s1" else "Technology", examples=False)
    return [dict(item) for item in port["expect"]["data"]["facts"]["candidates"]]


def replay_wiki():
    hits = wiki_hits("s1")
    assert same_value(hits, [dict(kind="Technology", id="t1", revision=1), dict(kind="UnitType", id="u2", revision=1)])
    assert same_value(wiki_hits("s2"), hits[:1])
    hits[0]["revision"] = True
    assert not same_value(hits, wiki_hits("s1")) and same_value(wiki_hits("s1")[:1], wiki_hits("s2"))


def replay_motion():
    a = choice(left["c0"], left["c1"])[2]
    for at, expected in ((13500, 19), (14000, 19), (14001, 14), (17000, 14), (17001, 9), (30000, 4)):
        assert distance(execution(sa, left["c2"]["at"]), execution(sb, at)) == Fraction(expected, 100)
        assert distance(a, choice(right["c0"], right["c1"])[2]) == Fraction(1, 25)


def replay_order():
    for sequence in permutations((replay_wiki, replay_motion, replay_garrison)):
        for job in sequence:
            previous = fingerprint([wiki_ports, early, station, nearby, economy, rows])
            job()
            assert previous == fingerprint([wiki_ports, early, station, nearby, economy, rows])
            assert ec(p["research_ms"], ledger) == er1


replay_order()

# P3 依原点编号到本版 11、12 表回查；只用行号定位，不取旧验词作本轮标准。
p3 = table(N / "ownership-p3.csv")
assert len({x["点编号"] for x in p3}) == len(p3) == 108
for stage, folder, expected_size in (("11", "11-knowledge", 34), ("12", "12-wiki-data", 108)):
    registered = table(D / folder / "trace.csv")
    line_map = {x["点编号"]: int(x["009第"+stage+"行"]) for x in p3 if x["009第"+stage+"行"] != "-"}
    assert len(line_map) == len(registered) == expected_size
    assert all(registered[line-2]["点编号"] == key for key, line in line_map.items())
    if stage == "11":
        assert [line_map[k] for k in ("F53.03", "F56.01", "F59.02", "F85.01", "K7.02", "K7.03")] == [4, 10, 16, 19, 34, 35]
        assert "11D1-discovery.md#135" in registered[32]["设计"] and "11D2-choice.md#126" in registered[33]["设计"]

print("F1～8 合成题，09E 未外调。双宽实读对照条数", dict(checks))

