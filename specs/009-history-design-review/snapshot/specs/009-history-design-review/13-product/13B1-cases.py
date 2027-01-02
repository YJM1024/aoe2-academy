"""T088. Independent finite teaching examples. Read-only and offline."""
import csv
import json
import re
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent
if not __debug__:
    raise RuntimeError("Run without -O to retain checks")


def data(file):
    return json.loads((D / file).read_text(encoding="utf-8"))


def index(file):
    with (HERE / file).open(encoding="utf-8-sig", newline="") as stream:
        return {key: rest for key, *rest in csv.reader(stream)}


ac, hist = index("acceptance.csv"), index("basis.csv")
for key in ("057", "058", "059", "060", "063", "064"):
    spec = ac["AC" + key]
    assert "B1" in spec[0].split() and "M05" in spec[1].split()
    assert spec[-1] == ("契约" if key == "064" else "操作")
for key in ("041", "043", "066", "067"):
    assert hist["13H" + key][5] == "B1"


def wood(basis, before):
    if basis not in ("gross", "net") or before is None:
        return None
    return 80 - (20 if basis == "gross" else 0) + (30 if before else 0) - 80


assert [wood("gross", False), wood("gross", True), wood("net", False),
        wood(None, False), wood("gross", None)] == [-20, 10, 0, None, None]


# All endpoints here integral seconds. Compare sets of occupied one-second cells.
def work(spans, limit=60):
    if spans is None:
        return None
    return {t for t in range(limit) if any(a <= t < b for a, b in spans)}


a = work([(0, 20), (15, 30), (40, 50)])
b = work([(20, 40), (50, 55)])
b2 = work([(50, 65)])
assert (len(a), len(b), len(a & b), len(b2), len(a & b2)) == (40, 25, 10, 10, 0)
assert work(None) is None and work([]) == set() and a & b == set(range(20, 30))


# D cumulative differences, known first spend and no other breakpoints.
def times(delta):
    possible = set()
    for ledger in product(*[(-1, 0) if d is None else (d,) for d in delta]):
        positive = [i for i, d in enumerate(ledger) if d >= 0]
        def first(indices):
            return next((i * 10000 for i in indices), None)
        possible.add((first(positive), first(i for i in positive if min(ledger[i:]) >= 0),
                      first(i for i in positive if any(d < 0 for d in ledger[:i]))))
    return possible


assert times([-60, 10, -5, 20]) == {(10000, 30000, 10000)}
assert times([-60, 10, -5]) == {(10000, None, 10000)}
assert times([-60, 10, None, 20]) == {(10000, 10000, 10000), (10000, 30000, 10000)}
assert times([0, 10, -5, 20]) == {(0, 30000, 30000)}
print("AC057–059 / 13H041 wood, parallel, first/held/after-loss OK")

ec = data("09-ai-review/economy.json")
p = ec["plan"]
row, = [r for r in ec["rows"] if r["game"] == "EC-01"]
cases = data("10-cross-match/research.json")["cases"]
prefix = cases["pay_early"]["response"]["data"]
observed, = [r for r in cases["expansion"]["response"]["data"]["rows"] if r["match"] == row["game"]]
assert (prefix["actor"], prefix["source"], prefix["slot"], prefix["window"]) == ("X", "e", 1, 1)
assert (prefix["build"], prefix["fact"], prefix["rule"]) == (ec["build"], ec["fact"], ec["rules"]) == ("EC1", "EF1", "ER1")
assert prefix["plan"]["credited_at"] == row["deposit_ms"] == 99000
assert all(prefix["plan"][k] == v for k, v in p.items() if k != "latest_start")
assert not {"order", "start", "delivered", "net_delta_wood"} & prefix.keys()
assert prefix["credit"] == "credited" and prefix["match"] == row["game"]


def schedule(deposit_ms, slots, research=None):
    spare = p["wood"] - p["held"] - p["price"]
    if deposit_ms < p["decision"]:
        spare += p["deposit"]
    elif deposit_ms == p["decision"]:
        spare = (spare, spare + p["deposit"])  # same tick, order unknown
    r = research or p["research_ms"]
    assert slots in (1, 2)
    earliest = p["decision"] + max(p["build_ms"], max(r) if slots == 2 else sum(r)) + p["train_ms"]
    return spare, earliest


assert schedule(row["deposit_ms"], row["slots"]) == (observed["free_wood_less_price"], observed["earliest_ms"]) == (10, 140000)
assert schedule(100001, 2) == (-20, 140000) and schedule(100000, 2)[0] == (-20, 10)
assert schedule(99000, 1) == (10, 160000) and schedule(99000, 2, (20000, 36000)) == (10, 146000)
assert row["order"] == observed["order_ms"] == p["decision"] == 100000
assert row["start"] == observed["start_ms"] == 101000
assert row["start"] < p["deadline"] - p["build_ms"] - p["train_ms"] == observed["build_limit_ms"] == 110000
assert row["building_done"] == 126000 and row["tech_done"] == row["first_work"] == 130000
assert row["delivered"] == observed["arrival_ms"] == 140000 < p["deadline"] == 145000
print("AC060 EC-01 observed vs prefix and independent branches OK")


