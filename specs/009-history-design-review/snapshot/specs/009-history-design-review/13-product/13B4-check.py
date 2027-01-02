"""T094 · 公开合成题的纸面判据与索引核对。只读，不模拟真实授权或冷启动。"""
import csv
import json
import re
import runpy
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent
if not __debug__:
    raise RuntimeError("演算需要启用断言")


def read(p):
    return p.read_text(encoding="utf-8")


def table(name):
    return list(csv.DictReader(read(HERE / (name + ".csv")).splitlines()))


def keyed(name, key):
    rows = table(name)
    ids = {r[key]: r for r in rows}
    assert len(rows) == len(ids)
    return ids


def indices():
    texts = {tag: read(HERE / ("13B4" + suffix + ".md"))
             for tag, suffix in (("主", ""), ("队", "-team"), ("赛", "-series"))}
    links = 0
    for text in texts.values():
        for target in re.findall(r'\]\(([^)]+)\)', text):
            path, _, fragment = target.partition("#")
            f = HERE / path
            assert f.is_file(), target
            if fragment:
                assert 'id="' + fragment + '"' in read(f), target
            links += 1
    basis = {r["义务ID"] for r in table("basis") if "B4" in r["责任"].split()}
    assert basis == {"13H%03d" % v for v in (5, 9, 37, 38, 39, 45, 46, 47, 53)}
    assert all(k in texts["主"].split("## 7　改动依据")[1] for k in basis)
    ix = keyed("13B4-cases", "用例")
    cases = {r["id"]: (i, r) for i, r in enumerate(table("acceptance"), 2) if "B0" in r["pages"]}
    assert set(ix) == set(cases) and len(ix) == 43
    for k, row in ix.items():
        i, r = cases[k]
        assert (row["专题"], row["页面"], row["验法"], row["核对动作"], row["退件"]) == (
            r["topic"], r["pages"], r["level"], r["action"], r["negative"])
        assert row["acceptance行"] == str(i) and bool(r["recovery"])
        assert (row["责任"] == "直接") == ("B4" in r["topic"].split())
    direct = [r for r in ix.values() if r["责任"] == "直接"]
    assert len(direct) == 26 and sum(r["验法"] == "操作" for r in direct) == 21
    trace = keyed("13B4-trace", "点编号")
    pages = {r["历史页号"]: r for r in table("ownership-pages") if r["009待核任务"] == "T094"}
    rows = {r["点编号"]: (i, r) for i, r in enumerate(table("ownership"), 2)
            if "T094" in r["待核专题"].split()}
    edges, p3 = table("ownership-edges"), table("ownership-p3")
    entities = keyed("ownership-entities", "实体ID")
    assert set(rows) == set(trace) and len(trace) == 83
    assert sum(r["树"] == "功能" for i, r in rows.values()) == 39
    assert set(pages) == {"B01", "B02", "B03", "B04"}
    source_rows = table("ownership")
    primaries, touched = set(), set()
    seen, local = set(), set()
    for k, row in trace.items():
        i, r = rows[k]
        assert str(i) == row["ownership行"]
        assert row["主实体"] == r["主对象ID"] and row["上下文"] == r["关联上下文ID"]
        assert {row["主实体"], *row["上下文"].split()} - {"-"} <= entities.keys()
        primaries.add(row["主实体"])
        touched.add(row["主实体"])
        assert k in entities[row["主实体"]]["主" + r["树"]].split()
        for ref in set(row["上下文"].split()) - {"-"}:
            assert k in entities[ref]["关联" + r["树"]].split()
            touched.add(ref)
        assert row["原判据"] == r["原树判据"] and row["直接对端"] == r["对端编号"]
        assert row["原范围"] == r["原范围"] and row["末项"] == r["末项"]
        assert set(row["相关用例"].split()) <= ix.keys()
        assert row["P3行"] == r["P3专项行"]
        if row["P3行"] != "-":
            assert p3[int(row["P3行"]) - 2]["点编号"] == k
        assert set(row["本域页"].split()) == {
            p for p, item in pages.items() if k in item["关联" + r["树"]].split()}
        related = {j for j, e in enumerate(edges, 2) if k in [e["功能"], e["技术"]]}
        assert related == {int(x) for x in row["关系行"].split() if x != "-"}
        opposite = {edges[j-2][end] for j in related for end in ("功能", "技术")} - {k}
        assert opposite == set(row["直接对端"].split()) - {"独立出口"}
        if not related:
            assert k == "S4.02" and row["原范围"] == "独立出口"
        seen |= related
        for j in related:
            e = edges[j - 2]
            for end in ("功能", "技术"):
                src = source_rows[int(e[end+"行"])-2]
                assert (e[end],e[end+"主对象"],e[end+"范围"]) == (
                    src["点编号"],src["主对象ID"],src["原范围"])
            if {e["功能"], e["技术"]} <= rows.keys():
                local.add(j)
    for r in list(ix.values()) + list(trace.values()):
        for item in r["位置"].split():
            key, parts = item.split("§")
            assert all("## " + p + "　" in texts[key] for p in parts.split("/")), item
    assert (len(seen), len(local), len(primaries), len(touched)) == (156, 80, 33, 63)
    assert sum(r["P3行"] != "-" for r in trace.values()) == 8
    assert sum(r["原范围"] == "引擎历史" for r in trace.values()) == 5
    print("T094 原义务 9、AC 26+17（直接操作21、契约5）、功能39、技术44、关系",
          len(seen), "其中两端均在本组", len(local), "对象 33／含上下文 63，P3 8，链接", links)
    return [json.loads(s) for s in re.findall(r'```json\n(.*?)\n```', texts["主"], re.S)]


