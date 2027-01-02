"""009 T093 验收方读数练习。只读合成稿及 009 现行口径，不启产品或历史试点。"""
from pathlib import Path
import csv
import hashlib
import json
import re
from collections import Counter
from fractions import Fraction
from itertools import product
from runpy import run_path

N = Path(__file__).resolve().parent
D, K = N.parent, N.parent / "11-knowledge"
O = N.parents[2] / "outputs/design-pilot/kpx-01/11/0002/out"
rules = run_path(str(K / "current.py"))
main = (N / "13B3.md").read_text(encoding="utf-8")
req, resp, anchor, ask, reply, study = map(json.loads, re.findall(r"```json\n(.+?)\n```", main))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def canon(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def verify_catalog():
    p, x = [{r["原地址"] for r in rows(O / f"{s}.csv")} for s in ["professions", "questions"]]
    assert [(len(t), len({s.split(".")[0] for s in t})) for t in (p, x)] == [(99, 19), (83, 24)]
    checks = [r["地址"] for r in rows(K / "11C1-activation.csv")]
    assert len(checks) == 182 and set(checks) == p | x
    ports = rows(O / "dependencies.csv")
    live = [r for f in sorted(K.glob("11C3-X*.csv")) for r in rows(f)]
    decl = {(r["消费节点"] + "." + r["序"], r["输入"]) for r in ports}
    assert len(ports) == len(live) == len(decl) == 252
    assert decl == {(r["端口"], r["输入"]) for r in live}
    assert {a.rsplit(".", 1)[0] for a, _ in decl} == x
    assert p - {b for _, b in decl} == {"P08.0"}
    assert all(b in p | x for a, b in decl)
    assert sum(1 for r in ports if r["来源"] == "原") == 230
    assert [b for a, b in sorted(decl) if a.startswith("X03.a.")] == ["P03.2","P04.1","P02.3"]
    assert {"P06.1", "P06.5"} <= {b for a,b in decl if a.startswith("X06.b.")}
    # AC077 的控制组只改角色或有效域。自环及三点环均拒绝。
    def relation(ref,role,domain="G1"):
        return (ref,"R@1","P03.2@1","分类","出",role,domain)
    teach, limit = relation("teach@1","讲授"), relation("limit@1","限制")
    edges = {teach,limit,relation("teach@2","讲授","G2"),teach}
    assert len(edges) == 3
    assert {x[0] for x in edges if x[-1]=="G1" and x != teach} == {"limit@1"}
    assert len({x[1:3] for x in edges}) == 1
    def cyclic(endpoints):
        pending = set(endpoints)
        while pending:
            new = {(i,j) for i,j in pending if j in {a for a,b in pending}}
            if new==pending:
                return True
            pending=new
        return False
    chain = [("丙","乙"),("乙","甲")]
    assert not cyclic(chain) and cyclic(chain+[("甲","甲")]) and cyclic(chain+[("甲","丙")])
    # 判定分母按题，无命中组不算率。
    need = {q: {q+"1", q+"2"} if q in "ac" else {q+"1"} for q in "abcdefg"}
    cert = set("a1 a2 b1 c1 e1".split())
    for change, expected, weak in [(set(), "abe", {"cd"}), ({"c2"}, "abce", {"cd", "eg"}),
                                   ({"c2","a2"}, "bce", {"abf"})]:
        ok = {q for q in "aabcdefg" if need[q] <= cert ^ change}
        assert ok == set(expected)
        rate = {g: Fraction(len(set(g) & ok),len(g)) for g in ("abf","cd","eg","") if g}
        assert {g for g,v in rate.items() if v == min(rate.values())} == weak
    print("目录 P19/99 X24/83，182 地址逐项核对，252 口，G3 三版。")


def delivery():
    run = rules["run"]
    reference = json.loads((K / "11A1.json").read_text(encoding="utf-8"))["request"]
    assert canon(req) == canon(reference)
    graph, raw = ["read", 1, "graph"], ["read", 1, "raw"]
    start = ["submit",1,req]
    stopped = {"state":"UNAVAILABLE"}
    events = [start, graph, ["stop","Recording/ui07@1"], ["read",1,"nav"], graph,
              ["stop","Relation/at07@1"], graph, raw]
    out = [step["reply"] for step in run(events)]
    assert canon(out[0]) == canon(resp | {"anchor": anchor | {"context":req["context"]}})
    assert out[1]["places"] == ["P03.2","P07.3"] and out[1]["claim"] == "ConditionalRule/R@1"
    assert out[1]["ports"] == ["P03.2","P04.1","P02.3"] and len(set(out[1]["evidence"])) == 4
    assert out[3]["navigation"] == ["P03.2"] and out[4] == out[1]
    assert out[6] == stopped and out[7]["interval"] == [6000,6000]
    alt = req | {"budget":[{"unit":"ms", "value":61},req["budget"][1]]}
    other = ["submit",1,alt]
    result = run([other,start,start,other,["read",2,"raw"],["stop","AccessGrant/raw@1"],["read",2,"raw"]])
    assert [r["reply"]["state"] for r in result] == [
        "INVALID","已校验","已校验","KEY_CONFLICT","STALE","COMMIT","UNAVAILABLE"]
    assert [r["audit"]["accepted"] for r in result] == [0,1,1,1,1,1,1]
    out = run([start,["race",1,"gap","Evidence/received@1"],graph,raw,["gap"],["gap"],
               ["stop","Recording/prefix@1"],["gap"]])
    assert [r["audit"]["gap_tasks"] for r in out] == [0,0,0,0,1,1,1,1]
    assert all(out[i]["reply"] == stopped for i in [1,2,3,7])
    assert out[4]["reply"]["answer"] == dict(field="initial",status="缺证",latest=1518000,
                                             unit="ms",clock="game",gaps=["本席最早有效送达"])
    out = [x["reply"] for x in run([start,["read",1,"room"],["race",1,"cache","Ruleset/F1-G1@1"],
           raw,["read",1,"actual"],["restore",1,"r2"],["analyse",2],["read",1,"link"],
           ["stop","AccessGrant/F1@5"],["read",2,"graph"]])]
    assert (out[1]["margin_ms"], out[1]["eta_ms"]) == (-4000,1564000)
    assert all(out[i]==stopped for i in (2,3,7,9))
    assert out[4]["arrived_ms"] - out[4]["started_ms"] == 42000
    assert out[6]["answer"]["interval"] == [6000,6000]
    assert out[6]["anchor"]["context"]["grantEpoch"] == 4
    assert out[6]["anchor"]["snapshot"] != anchor["snapshot"]
    print("N23 原体、回执、锚点，目录隐藏与撤销，重签、重放、禁线、缺证。")


def arrival():
    """独立按同一任务复原到场、两差和实隔，分开检验题内读权与原件冲突。"""
    review = D / "09-ai-review"
    data = json.loads((review/"09C-vectors.json").read_text(encoding="utf-8"))
    first, start, after = data["responses"][:3]
    c1, c2, c3 = [v["cells"] for v in (first,start,after)]
    key, = c3["arrival"]
    ticket = after["proofs"][key]
    plan = c1["plan"]
    assert plan["target"] == "G/inside" and c2["move"]["start_route"]=="S"
    assert c1["free"]["units"] == c2["move"]["units"] == ["a9","a10","a11","a12"]
    assert c2["move"]["task_root"]=="FG-01/A/1"
    binding = dict(task_root=c2["move"]["task_root"],units=c2["move"]["units"],kind="arrival",
                   target="G/inside",at_ms=1582000,locator="E08/arrival")
    assert canon(ticket)==canon(binding)
    # 11 的 actual 仅有时刻，不能授权地点。撤 E08.arrive 整包停，另核可取的 C2。
    actual = ["read",1,"actual"]
    out = rules["run"]([["analyse",1],actual,["stop","E08.arrive"],actual])
    assert out[1]["reply"] == dict(state="OK",root="FG-01/A/1", clock="game-ms",
                         ordered_ms=c2["order"],accepted_ms=c2["accept"],started_ms=c2["start"],
                         arrived_ms=ticket["at_ms"])
    assert out[3]["reply"] == {"state":"UNAVAILABLE"}
    # 各用途先取授权，地点、比较和间隔是可单独获准的分项。
    required = {"F411.1":"E08.arrive", "F413.1":"E06.a E08.arrive",
                "F412.2":"E08.arrive E09.breach","F414.1":"E08.start E08.arrive"}
    claims = {r["claim"]:r for r in rows(review/"09F-claims.csv")}
    assert all(claims[k]["support"]==v for k,v in required.items())
    assert "26:22 抵达东门内侧" in claims["F411.1"]["segment"]
    keys = ["start","arrival","site","deadline","breach","reveal"]
    def project(grants, proof, scene):
        result = {}
        if "reveal" in grants:
            if "start" in grants:
                result["start"]=c2["start"]
            # 此处 proof 仅模拟服务侧按签发身份校验，不返回未授权字段。
            if "arrival" in grants and canon(proof)==canon(binding):
                result["arrival"]=t=proof["at_ms"]
                if "site" in grants:
                    result["site"]=proof["target"]
                if "deadline" in grants:
                    result["late"]=t-plan["arrive_by_ms"]
                if "breach" in grants:
                    result["breach"]=t-c3["gate"]
                if "start" in grants:
                    result["elapsed"]=t-c2["start"]
        return scene,result
    edits=[{"target":t} for t in ("F","G","G/outside","S","双汊渡口",None)]
    edits += [dict(units=["a9"]),dict(task_root="FG-01/B/1"),dict(at_ms=1582001),
              dict(at_ms=1582000.0),dict(locator="E08/start"),dict(kind="start")]
    for a,b,c,d,e,f in product([False,True],repeat=len(keys)):
        perms={k for k,active in zip(keys,(a,b,c,d,e,f)) if active}
        expect = {}
        for ok,key,val in [(a,"start",1540000),(b,"arrival",1582000),(b and c,"site","G/inside"),
                          (b and d,"late",22000),(b and e,"breach",12000),(a and b,"elapsed",42000)]:
            if f and ok:
                expect[key]=val
        safe = {"start":1540000} if a and f else {}
        for scene in ["F","W","G"]:
            for edit in edits:
                assert project(perms,ticket|edit,scene)==(scene,safe)
            assert project(perms,ticket,scene)==(scene,expect)
    # 仅核同题关键句，正文定位与核数不替代图注及上下文人工核对。
    for clause in ["四骑于 26:22（1582000）抵达东门内侧 G/inside。",
                   "晚交接 22000","晚破口 12000","实隔 42000","1512000 减 1510000 得 2000"]:
        assert main.count(clause)==1,clause
    check = run_path(str(K/"11D-check.py"))
    time, audit = check["TIME_TASK"],check["AUDIT_TASK"]
    raw = json.loads((review/"09F-input.json").read_text(encoding="utf-8"))
    lines = (N.parents[2]/raw["source"]).read_text(encoding="utf-8").splitlines()
    for t,r,s,m in product([False,True],repeat=4):
        grants={name for name,ok in zip((time,audit,"E06.seen","E06.d"),(t,r,s,m)) if ok}
        for q in [time,audit]:
            actual_reads=[]
            def take(name):
                actual_reads.append(name)
                return check["signal_source"](raw,lines,name)
            value=check["signal_view"](take,q,grants|{"reveal","C1.msg"})
            if q==time and t and m:
                assert actual_reads==["E06.d"] and value==dict(delivered_ms=1512000)
            elif q==audit and r and s and m:
                assert actual_reads==["E06.seen","E06.d"]
                assert value==dict(delivered_ms=1512000,seen_ms=1510000,elapsed_ms=2000)
            else:
                assert not actual_reads and value is None
    print("到场 64 种授权 × 3 个手选点，12 类错件隔离并复原，32 组送达与观察实读核对。")


def time_checks():
    clock = rules["time_check"]
    assert clock() == dict(latest=1518000,slack=6000,eligible=True)
    for side, t in product(("received","released"), (1518000,1518001,1522000)):
        assert clock(**{side:t}, as_of=t) == dict(latest=1518000,slack=1518000-t,eligible=t<=1518000)
        assert clock(**{side:None}) == dict(latest=1518000,slack=None,eligible=None)
    for d, v in [(1512000, False),(1512001, None)]:
        assert clock(travel=None,goal=d) == dict(latest=None,slack=None,eligible=v)
    assert clock(received=1522000,released=None,as_of=1522000)==dict(
        latest=1518000,slack=None,eligible=False)
    assert run_path(str(N/"13B3-method.py"))["opening"](49,63001)==[False,63001,73001,-1,None,None]
    def branch(t, extend):
        eta = t+42000
        return 1560000-eta, eta if extend or eta<=1560000 else None
    assert [branch(t,flag) for t in (1518000,1518001,1522000) for flag in (False,True)] == [
        (0,1560000),(0,1560000),(-1,None),(-1,1560001),(-4000,None),(-4000,1564000)]
    assert clock(travel=50000)["slack"] == -2000

    def test_case(G1=True, **diff):
        body = ask | diff
        t = body["upper_ms"]
        remain = 6000 if G1 else -2000
        vetoes, gaps = [], []
        if remain < 0 or (t is not None and t > remain):
            vetoes.append("超时")
        if t is None:
            gaps.append("上界")
        for key, blocked in [("net", lambda a:a<0), ("fallback", lambda a:not a)]:
            if body[key] is None:
                gaps.append(key)
            elif blocked(body[key]):
                vetoes.append(key)
        pair = body["report"], body["no_report"]
        if None in pair:
            gaps.append("行动")
        decision = ("排除" if vetoes else "不查" if None not in pair and pair[0]==pair[1]
                    else "待核" if gaps else "候选")
        return decision, None if t is None else remain-t, vetoes,gaps
    assert test_case() == (reply["decision"], reply["guaranteed_margin_ms"],[],[]) == ("候选",2000,[],[])
    assert test_case(upper_ms=7000)[:2] == ("排除",-1000)
    assert test_case(upper_ms=None)[0] == "待核" and test_case(False,upper_ms=None)[0] == "排除"
    assert test_case(report="outer")[0] == "不查"
    assert test_case(net=-1,fallback=None) == ("排除",2000,["net"],["fallback"])
    assert test_case(net=-1,fallback=False,no_report=None,upper_ms=7000)[2:] == (
        ["超时","net","fallback"],["行动"])
    def react(at,complete,actions):
        end = 113000-10000
        if at > end:
            return "无机会"
        if any(at <= x <= end for x in actions):
            return "已响应"
        return "未执行" if complete else "待核"
    assert [react(104000,True,[]),react(102000,True,[]),react(102000,False,[]),
            react(102000,True,[103000])] == ["无机会","未执行","待核","已响应"]
    print("时限、拟启与首动、独立否决与缺项、D12 负查询补录。")


def research():
    cases = json.loads((D / "10-cross-match/research.json").read_text(encoding="utf-8"))["cases"]
    assert cases["baseline"]["request"] == study
    def roll(items):
        def fraction(seq):
            seq = [x for x in seq if x is not None]
            return [sum(seq),len(seq)]
        use = [i for i in items if i[1] is True]
        flags = []
        for game in {x[0] for x in items}:
            local = [x for x in items if x[0] == game]
            useable = [x[2] for x in local if x[1] is True]
            if True in useable:
                flags.append(True)
            elif useable and None not in useable and not any(x[1] is None for x in local):
                flags.append(False)
        return [fraction(i[2] for i in use),fraction(flags),fraction(i[3] for i in use)]
    def delta(samples):
        return sum((1 if arm else -1)*Fraction(sum(g),len(g)) for arm in [True,False]
                   for g in [[v for a,v in samples if a is arm and v is not None]])
    for tag in ("baseline","late","omit5","gap","withdraw"):
        r = cases[tag]["response"]
        assert (r["status"],r["code"]) == (200,"PARTIAL")
        obj = r["data"]
        assert hashlib.sha256(canon({k:v for k,v in obj.items() if k!="content"}).encode()).hexdigest() == obj["content"]
        score = obj["score"]
        indexed = {}
        for x in obj["rows"]:
            a, b, _, _ = rules["qualify"](x["receipt_ms"],x["free_ms"],x["deadline_ms"],x["travel_ms"],
                                          "open",0,"Y")
            known = {"Y":True,"N":False,"U":None}[a]
            assert known is x["eligible"]
            t = x["start_ms"]
            timely = t is not None and x["route"] == "outer" and known and b <= t <= x["latest_ms"]
            # 原封存研究的 no 须另有完整排查。a 缺有效扫描时不把迟启当作排空。
            verdict = "na" if not known else ("yes" if timely else ("no" if x["scan"]=="full" and
                       x["source"] in {"a","f"} and x["refs"]["scan"] else "unknown"))
            end = x["arrival_ms"]
            result = None if end is None else end <= x["deadline_ms"]
            assert verdict == x["adopt"] and result is x["on_time"]
            indexed[x["source"]] = (x["match"], known, {"yes":True,"no":False}.get(verdict), result)
        assert roll(list(indexed.values())) == [score[k] for k in ["adoption","appearance","arrival"]]
        pairs = [(x,y) for _,ok,x,y in indexed.values() if ok]
        assert delta(pairs) == Fraction(*score["delta"])
        if tag == "baseline":
            assert set(indexed) == set("abcdefg") and len({i[0] for i in indexed.values()}) == 6
            assert roll(list(indexed.values())) == [[4,6],[3,5],[3,6]]
            base = indexed
            lines = [r for r in main.splitlines() if re.match(r"^\|[a-g] 0[1-6]/",r)]
            assert len(lines) == 7
            for row, line in zip(obj["rows"], lines, strict=True):
                _, key, interval, action, result, verdict, _ = line.split("|")
                assert key == row["source"]+" "+row["match"][-2:]+"/"+"AB"[row["window"]-1]
                assert interval == f'{row["ready_ms"]}～{row["latest_ms"]}'
                assert action == ("缺且扫描不全" if row["start_ms"] is None else
                                  str(row["start_ms"])+{"outer":" 外","short":" 近"}[row["route"]])
                assert result == f'{row["arrival_ms"] or "缺"}／{row["deadline_ms"]}'
                shown = {True:"是",False:"否",None:"待核"}
                assert verdict == " · ".join(shown[z] for z in base[row["source"]][2:])
            all_diffs = [delta([(x if x is not None else g,y if y is not None else e)
                              for x,y in pairs]) for e,g in product([False,True],[True,False])]
            assert all_diffs == [Fraction(-1,10), Fraction(1,6), Fraction(1,10), Fraction(5,12)]
            assert base["c"][2:] == (True,False) and base["f"][2:] == (False,True)
    def change(key, eligible, adopted):
        match, _, _, result = base[key]
        return roll(list((base | {key:(match,eligible,adopted,result)}).values()))
    assert change("d",True,None) == [[3,5],[2,4],[3,6]]
    assert change("d",True,False) == [[3,6],[2,5],[3,6]]
    assert roll([(base["d"][0],True,False,base["d"][3])]) == [[0,1],[0,1],[1,1]]
    assert change("c",True,None) == [[3,5],[3,5],[3,6]]
    assert (change("f",None,None) == roll([x for k,x in base.items() if k != "f"])
            == [[4,5],[3,4],[2,5]])
    for t, ok in [(1758000,True),(1758001,False)]:
        assert (1754000 <= t <= 1758000) is ok and t <= 1803000
    U = 2**63-1
    for q, marker in [(U-42000,"N"),(U-41999,"U")]:
        val = rules["qualify"](1512000,1512000,1560000,42000,"open",q,"Y")
        assert val[0]==marker and (val[2] is None)==(marker=="U")
        assert change("a", False if marker=="N" else None, None) == [[4,5],[3,4],[3,5]]
    try:
        rules["qualify"](1512000,1512000,1560000,42000,"open",U+1,"Y")
    except ValueError:
        pass
    else:
        raise AssertionError("拒绝越界原料")
    for add, expected in [(6001,(3,4,1)),(7001,(3,3,0))]:
        keep = [x["adopt"] for x in cases["baseline"]["response"]["data"]["rows"] if x["slack_ms"]>=add]
        assert (keep.count("yes"),len(keep),keep.count("no"))==expected
    print("研究 5 批原回执复算，d 路线、c 遮时、f 缺证、耗时越界和变更标签。")


def implication():
    """只验方向。先把获准单根压为两项判读，再按本地真值表与原生护送题分别验。"""
    closed = "仅冻结全集成立"
    # 单根中按方向观察资格与目标，分开判读权限。第一行是资格未知，最后一行资格真。
    truth = {None:{None:"gap",False:"gap",True:"gap"},
             False:{None:"excluded",False:"excluded",True:"excluded"},
             True:{None:"gap",False:"counter",True:"support"}}
    def judge(values, frozen=True):
        result = []
        for k in (0,1):
            roles = [truth[row[k]][row[1-k]] for row in values]
            status = ("驳回" if "counter" in roles else "未证" if not frozen or "gap" in roles
                      else closed if "support" in roles else "不适用")
            result.append((status, roles))
        return result

    ferry = json.loads((D/"10-cross-match/research.json").read_text(encoding="utf-8"))
    sample = ferry["cases"]["baseline"]["response"]["data"]["rows"]
    marks = {"yes":True, "no":False, "unknown":None}
    data = {r["source"]:(marks[r["adopt"]],r["on_time"]) for r in sample}
    b,d,g = (data[i] for i in "bdg")
    # 改变一个可用件，保留另一路。Q2 另核近路且排空，不能由缺时点得到。
    exams = [[b,(None,d[1])], [b,(False,None)], [b,g], list(data.values()),
             [(v,None if name=="c" else y) for name,(v,y) in data.items()], [b,d]]
    expected = [("未证","未证"), (closed,"未证"), ("未证",closed),
                ("驳回","驳回"), ("未证","驳回"), (closed,closed)]
    def compare(prose):
        seen = [r.split("|") for r in prose.splitlines() if r.startswith("|Q")]
        for j,(ex,want,row) in enumerate(zip(exams,expected,seen,strict=True),1):
            assert row[1]==f"Q{j}" and tuple(row[3:5]) == want
            assert tuple(z[0] for z in judge(ex)) == want
    compare(main)
    faults = 0
    for text,wrong in [("|未证|未证|d 按期",f"|{closed}|未证|d 按期"),
                       ("|驳回|驳回|c 压线","|未证|未证|c 压线"),
                       (f"|{closed}|未证|充分排","|未证|未证|充分排")]:
        assert main.count(text)==1
        try:
            compare(main.replace(text,wrong))
        except AssertionError:
            faults += 1
    assert faults == 3

    # 同构的合法护送题。在此单件、单根题中固定 used=True，cond 可取三态。
    # 渡口的实测延迟绝不传给护送题。仅从目标真假选独立的正数、0 或缺读对照。
    search = rules["search"]
    count = 0
    states = (True,False,None)
    for size in range(4):
        domain = ["己","辛","庚"][:size]
        for frozen,values in product([True,False],product(product(states,states),repeat=size)):
            case = [(name,p,True,{True:1,False:0,None:None}[y]) for name,(p,y) in zip(domain,values)]
            out = search(case,domain,complete=frozen)
            for i,(v,roles) in enumerate(judge(values,frozen)):
                tag = ["sufficient","necessary"][i]
                group = out["directions"][tag]
                assert group["verdict"] == v == out[tag]
                assert group["complete"] is (frozen and "gap" not in roles)
                reads = [["cond","used"],["delay"]]
                for name,pair,role in zip(domain,values,roles):
                    row = group["roots"][name]
                    assert row["role"] == role
                    assert row["reads"] == reads[i]+(reads[1-i] if pair[i] is True else [])
                count += 1
    assert count == 3280
    good = ("己",True,True,2000)
    unknown = ("辛",None,True,1)
    test = search([good,unknown],["己","辛"])
    assert test["sufficient"] == test["necessary"] == "未证"
    assert test["directions"]["sufficient"]["roots"]["辛"]["reads"] == ["cond","used"]
    assert test["directions"]["necessary"]["roots"]["辛"]["reads"] == ["delay","cond","used"]
    # 异体、同根残片、独立反例和未授权分别核对。
    dispute = search([good,unknown,("辛",False,True,-1),("庚",True,True,-10)],["己","辛","庚"])
    assert dispute["sufficient"]=="驳回" and dispute["necessary"]=="未证"
    assert dispute["directions"]["necessary"]["dispute"]==["辛"]
    fragments = search([("己",True,True,None),("己",None,None,1)],["己"])
    assert fragments["sufficient"] == fragments["necessary"] == "未证"
    assert search([good],["己"],authorized=False)=={"state":"拒绝"}
    assert search([good],["己"],scanned=False)=={"state":"未扫"}
    print(f"K4 六表题，护送独立对照 {count} 个方向，首轮退件及三处错误判词均检出。")


def resume():
    """只对设计状态，重名的第二条合法记录不得取得焦点或替代原业务。"""
    ui = run_path(str(N/"13A2-return.py"))
    personal = ui["personal"]
    count = faults = 0
    for case in ui["cases"]:
        width, kind, prior = case
        if kind not in {"knowledge","exercise"}:
            continue
        action, target = ui["routes"][kind]
        assert action in main
        title = "list" if kind=="knowledge" else "learning"
        identity = ("ER06","east",1,"R@1","K3","G1") if kind=="knowledge" else (
            "N30","X06-AB",1,"题三","A",149000,"round1")
        row = (kind,identity,action)
        other = (kind,identity+("同名另一条",),action)
        before = {"closed":[], "other":[other], "self":[row]}[prior]
        expect = {row} | set(before)
        state,focus,opened = personal(row,before,[other,row],True)
        assert (state,focus,opened)==("RESTORE",row,expect)
        probe = dict(case=case,bottom=ui["bottom"],target=target,layer="S02",eligible=True,
                     details=row,open=opened,readable=True,focus=focus,hit=row,bounds=(36,192,314,243),
                     panel=(30,100,width-16,ui["widths"][width]-40),ring_visible=True,
                     note="",close=ui["bottom"])
        assert ui["accepts"](case,probe,row,expect)
        for diff in [dict(focus=other),dict(open={other}),dict(details=other),dict(hit=other),
                     dict(note="私注"),dict(bounds=(29,192,314,243)),dict(ring_visible=False),
                     dict(bottom=("W01","G1","斥候","资料范围与设置")),
                     dict(case=(width,kind,"self" if prior!="self" else "other"))]:
            assert not ui["accepts"](case,probe|diff,row,expect)
            faults += 1
        # 新版本同动作、改轮、动作已终止、有权但列表空，均不可重放。
        for change in [[],[other],[(kind,identity,"只查回执")],
                       [(kind,identity[:2]+(2,)+identity[3:],action)],
                       [(kind,identity[:2]+(True,)+identity[3:],action)],
                       [(kind,identity[:-1]+("新版本",),action)]]:
            assert personal(row,opened,change,True)==("TITLE",title,set())
        assert personal(row,opened,[other,row],False)==("UNAVAILABLE",None,set())
        assert personal(row,opened,[row],True)==("RESTORE",row,{row})
        count+=1
    assert count==12 and faults==108
    print("K01、K04 返回向量 12 组，108 处同次错误拒收，另验终态、覆写、空列表与失权。")


def trace():
    index, tree = rows(N / "13B3-index.csv"), rows(N / "13B3-tree.csv")
    basis, tests = rows(N / "basis.csv"), rows(N / "acceptance.csv")
    full = {row["义务ID"]:f"basis.csv#{i}" for i,row in enumerate(basis,2) if row["责任"]=="B3"}
    full.update({row["id"]:f"acceptance.csv#{i}" for i,row in enumerate(tests,2) if "K0" in row["pages"]})
    assert len(index) == len(full) == 66 and {row["编号"]:row["原行"] for row in index} == full
    own = {a["编号"]:a["验法"] for a in index if a["归属"]=="B3"}
    assert {a["id"] for a in tests if "B3" in a["topic"].split()} == {x for x in own if x.startswith("AC")}
    assert Counter(own.values()) == {"契约":10,"操作":25,"设计反查":7}
    for r in index+tree:
        for target in r["设计"].split():
            file, sep, mark = target.partition("#")
            text = (N / file).read_text(encoding="utf-8")
            if sep:
                assert f'id="{mark}"' in text
    points = rows(N / "ownership.csv")
    edges = rows(N / "ownership-edges.csv")
    ids = {r["点编号"] for r in points if "T092" in r["待核专题"].split()}
    assert {r["点编号"] for r in tree} == ids and len(ids)==len(tree)==97
    assert Counter(r["树"] for r in tree)=={"功能":43,"技术":54}
    assert len({r["主对象"] for r in tree}) == 36
    assert sum(r["专项行"]!="-" for r in tree) == 80
    p3 = rows(N / "ownership-p3.csv")
    entities = {r["实体ID"]:r for r in rows(N / "ownership-entities.csv")}
    seen = set()
    for r in tree:
        key = r["点编号"]
        source = points[int(r["原行"])-2]
        assert (key,r["原义验法"],r["主对象"],r["对端"]) == (
            source["点编号"],source["原树判据"],source["主对象ID"],source["对端编号"])
        assert set(r["关联题"].split()) <= full.keys()
        related = {str(i) for i,e in enumerate(edges,2) if key in (e["功能"], e["技术"])}
        assert set(r["关系行"].split())-{"-"} == related
        assert key in entities[r["主对象"]]["主"+r["树"]].split()
        assert source["P3专项行"] == r["专项行"]
        if r["专项行"] != "-":
            part = p3[int(r["专项行"])-2]
            assert (key,r["原行"])==(part["点编号"],part["总表行"])
            assert "T092" in part["待核专题"].split()
        for i in related:
            e=edges[int(i)-2]
            assert (r["主对象"],r["原行"])==(e[r["树"]+"主对象"],e[r["树"]+"行"])
        seen.update(related)
    assert len(seen) == 165
    print("7 义务 + 35 用例 + 24 协作，97 点 36 主对象 165 对。核对索引，不代表操作覆盖。")


if __name__ == "__main__":
    verify_catalog()
    time_checks()
    delivery()
    arrival()
    research()
    implication()
    resume()
    trace()