def check_pressure(effect, recover, ledger, floor, exit_known=True):
    diffs = [r - e for e in effect for r in recover]
    margin = (min(diffs), max(diffs))
    gain = None if ledger is None else 70 - sum(ledger)
    if margin[1] <= 0 or (gain is not None and gain <= 0) or floor < 0:
        state = "stop"
    elif margin[0] > 0 and gain is not None and exit_known:
        state = "candidate"
    else:
        state = "pending"
    return margin, gain, state


cost_a, cost_b = (20, 15, 10), (35, 20, 20)
effect, late, early = range(22, 27), range(28, 36), range(18, 26)
assert [check_pressure(effect, window, bill, 5) for window, bill in product((late, early), (cost_a, cost_b))] == [
    ((2, 13), 25, "candidate"), ((2, 13), -5, "stop"),
    ((-8, 3), 25, "pending"), ((-8, 3), -5, "stop")]
assert check_pressure(effect, range(26, 36), cost_a, 5) == ((0, 13), 25, "pending")
assert check_pressure([26], [26], cost_a, 5) == ((0, 0), 25, "stop")
assert check_pressure(effect, late, None, 5) == ((2, 13), None, "pending")
assert check_pressure(effect, late, cost_a, 5, False)[2] == "pending"
assert check_pressure(effect, late, cost_a, 0)[2] == "candidate"
assert check_pressure(effect, late, (35, 20, 15), 5)[2] == "stop"
assert check_pressure(effect, late, cost_a, -1)[2] == "stop"
assert check_pressure(effect, late, None, -1)[2] == "stop"
assert {(24000 + d) - (22000 + d) for d in range(4001)} == {2000}
acc = [0]
for bill in (cost_a, cost_b):
    acc.append(acc[-1] + 70 - sum(bill))
assert acc == [0, 25, 20] and acc[-1] - acc[-2] == -5
print("AC063–064 / 13H043 timing × ledger, exit and floor OK")

record = (D.parents[1] / "docs/architecture/des-05.md").read_text(encoding="utf-8")
line, = [x for x in record.splitlines() if x.startswith("| 甲 | 1893 |")]
done, previous, same, rise = map(int, line.split("|")[4:8])
assert (done, previous, same, rise) == (920995, 928979, 929995, 930997)
assert (same - done, rise - same) == (9000, 1002)
assert [t for t in [done, previous, same, rise] if t <= done] == [done]
r1, r2 = work([(0, 6), (8, 14)]), work([(4, 10), (13, 17)])
parallel = r1 & r2
assert (len(r1) + len(r2), len(r1 | r2), len(parallel)) == (22, 17, 5)
assert [parallel & work([w]) for w in [(5, 11), (8, 14), (10, 14)]] == [{5, 8, 9}, {8, 9, 13}, {13}]


def tower(done, other):
    # Synthetic disjoint labor intervals, independently evidenced alternate mine.
    distance_squared = (6 - 3)**2 + (8 - 4)**2
    return sum(40 + t for t in [30] * 4 + [10]), distance_squared, done and distance_squared <= 6**2, (110 - 104) * 5 if other else None


assert tower(True, True) == (330, 25, True, 30)
assert tower(False, True) == (330, 25, False, 30)
assert tower(True, False) == (330, 25, True, None)
print("13H066–067 discrete history, synthetic intervals and tower OK")

# Read back the candidate itself. No runtime calls to any pilot.
doc = Path(__file__).with_suffix(".md").read_text(encoding="utf-8")
links = re.findall(r"\]\(([^)]+)\)", doc)
for link in links:
    filename, _, anchor = link.partition("#")
    target = HERE / filename
    assert target.is_file(), link
    if anchor:
        assert 'id="' + anchor + '"' in target.read_text(encoding="utf-8")
