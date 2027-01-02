"""009 r1 · T024–027 交叉验算。只在内存改变各自登记下的合成副本。"""
from copy import deepcopy
from csv import DictReader
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path
from runpy import run_path

K = Path(__file__).resolve().parent
H = K.parents[2] / "outputs/design-pilot/kpx-01/10/0001/out"


def load(topic):
    return run_path(str(K / f"10{topic}.py"))


def ferry(b):
    """对同一题的已判表和独立重建链分别算三项，禁止用结果补选择。"""
    a, evaluate = load("A"), load("D")["evaluate"]
    build = a["build"]
    # 只在 R-FERRY/V1 内使用显式对照。原表 A/B 是本局观察窗代号。
    lookup = {
        ("FG-01", "A"): ("a", 1), ("FG-02", "A"): ("b", 1), ("FG-02", "B"): ("c", 2),
        ("FG-03", "A"): ("d", 1), ("FG-04", "A"): ("e", 1), ("FG-05", "A"): ("f", 1),
        ("FG-06", "A"): ("g", 1),
    }
    with (H / "opportunities.csv").open(encoding="utf-8", newline="") as stream:
        original = list(DictReader(stream))
    assert len(lookup) == len(original)
    assert set(lookup) == {(r["match"], r["opportunity"]) for r in original}
    base = build()
    assert (base["study"], base["rev"], base["snapshot"]) == ("R-FERRY", "V1", "Ferry-1")
    for r in original:
        key = lookup[r["match"], r["opportunity"]]
        row, = [x for x in base["rows"] if x["match"] == r["match"]
                and (x["source"], x["window"]) == key]
        assert row["actor"] == "U" and row["slot"] == 1 and row["eligible"] is True
        assert r["study"] == base["study"] and r["build"] == row["build"]
        assert row["adopt"] is {"yes": True, "no": False, "unknown": None}[r["adopt"]]
        assert row["ready_ms"] - row["deadline_ms"] == 1000 * int(r["ready_rel_s"])
        assert row["travel_ms"] == 1000 * int(r["outer_s"])
        assert row["arrival_ms"] == (row["deadline_ms"] + 1000 * int(r["arrive_rel_s"])
                                     if r["arrive_rel_s"] else None)
    expected = {
        "base": ([4, 6], [3, 5], [3, 5]),
        "once": ([3, 6], [3, 5], [1, 2]),
        "mixed": ([2, 5], [2, 4], [2, 5]),
        "partial": ([3, 5], [3, 5], [3, 5]),
    }
    for change, values in expected.items():
        for source in (b["ferry"](change), evaluate(build(change))):
            result = tuple(source[k] for k in ("adoption", "appearance", "equal_match"))
            assert result == values, (change, values, result)
    print("R-FERRY V1", "7/7", expected)
    # b、c 单独核资格。未取得证据和明确否决都不占机会分母，却须保留各自的原因。
    for left, right in product("YNU", repeat=2):
        change = "goal" + left + right
        frozen, bundle = a["qualify"](change), build(change)
        assert frozen["freeze"] == bundle["freeze"] and "choice_digest" not in frozen
        assert bundle["choice_digest"] and "rows" not in frozen
        accepted = {k[3] for k in frozen["opportunities"]}
        for source, state in zip(("b","c"), (left,right)):
            row, = [r for r in bundle["rows"] if r["source"] == source]
            assert row["eligible"] is {"Y":True,"N":False,"U":None}[state]
            assert (source in accepted) == (state == "Y")
        chosen = (left, right).count("Y")
        result = evaluate(bundle)
        assert result["adoption"] == [2+chosen, 4+chosen]
        assert result["appearance"] == ([3,5] if chosen else [2,4])
        assert result["equal_match"] == ([3,5] if chosen else [1,2])
    print("R-FERRY", "9 independent goal pairs, qualification -> choice -> effect")


def fraction(pair):
    return None if pair is None else Fraction(*pair)