def ferry(messages):
    src = json.loads(read(D / "09-ai-review/bridge.json"))
    original = json.dumps(src, sort_keys=True)
    a, p = src["after"], src["prior"]
    assert src["members"] == ["a9", "a10", "a11", "a12"]
    assert [a[k + "_ms"] for k in ("ordered", "accepted", "started")] == [1540000] * 3
    assert [a["arrived_ms"] - x for x in (p["deadline_ms"], a["breach_ms"])] == [22000, 12000]
    check = runpy.run_path(str(D / "11-knowledge/timing.py"))["time_check"]
    b, d = max(p["delivered_ms"], p["release_ms"]), p["deadline_ms"]
    def duration(dist, speed):
        return (1000 * dist + speed - 1) // speed
    t = duration(84, 2)
    assert t == p["travel_ms"] and check() == dict(latest=1518000, slack=6000, eligible=True)
    assert duration(1, 3) == 334
    # 独立枚举同刻先后、未知耗时、严格截止和保证边界，按“最早到达”正推。
    n = 0
    for recv, free, travel, goal, clear, inclusive in product(
            [None, b, 1518000, 1518001, 1522000], [None, b, 1541000],
            [None, 1, 42000, 50000], [b, b+1, d, d+1], [True, False, None], [True, False, None]):
        start = max(b, recv or 0, free or 0)
        lower_arrival = start + (travel or 1)
        known = None not in (recv, free, travel)
        margin = goal - lower_arrival if known else None
        if clear is False or lower_arrival > goal or (inclusive is False and lower_arrival == goal):
            verdict = False
        elif known and clear and lower_arrival <= d and (margin > 0 or inclusive is True):
            verdict = True
        else:
            verdict = None
        latest = None if travel is None or inclusive is None else goal - travel - int(not inclusive)
        out = check(received=recv, released=free, travel=travel, goal=goal,
                    clear=clear, allow_equal=inclusive, as_of=start)
        assert out == dict(latest=latest, slack=margin, eligible=verdict)
        n += 1

    def preview(start, ready=b, trip=t, extend=False):
        if ready is None or start < ready or not b <= start <= 1540000:
            return ("待核" if ready is None else "重选", None, None)
        arrival = start + trip
        return ("按期" if arrival <= d else "超时", d-arrival, arrival if extend or arrival <= d else None)

    assert [preview(x) for x in (1518000, 1518001, 1522000)] == [
        ("按期", 0, d), ("超时", -1, None), ("超时", -4000, None)]
    assert preview(1518000, 1522000) == ("重选", None, None)
    assert preview(1518000, None) == ("待核", None, None)
    assert preview(1522000, 1522000, extend=True) == ("超时", -4000, 1564000)
    assert preview(1522000, trip=duration(100, 2), extend=True) == ("超时", -12000, 1572000)
    assert [d - b - duration(100, x) for x in (2, 4)] == [-2000, 23000]
    assert [4 * (a["started_ms"] - v) // 1000 for v in (b,1518000,1522000,1540000)] == [112,88,72,0]
    assert [check(travel=t+prep)["eligible"] for prep in [6000,6001]] == [True,False]
    assert [preview(v, extend=True)[2] for v in [1518001,1522000]] == [1560001,1564000]
    # 未揭投影只消费白名单前缀和教材标尺。
    def prefix(case):
        return (case["prior"]["release_ms"], case["prior"]["delivered_ms"],
                (1512000, 1540000, 1518000), preview(1518000))
    assert len({prefix(dict(src, after={"started_ms": x})) for x in (1531000,1547000,None)}) == 1
    req, rep, save, receipt = messages
    assert req["request"] == rep["request"] and save["request"] == receipt["request"]
    assert save["body"]["expect"] == req["branch"]["revision"] == 2
    assert save["body"]["camera"]["area"] == "西坡" and save["body"]["camera"]["zoom"] == 2
    assert receipt["projection"]["branch"] == "west@3"
    out = rep["projection"]
    assert preview(req["changes"][0]["value"])[1:] == (out["proposal"]["margin_ms"], out["proposal"]["arrival_ms"])
    assert out["initial"]["slack_ms"] == check()["slack"]
    assert json.dumps(src, sort_keys=True) == original
    print("AC034–040/043/088 端点差 22000、12000；时限对照", n, "组；首差 4000，撤警差16")


def scout(slack, upper, balance=0, escape=True, feedback=("近","外")):
    # 只验题设的两种可靠信号，其他条件均已满足。
    no, missing = [], []
    for reason, present, denied in [
            ("时间", upper is not None, slack < (upper or 0)),
            ("预算", balance is not None, balance is not None and balance < 0),
            ("退路", escape is not None, escape is False)]:
        if not present:
            missing.append(reason)
        if denied:
            no.append(reason)
    if len(feedback) != 2 or None in feedback:
        missing.append("反馈")
    verdict = ("否决" if no else "不查" if "反馈" not in missing and len(set(feedback)) == 1
               else "待核" if missing else "候选")
    return verdict, no, missing


def tradeoffs():
    assert [scout(6000,x)[0] for x in (4000,7000,None)] == ["候选","否决","待核"]
    assert [scout(x,None) for x in (-2000,-4000,-23000)] == [("否决",["时间"],["时间"])] * 3
    assert scout(6000,4000,-1,None) == ("否决",["预算"],["退路"])
    assert scout(6000,4000,feedback=("外","外"))[0]=="不查"
    assert scout(6000,4000,feedback=("外",None))[0]=="待核"
    ec=json.loads(read(D/"09-ai-review/economy.json"))
    p=ec["plan"]
    r=ec["rows"][0]
    assert (ec["build"],ec["fact"],ec["rules"],r["game"])==("EC1","EF1","ER1","EC-01")
    def payment(t):
        if t==p["decision"]:
            return None
        return p["wood"]-p["held"]+p["deposit"]*(t<p["decision"])-p["price"]
    assert [payment(t) for t in (r["deposit_ms"],100000,100001)] == [10,None,-20]
    assert [p["decision"]+max(p["build_ms"],f(p["research_ms"]))+p["train_ms"]
            for f in (max,sum)] == [140000,160000]
    assert (r["order"],r["start"],r["delivered"])==(100000,101000,140000)
    net=[0,10,-5,20]
    first=next(i for i,v in enumerate(net) if v>=0)
    held=next(i for i in range(4) if min(net[i:])>=0)
    after_loss=next(i for i,v in enumerate(net) if v>=0 and min(net[:i+1])<0)
    assert (first,held,after_loss)==(0,3,3) and 29999 < held*10000 <= 30000
    def choose(loss,miss=False):
        outcomes=[(20,6,0),(-20,-10,0)] + ([(20,-10,0)] if miss else [])
        regret=[max(max(row)-row[j] for row in outcomes) for j in range(3)]
        eligible=[j for j in range(3) if min(row[j] for row in outcomes)>=-loss]
        return regret,min(eligible,key=lambda j:regret[j])
    assert choose(12)==([20,14,20],1) and choose(9)[1]==2 and choose(12,True)==([20,30,20],2)
    assert [100-30-x for x in (20,0,10)]==[50,70,60]
    assert [max(0,x-y) for x,y in zip((150,7,2),(120,6,1))]==[30,1,1]
    assert [sum(x*y for x,y in zip(row,[5,5,15,60,15])) for row in [(62,72,93,97,96),(100,98,94,86,97)]]==[9325,9015]
    print("AC041/042/060/062/089 预算与退路分列；支付差10/待核/-20；交付140000/160000；父支余70")


def permissions():
    """分次取件的纸面预期。先验票再按本次独立用途出值，不模拟许可签发。"""
    vectors = json.loads(read(D / "09-ai-review/09C-vectors.json"))
    ctx = json.loads(read(HERE / "13A-state.json"))
    same = runpy.run_path(str(HERE / "13A-state.py"))["same"]
    meta = vectors["common"]
    cases = {r["id"]: r for r in vectors["responses"]}
    first, second, third = [cases[k]["cells"] for k in ("C1", "C2", "C3")]
    c3 = next(r for r in vectors["requests"] if r["id"] == "C3")
    endpoints = {i[0]: i[-1] for i in c3["slots"]}
    assert (endpoints["arrival"], endpoints["gate"]) == ("E08/arrival", "E09/breach")
    (link,) = third["arrival"]
    ticket = cases["C3"]["proofs"][link]
    plan = first["plan"]
    assert link == "proof-arrival" and plan["target"] == "G/inside"
    assert first["cost"]["near_via"] == ["W","F","G"]
    assert first["cost"]["via"] == ["W","S","G"]
    assert first["route"] == [42000,42000]
    a = ctx["A"]
    selected = [x.split("@")[0] for x in a["selection"]]
    expected = dict(kind="arrival", target="G/inside", units=selected,
                    task_root="FG-01/A/1", at_ms=a["at"], locator="E08/arrival")
    assert same(ticket,expected) and meta["clock"] == a["clock"] == "game-ms"
    assert (meta["game"],meta["task_root"],meta["units"]) == (a["match"],expected["task_root"],selected)
    assert second["move"]["units"] == selected and second["move"]["task_root"] == expected["task_root"]
    assert ticket["at_ms"] - second["start"] == 42000
    assert set(ctx["result"]["projection"]) == {
        "purpose","page","at","clock","event","field","item","source","unit","cutoff","build","slot"}
    assert vectors["support"]["arrival_delta"] == ["arrival","plan"]
    assert vectors["support"]["breach_delta"] == ["arrival","gate"]

    def after(proof, clock, actual, place, deadline, breach, assigned=plan):
        if not actual or not same(proof,expected) or clock != a["clock"]:
            return {}
        out = {"arrived_ms":proof["at_ms"]}
        if place:
            out["location"] = proof["target"]
        if deadline and same(assigned,plan):
            out["vs_plan_ms"] = proof["at_ms"] - assigned["arrive_by_ms"]
        if breach:
            out["vs_breach_ms"] = proof["at_ms"] - third["gate"]
        return out

    full = dict(arrived_ms=1582000,location="G/inside",vs_plan_ms=22000,vs_breach_ms=12000)
    for auth in product((False,True),repeat=4):
        want = {k:v for granted,(k,v) in zip(auth,full.items()) if granted and auth[0]}
        assert after(ticket,"game-ms",*auth) == want
    wrong = [dict(target="F"),dict(target="G"),dict(task_root="FG-01/B/1"),
             dict(units=selected[:3]+["a13"]),dict(locator="E08/start"),dict(at_ms=1582000.0)]
    rights = (True,)*4
    for change in wrong:
        assert after(ticket|change,"game-ms",*rights) == {}
    assert after(ticket,"wall-ms",*rights) == {}
    assert after(ticket,"game-ms",*rights,assigned=plan|{"target":"F"}) == {
        k:v for k,v in full.items() if k != "vs_plan_ms"}
    # 仅取讲解依赖，不读取观察或消息正文。无有效收报不得重放旧题。
    def initial(authorized):
        if not {"receipt","release","route","goal"} <= authorized:
            return None
        (msg,) = first["msg"]
        assert msg["valid"] and msg["earliest_verified"]
        ready = max(first["free"]["release_ms"],msg["delivered_ms"],first["cost"]["route_ready_ms"],
                    plan["formed_ms"],first["cost"]["route_known_ms"])
        return plan["arrive_by_ms"]-first["route"][1]-ready
    grants = {"receipt","release","route","goal","observation"}
    assert initial(grants) == initial(grants-{"observation"}) == 6000
    assert initial(grants-{"receipt"}|{"content"}) is None and initial({"content"}) is None
    print("AC034/035 09C 身份、错址等 7 种坏票、独立错计划、16 种分权；撤观察余 6000，正文不能补送达")


def restore():
    # 从 A 的冻结定位逐项改绑。不接外部服务，不签发凭据。
    ctx = json.loads(read(HERE/"13A-state.json"))
    a = ctx["A"]
    t = dict(a, **ctx["Tdiff"])
    assert (a["scene"], a["field"], a["at"]) == ("渡口","arrived",1582000)
    assert (t["scene"], t["field"], t["at"]) == ("西坡","started",1540000)
    assert t["versions"] == a["versions"] and t != a
    exact = runpy.run_path(str(HERE / "13A-state.py"))["exact"]
    def resolve(frozen, requested, allowed=True, current=True):
        guards = {g: True for g in ctx["guards"]}
        guards["target"] = allowed
        result = exact(frozen, requested, guards, current_grant=3 if current else 4)
        return requested["field"] if result == "RESTORE" else result
    for version in [True,1.0,"1",2,None]:
        bad = dict(a,ref=dict(a["ref"],revision=version))
        assert resolve(a,bad) == "STALE" and resolve(a,bad,False) == "UNAVAILABLE"
    for field in a:
        changed = {**a, field: None}
        assert resolve(a, changed) == "STALE"
        assert resolve(a, changed, False) == "UNAVAILABLE"
    assert resolve(a,t) == "STALE" and resolve(t,t) == "started" and resolve(a,a) == "arrived"
    assert resolve(a,a,current=False) == "STALE"
    deps = ctx["dependencies"]
    def visible(blocked):
        def live(k):
            return k not in blocked and all(live(j) for j in deps.get(k, ()))
        return {k for k in deps if live(k)}
    assert visible({"G1"}) == {"otherBuild","endpoints","handoverGap","breachGap"}
    assert "breachGap" not in visible({"E09"}) and "handoverGap" in visible({"E09"})
    assert not {"branch","initial","gapAnswer"} & visible({"E06.d","explicit"})
    assert "gapAnswer" in visible({"E06.d"}) and "gapAnswer" not in visible({"E06.d","prefix"})
    # 预存和撤步的纸面状态，只按独立命中取值。
    parent = (("common",30),)
    paths = {"甲": parent + (("alpha",20),), "乙": parent + (("beta",10),)}
    def value(name, blocked=()):
        if name not in paths or any(ref in blocked for ref, _ in paths[name]):
            return None
        return 100 - sum(amount for _, amount in paths[name])
    assert value("甲")==50 and value("乙")==60
    assert value("甲",{"alpha"}) is None and value("乙",{"alpha"})==60
    assert all(value(k,{"common"}) is None for k in paths)
    paths["甲"] = parent
    assert value("甲")==70 and value("乙")==60
    del paths["甲"]
    assert value("甲") is None and value("乙")==60
    print("AC039/045/046/089/106 逐项定位拒错",len(a),"项；送达、公共前缀、规则和独占支分别撤回")


def resume(messages):
    """从 r41 与 r43 的实值回到 S02。补测同控件错绑定，不替代分册双宽同次观测。"""
    state = runpy.run_path(str(HERE / "13A-state.py"))
    personal, same = state["personal"],state["same"]
    preview, result, save, receipt = messages
    body = save["body"]
    out = receipt["projection"]
    assert same(body["source"],preview["parent"])
    assert same(body["target"],preview["branch"])
    assert same(body["changes"][0],preview["changes"][0])
    assert same(body["changes"][1],dict(field="extend_clear",value=True,unit="flag"))
    assert same(out,dict(branch="west@3",node="n1@1",focus="duration",saved=True))
    assert out["branch"] == body["target"]["id"]+"@"+str(body["expect"]+1)
    assert body["seat"] == "A"
    def label(ref):
        return ref["id"]+"@"+str(ref["revision"])
    assert (label(preview["root"]),label(body["source"]),out["node"]) == ("ferry@1","n0@1","n1@1")
    assert same((body["changes"][0]["value"],result["projection"]["initial"]["duration_ms"],
                 body["camera"]["area"],body["camera"]["zoom"]),(1522000,42000,"西坡",2))
    # 对齐服务保存的全键。此处的 W、reader 仅为两条获权的合成身份。
    plan = ("plan","W","reader","乙","openPlan","P",1,"SER-3@1","SET@1","B01")
    branch = ("branch","W","reader","A","openBranch",out["branch"],"ferry@1",
              label(body["source"]),out["node"],"G1",None,"B01")
    alternate = ("report","W","reader","R1","03","F303")
    count = 0
    for row,other in [(plan,branch),(branch,plan)]:
        for pos in range(len(row)):
            wrong = row[:pos]+("另一项",)+row[pos+1:]
            # 本人列表有权，记录虽显示同名，任一键变化都退分区标题。
            assert personal(row,[row,other],[other,wrong],True) == ("TITLE","list",set())
            assert personal(row,[row,other],[other,wrong],False) == ("UNAVAILABLE",None,set())
            count += 1
        # 先开另一行，另一行换版，本行移到页尾；只保留本行，二次回退重核。
        replacement = (*other[:-2],"换版",other[-1])
        assert personal(row,[other],[replacement,alternate,row],True) == ("RESTORE",row,{row})
        assert personal(row,[row],[replacement,alternate],True) == ("TITLE","list",set())
    # 保持同一个 B01 名字和控件，上一轮误传 P@1 作为无关联支的计划。
    assert personal(branch,[],[plan,branch[:-2]+("P@1","B01")],True) == ("TITLE","list",set())
    print("AC009/088/101/106 从 r43 复核两条来处，逐键更换",count,"项及叠加失权，换版他行剔除")


def readbacks():
    """AC098. Compare the three local decisions with a separate table of expected signals."""
    series = runpy.run_path(str(HERE / "13B4-series.py"))
    # 复述发出后，指挥能否及时获得它。末列由判断点的先序手算。
    scenarios = [
        (711999, {}, True), (712001, {}, False), (None, {}, False),
        (712000, {}, None), (712000, {"before": True}, True),
        (712000, {"before": False}, False), (None, {"complete": False}, None),
        (711999, {"same": False}, False),
    ]
    support = 0
    views = {"L":set(), "R":set()}
    for side, (at, options, expected), safe in product(("L","R"), scenarios, (True,False,None)):
        # 两翼没有收到乙的实收单。各自的动作只由本人输入决定。
        other = "R" if side == "L" else "L"
        addressed = series["flank"](710000,711000,side=side)
        far = series["flank"](None,None,side=other)
        views[side].add((addressed,far))
        assert addressed == ("HOLD_"+side,"SENT") and far == ("HOLD_"+other,"NO_CALL")
        if at is not None and options.get("same", True):
            assert series["check_order"](711000,at) == "OK"
        timely = series["receipt"](at, **options)
        assert timely is expected
        decision = series["captain"](timely,safe=safe,side=side)
        allowed = expected is True and safe is True
        support += allowed
        assert decision == ("COVER_"+side if allowed else "HOME")
        assert series["review_signal"](True,timely) == {
            True:"DELIVERED",False:"SENT_NOT_TIMELY",None:"UNKNOWN"}[expected]
    assert support == 4 and all(len(v) == 1 for v in views.values())
    # 应答时刻之后的事件不能进乙的本人题。甲只取自己的发件，丙在本例未收到指令。
    def local_views(history):
        # 本对照仅含严格早、晚两种已授权复述事件，同刻另由上表处理。
        by_seat = {k:[] for k in ("甲","乙","丙")}
        for actor,task,at,kind in history:
            if at < 712000 and task == "SER-3/2/P@2/left":
                by_seat[actor].append((kind,at))
        return by_seat
    task = "SER-3/2/P@2/left"
    head = [("甲",task,710000,"heard"),("甲",task,711000,"sent")]
    early, late = [local_views(head+[("乙",task,stamp,"reply")]) for stamp in (711999,712001)]
    empty = local_views(head)
    assert late == empty == local_views(head+[("乙","SER-3/1/P@1/left",711999,"reply")])
    assert early["甲"] == late["甲"] == [("heard",710000),("sent",711000)]
    assert early["丙"] == late["丙"] == [] and early["乙"] == [("reply",711999)]
    assert empty["乙"] == [] and local_views(head[:1])["甲"] != late["甲"]
    assert series["flank"](710000,None) == ("HOLD_L","NO_REPLY")
    assert series["review_signal"](False,False) == "NO_REPLY"
    assert series["review_signal"](False,True) == "CONFLICT"
    assert [series["check_order"](711000,t) for t in (710999,711000,711001)] == [
        "CONFLICT","UNKNOWN","OK"]
    # 自造反例：及时实收不改变转场上界，时限缩短一毫秒已无法承诺。
    assert [series["captain"](True, safe=712000+3000<=cut) for cut in
            (715000,714999)] == ["COVER_L","HOME"]
    audit = series["audit"]
    assert audit(repeat=None) == ("UNKNOWN",2000,1000)
    assert audit(repeat=False) == ("CHECK_HOME",None,None)
    assert [audit(first=t,cancel=True)[0] for t in (720000,720001,None)] == [
        "CHECK_EXIT","PAY1","UNKNOWN"]
    # 重开后换成同一合法文明集合、颠倒玩家分配，不能仅查集合。
    arena = series["A"]
    civs = series["CIVS"][arena]
    decision = series["Decision"]
    redo = decision(1,"redo",arena,"redo",civs)
    good = decision(1,"ok",arena,"L",civs,"redo")
    bad = decision(1,"bad",arena,"L",tuple(reversed(civs)),"redo")
    assert series["replay"]([redo,good]) == (0,1,6,series["H"])
    assert series["replay"]([redo,bad]) == (0,0,9,"RECHECK")
    print("AC097/098/100 两翼各8种实收×3种独立条件，共48组，4组可接应。重开调换、取消前迟付可识别")


if __name__ == "__main__":
    messages = indices()
    ferry(messages)
    resume(messages)
    tradeoffs()
    permissions()
    restore()
    readbacks()