intent, study = [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", doc)]
assert study == cases["pay_early"]["request"]
reply = json.loads(re.search(r'合法返回示意为 `(\{.*?\})`', doc).group(1))
assert all(intent[key] == reply[key] for key in ("request", "epoch"))
assert reply["value"] == wood("gross", False) and reply["unit"] == "木"
assert reply["snapshot"] == intent["focusRef"]["id"] + "@" + str(intent["focusRef"]["revision"])
print("B1 document readback OK", len(links), "references and 3 JSON examples")


# Round 3. This finite oracle checks the EC-06 handoff against the other
# five original rows. It models no service authorization.
def adoption(check):
    accepted = known = delivered = opportunities = 0
    for item in ec["rows"]:
        line = check if item["game"] == check["game"] else item
        path = [p["decision"], *(line.get(k) for k in
                ("order", "start", "building_done", "first_work", "delivered"))]
        shown = [t for t in path if t is not None]
        if shown != sorted(shown):
            return "CONFLICT"
        limit = p["deadline"] - p["build_ms"] - p["train_ms"]
        if line["start"] is None and line["work_closed"] and any(
                t is not None and t <= limit for t in path[3:]):
            return "CONFLICT"
        spare, earliest = schedule(line["deposit_ms"], line["slots"])
        if type(spare) is not int or spare < 0 or earliest > p["deadline"]:
            continue
        starts = line["start"] is not None and line["start"] <= limit
        accepted += starts
        known += starts or line["work_closed"]
        delivered += line["delivered"] <= p["deadline"]
        opportunities += 1
    return (accepted, known), (delivered, opportunities)


fifth, = [r for r in ec["rows"] if r["game"] == "EC-05"]
sixth, = [r for r in ec["rows"] if r["game"] == "EC-06"]
for closed in (False, True):
    for order, start in ((100000, 99999), (100500, 100499)):
        assert adoption(dict(sixth, order=order, start=start, work_closed=closed)) == "CONFLICT"
    for start in (100000, 109999, 110000, 110001, 111000):
        expected = (2, 2) if start <= 110000 else (1, 2 if closed else 1)
        assert adoption(dict(sixth, start=start, work_closed=closed)) == (expected, (2, 3))
assert adoption(dict(fifth, work_closed=True, delivered=110000)) == "CONFLICT"
assert adoption(dict(fifth, work_closed=True, delivered=110001)) == ((1, 3), (2, 3))
print("AC060 ↔ AC061 EC-05/06 order, closed scans and independent deliveries OK")


def table(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


points = table("ownership.csv")
entities = {x["实体ID"]: x for x in table("ownership-entities.csv")}
edges = table("ownership-edges.csv")
p3 = {x["点编号"]: x for x in table("ownership-p3.csv")}
assert (len(points), len(entities), len(edges), len(p3)) == (816, 110, 905, 108)
functions = {base + side for base in ("F19.02.", "F20.01.", "F20.02.", "F20.03.",
                                       "F24.01.", "F25.03.", "F25.05.")
             for side in "ab"} | {"F88.04", "F88.05"}
by_id = {x["点编号"]: x for x in points}
declared = {(key, name) for key in functions for name in by_id[key]["对端编号"].split()}
assert by_id["D6.04"]["对端编号"] == "F61.01" and p3["D6.04"]["追加验收页"] == "M04"
assert len(declared) == 42
declared.add(("F61.01", "D6.04"))
covered = set()
for edge in edges:
    if edge["功能"] not in functions and edge["技术"] != "D6.04":
        continue
    for kind, other in (("功能", "技术"), ("技术", "功能")):
        item = points[int(edge[kind + "行"]) - 2]
        assert item["点编号"] == edge[kind] and edge[other] in item["对端编号"].split()
        assert item["主对象ID"] == edge[kind + "主对象"]
        assert item["点编号"] in entities[item["主对象ID"]]["主" + kind].split()
        covered.add(item["主对象ID"])
    declared.remove((edge["功能"], edge["技术"]))
assert not declared and len(covered) == 18
print("16 M05 functions plus D6.04, 43 direct pairs, 18 primary entities OK")

# Cross-case guard. A map selection and a timestamp cannot supply an arrival proof.
vectors = data("09-ai-review/09C-vectors.json")
c = {x["id"]: x for x in vectors["responses"]}
decision, outcome = c["C1"]["cells"], c["C3"]["cells"]
arrival_ref, = outcome["arrival"]
actual = c["C3"]["proofs"][arrival_ref]
bookmark = data("13-product/13A-state.json")["A"]
assert bookmark["scene"] == "渡口" and decision["plan"]["target"] == "G/inside"


def gaps(proof, plan=True, gate=True):
    if (proof is None or proof["target"] != "G/inside" or proof["task_root"] != vectors["common"]["task_root"]
            or proof["units"] != vectors["common"]["units"] or proof["locator"] != "E08/arrival"):
        return None, None
    at = proof["at_ms"]
    return (at - decision["plan"]["arrive_by_ms"] if plan else None,
            at - outcome["gate"] if gate else None)


assert gaps(None) == (None, None)
assert actual["at_ms"] == bookmark["at"] == 1582000
assert actual["at_ms"] - c["C2"]["cells"]["start"] == 42000
assert gaps(actual) == (22000, 12000) and gaps(dict(actual, target="F")) == (None, None)
assert gaps(actual, False) == (None, 12000) and gaps(actual, gate=False) == (22000, None)
assert "seen" not in vectors["support"]["slack"] and "msg" in vectors["support"]["slack"]
cue, = decision["msg"]
ready = max(cue["delivered_ms"], decision["free"]["release_ms"], decision["cost"]["route_ready_ms"])
assert decision["plan"]["arrive_by_ms"] - ready - max(decision["route"]) == 6000
print("09C C1/C3 vs bookmark, wrong location and independent references OK")