def composition(b):
    """改研究子集和终点，核算分组先行及共同支持范围。"""
    with (H / "cross.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(DictReader(stream))
    assert len(rows) == len({r["match"] for r in rows}) == 200

    def check(sample, raw, standard, opened, closed):
        report = b["cross"](sample)
        actual = tuple(map(fraction, (report["raw"], report["standard"],
                                      report["by"]["open"], report["by"]["closed"])))
        assert actual == (raw, standard, opened, closed), actual
        return report

    tenth, coarse = Fraction(1, 10), Fraction(-11, 50)
    check(list(reversed(rows)), coarse, tenth, tenth, tenth)
    # 封闭地无 Y，粗差 44/100 - 63/90。原权重不可用。
    partial = [r for r in rows if (r["terrain"], r["arm"]) != ("closed", "Y")]
    absent = check(partial, Fraction(-13, 50), None, tenth, None)
    unknown = [dict(r, on_time="") if (r["terrain"], r["arm"]) == ("closed", "Y")
               else r for r in rows]
    pending = check(unknown, Fraction(-13, 50), None, tenth, None)
    assert absent["absent"] == ["closed.Y"] and pending["absent"] == []
    assert pending["weakCoverage"] == ["closed.Y"]
    assert (absent["cells"]["closed.Y"], pending["cells"]["closed.Y"]) == ([0, 0, 0], [0, 0, 10])
    # 仅交换 X 两个终点。粗差不变，开阔地打平，封闭地 37/90 - 3/10。
    switched = deepcopy(rows)
    for terrain, before, after in (("open", "1", "0"), ("closed", "0", "1")):
        row = next(r for r in switched if (r["arm"], r["terrain"], r["on_time"]) ==
                   ("X", terrain, before))
        row["on_time"] = after
    check(switched, coarse, Fraction(1, 18), 0, Fraction(1, 9))
    check(rows, coarse, tenth, tenth, tenth)
    print("R-CROSS V1", "raw -11/50", "standard 1/10 -> null | 1/18 -> 1/10")


def roster_checks(b):
    """从名册逐格推回实收、终点与差值。行数相同也须先核原局。"""
    with (H / "cross.csv").open(encoding="utf-8",newline="") as stream:
        original = list(DictReader(stream))
    answer = b["answer"]
    summary,member = b["V"]["requests"][:2]
    strata,arms = ("open","closed"), ("X","Y")
    roster = {s+"."+a:[r for r in original if (r["terrain"],r["arm"]) == (s,a)]
              for s,a in product(strata,arms)}
    assert [len(v) for v in roster.values()] == [10,90,90,10]
    assert [r["match"] for r in original] == [f"C{i:03}" for i in range(1,201)]

    def ratio(rows):
        known = [r["on_time"] for r in rows if r["on_time"] != ""]
        return Fraction(known.count("1"),len(known)) if known else None

    def difference(x,y):
        return None if x is None or y is None else x-y

    # 四格各有六种状态，局部缺件与终点未判可以在同格同现。
    cases = ("full","loss","absent","endpoint","undecided","both")
    for states in product(cases, repeat=4):
        rows, gaps, missing, unknown, members, rates, coverage = [], [], {}, {}, {}, {}, {}
        for (cell,full),state in zip(roster.items(),states):
            sample = full[1:] if state in ("loss","both") else [] if state=="absent" else full
            if state in ("endpoint","both","undecided"):
                sample = [dict(r,on_time="") if i==0 or state=="undecided" else r for i,r in enumerate(sample)]
            rows.extend(sample)
            members[cell] = [r["match"] for r in sample]
            missing[cell] = sorted({r["match"] for r in full} - set(members[cell]))
            unknown[cell] = [r["match"] for r in sample if not r["on_time"]]
            if missing[cell]:
                gaps.append(cell+(".missing" if sample else ".absent"))
            if unknown[cell]:
                gaps.append(cell+".endpoint")
            rates[cell] = ratio(sample)
            if sample:
                coverage[cell] = Fraction(len(sample)-len(unknown[cell]),len(full))
        result = answer(summary,source=list(reversed(rows))+rows[:3],seen={})
        assert result["status"]==200 and result["code"]==("PARTIAL" if gaps else "OK")
        d = result["data"]
        assert d["gaps"] == gaps and d["groups"] == len(rows) and d["members"] == members
        assert d["weakCoverage"] == [cell for cell,x in coverage.items() if x==min(coverage.values())]
        assert fraction(d["raw"]) == difference(*(ratio(r for r in rows if r["arm"]==a) for a in arms))
        observed = d
        if gaps:
            assert d["missing"] == missing and d["unknown"] == unknown and d["same_domain"] is False
            assert d["standard"] is d["rates"] is None
            observed = d["observed"]
        for s in strata:
            pair = [s+"."+a for a in arms]
            delta = difference(*(rates[cell] for cell in pair))
            assert fraction(observed["by"][s]) == delta
            complete = not any(missing[cell] or unknown[cell] for cell in pair)
            assert fraction(d["by"][s]) == (delta if complete else None)
        if None in rates.values():
            assert observed["standard"] is observed["rates"] is None
        else:
            standard = {a:sum(rates[s+"."+a] for s in strata)/2 for a in arms}
            assert fraction(observed["standard"]) == standard["X"]-standard["Y"]
            assert {a:fraction(v) for a,v in observed["rates"].items()} == standard

    # 重复补齐到 200 行，原题的正差不能用实收子集的负差替代。
    short = original[6:]+original[6:12]
    d = answer(summary,source=short,seen={})["data"]
    assert d["groups"]==194 and d["missing"]["open.X"]==[f"C{i:03}" for i in range(1,7)]
    assert d["standard"] is None and fraction(d["observed"]["standard"]) == Fraction(-1,20)
    # 对换四格中任意两格的一对局号。行数、单格人数、终点分布全不变。
    for x,y in combinations(roster.values(),2):
        changed = deepcopy(original)
        left,right = (next(r for r in changed if r["match"]==rows[0]["match"]) for rows in (x,y))
        left["match"],right["match"] = right["match"],left["match"]
        for q in (summary,member):
            book = {}
            refused = answer(q,source=changed,seen=book)
            assert refused["status"]==409 and refused["data"] is refused["snapshot"] is None and not book
    # 本局缺原件、只缺终点、域外未命中，与另一局漏交分开。
    unavailable = original[:8]+original[9:]
    outside = dict(member,body=dict(member["body"],id="C201"))
    for q,source,gaps,length in ((member,unavailable,["missing"],0),
        (member,original[10:],["missing"],0), (outside,unavailable,[],0), (member,short,[],1),
        (member,original[:8]+[dict(original[8],on_time="")]+original[9:],["endpoint"],1)):
        out = answer(q,source=source,seen={})
        assert out["status"]==200 and out["code"]==("PARTIAL" if gaps else "OK")
        assert out["data"]["gaps"]==gaps and len(out["data"]["rows"])==length
    # 受理依据是整件。包括 b4 不参与计算的 Q2，也不能换件重用旧键。
    q4 = b["V"]["requests"][3]
    series = b["V"]["series"]
    newer = deepcopy(series)
    q2, = [r for r in newer["facts"] if r[0]=="Q2"]
    q2[series["columns"].index("payments")][0][1] = 140
    for q,before,after in ((summary,original,short),(member,original,unavailable),
                           (member,original,short),(q4,series,newer)):
        book = {}
        prior = answer(q,source=before,seen=book)
        saved = deepcopy(book)
        for auth,code in ((True,410),(False,403)):
            r = answer(q,rights=auth,source=after,seen=book)
            assert r["status"]==code and r["data"] is r["snapshot"] is None and book==saved
        assert answer(q,source=before,seen=book)==prior
        fresh = answer(dict(q,key="fresh"),source=after,seen=book)
        if q is q4 or after is short and q is member:
            assert fresh["data"] == prior["data"]
        else:
            assert fresh["code"] == "PARTIAL"
    print("R-CROSS", "6^4 roster/endpoint patterns, 200 rows but 194 groups, member and series replay")


def reverse_control(b):
    """两组内部各自可比，组间换岗时撤回作为反证的资格。"""
    plan = "draft-2"
    s = deepcopy(b["V"]["series"])
    assert b["interpretation"](b["sequence"](plan, s)) == "also_without"
    for r in s["facts"]:
        if r[0] in ("Q1", "Q2"):
            r[s["columns"].index("role")] = "middle"
    result = b["sequence"](plan, s)
    for pair in ("R2-R3", "Q1-Q2"):
        assert result["pairs"][pair]["wood"] == -40
    assert b["interpretation"](result) == "need_control"
    assert b["interpretation"](b["sequence"](plan)) == "also_without"
    print("R-SERIES V1", "Q role: also_without -> need_control -> also_without")


def series_checks(b):
    """R1 的两名队员下一次出场时可选的文明不同。投入的替代另判。"""
    vectors = b["V"]
    first, second = vectors["requests"][3:5]

    def read(s, q=first):
        # 每次扰动均为从原表出发的独立教学副本，受理记录不能串用。
        return b["answer"](q, source=s, seen={})

    def update(s, game, field, value):
        row, = [x for x in s["facts"] if x[0] == game]
        row[s["columns"].index(field)] = value

    def choices(s):
        return read(s)["data"]["series"]["games"]["R2"]

    s = deepcopy(vectors["series"])
    assert choices(s)["pools"]["civ"] == ["B"]
    update(s, "R2", "player", "vR")
    assert choices(s)["civ_before"] == ["A"] and choices(s)["gap"] == "draft_conflict"
    s = deepcopy(vectors["series"])
    s["plans"]["draft-1"]["repeat_scope"] = "party"
    assert choices(s)["civ_before"] == [] and choices(s)["gap"] == "empty_civ_pool"
    del s["teammate_picks"]["R1"]
    assert choices(s)["civ_before"] is None and choices(s)["gap"] == "teammate_gap"

    # 枚举 100 与另一金额，另一个金额可以高于 100，仍不够维持 140。
    for extra in (99, 100, 120, 139, 140, 141):
        s = deepcopy(vectors["series"])
        for game in ("R3", "Q2"):
            update(s, game, "legal_wood", [100, extra])
        report = read(s, second)["data"]
        for key in ("R2-R3", "Q1-Q2"):
            pair = report["series"]["pairs"][key]
            assert pair["wood"] == -40 and pair["other_amount"] == (extra != 100)
            assert pair["can_hold_or_raise"] == pair["alternative"] == (extra >= 140)
            assert pair["forced_direction"] == ("cut" if extra < 140 else "none")
        assert report["interpretation"] == ("no_link" if extra < 140 else "also_without")
        assert (b["explanation_input"](report["series"]) is None) == (extra < 140)
    # 另一方向也要核选择。R1 付 60，下一局可付 61 或 140 时只能加防。
    s = deepcopy(vectors["series"])
    update(s, "R2", "legal_wood", [61, 140])
    pair = read(s)["data"]["series"]["pairs"]["R1-R2"]
    assert pair["wood"] == 80 and pair["other_amount"] and not pair["alternative"]
    assert pair["forced_direction"] == "raise"
    # 逐一撤局，核对缺件、残余对与补件后的恢复。
    for slot in ("R1", "R2", "R3", "Q1", "Q2"):
        s = deepcopy(vectors["series"])
        s["facts"] = [r for r in s["facts"] if r[0] != slot]
        out = read(s, second)
        assert out["code"] == "PARTIAL" and slot in out["data"]["gaps"]
        seq = out["data"]["series"]
        assert seq["gaps"] == [slot]
        assert set(seq["pairs"]) == {p for p in ("R1-R2", "R2-R3", "Q1-Q2") if slot not in p}
    assert read(vectors["series"], second)["code"] == "OK"
    print("R-SERIES", "uR/vR/party, 6 cut tests, forced raise, 5 omissions")


def reference_checks(b):
    """从席位重算局均值、闭窗和四分位，直接对外层响应断言。"""
    vectors = b["V"]
    for target, seats in (([15000], [60001]), ([15000], [30000, 30001]),
                          ([0, 1], [None, 0, 60000, 60001]), ([60001], [60000])):
        v = deepcopy(vectors["reference"])
        for row in v["rows"]:
            if row[0] in ("T", "C"):
                row[2] = target if row[0] == "T" else seats
        out = b["answer"](vectors["requests"][2], source=v, seen={})
        data = out["data"]
        assert out["code"] == "PARTIAL" and data["all_groups"] == data["eligible"] == 4
        valid = [s for s in seats if s is not None and 0 <= s <= 60000]
        values = dict(A=10000, B=20000)
        if valid:
            values["C"] = Fraction(sum(valid), len(valid))
        assert {k:fraction(x) for k,x in data["values"].items()} == values
        assert data["groups"] == len(values)
        a, *middle, z = sorted(values.values())
        m = middle[0] if middle else Fraction(a+z, 2)
        assert list(map(fraction, data["quartiles"])) == [Fraction(a+m, 2), m, Fraction(m+z, 2)]
        missing = [[i, "missing" if t is None else "outside_window"]
                   for i,t in enumerate(seats, 1) if t is None or t > 60000]
        assert data["seat_gaps"].get("C", []) == missing
        if target == [60001]:
            assert data["target_ms"] is None and "target_missing" in data["gaps"]
        else:
            assert fraction(data["target_ms"]) == Fraction(sum(target), len(target))
    print("R-BENCH", "0..60000, missing, outside, fractional target/value/quartile")


def registered_bench(b):
    """独立教学副本、已受理后换料和整表换料，三种情况下都不得改写题定参照。"""
    v, answer = b["V"], b["answer"]
    q, origin, accepted = v["requests"][2], v["reference"], {}
    baseline = answer(q,seen=accepted)
    summary = baseline["data"]
    assert baseline["code"] == "PARTIAL" and summary["groups"] == 3
    assert summary["score"] is summary["interval"] is None and "groups" in summary["gaps"]
    assert set(summary["values"]) == {"A","B","C"}
    samples = []
    for i,k in enumerate(origin["dimensions"]):
        wrong = dict(unit="s",anchor=None,build="G2",method="clock-2").get(k,"other")
        altered = deepcopy(origin)
        altered["expected"][i] = wrong
        samples.append(altered)
        # 同改条件和成员的偏离列，以免仅靠两边相符就当作登记。
        source = deepcopy(altered)
        for _,changes,_ in source["rows"]:
            changes.pop(k,None)
        samples.append(source)
    for field,wrong in (("target","A"), ("min_groups",3), ("min_groups",0), ("min_groups",True),
                        ("min_groups",8.0), ("min_valid",950.0), ("closed_window_ms",[False,60000]),
                        ("columns",origin["columns"][::-1]), ("links",origin["links"][:-1])):
        samples.append(dict(origin, **{field:wrong}))
    for movement in (slice(None,None,-1), slice(1,None)):
        samples.append(dict(origin,dimensions=origin["dimensions"][movement],expected=origin["expected"][movement]))
    for sample in samples:
        for book,permission,expected in (({},True,409), (deepcopy(accepted),True,410),
                                         (deepcopy(accepted),False,403)):
            before = deepcopy(book)
            r = answer(q,rights=permission,seen=book,source=sample)
            assert r["status"] == expected and r["snapshot"] is r["data"] is None and book == before
        try:
            v["reference"] = sample
            assert answer(q,seen={})["status"] == 409
        finally:
            v["reference"] = origin
    assert answer(q,seen=accepted) == baseline
    print("R-BENCH", len(samples), "registration changes, first 409, replay 410, denied 403")


def registered_series(b):
    """两局同错不能相互作证。按正确局的原始支付复核局内事实和未波及的对。"""
    v, answer = b["V"], b["answer"]
    origin = v["series"]
    count = 0
    for q in v["requests"][3:5]:
        book = {}
        baseline = answer(q,seen=book)
        seq = baseline["data"]["series"]
        pairs = (("R1","R2"),) if q["key"] == "b4" else (("R2","R3"),("Q1","Q2"))
        for pair in pairs:
            prefix = pair[0][0]
            actors = ("blueQ","uQ") if prefix == "R" else ("blueR","uR")
            wrong = (("build","G2"), ("build",None), ("rule","play-2"), ("rule",None),
                     ("party",actors[0]), ("party","team-X"), ("player",actors[1]))
            for field,value in wrong:
                for slots in (pair[:1],pair[1:],pair):
                    sample = deepcopy(origin)
                    if field in ("build","rule"):
                        sample["context_changes"] = {k:{field:value} for k in slots}
                    else:
                        for row in sample["facts"]:
                            if row[0] not in slots:
                                continue
                            row[sample["columns"].index(field)] = value
                            if field == "party":
                                for pick in sample["drafts"][row[0]]:
                                    if pick[3] == "pick":
                                        pick[1] = value
                    out = answer(q,source=sample,seen={})
                    assert out["code"] == "PARTIAL" and out["data"]["gaps"]
                    altered = out["data"]["series"]
                    for k in slots:
                        x,y = altered["games"][k], seq["games"][k]
                        assert field in x["scope_gap"] and (x["paid"],x["start"]) == (y["paid"],y["start"])
                    for name,result in altered["pairs"].items():
                        if set(slots).isdisjoint(name.split("-")):
                            assert result == seq["pairs"][name]
                        else:
                            assert result["comparable"] is False
                            assert all(result[k] is None for k in ("wood","first_ms","other_amount",
                                "alternative","can_hold_or_raise","can_hold_or_cut","forced_direction"))
                    if q["key"] == "b5":
                        assert out["data"]["interpretation"] == ("no_link" if prefix=="R" else "need_control")
                    assert b["explanation_input"](altered) is None
                    assert answer(q,source=sample,seen=book)["status"] == 410
                    count += 1
        assert answer(q,seen=book) == baseline
    print("R-SERIES", count, "build, rule, party and player changes, payments retained, comparisons held")


def measure_checks(b):
    """同错两局看似可比，仍须回到题定的支出、单位、锚和窗口。"""
    v, q = b["V"]["series"], b["V"]["requests"][4]
    original = b["answer"](q)["data"]["series"]
    cases = [("unit", "food"), ("anchor", "castle"), ("method", "planned"),
             ("purpose", "raid"), ("window_ms", 60000), ("window_ms", 120000.0)]
    sides = [("Q2",), ("R2",), ("Q1","Q2"), tuple(original["games"])]
    for (field, value), touched in product(cases, sides):
        sample = deepcopy(v)
        if len(touched) == 5:
            sample["common"][field] = value
        else:
            sample["context_changes"] = {k:{field:value} for k in touched}
        out = b["answer"](q, source=sample, seen={})
        data = out["data"]
        assert out["code"] == "PARTIAL" and data["gaps"]
        seq = data["series"]
        for game in touched:
            fact = seq["games"][game]
            assert fact["pools"] == original["games"][game]["pools"]
            assert fact["paid"] is fact["start"] is fact["legal"] is None
        for key, pair in seq["pairs"].items():
            if set(touched).isdisjoint(key.split("-")):
                assert pair == original["pairs"][key]
            else:
                assert pair["comparable"] is False
                assert all(pair[k] is None for k in ("wood","first_ms","other_amount","alternative",
                           "can_hold_or_raise","can_hold_or_cut","forced_direction"))
        assert b["explanation_input"](seq) is None
    assert b["answer"](q)["data"]["series"] == original
    print("R-SERIES", "24 incompatible measurements, no derived amount, timing or direction")


def wire(b, c):
    """在有权、失效和失权三种状态下检查两个操作的错误体。"""
    for op, call, req in (("compare", b["answer"], b["V"]["requests"][0]),
                          ("discover", c["respond"], c["source"]["request"])):
        assert req["op"] == op
        ok = call(req)
        assert ok["status"] == 200 and ok["snapshot"] == req["snapshot"]
        for key in (True, [], "  "):
            bad = dict(req, key=key)
            for right, status, code in ((True, 422, "INVALID"), (False, 403, "DENIED")):
                assert call(bad, right) == dict(wire="study/1", status=status, code=code,
                                                data=None, key=None, snapshot=None)
        for right, status, code in ((True, 410, "RETIRED"), (False, 403, "DENIED")):
            assert call(req, right, False) == dict(wire="study/1", status=status, code=code,
                                                   data=None, key=req["key"], snapshot=None)
    print("study/1", "compare + discover", "invalid, retired and denied envelopes")


def reissue():
    """用同一受理账依次办旧代、重授和新读。只改 key 字符串不能获得旧内容。"""
    a, b, c = load("A-index"), load("B"), load("C")
    ledger, compare, discover = {}, {}, {}
    def search(q, fresh, active):
        context = a["issue"]("recover" if fresh else "base")
        return a["response"](q, dict(context, active=active), ledger)
    def summary(q, fresh, active):
        return b["answer"](q, seen=compare, epoch=2 if fresh else 1, live=active)
    def identify(q, fresh, active):
        return c["respond"](q, seen=discover, restored=fresh, active=active)
    def forbidden(ans, key):
        assert ans == dict(wire="study/1", key=key, status=403, code="DENIED",
                           snapshot=None, data=None), ans
    full = c["read_request"]
    prefix = dict(full, body=dict(full["body"], includeOutcome=False))
    calls = [(search, a["first"], None), (summary, b["V"]["requests"][0], "Cross-2"),
             (identify, full, "Early-1R"), (identify, prefix, "Early-1R")]
    checks = 0
    for n, (call, template, snapshot) in enumerate(calls):
        q = dict(template, key=f"受理/{n}/a")
        before = call(q, False, True)
        assert before["status"] == 200 and before == call(deepcopy(q), False, True)
        current = dict(q, snapshot=snapshot)
        variants = [q, current, dict(current, rev="V0"), dict(current, body=True),
                    dict(current, snapshot="absent"), {k:v for k,v in current.items() if k!="body"}]
        for active, candidate in product((True,False), variants):
            forbidden(call(candidate, True, active), q["key"])
            checks += 1
        new = dict(current, key=f"受理/{n}/b")
        assert call(new, True, False)["status"] == 410
        after = call(new, True, True)
        assert after["status"] == 200 and after == call(new, True, True)
        if call == identify:
            assert after["data"]["status"] == ("AWAIT_RECHECK" if n==2 else "PREFIX_ONLY")
        forbidden(call(q, True, False), q["key"])
    assert checks == 48
    print("study/1", "A/B/C full and prefix, 48 revoked variants denied before status or decode")

    # 不传 replay 或受理账，仍在同一题内服务。新读键与失权旧键任意命名。
    for include in (False, True):
        req = dict(full, key=f"case-{int(include)}", body=dict(full["body"], includeOutcome=include))
        assert c["respond"](req)["status"] == 200
        changed = dict(req, snapshot="Early-1R", body=dict(req["body"], includeOutcome=not include))
        for active, prior in product((False,True), (None, req, changed)):
            forbidden(c["respond"](changed, active=active, restored=True, replay=prior), req["key"])
        if include:
            downgrade = dict(changed, snapshot=req["snapshot"])
            forbidden(c["respond"](downgrade, outcome_auth=False), req["key"])
        fresh = dict(changed, key=req["key"]+"-next")
        assert c["respond"](fresh, restored=True)["status"] == 200
        for purpose in ("review", "authoring"):
            forbidden(c["respond"](fresh, restored=True, active=False, purpose=purpose), fresh["key"])
    print("discover", "implicit ledger, changed projections, altered replay and purpose held")

    # 部分返回和待取任务也是已受理的读请求。不得以同一个旧键发起另一次全读。
    for pending, scans, status in ((True,True,202), (False,False,200)):
        q = dict(prefix, key="job-"+str(status))
        ack = c["respond"](q, outcome_auth=False, pending=pending, scans=scans)
        assert ack["status"] == status and ack["code"] == ("PENDING" if pending else "PARTIAL")
        candidate = dict(full, key=q["key"], snapshot="Early-1R")
        forbidden(c["respond"](candidate, restored=True), q["key"])
        forbidden(c["respond"](candidate, restored=True, replay=q, active=False), q["key"])
    # 另一读口用默认受理账核首读和单局子查询，调用方没有旧请求也不影响拒绝。
    original, member = b["V"]["requests"][:2]
    for parent, sub in ((original, member), (member, original)):
        q = dict(parent, key="retry-"+parent["key"])
        assert b["answer"](q)["status"] == 200
        new = dict(sub, key=q["key"], snapshot="Cross-2")
        for active in (False,True):
            forbidden(b["answer"](new, epoch=2, live=active), q["key"])
        assert b["answer"](dict(new,key=new["key"]+"-next"), epoch=2)["status"] == 200
    for read, q in ((b["answer"],original),(c["respond"],full)):
        for bad in ({"tenant":"other"}, {"purpose":"review"}, {"subject":"other"}):
            forbidden(read(q, True, False, **bad), q["key"])
        for other in (dict(q,study="unknown"), dict(q,snapshot="unknown")):
            forbidden(read(other, True, False), q["key"])
    print("study/1", "pending, partial, member, summary, principal and target coverage")


def time_bounds(b, c):
    """横查其他读数能否误接上窗交易、信号或终态。"""
    sample = deepcopy(b["V"]["series"])
    facts = {row[0]:row for row in sample["facts"]}
    col = sample["columns"].index
    anchor = facts["R3"][col("anchor_ms")]
    facts["R3"][col("payments")].extend([[anchor-1,130], [anchor+120000,190]])
    for received in (999,1000,1001,1999,2000,2001):
        facts["R2"][col("seen_wall_s")] = received
        series = b["sequence"]("draft-2",sample)
        assert series["games"]["R3"]["paid"] == 100 and series["pairs"]["R2-R3"]["wood"] == -40
        assert b["interpretation"](series) == ("also_without" if 1000 < received < 2000 else "no_link")
    for row, change in product(c["source"]["rows"][:2], (-1,0,1)):
        trial = deepcopy(row)
        trial["c2"]["at"] = row["c1"]["start"][0]+change
        outcome = c["execution"](trial)
        assert outcome["result"] == (row["c2"]["result"] if change > 0 else "unresolved")
        assert c["prefix"](trial) == c["prefix"](row)
    print("B/C", "2 out-of-window payments, 6 signal boundaries and 6 execution boundaries")


def eligibility(c, anchor):
    """固定触发先后，只改资格和实启的必要条件。核有硬否决、全证、其余三种情形。"""
    row = deepcopy(anchor)
    counts = {"YES": 0, "NO": 0, "UNKNOWN": 0}
    conflicts = 0
    task = {True: "line", False: "gather", None: None}
    risk = {True: "gate", False: "other", None: None}
    for terms in product((True, False, None), repeat=8):
        duty, route, opened, ready, option, still_open, whole, outer = terms
        row["c0"].update(task=task[duty], risk=risk[route], open=opened, ready=ready, outer=option)
        row["c1"].update(open=still_open, whole=whole, outer=outer)
        projected = c["prefix"](row)
        verdict = c["judge"](projected)
        verdict["frozen"] = c["opportunity"](projected)
        checked = list(terms)
        if opened is False and still_open is True:
            conflicts += 1
            checked[2] = checked[5] = None
            assert "CLOSED0_OPEN" in c["conflicts"](projected)
        for name, required in (("frozen", terms[:5]), ("eligible", checked[:5]), ("early", checked)):
            answer = "YES" if all(required) else ("NO" if False in required else "UNKNOWN")
            assert verdict[name] == answer, (name, terms, verdict)
        counts[verdict["early"]] += 1
    assert conflicts == 729 and counts == {"YES": 1, "NO": 6241, "UNKNOWN": 319}
    print("R-EARLY V1", "3**8 cases, 729 conflicting routes", counts)


def discovery():
    """先凭前缀重建成员，再读后效验证反例归属。"""
    c = load("C")
    project, judge = c["prefix"], c["judge"]
    data = json.loads((K / "10C.json").read_text(encoding="utf-8"))
    rows, h = data["rows"], data["handoff"]
    assert (h["study"], h["rev"], h["snapshot"], h["draft"], h["status"]) == (
        "R-EARLY", "V1", "Early-1", "ER02@1", "PROPOSE_ONLY")
    assert h["groups"] == {r["match"]: r["group"] for r in rows}
    assert set(h["exposed"]) == set(h["groups"].values())
    assert len(rows) == len(h["groups"]) == len(h["exposed"]) == 4
    assert c["handoff"](rows) == h
    eligibility(c, next(r for r in rows if r["match"] == "EY-01"))
    model = json.loads((K / "10C-model.json").read_text(encoding="utf-8"))
    prompt = deepcopy(model["prompt"])
    assert c["packet"](rows) == prompt
    assert c["verify_model"](rows, prompt, model["reply"])
    assert prompt["rows"][0][4] is True
    prompt["rows"][0][4] = 1
    assert not c["verify_model"](rows, prompt, model["reply"])
    states = {r["match"]: judge(project(r))["early"] for r in rows}
    for field, state in (("members", "YES"), ("negative", "NO"), ("unknown", "UNKNOWN")):
        assert sorted(h[field]) == sorted(k for k, v in states.items() if v == state)
    assert len(h["members"]) == 2 and len(h["negative"]) == len(h["unknown"]) == 1
    blocked = [r["match"] for r in rows if states[r["match"]] == "YES"
               and r["c2"]["result"] == "intercepted"]
    assert blocked == [h["counter"]]
    # 结果可以变，前缀必须逐字段相同。反证随结果另判，不重签旧提案。
    for row, other in product(rows, repeat=2):
        old = project(row)
        altered = deepcopy(row)
        altered["c2"] = deepcopy(other["c2"])
        assert "c2" not in old and project(altered) == old
        assert judge(project(altered))["early"] == states[row["match"]]
        sample = [altered if r["match"] == row["match"] else r for r in rows]
        assert c["packet"](sample) == model["prompt"]
    for row in rows:
        if row["match"] not in h["members"]:
            continue
        missing = deepcopy(row)
        missing["c0"]["receipt"] = None
        result = judge(project(missing))
        assert result["eligible"] == result["early"] == "UNKNOWN"
        missing["c0"]["task"] = "gather"
        assert judge(project(missing))["early"] == "NO"
    for change in ("repeat", "lost", "blank", "no_counter"):
        altered = deepcopy(rows)
        if change == "repeat":
            altered[0]["group"] = altered[1]["group"]
        elif change == "lost":
            altered = [r for r in altered if r["match"] not in h["unknown"]]
        elif change == "blank":
            altered[0]["match"] = ""
        else:
            for r in altered:
                if r["match"] in blocked:
                    r["c2"] = dict(result="unknown", at=None)
        try:
            proposal = c["handoff"](altered)
        except ValueError:
            proposal = None
        assert proposal is None, (change, proposal)
    assert c["handoff"](rows) == h
    print("R-EARLY V1", states, "outcome swaps 16, counter", blocked, h["status"])
    return h


def denied(operation):
    try:
        operation()
    except ValueError:
        return
    raise AssertionError("invalid evidence accepted")


def supplement_checks(c, e, old):
    """丁补证。用本题四条对角线轨道独算六条边，另开后效核反证。"""
    src = json.loads((K / "10C.json").read_text(encoding="utf-8"))
    rows = deepcopy(src["rows"])
    a, b, other, d = ("EY-01", "EY-02", "EY-03", "EY-04")
    by = {r["match"]: r for r in rows}
    by[d]["c0"].update(receipt=[8500,9000,1], risk="gate")
    by[d]["c1"]["xy"][-1] = "E"
    assert rows == c["supplement_rows"]() and src["rows"] == c["source"]["rows"]
    vectors = {}
    for i, row in by.items():
        f = row["c1"]
        t = f["start"][0]
        x,y,w,h,direction = f["xy"]
        coord = Fraction(w-x if direction == "W" else x, w)
        assert coord == Fraction(y,h) and f["whole"] and f["outer"]
        active = tuple(t <= tick for tick in (11000,14000,17000,20000))
        vectors[i] = t, coord, active
    # 四局同属确认后整队外路实启。空间欧氏距离除以根号二，恰为单轴差。
    distances = {}
    for i,j in combinations(sorted(by), 2):
        t,x,u = vectors[i]
        s,y,v = vectors[j]
        difference = Fraction(sum(m != n for m,n in zip(u,v)), 4)
        distances[i,j] = (Fraction(abs(t-s),10000) + abs(x-y) + difference)/5
    members = (a,b,d)
    totals = {i:sum(v for p,v in distances.items() if i in p and other not in p) for i in members}
    assert [250*totals[k] for k in members] == [19,11,10]
    assert min(totals, key=totals.get) == d
    assert distances[a,d] > distances[b,d] and distances[a,b] > distances[a,d]
    assert [i for i in members if by[i]["c2"]["result"] == "intercepted"] == [b]
    issue, verify = c["supplement_handoff"], c["verify_supplement"]
    revised = issue(rows)
    assert revised["status"] == "AWAIT_RECHECK" and revised["name"] is None
    assert revised["supersedes"] == [old[k] for k in ("rev","snapshot","facts","draft")]
    assert [revised[k] for k in ("rev","snapshot","facts","draft")] == [
        "V1.1","Early-1S","fv2","ER02@2"]
    assert revised["groups"] == old["groups"] and revised["exposed"] == old["exposed"]
    assert revised["members"] == list(members) and revised["negative"] == [other]
    assert revised["unknown"] == [] and revised["outcomeUnknown"] == [d]
    assert revised["outcomes"] == {i:by[i]["c2"]["result"] for i in members}
    assert [revised[k] for k in ("representative","edge","counter")] == [d,a,b]
    assert revised["farthest"] == [[a,b]] and revised["nearestOutside"] == [[b,other]]
    assert revised["sums"] == {i:str(v) for i,v in totals.items()}
    assert revised["distances"] == {"/".join(k):str(v) for k,v in distances.items()}
    for perm in permutations(rows):
        _, groups, edges, missing = c["discover"](perm)
        assert not missing and groups == [members, (other,)]
        assert edges == {p:(v,v) for p,v in distances.items()}
        assert issue(perm) == revised and verify(perm,revised)
        assert c["handoff"](perm) is None and not verify(perm,old)
    # 收报齐而缺向、只知方向、组重合、改写乙的失败和丁的未知后效。
    for i,field,key,value in [(d,"c1","xy",[18,18,100,100,None]), (d,"c0","receipt",None),
                              (d,None,"group",by[a]["group"]), (b,"c2","result","delivered"),
                              (d,None,"c2",by[b]["c2"])]:
        partial = deepcopy(by)
        (partial[i][field] if field else partial[i])[key] = value
        changed = list(partial.values())
        assert issue(changed) is None and not verify(changed,revised)
        assert c["handoff"](changed) is None
        if key in ("result","c2"):
            assert c["discover"](changed) == c["discover"](rows)
    for field,value in (("representative",b), ("edge",b), ("counter",a), ("status","PROPOSE_ONLY"),
                        ("draft",old["draft"]), ("sourceDigest",revised["prefixDigest"]),
                        ("outcomeUnknown",[]), ("slot",True)):
        assert not verify(rows,dict(revised, **{field:value}))
    assert not verify(src["rows"],revised) and not c["verify_bundle"](rows,c["model"])
    assert not c["verify_package"](dict(src, rows=rows, handoff=revised), c["model"])
    denied(lambda: e["isolate"](e["D"], revised))
    denied(lambda: e["isolate"](e["D"], dict(old,members=list(members),representative=d,edge=a)))
    assert c["handoff"](src["rows"]) == old
    print("R-EARLY V1.1", "24 orders, sums 19/11/10 over 250, rep 04 edge 01 counter 02, review only")


def timing(c, e):
    """让中止点逐个跨过实启、采样和截止界。旧执行曲线与前缀各算一次。"""
    rows = c["source"]["rows"]
    base = c["discover"](rows)
    a, b = [c["vector"](c["prefix"](r)) for r in rows[:2]]
    assert a[3] == b[3] == (0, 1, 1, 1)
    assert c["distance"](a, b) == (Fraction(1, 25),)*2
    for at, active in ((13000, None), (13500, (0,0,0,0)), (14000, (0,0,0,0)),
                       (14001, (0,1,0,0)), (17001, (0,1,1,0)), (20000, (0,1,1,0)),
                       (20001, (0,1,1,1)), (40000, (0,1,1,1)), (40001, None)):
        sample = deepcopy(rows)
        sample[1]["c2"]["at"] = at
        assert c["discover"](sample) == base and c["packet"](sample) == c["model"]["prompt"]
        assert c["handoff"](sample) is None
        seen = c["execution"](sample[1])
        assert seen["active"] == active
        assert seen["result"] == ("unresolved" if at == 13000 else
                                  "unknown" if at > 40000 else "intercepted")
        if at == 13500:
            # 反算混用后效的错误距离。三点相差 1，错误增量为 3/4 × 1/5。
            contaminated = b[:3] + (tuple(map(Fraction, active)),)
            assert c["distance"](a, contaminated) == (Fraction(19, 100),)*2
    print("R-EARLY", "9 end times, cumulative 1/25, leaked activity 19/100")
    not_outer = deepcopy(rows[1])
    not_outer["c1"]["outer"] = False
    assert c["execution"](not_outer)["active"] is None

    # 同样的关口和实启。空查冲突、原路重开冲突、后知冲突和证据恢复。
    blocked = dict(open=False, trapped=True, close=[8500, 9500, 1])
    for early, launch, issue, asof in (
            ({}, {"empty":True}, "EMPTY_START", "YES"),
            ({"open":False}, {}, "CLOSED0_OPEN", "NO"),
            ({}, blocked, "OPEN0_CLOSED", "UNKNOWN"),
            ({}, dict(blocked, start=None), "OPEN0_CLOSED", "UNKNOWN"),
            ({}, dict(blocked, close=[8500, 12800, 1]), "OPEN0_CLOSED", "YES"),
            ({}, {"order":12001}, "ORDER_START", "YES")):
        sample = deepcopy(rows)
        sample[0]["c0"].update(early)
        sample[0]["c1"].update(launch)
        p = c["prefix"](sample[0])
        assert issue in c["conflicts"](p) and c["opportunity"](p) == asof
        facts, clusters, edges, missing = c["discover"](sample)
        assert facts["EY-01"]["early"] == "UNKNOWN" and "EY-01" in missing
        assert not any("EY-01" in pair for pair in [*clusters, *edges])
        assert all(e["classify"](p, mode) == "U" for mode in (False, True))
        assert c["handoff"](sample) is None
        denied(lambda: c["packet"](sample))
    assert c["discover"](rows) == base and c["handoff"](rows) == c["source"]["handoff"]
    print("R-EARLY", "6 contradictory prefixes held by C and both E classifiers")


def audit_checks(c):
    """分别处理重传、异体、独立路径和指定抽次，不能靠重复送行增加一票。"""
    audit = c["audit"]
    rows = c["source"]["audit"]
    assert [r["id"] for r in rows] == ["W1", "W2", "W3", "W4", "W5"]
    expected = (4, 8, 4, 1, 1, 2, Fraction(2,3), Fraction(1,2))
    assert audit(rows) == expected
    for r in rows:
        assert audit([deepcopy(r), *reversed(rows), deepcopy(r)]) == expected
    duplicate = deepcopy(rows[0])
    duplicate["pi"] = "2/4"
    duplicate["pred"].reverse()
    assert audit(rows+[duplicate]) == expected
    for change in ({"pi":"1/3"}, {"ref":[]}, {"id":" W1"}, {"id":"W6"}):
        denied(lambda: audit(rows+[dict(rows[0], **change)]))
    repeats = {r["id"]:1 for r in rows}
    repeats["W1"] = 2
    assert audit(rows+[duplicate], repeats) == (8, 10, 8, 1, 1, 2, Fraction(5,9), Fraction(1,2))
    paths = [("first","1/2"), ("extra","1/4"), ("first","1/2")]
    pi = c["joint_probability"](paths)
    assert pi == Fraction(5,8)
    # 新设计两条独立路径的联合概率不是 W1 登记的 1/2，不能混入旧题。
    enlarged = [dict(rows[0], pi=str(pi)), *rows[1:]]
    denied(lambda: audit(enlarged))
    assert audit(enlarged, design="Audit-2")[6] == Fraction(19,27)
    denied(lambda: audit(rows, design="Audit-2"))
    denied(lambda: c["joint_probability"](paths + [("extra","1/3")]))
    print("R-AUDIT", "unique 2/3, explicit repeat 5/9, new design pi=5/8 -> 19/27, no mixing")


def audit_roster(c, e, h):
    """缺窗不是抽零次。先检五份原件，后给每个窗选择 0、1 或 2 个抽次。"""
    report, audit = c["audit_report"], c["audit"]
    original = c["source"]["audit"]
    ids = ["W1","W2","W3","W4","W5"]
    for design,w1 in (("Audit-1",Fraction(2)), ("Audit-2",Fraction(8,5))):
        rows = [dict(original[0],pi=str(1/w1)), *original[1:]]
        first = report(rows,design=design)
        assert first["kind"] == "FULL" and first["design"] == design
        assert first["counts"] == dict.fromkeys(ids,1)
        for keep in product((False,True),repeat=5):
            if all(keep):
                continue
            subset = [r for r,present in zip(rows,keep) if present]
            # 有件时用重复行补齐到五条，仍缺登记的窗。
            padded = subset + subset[:1]*(5-len(subset))
            denied(lambda: audit(subset,design=design))
            denied(lambda: report(padded,{},design=design))
            denied(lambda: report(padded,{r["id"]:1 for r in subset},design=design))
        # W2 与 W5 的扫描状态、空命中及入样概率相同。调包会丢掉 W2 的漏检归属。
        swapped = deepcopy(rows)
        swapped[1]["ref"],swapped[4]["ref"] = swapped[4]["ref"],swapped[1]["ref"]
        denied(lambda: report(swapped,design=design))
        for n in product(range(3),repeat=5):
            a,b,f,g,_ = n
            tp = fp = 2*w1*a
            fn = w1*a+4*b+2*f
            expected = (tp,fn,fp,g,g,2*f,fn/(tp+fn) if tp+fn else None,fp/(tp+fp) if tp+fp else None)
            draws = {k:t for k,t in zip(ids,n) if t}
            actual = report(rows+rows[::-1],draws,design=design)
            assert actual == dict(kind="REPLICATE",design=design,counts=dict(zip(ids,n)),metrics=expected)
        assert report(rows,design=design) == first
    # 三窗算术只能由完整材料上的明示复抽得到。改 C 原包审计件不改变前缀，却使全读和 E 建案失效。
    select = {"W1":1,"W4":1,"W5":1}
    projected = report(original,select)
    assert projected["kind"] == "REPLICATE" and projected["metrics"][5:7] == (0,Fraction(1,3))
    req = c["source"]["request"]
    front = dict(req,key="audit-prefix",body=dict(req["body"],includeOutcome=False))
    try:
        c["source"]["audit"] = [r for r in original if r["id"] in select]
        assert c["respond"](front,seen={},outcome_auth=False)["data"]["status"] == "PREFIX_ONLY"
        assert c["respond"](req,seen={})["status"] == 409
        denied(lambda: e["isolate"](e["D"],h))
    finally:
        c["source"]["audit"] = original
    assert report(original)["metrics"][5:7] == (2,Fraction(2,3))
    assert c["respond"](req,seen={})["status"] == 200 and len(e["isolate"](e["D"],h)) == 48
    print("R-AUDIT", "62 incomplete frames held, 486 explicit draws, C full read and J8 restored")


def closure_checks(c, e):
    """从唯一生效点推导两个状态，再分别伪造其中一个或两个，重新取证。"""
    rows = c["source"]["rows"]
    base = c["discover"](rows)
    valid = rejected = 0
    for at, heard in ((9999,11500), (10000,11500), (10001,11500),
                      (11999,11999), (11999,12500), (12001,12500)):
        for first, last in product((True,False),repeat=2):
            sample = deepcopy(rows)
            sample[0]["c0"]["open"] = first
            sample[0]["c1"].update(open=last, trapped=not last, close=[at,heard,1])
            p = c["prefix"](sample[0])
            assert c["opportunity"](p) == ("YES" if first else "NO")
            labels = [e["classify"](p, mode) for mode in (False,True)]
            facts, clusters, edges, missing = c["discover"](sample)
            if (first,last) == (at > 10000, at > 12000):
                valid += 1
                assert not c["conflicts"](p) and clusters == base[1] and edges == base[2]
                assert facts["EY-01"]["block"] == ("YES" if heard < 12000 else "NO")
                assert labels == (["B","B"] if heard < 12000 else ["N","E"] if last else ["N","N"])
            else:
                rejected += 1
                assert c["conflicts"](p) and labels == ["U","U"]
                assert "EY-01" in missing and not any("EY-01" in k for k in [*clusters,*edges])
                assert c["vector"](p) is None and c["execution"](sample[0])["active"] is None
                denied(lambda: c["packet"](sample))
            assert c["handoff"](sample) is None
    assert (valid,rejected) == (6,18)
    # 12000 实启，获悉序号 1 在启动序号 2 前，可反推封路必在启动前。
    for seq, expected in ((1,"B"), (2,"U"), (None,"U"), (3,"N")):
        row = deepcopy(rows[0])
        row["c1"].update(open=False, trapped=True, close=[12000,12000,seq])
        p = c["prefix"](row)
        assert all(e["classify"](p, mode) == expected for mode in (False,True))
    # 同毫秒封路，12500 才获知。生效在启动之前仍不知情，反序则冲突。
    for actual_order, expected in ((1,"N"), (3,"U")):
        row = deepcopy(rows[0])
        row["c1"].update(open=False, trapped=True, close=[12000,12500,1], closeSeq=actual_order)
        p = c["prefix"](row)
        assert all(e["classify"](p, mode) == expected for mode in (False,True))
        assert bool(c["conflicts"](p)) == (actual_order == 3)
    assert c["discover"](rows) == base and c["handoff"](rows) == c["source"]["handoff"]
    print("R-EARLY", "6 matched and 18 contradictory route pairs, 6 same-tick cases")


def passage_checks(c, e):
    """以毫秒枚举和独立的同刻次序作对照。分开核物理通行、原资格、分类与提示。"""
    rows = c["source"]["rows"]
    def event(**attrs):
        r = deepcopy(rows[0])
        r["c1"].update(attrs)
        return r
    def labels(p):
        return tuple(e["classify"](p, mode) for mode in (False,True))
    def prompt(r):
        return c["packet"]([r,*rows[1:]])

    # 反馈获知晚于实启也按实启生效时刻比较。裸投影不得被新推论改写。
    seen = 0
    for s,dt,seq,heard,initial in product((10002,13300,19998),(-1,0,1),(1,2,3,None),
                                           (20000,20001),(True,None)):
        r = event(order=s-1,start=[s,20000,2],open=None,close=[s+dt,heard,4],closeSeq=seq)
        r["c0"]["open"] = initial
        p = c["prefix"](r)
        frozen = "YES" if initial else "UNKNOWN"
        if heard>20000:
            physical = None
            assert p["c1"]["close"] is None and "closeSeq" not in p["c1"]
        elif dt:
            physical = dt>0
        else:
            physical = {1:False,2:None,3:True,None:None}[seq]
        expected = "NO" if physical is False else frozen if physical else "UNKNOWN"
        got = c["judge"](p)
        assert c["opportunity"](p) == got["eligible"] == frozen
        assert got["early"] == expected and c["passage"](p) is physical, (s,dt,seq,heard,initial,got)
        assert p == c["prefix"](r) and p["c1"]["open"] is None
        tie = heard<=20000 and dt==0 and seq in (None,2)
        if tie:
            assert "CLOSE_ORDER_UNKNOWN" in c["conflicts"](p) and labels(p)==("U","U")
            denied(lambda: prompt(r))
        else:
            assert not c["conflicts"](p)
            assert labels(p) == ("N", {"YES":"E","NO":"N","UNKNOWN":"U"}[expected])
            without = deepcopy(r)
            without["c1"].update(close=None,closeSeq=None,order=None,trapped=None)
            without["c2"] = dict(result="intercepted",at=s+1)
            packet = prompt(r)
            assert packet == prompt(without) and packet["columns"] == c["model"]["prompt"]["columns"]
            assert len(packet["rows"][0]) == 11 and packet["rows"][0][8] is None
        seen += 1

    # 对缺点证的同根承诺，枚举所有可能实启。T=S 且无启动序时不能证明必封。
    count = 0
    orders = (None,9999,10000,10001,14600,14601,19999,20000,20001)
    for order in orders:
        possibilities = [s for s in range(10000,20001)
                         if order is None or order>20000 or order<=s]
        for t,heard,scan in product((9999,10000,10001,14599,14600,14601,19999,20000),
                                    (20000,20001),("FULL","GAP","UNSCANNED")):
            r = event(order=order,start=None,close=[t,heard,4],scan=scan)
            r["c0"]["open"] = None if t<=10000 else True
            p = c["prefix"](r)
            assert not c["conflicts"](p)
            assert c["launch_bounds"](p)==(possibilities[0],possibilities[-1])
            assert all(p["c1"][k] is None for k in ("start","open","whole","outer","trapped","xy"))
            # 即使启动能与实封同刻，末端截面也可能已确定不满足原路通这一必要条件。
            end_closed = heard<=20000 and t<=10000
            blocked = end_closed or (heard<=20000 and all(t<s for s in possibilities))
            got = c["judge"](p)
            assert got["early"] == ("NO" if blocked else "UNKNOWN"), (order,t,heard,scan,got)
            assert c["opportunity"](p) == ("UNKNOWN" if t<=10000 else "YES")
            assert got["eligible"] == ("NO" if end_closed else c["opportunity"](p))
            assert got["block"] == "UNKNOWN" and labels(p)==("U","U")
            if scan=="FULL":
                r["c1"]["empty"] = True
                p = c["prefix"](r)
                assert c["launch_bounds"](p)==() and labels(p)==("Z","Z")
                assert c["judge"](p)["early"] == c["judge"](p)["block"] == "NO"
            count += 1
    print("R-EARLY", seen, "known launches,", count, "missing launches; full empty receipts checked separately")

    # 缺 T 时只取已证 H 给出的上界。不能反推 H 晚就一定通行。
    for observed,dt,seq in product((True,False),(-1,0,1),(1,2,3,None)):
        r = event(order=14601,start=[14601,15000,2] if observed else None,open=None,
                  close=[None,14601+dt,seq])
        p = c["prefix"](r)
        before = dt<0 or observed and dt==0 and seq==1
        assert "CLOSE_TIME_UNKNOWN" in c["conflicts"](p)
        assert c["judge"](p)["early"] == ("NO" if before else "UNKNOWN"), (observed,dt,seq)
        assert c["judge"](p)["block"] == ("NO" if observed else "UNKNOWN")
        assert labels(p)==("U","U")
        denied(lambda: prompt(r))

    # 整刻末已封与该毫秒内先启动可以同时成立，持续可通与末端已封则矛盾。
    r = event(order=None,start=[10000,10000,2],open=None,close=[10000,10100,4],closeSeq=3)
    r["c0"]["open"] = False
    p = c["prefix"](r)
    assert c["passage"](p) is True and not c["conflicts"](p) and labels(p)==("N","N")
    assert c["opportunity"](p)=="NO" and c["judge"](p)==dict(eligible="NO",early="NO",block="NO")
    r["c0"]["open"] = None
    p = c["prefix"](r)
    assert c["passage"](p) is True and not c["conflicts"](p) and labels(p)==("N","N")
    assert c["opportunity"](p)=="UNKNOWN" and c["judge"](p)==dict(eligible="NO",early="NO",block="NO")
    r["c1"]["open"] = True
    p = c["prefix"](r)
    assert "CLOSED0_OPEN" in c["conflicts"](p) and labels(p)==("U","U")
    # 单闭无重开的不对称性。末通能证同毫秒的点通，末封不能证该刻内已封。
    # 反向由启动点实封推断整刻末封，也仅限于 S=c0。
    for s,initial in product((10000,10001),(True,False,None)):
        r = event(order=None,start=[s,15000,2],open=None,close=None)
        r["c0"]["open"] = initial
        p = c["prefix"](r)
        at_launch = True if initial is True and s==10000 else False if initial is False and s>10000 else None
        assert c["passage"](p) is at_launch and c["launch_bounds"](p)==(s,s)
        expected = "YES" if at_launch else "NO" if initial is False else "UNKNOWN"
        assert c["judge"](p)["early"]==expected
        assert labels(p)==("N",{"YES":"E","NO":"N","UNKNOWN":"U"}[expected])
        assert prompt(r)["rows"][0][8] is None
    for s,(opened,trapped) in product((10000,10001),((False,None),(None,True),(False,True))):
        r = event(order=None,start=[s,15000,2],open=opened,trapped=trapped,close=None)
        r["c0"]["open"] = None
        p = c["prefix"](r)
        assert c["opportunity"](p)=="UNKNOWN"
        assert c["judge"](p)["eligible"]==("NO" if s==10000 else "UNKNOWN")
        assert c["judge"](p)["early"]=="NO"
    # H 本身也能约束 c0 末状态。T 缺失时 E 仍须暂扣。H 缺失时不偷用 T 或序号。
    for heard in (9999,10000,10001):
        r = event(order=None,start=None,close=[None,heard,2])
        r["c0"]["open"] = None
        p = c["prefix"](r)
        expected = "NO" if heard<=10000 else "UNKNOWN"
        assert c["opportunity"](p)==expected and labels(p)==("U","U")
        assert c["judge"](p)==dict(eligible=expected,early=expected,block="UNKNOWN")
        r["c1"].update(close=[heard,None,2],closeSeq=3)
        p = c["prefix"](r)
        assert p["c1"]["close"]==[None,None,None] and "closeSeq" not in p["c1"]
        assert c["opportunity"](p)=="UNKNOWN" and labels(p)==("U","U")
        assert all(v=="UNKNOWN" for v in c["judge"](p).values())
    # 实封序与收报序冲突，不能只择一条有利的先后关系。空查或命令与实启互斥时也无可信点。
    for change,issue in ((dict(close=[12000,12000,1],closeSeq=3),"CLOSE_RECEIPT_BEFORE_EFFECT"),
                         (dict(empty=True),"EMPTY_START"),(dict(order=12001),"ORDER_START")):
        r = event(open=None,**change)
        p = c["prefix"](r)
        assert issue in c["conflicts"](p) and c["passage"](p) is None
        if issue!="CLOSE_RECEIPT_BEFORE_EFFECT":
            assert c["launch_bounds"](p) is None
        assert c["judge"](p)["early"]=="UNKNOWN" and labels(p)==("U","U")
        denied(lambda: prompt(r))
    denied(lambda: c["prefix"](event(close=[11500,11499,1])))
    # 风险收报与封路收报是两种不同的先后关系。
    for seq,answer in ((1,"YES"),(2,"UNKNOWN"),(None,"UNKNOWN"),(3,"NO")):
        r = event(order=None,start=[10000,10000,2],open=None,close=[10001,15000,4])
        r["c0"]["receipt"] = [9000,10000,seq]
        p = c["prefix"](r)
        assert c["opportunity"](p)=="YES" and c["judge"](p)["early"]==answer
    # 两条通行见证冲突时，独立否决仍生效。E 不消费有冲突的前缀。
    for negative in ("task","whole","outer"):
        r = event(open=True,close=[11500,11800,1])
        if negative=="task":
            r["c0"]["task"] = "gather"
        else:
            r["c1"][negative] = False
        p = c["prefix"](r)
        assert "OPEN1_CLOSED" in c["conflicts"](p) and labels(p)==("U","U")
        assert c["judge"](p)["early"] == c["judge"](p)["block"] == "NO"
    assert c["handoff"](rows)==c["source"]["handoff"] and c["packet"](rows)==c["model"]["prompt"]
    print("R-EARLY", "24 receipt bounds, opening tick, risk order, missing times and independent denials")


def closure_receipts(c):
    """两代、两种后效许可、三种受理阶段。即使原四例读数相同，判据变更仍须重算。"""
    read = c["respond"]
    trials = 0
    for restored,outcome,stage in product((False,True),(False,True),("PENDING","UNSCANNED","DONE")):
        q = deepcopy(c["source"]["request"])
        q["key"] = "c-revision"
        q["snapshot"] = "Early-1R" if restored else "Early-1"
        q["body"]["includeOutcome"] = outcome
        book = {}
        args = dict(restored=restored,pending=stage=="PENDING",scans=stage!="UNSCANNED")
        response = read(q,seen=book,**args)
        receipt, = book.values()
        assert receipt["phase"]==stage and receipt["revision"][-2]=="closure4"
        assert read(q,replay=q,seen=book,**args)==response
        # 仅用登记和原四例重建旧方法的指纹，不把已登记的旧版当成任意畸形修订。
        receipt["revision"] = (*receipt["revision"][:-2],"closure3","access4")
        evidence = [receipt["revision"],c["registered_prefix"]]
        if stage=="DONE" and outcome:
            evidence.append({r["match"]:r["c2"] for r in c["source"]["rows"]})
            if not restored:
                evidence.extend([c["registered_data"],c["model"]])
        receipt["inputs"] = c["fingerprint"](evidence)
        old = deepcopy(book)
        for replay,permitted in product((None,q),(True,False)):
            r = read(q,replay=replay,seen=book,key_auth=permitted,**args)
            assert r["status"]==(410 if permitted else 403) and r["data"] is r["snapshot"] is None
            assert book==old
        fresh = dict(q,key="new-revision")
        current = read(fresh,seen=book,restored=restored)
        assert current["status"]==200 and read(fresh,replay=fresh,seen=book,restored=restored)==current
        assert all(book[k]==v for k,v in old.items())
        trials += 1
    print("R-EARLY", trials, "closure3 receipts retired, 403 first, closure4 recomputed")


def admission_checks(e, h):
    """本次准入只用 K、V 实况。M 的预定身份、分层和窗数仍须核验。"""
    d, isolate, projection = e["D"], e["isolate"], e["admission_data"]
    sets = d["sealedSets"]
    k, v, m = (sets[key] for key in ("calibration","holdout","monitor"))
    assert k == ["K1","K2"] and v == [f"V{i}" for i in range(1,7)] and m == ["M1","M2"]
    assert set(sets["discovery"]) == set(h["exposed"])
    assert {"R-BENCH/all","R-SERIES/all","R-CROSS/all"} <= set(sets["additional_exposures"])
    exposed = sets["discovery"] + sets["additional_exposures"]
    assert len(set(exposed+k+v+m)) == len(exposed+k+v+m)
    assert d["registration"]["scope"]["output"] == "structure-only"
    assert d["monitorPlan"] == {"M1":{"stratum":"P","windows":6},"M2":{"stratum":"Q","windows":6}}
    # 先移走下一期实况，连同监测票与恢复凭据都不出现在这份供料里。
    current = deepcopy(d)
    for key in ("monitorBlind","monitorVotes","monitorRuling","restoreO0"):
        current.pop(key)
    del current["performance"]["alarm"], current["performance"]["restore"], current["guard"]["onlineCases"]
    for g in m:
        del current["frames"][g]
        current["registry"][g] = current["registry"][g][:5]
    admitted = isolate(current,h)
    plan = projection(current)
    assert len(admitted) == 48 and set(admitted) == {f"{g}-{n}" for g in k+v for n in range(1,7)}
    assert set(plan["frames"]) == set(k+v)
    assert set(plan["inputs"]) == {x for g in k+v for x in d["frames"][g][1:]}
    assert plan["monitorPlan"] == d["monitorPlan"] and plan["registry"] == current["registry"]
    assert plan["guard"] == current["guard"]
    for g in m:
        assert len(plan["registry"][g]) == 5
    for g in k+v:
        assert all(admitted[f"{g}-{n}"]["group"] == g for n in range(1,7))
    # 补、换、缺 M 实测均不得改变准入依据。新原型仅被 M 引用。
    for change in ("complete","shift","swap","missing","future_only"):
        later = deepcopy(d)
        if change == "shift":
            later["registry"]["M1"][5][0] += 1
        if change == "swap":
            later["frames"]["M1"][2] = "x02"
        if change == "missing":
            later["frames"]["M1"][2] = None
        if change == "future_only":
            later["inputs"]["x13"] = deepcopy(later["inputs"]["x08"])
            later["inputs"]["x13"][1][0] -= 1
            later["frames"]["M1"][2] = "x13"
        assert projection(later) == plan and isolate(later,h) == admitted
    # M 身份各列与已验 V 重合，即使还没有一条监测实况也必须拒收。
    for i in range(5):
        bad = deepcopy(current)
        bad["registry"]["M1"][i] = bad["registry"]["V1"][i]
        denied(lambda: isolate(bad,h))
    for change in ("missing_id","swap_role","columns","layer","count","seen","unknown","early","removed",
                   "calibration","validation","shared_input"):
        bad = deepcopy(current)
        if change == "missing_id":
            bad["registry"]["M2"].pop()
        if change == "swap_role":
            bad["registry"]["M2"][3] = bad["registry"]["K1"][2]
        if change == "columns":
            columns = bad["registryFields"]
            columns[0],columns[4] = columns[4],columns[0]
        if change == "layer":
            bad["monitorPlan"]["M1"]["stratum"] = "Q"
        if change == "count":
            bad["monitorPlan"]["M2"]["windows"] = 5
        if change == "seen":
            bad["sealedSets"]["monitor"][0] = h["exposed"][0]
        if change == "unknown":
            bad["sealedSets"]["unknownLinks"] = [["M1","V1"]]
        if change == "early":
            bad["sealedSets"]["earlyReaders"] = ["V2"]
        if change == "removed":
            bad["sealedSets"]["additional_exposures"].remove("R-BENCH/all")
        if change == "calibration":
            bad["registry"]["K1"][5][0] += 1
        if change == "validation":
            del bad["frames"]["V1"]
        if change == "shared_input":
            # x08 同时被本期与后期引用，修改它就已经改变了本期原件。
            bad["inputs"]["x08"][1][0] -= 1
        denied(lambda: isolate(bad,h))
    c = e["C"]
    revision = c["supplement_handoff"](c["supplement_rows"]())
    denied(lambda: isolate(current,revision))
    assert isolate(current,h) == isolate(d,h) == admitted
    print("R-EARLY J8", "K 12 + V 36, M plan only, 5 observation variants, 17 identity/plan/input refusals")
    return admitted


def retrospective(e, admitted):
    """所有教学原件齐备后再回顾 60 窗。此结果不反馈给准入。"""
    d = e["D"]
    all_rows = e["expand"](d)
    future = {f"M{i}-{j}" for i in (1,2) for j in range(1,7)}
    assert len(all_rows) == 60 and set(all_rows) - set(admitted) == future
    assert all(all_rows[k] == row for k,row in admitted.items())
    for key,row in all_rows.items():
        group,slot = key.split("-")
        origin,series,actor,opp,source,offsets = d["registry"][group]
        assert (row["group"],row["series"],row["actor"],row["opposition"]) == (group,series,actor,opp)
        assert row["match"] == origin+"/"+slot and row["item"] == source+"/"+slot
        assert row["stratum"] == d["frames"][group][0]
        if key in future:
            assert row["stratum"] == d["monitorPlan"][group]["stratum"]
        witness = dict(zip(d["prefixFields"],d["inputs"][d["frames"][group][int(slot)]],strict=True))
        delta = offsets[int(slot)-1]
        if witness["receipt"] is not None:
            assert row["c0"]["receipt"][0] + delta == witness["receipt"][0]
        elif witness["start"] is not None:
            assert row["c1"]["start"][0] + delta == witness["start"][0]
    print("R-EARLY retrospective", "60 windows including 12 M observations, separate from J8")


def intake(h):
    """用 C 从四局重建的交接试取 E。不验证实际比赛独立性。"""
    e = load("E")
    d = e["D"]
    c = e["C"]
    supplement_checks(c, e, h)
    timing(c, e)
    closure_checks(c, e)
    passage_checks(c,e)
    closure_receipts(c)
    audit_checks(c)
    audit_roster(c,e,h)
    frames = admission_checks(e,h)
    # 改一项且维持表面上的独立组数。保留原始失败版本的具体输入。
    mutations = {"snapshot": "Early-9", "rev": "V2", "counter": "EY-01",
                 "unknown": [], "members": ["EY-02", "EY-03"],
                 "necessary": "other", "status": "RELEASED"}
    for key, value in mutations.items():
        try:
            e["isolate"](d, dict(h, **{key: value}))
        except ValueError:
            continue
        raise AssertionError(("altered C proposal accepted by E", key))
    assert e["isolate"](d, h) == frames
    # 只改 E 实收的 C 原件之一，不改提案。全量回执须拒，前缀不依赖后效。
    request = c["source"]["request"]
    prefix_only = dict(request, key="local", body=dict(request["body"], includeOutcome=False))
    scope = c["source"]["registration"]
    for key in ("actor", "build", "mask", "cuts", "method"):
        original = scope[key]
        try:
            scope[key] = False
            assert c["respond"](prefix_only, outcome_auth=False)["status"] == 409
            assert c["respond"](prefix_only, auth=False)["status"] == 403
            denied(lambda: e["isolate"](d, h))
        finally:
            scope[key] = original
        assert c["respond"](prefix_only, outcome_auth=False)["status"] == 200
    for obj, key, change in (
            (c["model"]["prompt"]["rows"][0], 1, "gather"),
            (c["model"]["reply"], "support", ["p","r"]),
            (c["source"]["rows"][1]["c2"], "at", 13500)):
        original = obj[key]
        try:
            obj[key] = change
            assert c["respond"](prefix_only, outcome_auth=False)["data"]["status"] == "PREFIX_ONLY"
            assert c["respond"](request)["status"] == 409
            assert not c["verify_package"](c["source"], c["model"])
            denied(lambda: e["isolate"](d, h))
        finally:
            obj[key] = original
        assert e["isolate"](d, h) == frames
    print("R-EARLY", "V1 proposal -> V2 evaluation input", len(frames),
          "synthetic windows,", len(mutations), "altered proposals, 5 scope and 3 witness changes held")
    retrospective(e,frames)


if __name__ == "__main__":
    compare = load("B")
    ferry(compare)
    composition(compare)
    roster_checks(compare)
    reverse_control(compare)
    series_checks(compare)
    reference_checks(compare)
    registered_bench(compare)
    registered_series(compare)
    measure_checks(compare)
    proposal = discovery()
    wire(compare, load("C"))
    reissue()
    time_bounds(compare, load("C"))
    intake(proposal)
