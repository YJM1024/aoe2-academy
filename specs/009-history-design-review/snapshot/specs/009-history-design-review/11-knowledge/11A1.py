"""009 r1 · 11A1. Offline synthetic exercises, no service or persistent store."""
import csv
from copy import deepcopy
import hashlib
from itertools import product
import json
from pathlib import Path

K = Path(__file__).resolve().parent
D, ROOT = K.parent, K.parents[2]
W = ROOT / "outputs/design-pilot/kpx-01"
OUT = W / "11/0002/out"
H = OUT / "handoff.md"
B = D / "09-ai-review/bridge.json"
C = D / "09-ai-review/09C-vectors.json"
G = W / "12/0002/out/fixture.json"
PORTS = OUT / "dependencies.csv"
SIG = W / "10/0001/out/signals.csv"
OPP = W / "12/0002/out/opportunities.csv"
R = "ConditionalRule/R@1"
LEAVE = "ConditionalRule/leave@1"
ALWAYS = "Principle/alwaysOnTime@1"
WHERE = ["P07.3", "P03.2"]
FEEDS = ["P03.2", "P04.1", "P02.3"]


def wire(d):
    return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(d):
    return hashlib.sha256(wire(d).encode()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def f1():
    return json.loads("\n".join(H.read_text(encoding="utf-8").splitlines()[50:67]))


def sources():
    # Trusted offline exercise setup. Never hand the full audit files to a consumer.
    bridge, c, g = load(B), load(C), load(G)
    agent = c["common"]
    msg = c["requests"][0]
    cell = c["responses"][0]["cells"]
    assert agent["game"] == bridge["match"] == "FG-01"
    assert agent["build"] == bridge["build"] == "G1"
    assert [agent[k] for k in ("fact","tactic","definition","report")] == bridge["revisions"] == ["F1","T1","V1","R1"]
    assert agent["clock"] == bridge["clock"] == "game-ms"
    assert agent["task_root"] == bridge["task_root"] == "FG-01/A/1"
    assert agent["question"] == bridge["question"] == "FG-01/A/1/S"
    assert msg["view"] == agent["side"] == bridge["actor"] == "A"
    assert msg["same_tick"] == "after_receipt" and msg["cut_ms"] == 1512000
    assert bridge["research_alias"] == dict(protocol="R-FERRY", item="V01", actor="U",
        slot=1, source="a", window=1, orders="m1", route="outer")
    pr = bridge["prior"]
    plan, cost, free = (cell[k] for k in ("plan","cost","free"))
    assert free["units"] == agent["units"] == bridge["members"] == ["a9","a10","a11","a12"]
    assert free["unlocked"] and pr["release_ms"] == free["release_ms"]
    assert len(cell["msg"]) == 1
    m = cell["msg"][0]
    assert m["valid"] and m["earliest_verified"] and m["delivered_ms"] == pr["delivered_ms"]
    assert plan["inclusive"] and plan["team"] and plan["target"] == cost["target"]
    assert plan["formed_ms"] == pr["goal_ms"] and plan["arrive_by_ms"] == pr["deadline_ms"]
    assert cost["via"] == ["W","S","G"] and cost["includes_start"] and cost["legal"]
    assert not cost["new_payment"] and not cost["new_step"]
    assert cell["open"] and cost["through_deadline"] and cost["through_ms"] >= plan["arrive_by_ms"]
    rule = g["rules"]
    assert rule["endpoint"] == "inclusive" and rule["party"] == 4 and rule["rounding"] == "ceil_ms"
    speed = rule["speed_u_per_s"]
    travel = (1000*g["layouts"]["G1"]["outer_u"] + speed-1)//speed + rule["preparation_ms"]
    assert cell["route"] == [travel, travel] and pr["travel_ms"] == travel
    return {"received":m["delivered_ms"], "released":free["release_ms"],
            "route":travel, "passage":[cost[k] for k in ("route_known_ms","route_ready_ms","through_ms")],
            "goal":[plan["formed_ms"], plan["arrive_by_ms"]]}


def ports():
    ports = [r for r in rows(PORTS) if r["消费节点"] == "X03.a"]
    assert [r["输入"] for r in ports] == FEEDS
    assert [r["角色"] for r in ports] == ["必", "条", "否"]
    return {r["上游返回路径"]:r["输入"] for r in ports}


# Independently stipulated sources in W2 exercise copies only. No attribution to 09.
BACKUP = {"received":1512000, "released":1512000, "route":42000,
          "passage":[1512000,1512000,1560000], "goal":[1488000,1560000]}


def project(request, *, hidden=(), revoked=(), primary="P07", alternatives=(), now=1):
    """All keyword arguments are fixture-side controls, not client request fields."""
    deny = {"state":"UNAVAILABLE"}
    if type(now) is not int or not 0 <= now < 10:
        return deny
    try:
        revoked = set(revoked)
        if {"query","claim"} & revoked or not revoked <= set(BACKUP) or wire(request)!=wire(f1()):
            return deny
    except (TypeError, ValueError, RecursionError):
        return deny
    hidden, alternatives = map(set, (hidden, alternatives))
    if not hidden <= set(WHERE) or primary not in ("P03","P07"):
        raise ValueError("bad catalogue fixture")
    if not alternatives <= set(BACKUP):
        raise ValueError("bad exercise")
    present = [a for a in WHERE if a not in hidden]
    original = sources()
    usable = {k:v for k,v in original.items() if k not in revoked}
    renewed = alternatives & revoked
    usable.update({k:BACKUP[k] for k in renewed})
    refs = {}
    for k in usable:
        refs[k] = "Evidence/" + ("fresh-" if k in renewed else "") + k + "@1"
    # The combined citation contains both route facts. Its partial reuse is forbidden.
    if not {"route","passage"} & revoked:
        refs["passage"] = refs["route"]
    elif "route" in usable and "route" not in renewed:
        refs["route"] = "Evidence/duration-only@1"
    if "passage" in usable and "route" in revoked and "passage" not in renewed:
        refs["passage"] = "Evidence/open-only@1"
    support = list(dict.fromkeys(refs[k] for k in BACKUP if k in refs))
    result = dict(state="PARTIAL", claim=R, primary=primary,
                  visible=present, ports=list(ports().values()), supports=support,
                  count=dict(claims=1, opportunities=1, placements=len(present), supports=len(support)),
                  unit="ms", clock="game", allowEqual=True)
    if {"goal","route"} <= usable.keys():
        plan, due = usable["goal"]
        last = due - usable["route"]
        result["latest"] = last
        if {"received","released"} <= usable.keys():
            bound = max(plan, usable["received"], usable["released"])
            if "passage" in usable:
                known, opened, through = usable["passage"]
                first = max(bound, known, opened)
                if first <= request["context"]["asOfGameMs"] and through >= due:
                    result.update(initial=last-first, eligible=first <= last, state="OK")
            else:
                result.update(conditional=last-bound)
    return result


def cases():
    req = f1()
    assert req["request_key"] == "W/F1/time/1" and req["context"]["claim"] == R
    assert req["context"]["asOfGameMs"] == 1512000 and req["context"]["reveal"] is False
    ok = project(req)
    assert ok["initial"] == 6000 and ok["latest"] == 1518000
    assert ok["count"] == dict(claims=1, opportunities=1, placements=2, supports=4)
    result = {"base":ok}
    for a in WHERE:
        h = project(req, hidden=[a])
        assert h["visible"] == [p for p in WHERE if p != a] and h["initial"] == 6000
        assert h["ports"] == FEEDS and h["count"]["placements"] == 1
        result["hide "+a] = h
    for k in BACKUP:
        lost = project(req, revoked=[k])
        assert lost["state"] == "PARTIAL" and "initial" not in lost and "eligible" not in lost
        assert ("latest" in lost) == (k not in ("route","goal"))
        assert ("conditional" in lost) == (k == "passage")
        recovered = project(req, revoked=[k], alternatives=[k])
        assert recovered["state"] == "OK" and recovered["initial"] == 6000
        old = "Evidence/"+("route" if k == "passage" else k)+"@1"
        assert old not in wire([lost,recovered]) and f"Evidence/fresh-{k}@1" in recovered["supports"]
        result[k] = dict(lost=lost, recovered=recovered)
    for k in ("query","claim"):
        result[k] = project(req, revoked=[k], alternatives=list(BACKUP))
        assert result[k] == {"state":"UNAVAILABLE"}
    result["both"] = project(req, revoked=["route","passage"])
    assert "latest" not in result["both"] and result["both"]["count"]["supports"] == 3
    for k,v in (("view","B"),("grantEpoch",4),("build","G2"),("reveal",0),
                ("allowEqual",1),("asOfGameMs",1511999),("claim","Category/P03.2@1")):
        bad = deepcopy(req)
        bad["context"][k] = v
        assert project(bad) == {"state":"UNAVAILABLE"}
    assert project(req, now=9) == ok and project(req, now=10) == {"state":"UNAVAILABLE"}
    for denied in (dict(now=10),dict(revoked=["query"]),dict(revoked=["claim"])):
        assert project(req,hidden=None,primary="",alternatives=None,**denied)=={"state":"UNAVAILABLE"}
    assert project({"bad":float("nan")},hidden=None)=={"state":"UNAVAILABLE"}
    return result


def closure(start, edges):
    below, lines = set(), set()
    def go(node, stack):
        if node in stack:
            raise ValueError("→".join(stack[stack.index(node):]+[node]))
        if node not in below:
            below.add(node)
            for a,b in edges:
                if a == node:
                    lines.add((a,b))
                    go(b,stack+[a])
    go(start,[])
    return below, lines


def declaration():
    edges = [(r["消费节点"],r["输入"]) for r in rows(PORTS)]
    old = [(r["原地址"],i) for r in rows(OUT/"questions.csv") for i in r["声明输入"].split()]
    assert len(old)==230 and len(edges)==252
    link = ("X23.d","X14.d")
    result = {}
    for v,g in (("v2.1",old),("0002",edges)):
        below, lines = closure("X04.d",g)
        team = {q:[len(closure(q,z)[0]) for z in (g,[e for e in g if e!=link])]
                for q in ("X23.d","X24.c")}
        result[v] = {"p":sum(a.startswith("P") for a in below),
                     "x":sum(a.startswith("X") for a in below),"edges":len(lines),
                     "with_edge/without_edge":team}
    assert result["v2.1"] == dict(p=13,x=8,edges=22,**{"with_edge/without_edge":
                                 {"X23.d":[83,73],"X24.c":[109,99]}})
    assert ("X04.d","P03.2") not in edges and ("X03.a","P07.3") not in edges
    try:
        closure("X04.a",edges+[("X04.a","X04.c")])
    except ValueError as e:
        result["cycle"] = str(e)
    else:
        raise AssertionError("cycle accepted")
    result["supply"] = ports()
    result["direct"] = {p:sorted(a for a,b in edges if b==p) for p in WHERE}
    return result


def reverse():
    # Example 66 fragments, projected for an authorized verifier. Not full records.
    run, result, exp = "Run/time@1","DimensionResult/time@1","Recording/answer@1"
    snap = "Recording/exception-list@1"
    selector = dict(workspace="W", purpose="讲解时限", generation=3, build="G1",
                    view="U", cut_ms=1512000, reveal=False, question="FG-01/A/1/S")
    links = []
    def use(dst, src, port, role="原始", hits=1):
        query = selector | ({"predicate":"例外", "claim":R} if not hits else {})
        record = dict(consumer=dst, input=src, port=port, role=role, hits=hits, selector=query)
        record["fingerprint"] = digest(record)
        links.append(record)
    use(exp,result,"answer.initial","输出")
    use(result,run,"run","过程")
    value, make, reuse = "FeatureValue/slack@1","Run/T106@1","Recording/raw-time@1"
    feature = "FeatureDefinition/decision.slack_ms@1"
    use(result,value,"features","过程")
    use(run,value,"k3.margin","过程")
    use(reuse,value,"read.slack","过程")
    use(value,make,"producer","过程")
    use(value,feature,"definition")
    use(value,"Method/T106@1","method")
    use(value,"Option/outer@1","subject")
    use("Option/outer@1","Opportunity/FG01A@1","opportunity")
    use("Opportunity/FG01A@1","DecisionContext/FG01A@1","context")
    use("DecisionContext/FG01A@1","FactRevision/FG01@1","facts")
    use(make,"DecisionContext/FG01A@1","prefix")
    use(make,"AccessGrant/F1@3","grant","权限")
    use(make,feature,"definition")
    use(R,feature,"signals")
    use(run,R,"condition")
    use(run,"AccessGrant/F1@3","grant","权限")
    use(run,"Manifest/F1@1","definitions")
    use(run,"Relation/at03@1","condition.at")
    use(run,"Category/X03.a@1","node")
    use(run,"Recording/catalog1@1","bound-ports")
    use("Recording/catalog1@1","Relation/at03@1","condition.at")
    use("Recording/catalog1@1","Relation/at07@1","condition.at")
    for p,addr in ports().items():
        use(run,"Category/"+addr+"@1",p)
    use(run,snap,"veto","负查询",0)
    basis = {"received":("E06.d/receipt",1),"released":("E06.c",3),
             "route":("E06.b",2),"goal":("E06.a",1)}
    for k,(loc,i) in basis.items():
        e = "Evidence/"+k+"@1"
        use(run,e,"supply.X03.a."+str(i))
        use(make,e,"input."+k)
        use(e,"Recording/prefix@1",loc)
    use(make,"Recording/G1@1","duration.check")
    use(make,"Ruleset/F1-G1@1","duration.rules")
    use("Ruleset/F1-G1@1","Recording/G1@1","source")
    use("Recording/browse07@1","Relation/at07@1","display")
    use("Recording/browse03@1","Relation/at03@1","display")
    for browse in ("Recording/browse07@1","Recording/browse03@1",reuse):
        use(browse,"AccessGrant/F1@3","grant","权限")
    for r in ("Relation/at07@1","Relation/at03@1"):
        use(r,R,"subject")
    use("Recording/browse07@1","Recording/ui07@1","display")
    def impacted(src):
        return sorted(closure(src,[(l["input"],l["consumer"]) for l in links])[0]-{src})
    roots = ["Recording/G1@1","Evidence/received@1","AccessGrant/F1@3",feature,
             "Ruleset/F1-G1@1","FactRevision/FG01@1","Evidence/goal@1",
             "Evidence/released@1","Evidence/route@1"]
    depend = ["Relation/at07@1","Relation/at03@1","Category/X03.a@1",R,snap]
    scan = {k:impacted(k) for k in roots+depend+["Recording/ui07@1"]}
    assert scan["Recording/ui07@1"] == ["Recording/browse07@1"]
    assert all({exp,reuse,value} <= set(scan[k]) for k in roots)
    assert all(exp in scan[k] and reuse not in scan[k] for k in depend)
    return dict(edges=links, reverse=scan)


def changes():
    # Toy revision ledger. Each accepted entry replaces the entire current
    # domain slice. This demonstrates preconditions, not concurrency control.
    def index(version, primary, places):
        return dict(version=version, primary=primary, placements=sorted(places),
                    roles={p[:3]:("主" if p[:3]==primary else "关联") for p in places},
                    export=f"Recording/catalog{version}@1", notice=version)
    journal = [index(1,"P07",WHERE)]
    receipts, trace = {}, []
    def edit(key, expected, primary, places, *, reject=False, write=True, fail=False):
        body = dict(expected=expected,primary=primary,places=sorted(set(places)))
        if not write or reject:
            state = "UNAVAILABLE"
        elif key in receipts:
            state = "REPLAY" if digest(body)==receipts[key] else "KEY_CONFLICT"
        elif journal[-1]["version"] != expected:
            state = "STALE"
        elif not set(places)<=set(WHERE) or (primary is None and places) or (
                primary is not None and primary not in {i[:3] for i in places}):
            state = "INVALID"
        else:
            draft = index(expected+1,primary,body["places"])
            if fail:
                state = "ABORT"
            else:
                journal.append(draft)
                receipts[key] = digest(body)
                state = "COMMIT"
        trace.append([key,body,state,journal[-1]["version"]])
        return state
    assert edit("drop",1,"P07",["P03.2"])=="INVALID"
    assert edit("move",1,"P03",["P03.2"],fail=True)=="ABORT" and len(journal)==1
    assert edit("move",1,"P03",["P03.2"])=="COMMIT"
    assert edit("move",1,"P03",["P03.2"])=="REPLAY"
    assert edit("move",1,"P03",WHERE)=="KEY_CONFLICT"
    assert edit("race",1,"P07",WHERE)=="STALE"
    assert edit("move",1,"P03",["P03.2"],write=False)=="UNAVAILABLE"
    assert edit("move",1,"P03",["P03.2"],reject=True)=="UNAVAILABLE"
    assert edit("bad",1,"P03",["P03.2"],reject=True)=="UNAVAILABLE"
    assert edit("reset",2,"P07",WHERE,reject=True)=="UNAVAILABLE"
    assert edit("exit",2,None,[])=="COMMIT"
    assert edit("new",3,"P07",WHERE+WHERE)=="COMMIT"
    assert edit("move",1,"P03",["P03.2"])=="REPLAY" and len(journal)==4
    assert journal[0]["roles"]==journal[-1]["roles"] and journal[0]["export"]!=journal[-1]["export"]
    return {"journal":journal,"trials":trace}


def study():
    a = rows(SIG)[0]
    br = load(B)
    assert [a[k] for k in ("match","actor","slot","source","window","orders","route")]==[
             "FG-01","U","1","a","1","m1","outer"]
    assert [1000*int(a[k]) for k in ("receipt","free","travel","deadline","start","arrival")]==[
          *[br["prior"][k] for k in ("delivered_ms","release_ms","travel_ms","deadline_ms")],
          br["after"]["started_ms"],br["after"]["arrived_ms"]]
    opportunities = rows(OPP)
    def by_unit(rset):
        reduced = {(r["match"],r["opportunity"]):r["adopt"] for r in rset}
        assert len(reduced)==sum(len({v["adopt"] for v in rset if (v["match"],v["opportunity"])==k})
                                 for k in reduced)
        matches = {m:{v for (game,o),v in reduced.items() if m==game} for m,_ in reduced}
        return {"known":[list(reduced.values()).count("yes"),sum(v!="unknown" for v in reduced.values())],
                "matches":[sum("yes" in s for s in matches.values()),sum("yes" in s or "unknown" not in s for s in matches.values())]}
    source = by_unit(opportunities)
    assert source==dict(known=[4,6],matches=[3,5])==by_unit(opportunities+opportunities)
    b = opportunities[2]
    assert (b["match"],b["opportunity"],b["adopt"],b["arrive_rel_s"])==("FG-02","B","yes","3")
    return dict(aliasesChecked=True, source=source, counterexample={ALWAYS:b}, late_ms=(
                br["after"]["arrived_ms"]-br["prior"]["deadline_ms"]))


def edit_examples():
    # Editorial decisions in this exercise only. Alias candidates never bypass approval.
    proposals = {
        "term-change":{"from":[R],"to":["ConditionalRule/R@2"],"previous":R},
        "split":{"from":["ConditionalRule/legacy@1"],"to":[R,LEAVE],"relationship":"纠正"},
        "merge":{"from":["ConditionalRule/shortA@1","ConditionalRule/shortB@1"],
                 "to":["ConditionalRule/bound@1"],"relationship":"替代"}}
    domains = {"讲解/G1":{"A"}, "练习/G1":{"B"}, "推荐/G1":set()}
    proof = {"A":{"d1","t1"}, "B":{"d2","t2"}}
    def valid(retained):
        return {u:sorted(g for g in groups if proof[g]<=retained)
                for u,groups in domains.items()}
    proposals["merge"]["before"] = valid({"d1","t1","d2","t2"})
    after = proposals["merge"]["after"] = valid({"t1","d2","t2"})
    assert after=={"讲解/G1":[], "练习/G1":["B"], "推荐/G1":[]}
    assert not any(valid({"d1","t2"}).values())  # no mixing source groups
    # A historical citation may be readable even when current choices are ambiguous.
    allowed = {R, LEAVE}
    selected = proposals["split"]["to"]
    assert len(set(selected)&allowed)==2
    return proposals


def scenarios():
    d = sources()
    base, last = d["received"], d["goal"][1]-d["route"]
    move, release = 1522000, d["released"]
    vectors = {}
    for name,msg,free,cut,start in [
        ("F1",base,release,base,None), ("S",base,release,base,move),
        ("T",base,move,move,move), ("L",move,release,move,1540000),
        ("U",base,None,base,None), ("E",base,last,last,last),
        ("E+1",base,last+1,last+1,last+1), ("L at original cut",move,release,base,None)]:
        v = {"cut":cut,"latest":last}
        if msg<=cut and free is not None and free<=cut:
            first = max(msg,free,*d["passage"][:2],d["goal"][0])
            v.update(first=first, slack=last-first)
            if start is not None:
                assert start>=first
                v.update(proposed=start, eta=start+d["route"], extra_assumption=start>last)
        vectors[name] = v
    assert [r.get("slack") for r in vectors.values()] == [6000,6000,-4000,-4000,None,0,-1,None]
    assert vectors["S"]["eta"] == vectors["T"]["eta"] == 1564000
    assert vectors["L"]["eta"]==1582000 and vectors["E"]["eta"]==1560000
    return vectors


def bundle():
    files = [B,C,H,G,SIG,OPP,PORTS,OUT/"questions.csv"]
    assert __debug__, "请保留断言"
    return {"source_sha256": {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
            "teaching_only":True, "request":f1(), "view":cases(), "scenarios":scenarios(),
            "research":study(), "definition":declaration(), "runtime":reverse(),
            "transactions":changes(), "identity":edit_examples()}


def negative_tests(current):
    # Independent presentation checks against all 3**5 states in this small fixture.
    req = f1()
    names = ("received","released","route","passage","goal")
    n = 0
    for states in product(range(3), repeat=len(names)):
        missing = {k for k,s in zip(names,states) if s==1}
        revoked = {k for k,s in zip(names,states) if s!=0}
        v = project(req,revoked=revoked,alternatives=revoked-missing)
        assert ("initial" in v) == (not missing) == (v["state"]=="OK")
        assert ("latest" in v) == (not (missing & {"route","goal"}))
        assert ("conditional" in v) == (missing=={"passage"})
        for k in revoked:
            assert "Evidence/"+("route" if k=="passage" else k)+"@1" not in v["supports"]
        n += 1
    for cycle,edges in [(True,[("A@1","B@2"),("B@2","A@3")]),
                        (False,[("A@1","B@2"),("B@2","C@3")])]:
        try:
            closure("A",[(x.split("@")[0],y.split("@")[0]) for x,y in edges])
        except ValueError:
            assert cycle
        else:
            assert not cycle
    edges = current["runtime"]["edges"]
    omit = ("Run/T106@1","FeatureValue/slack@1")
    broken = [(x["input"],x["consumer"]) for x in edges if (x["input"],x["consumer"]) != omit]
    assert "Recording/raw-time@1" not in closure("Evidence/received@1",broken)[0]
    assert "Recording/raw-time@1" in current["runtime"]["reverse"]["Evidence/received@1"]
    print("分件授权向量", n, "稳定身份环、删去生产依赖的反例已检出")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python 3.12 -IBS")
    current = bundle()
    negative_tests(current)
    assert wire(current)==wire(load(K/"11A1.json")), "交接样例与复算有差异"
    print("11A1 合成演算一致", {k:len(d) for k,d in {
        "sources":current["source_sha256"],"views":current["view"],"windows":current["scenarios"],
        "edges":current["runtime"]["edges"],"reverse":current["runtime"]["reverse"],
        "transactions":current["transactions"]["trials"]}.items()})
