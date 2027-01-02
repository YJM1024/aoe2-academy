"""009 r1 · 10A→10D 制作组内审。只读题内已授权的离线合成原件，不启动旧试点。"""
import csv
from hashlib import sha256
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, product
import json
from pathlib import Path
import runpy
from unittest.mock import patch


K = Path(__file__).resolve().parent
P = K.parent / "09-ai-review"
H = K.parents[2] / "outputs/design-pilot/kpx-01/10/0001/out"


def table(name):
    with (H / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def same(actual, expected, note):
    def exact(x):
        return json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False)
    if exact(actual) != exact(expected):
        raise ValueError((note, actual, expected))


def check_sources(base):
    # 独立复取有权点证。FG-01 不由旧表的 full 字段证明空窗。
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    tx = runpy.run_path(str(P / "transfer.py"))["transfer"]
    transfer, fixture = read(P / "outbound.json"), read(P / "bridge.json")
    seen = {}
    def ask(part, key, session="s1", version="F1"):
        body = dict(transfer["request"], part=part, key=key, fact=version)
        return tx(transfer["sessions"][session], body, fixture, version, seen)
    pre = ask("prefix", "q1")["row"]["prior"]
    action = ask("action", "q2")["row"]["after"]
    end = ask("result", "q8")["row"]["after"]
    same(ask("action", "q2", "s2"), {"key":"q2", "code":"DENIED"}, "s2")
    same(ask("prefix", "q7", "s5", "F1-withdraw")["row"]["prior"]["delivered_ms"],
         None, "withdraw delivery")
    same(ask("result", "q8", "s5", "F1-withdraw")["row"]["after"], end, "rebind result")
    grant = read(K / "10A-data.json")["c5_grant"]
    query = read(P / "09C-vectors.json")["search"]
    same([grant[k] for k in ("tenant","subject","epoch","purpose","study","rev","fact",
                              "build","question","view","index","watermark")],
         ["demo","research-service",1,"study","R-FERRY","V1","F1","G1","FG-01/A/1/S","A","w1",1],
         "C5 study scope")
    scan = runpy.run_path(str(P / "09C-replay.py"))["scan"]
    same(scan(query), {"hits":[], "cell":"KNOWN", "reason":"EMPTY_COMPLETE"}, "C5")
    same(scan(dict(query, scanned=[]))["reason"], "UNSCANNED", "missing shard")
    same(scan(dict(query, coverage_closed_ms=[1512000,1517999]))["reason"], "GAP", "end −1 ms")
    same(query["closed_ms"], [max(pre["delivered_ms"],pre["release_ms"]),
                              pre["deadline_ms"]-pre["travel_ms"]], "closed interval")
    same(query["proofs"]["E08/start"]["at_ms"], action["started_ms"], "C5 start")

    copies = table("intake.csv")
    origins = {(x["source_key"],x["context"]) for x in copies}
    same([len(copies),len(origins)], [10,9], "copies")
    basis = read(K / "10A-data.json")["intake_basis"]
    expected_basis = {}
    for n in range(1,10):
        key = "ladder/%02d"%n
        seat = [x for x in copies if x["source_key"]==key and x["view"]=="p1"]
        same([r["item"] for r in seat],["V%02d"%n],key+" original seat")
        raw = json.dumps(seat,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
        expected_basis["FG-%02d"%n] = dict(item=seat[0]["item"],digest=sha256(raw).hexdigest())
    same(basis,expected_basis,"all anchors from intake.csv")
    keep = {x["source_key"] for x in copies if x["view"]=="p1" and x["build"]=="G1" and x["goal"]=="yes"
            and int(x["ready_offset_s"])+int(x["travel_s"])<=0}
    same(sorted(keep), ["ladder/%02d"%n for n in range(1,7)], "first windows")
    values = {x["source"]:x for x in base["rows"]}
    times = ("receipt","free","deadline","travel","start","arrival")
    for raw in table("signals.csv"):
        key = raw["source"]
        row = values[key]
        same([row[n] for n in ("match","actor","slot","source","window")],
             [raw["match"],raw["actor"],int(raw["slot"]),key,int(raw["window"])], key)
        expected = [int(raw[t])*1000 if raw[t] else None for t in times]
        if key=="a":
            authorized = [pre["delivered_ms"],pre["release_ms"],pre["deadline_ms"],
                          pre["travel_ms"],action["started_ms"],end["arrived_ms"]]
            same(expected, authorized, "FG-01 historical match")
            expected = authorized
        same([row[t+"_ms"] for t in times], expected, key+" ms")
        same(row["slack_ms"], expected[2]-max(expected[:2])-expected[3], key+" slack")
        same(row["orders"], raw["orders"].split("+") if raw["orders"] else [], key+" orders")
        same(row["route"], raw["route"], key+" route")
    same(values["b"]["root"], "m2", "revised order")


def check_boundaries(A):
    """整数毫秒、矩形独立区间。取全部容许的端点语义和内点求真值。"""
    spans = [(i,j) for i in range(4) for j in range(i,4)]
    for deadline, ready, travel, incl in product(spans,spans,spans,(True,False,None)):
        clocks = [range(lo,hi+1) for lo,hi in (deadline,ready,travel)]
        rules = [True,False] if incl is None else [incl]
        possible = {t+r < d or (i and t+r == d)
                    for d,r,t,i in product(*clocks,rules)}
        observed = A["interval"](deadline,ready,travel,incl)
        same(observed, possible.pop() if len(possible)==1 else None,
             ("interval",deadline,ready,travel,incl))
    print(len(spans)**3*3,"intervals verified")


def check_scan(A, D):
    auth = A["authority"]("base")
    row = A["get_row"]("a")
    grant = A["data"]["c5_grant"]
    action = A["ask"](auth, "F1", "action", {})
    query = A["read"](P / "09C-vectors.json")["search"]
    ask = A["empty_receipt"]
    for delta, point, status in [({}, action, "full"), ({"scanned":[]}, action, "unscanned"),
                                 ({"complete":False}, action, "gap"), ({"unresolved":1}, action, "gap"),
                                 ({"coverage_closed_ms":[1512000,1517999]}, action, "gap"),
                                 ({}, dict(action,coverage_closed_ms=None), "gap")]:
        observed, proof = ask(auth,grant,row,point,dict(query,**delta))
        same(observed, status, delta)
        choice = A["observation"](True,1512000,1518000,1540000,"outer",observed)
        projected = dict(row, refs=dict(row["refs"],scan=proof),scan=observed,adopt=choice)
        checked = D["window"](projected)
        same([checked[k] for k in ("eligible","adopt","start_ms","arrival_ms")],
             [True,False if status=="full" else None,1540000,1582000],status)
    for role, license_, match in [
            (dict(auth,purpose="review"),grant,row),
            (dict(auth,subject="demo-coach"),grant,row),
            (auth,dict(grant,epoch=True),row),
            (auth,dict(grant,watermark=True),row),
            (auth,grant,dict(row,slot=True)),
            (auth,grant,dict(row,build="G2")),
            (auth,grant,dict(row,fact="F1-withdraw"))]:
        try:
            ask(role,license_,match,action,query)
        except ValueError:
            continue
        raise ValueError(("invalid C5 binding",role,license_,match))
    print("6 C5 coverage and 7 binding checks")


def check_handoff(A):
    auth = A["authority"]("base")
    action = A["ask"](auth,"F1","action",{})
    point = A["read"](P / "09C-vectors.json")["search"]["proofs"]["E08/start"]
    for auth_change, point_change in [({"epoch":True},{}),({"epoch":2},{}),
                                      ({"subject":"demo-coach"},{}),({},{"whole_start":1}),
                                      ({},{"side":"B"}),({},{"units":["a9","a10","a11"]})]:
        try:
            A["check_binding"](dict(auth,**auth_change),dict(point,**point_change),action,"F1")
        except ValueError:
            continue
        raise ValueError(("current point accepted wrong binding",auth_change,point_change))
    # 模拟提供方回执与已登记原件冲突。注入仅发生于临时模块，保留磁盘原件。
    for change in ({"goal_ms":1522000},{"goal_ms":1512001},{"delivered_ms":1511000}):
        copy = runpy.run_path(str(K / "10A.py"))
        def offered(auth, fact, part, seen):
            item = copy["ask"](auth,fact,part,seen)
            if part == "prefix":
                item.update(change)
            return item
        fn = copy["get_row"]
        fn.__globals__["ask"] = offered
        try:
            record = fn("a")
        except ValueError:
            continue
        if record["eligible"] is True:
            raise ValueError(("new prefix borrowed old window",change))
    for case, old in (("late","E06.c"),("lateReceipt","E06.d")):
        refs = A["get_row"]("a",case)["refs"]
        if (old not in refs["prefix"] or refs.get("superseded") != [old]
                or not refs.get("prefix_override")):
            raise ValueError(("stale citation",case))
    print("6 point, 3 prefix and 2 override checks")


# 独立预期按原件中的信号根列出。只在这七窗中 a～g 唯一。
# 顺序为合格窗、采用、已证未采用、按期、已证未按期、可见外路实启根数。
BASE = ("abcdefg","bcde","af","bdf","acg",5)
LATE = ("bcdefg","bcde","f","bdf","cg",5)
GAP = ("abcdefg","bcde","f","bdf","acg",5)
EXPECT = {
    **dict.fromkeys(("base","whatif","recover","extra","positive","surveyGap"), BASE),
    **dict.fromkeys(("late","lateReceipt","withdraw"), LATE),
    **dict.fromkeys(("gap","unscanned"), GAP),
    "omit5": ("abcdeg","bcde","a","bd","acg",5),
    "once": ("abcdefg","bde","acf","bdf","acg",4),
    "mixed": ("abcdefg","de","abf","bdf","acg",3),
    "partial": ("abcdefg","bde","af","bdf","acg",4),
    "silent": ("abcdefg","bcde","afg","bdf","acg",5),
    "outcomeGap": ("abcdefg","bcde","af","bdf","ag",5),
    "bothGap": ("abcdefg","bcde","af","bdf","ac",5),
}


def subsets(values):
    for n in range(len(values)+1):
        for members in combinations(sorted(values), n):
            yield set(members)


def check_case(name, a, d, alternative=None, pending=()):
    expectation = EXPECT[name] if alternative is None else alternative
    whole, yes, no, reached, late = map(set, expectation[:5])
    n = expectation[5]
    known, ends = yes|no, reached|late
    games = [u & whole for u in map(set, ("a","bc","d","e","f","g")) if u & whole]
    positives = sum(bool(u & yes) for u in games)
    negatives = sum(u <= no and not (name=="surveyGap" and "f" in u) for u in games)
    local = [Q(len(u & yes),len(u & known)) for u in games if u & known]
    pair = lambda x:[x.numerator,x.denominator]
    ratio = lambda v:[len(v & reached),len(v & ends)]
    def delta(arm, rest, hits):
        return Q(len(arm & hits),len(arm))-Q(len(rest & hits),len(rest))
    # 穷举两类缺失的全部可能集合，不借用 D 的状态或填补分布。
    completed = [delta(yes|u,whole-(yes|u),reached|v)
                 for u in subsets(whole-known) for v in subsets(whole-ends)]
    expected = dict(eligible=len(whole), games=len(games), both=len(known & ends),
                    adoption=[len(yes),len(known)], appearance=[positives,positives+negatives],
                    arrival=ratio(whole), use_arrival=ratio(yes), other_arrival=ratio(no),
                    execution=[n,n], equal_match=pair(sum(local)/len(local)),
                    delta=pair(delta(yes & ends,no & ends,reached)),
                    bounds=[pair(min(completed)),pair(max(completed))])
    same({k:d[k] for k in expected},expected,name)
    rows = a["rows"]
    sources = "abcdeg" if name=="omit5" else "abcdefg"
    same(sorted(r["source"] for r in rows), sorted(sources), name+" visible")
    unknown = set(pending) | ({"a"} if name == "withdraw" else set())
    same(sorted(k[3] for k in d["unknown"]["eligibility"]), sorted(unknown), name+" pending")
    for row in rows:
        k = row["source"]
        same(row["eligible"], None if k in unknown else k in whole, name+k)
        if k in whole:
            same(row["adopt"], k in yes if k in known else None, name+k+" adoption")
            same(row["on_time"], k in reached if k in ends else None, name+k+" delivery")
    same([d[k] for k in ("study","rev","snapshot")],
         ["R-FERRY","V1",a["snapshot"]], name+" version")
    for role, keys in (("timely_but_failed",yes & late),("other_but_met",no & reached)):
        same(sorted(v[3] for v in d["counterexamples"][role]),sorted(keys),name+role)
    for gap, keys in (("choice",ends-known),("arrival",known-ends),("both",whole-known-ends)):
        same(sorted(v[3] for v in d["unknown"][gap]),sorted(keys),name+gap)
    same(d["recommendation"],None,name+" scope")
    if name=="withdraw":
        a1 = next(r for r in rows if r["source"]=="a")
        same([a1[k] for k in ("receipt_ms","start_ms","arrival_ms")],
             [None,1540000,1582000],"withdraw")
    print(name, *(f"{k}={d[k]}" for k in ("adoption","appearance","arrival","delta","bounds")))


def check_goals(A, D):
    """FG-02 的两次任务逐窗独立取值。条件只改一个目标，不撤行动和交付。"""
    labels = {"Y": True, "N": False, "U": None}
    for left, right in product(labels, repeat=2):
        name = "goal" + left + right
        a = A["build"](name)
        d = D["evaluate"](a, issuer=A)
        states = dict(b=labels[left], c=labels[right])
        extra = {k for k, v in states.items() if v is True}
        pending = {k for k, v in states.items() if v is None}
        expected = (set("adefg")|extra, set("de")|extra, "af",
                    set("df")|(extra & {"b"}), set("ag")|(extra & {"c"}), 5)
        check_case(name, a, d, expected, pending)
        status = "IN" if extra else "PENDING" if pending else "OUT"
        same([r["status"] for r in a["intake"] if r["match"]=="FG-02"], [status], name)
        same([k[3] for k in a["opportunities"] if k[0]=="FG-02"], sorted(extra), name)
        rows = {r["source"]:r for r in a["rows"] if r["match"]=="FG-02"}
        if rows["b"]["refs"]["goal"] == rows["c"]["refs"]["goal"]:
            raise ValueError(name+" borrowed task")
        for s, state in states.items():
            r = rows[s]
            same([r["goal"],r["adopt"],r["on_time"]], [state, state or None, s=="b"], name+s)
            if state is not True:
                same(r["scan"], "na", name+s)
            same(A["get_row"](s,name),r,name+s+" single window")
        same(A["compose"](name,a["rows"]),a,name+" assembled")
    # 单独丢掉 f 的闭窗检索，保留其实启、到达和所有其他窗口。
    a = A["build"]("fGap")
    d = D["evaluate"](a, issuer=A)
    check_case("fGap",a,d,("abcdefg","bcde","a","bdf","acg",5))
    same([d["delta"],d["arrival"]], [[2,3],[3,6]], "fGap")


def freeze_from_wire(I):
    log, ctx = {}, I["issue"]()
    searched = I["response"](I["first"],ctx,log)
    req = dict(I["first"],key="lock",op="freeze",snapshot=searched["snapshot"],
               body=dict(purpose="discovery",selection=searched["data"]["selection"]))
    locked = I["response"](req,ctx,log)
    same(locked["status"],200,"freeze without results")
    return locked["data"]


def check_v02(D):
    """在独立加载的供应方上直接修改 V02，绕过所有登记变体。"""
    for value, state in (("unknown",None),("no",False)):
        I = runpy.run_path(str(K/"10A-index.py"))
        A = I["A"]
        def change(*args,**kwargs):
            items = A["raw"](*args,**kwargs)
            for item in items:
                if item.get("item")=="V02":
                    item["goal"] = value
            return items
        A["build"].__globals__["raw"] = change
        frozen = freeze_from_wire(I)
        a = A["build"]()
        rows = {r["source"]:r for r in a["rows"]}
        same([rows[s]["goal"] for s in "bc"],[state,True],"direct V02")
        same([k[3] for k in frozen["opportunities"]], list("acdefg"),"only b removed")
        reason = "BLOCKED" if state is False else "PREFIX_GAP"
        same([s for key,s in frozen["review"] if key=="FG-02"],["b / "+reason],"b review")
        same(frozen["freeze"], a["freeze"], "qualification reused")
        d = D["tabulate"](a["rows"])
        same([d["adoption"],d["appearance"],d["arrival"],d["delta"]],
             [[3,5],[3,5],[2,5],[0,1]], "retained c")
        same([k[3] for k in d["unknown"]["eligibility"]], ["b"] if state is None else [], value)
    for mark in ("lost", "late", "other"):
        A = runpy.run_path(str(K/"10A.py"))
        inputs = A["data"]["window_goals"]
        if mark == "lost":
            del inputs["c"]
        elif mark == "late":
            inputs["c"]["formed_ms"] = 1754001  # 仅比首次收报晚 1 ms，仍早于实启
        else:
            inputs["c"]["key"] = inputs["b"]["key"]
        try:
            bundle = A["build"]()
        except ValueError as err:
            same([mark,str(err)], ["other","GOAL_BINDING"], "misbound c")
            continue
        if mark == "other":
            raise ValueError("borrowed first goal")
        same([r["eligible"] for r in bundle["rows"][1:3]], [True,None],mark+" c")
        out = D["tabulate"](bundle["rows"],bundle["freeze"],bundle["choice_digest"])
        same([out["adoption"],out["appearance"],out["arrival"],out["delta"]],
             [[3,5],[3,5],[3,5],[1,2]], "retained b")
        same([k[3] for k in out["unknown"]["eligibility"]],["c"],mark)
    print("direct V02 unknown and no retained c; missing or late c retained b; wrong goal key rejected")


def check_blind():
    """在新实例阻断越层访问。资格读口和全量封存分别试，无须接收任何结果。"""
    I = runpy.run_path(str(K/"10A-index.py"))
    A = I["A"]
    g = A["build"].__globals__
    history, requests = [], []
    class Withheld(PermissionError):
        pass
    def observe(f, label):
        def call(*args, **kwargs):
            stage = (args[2] if label=="ask" else
                     args[0] if label in ("signals","projection_revisions") else
                     "result" if label in ("outcome","reuse_result","task_change") else
                     args[0][4:-4] if label=="raw" and args[0].startswith("10A-") else label)
            if stage == "result":
                same([history.count(k) for k in ("freeze","seal_choices","observation")],
                     [1,1,7],"read before choice lock")
                i,j = history.index("freeze"),history.index("seal_choices")
                assert i < j and history[i+1:j].count("observation")==7
                assert set(history[j+1:]) <= {"raw","prefix","action","empty_receipt"}
                assert "empty_receipt" in history[j+1:]
                same(requests,["prefix","prefix","action","prefix","action"],
                     "fresh q1 before action and q1/q2 before outcome")
                raise Withheld("no outcome access")
            if stage in ("action","empty_receipt","observation") and "freeze" not in history:
                raise ValueError("observed before qualification")
            if stage == "freeze" or stage == "seal_choices":
                blocked = {"arrival_ms","on_time","result","result_override","result_conflict","result_revision"}
                if stage=="freeze":
                    blocked |= {"start_ms","adopt","scan","action","action_override","action_revision"}
                for row in args[1]:
                    same(sorted(blocked & (set(row) | set(row["refs"]))), [], stage+" projection")
                if stage=="seal_choices":
                    same([r["adopt"] for r in args[1]], [False,True,True,True,True,False,None],
                         "blind assignments")
            out = f(*args, **kwargs)
            history.append(stage)
            if label=="ask":
                requests.append(stage)
            return out
        return call
    for name in ("ask","signals","raw","projection_revisions","empty_receipt","observation",
                 "freeze","seal_choices","outcome","reuse_result","task_change"):
        g[name] = observe(A[name],name)
    frozen = freeze_from_wire(I)
    same(len(frozen["opportunities"]), 7, "freeze with result denied")
    same(sorted(set(history)), ["freeze","prefix","raw"], "eligibility only")
    same(sorted(set(requests)), ["prefix"], "eligibility asks q1 only")
    history.clear()
    requests.clear()
    try:
        A["build"]()
    except Withheld:
        pass
    else:
        raise ValueError("result bypassed")
    # 失败之后请求域不可遗留上轮的读结果权限。
    for fn,args in ((A["ask"], (A["authority"]("base"),"F1","result",{})),
                    (A["signals"], ("result", A["data"]["decisions"]))):
        try:
            fn(*args)
        except ValueError as err:
            same(str(err),"BLIND_ORDER","blocked outside sealed phase")
        else:
            raise ValueError("read allowed without seal")
    print("freeze while all results withheld, seven choices sealed before first read, direct q8 denied")


def check_stage_consistency():
    """在已授权读取的交界换件。记录实际开过的层、来源和账本，拒发本身不证明盲序成立。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A = T["A"]
    base = A["build"]()
    original = deepcopy(base)
    cached = {r["source"]:r for r in base["rows"]}
    narrowed = {k:r for k,r in cached.items() if k!="c"}
    rights = T["reader"](base)
    effect = deepcopy(T["fixtures"]["request"])
    effect["body"]["fingerprint"] = base["fingerprint"]
    sample = V["dat"]()["cases"]["baseline"]
    grant = V["dat"]()["grants"][sample["given"]]
    totals = {"stop":0,"last":0,"permission":0,"delivery":0,"isolated":0}
    def attempt(path,edge,field,case="base",*,deny=False,again=False,control=False):
        owner = V["provider"] if path=="research" else A
        env = owner["build"].__globals__
        data,sessions = owner["data"],owner["wire"]["sessions"]
        actions,results,queries,sources,switched = [],[],[],[],[]
        book = {}
        note = [path,edge,field,case,deny,again]
        ports = {"effect":lambda:R["effect"](effect,base,rights,rights,book),
                 "research":lambda:R["research"](sample["request"],grant,book)}
        ports.update(full=lambda:owner["build"](case), prefix=lambda:owner["qualify"](case),
                     reuse=lambda:owner["get_rows"]([],case,cached),
                     delta=lambda:owner["get_rows"](["c"],case,narrowed),
                     recheck=lambda:owner["revisions_equal"](base),
                     evaluation=lambda:T["evaluate"](base,issuer=owner))
        take = ports[path] if path in ports else lambda:owner["get_row"](path,case)
        wire = path in ("research","effect")
        if again:
            same(take()["status"],200,note)
        prior = deepcopy(book)
        if control:
            expected = take()
        def switch(where):
            if switched or where!=edge:
                return
            switched.append(where)
            if field=="goal":
                data["window_goals"]["c"]["goal"] = "no"
            elif field=="protocol":
                data["protocol"]["error_ms"] += 1
            elif field=="parent":
                data["order_parent"]["m3"] = "m30"
            elif field=="alias":
                data["order_parent"]["m1"] = "m100"
            elif field=="withdrawn":
                data["withdrawn_point"]["proof"]["at_ms"] += 1
            elif field=="variant":
                key,column,value = {
                    "late":("a","free_ms",1522001), "lateReceipt":("a","receipt_ms",1522001),
                    "surveyGap":("f","survey",True), "once":("c","route","outer"),
                    "positive":("d","order_covered","full"), "outcomeGap":("c","arrival","1803"),
                    "whatif":("a","proposed_ms",1522001)}[case]
                data["variants"][case][key][column] = value
            if deny:
                sessions["s1"] = sessions["s2"]
        def after(name):
            def call(*args,**kw):
                value = owner[name](*args,**kw)
                switch(name)
                return value
            return call
        def ask(auth,fact,part,seen):
            queries.append(part)
            if part=="action":
                actions.append("q2")
            if part=="result":
                results.append("q8")
            value = owner["ask"](auth,fact,part,seen)
            switch("after_"+part)
            return value
        def raw(name,*args,**kw):
            if name=="10A-action.csv":
                actions.append(name)
                switch("open")
            if name=="10A-result.csv":
                results.append(name)
            records = owner["raw"](name,*args,**kw)
            if name.startswith("10A-"):
                sources.extend((name,r["source"]) for r in records)
            if switched:
                for r in records:
                    if field=="directory" and r.get("item")=="V03":
                        r["goal"]="no"
                    if r.get("source")=="c":
                        for test,col,replacement in (("prefix","receipt","1759"),("action","start","01758"),
                                                     ("result","arrival","01803")):
                            if field==test and col in r:
                                r[col]=replacement
            return records
        def read(file):
            value = owner["read"](file)
            if switched and file.name=="bridge.json":
                if field=="q1": value["prior"]["delivered_ms"] -= 1
                if field=="q2": value["after"]["coverage_closed_ms"][0] += 1
                if field=="q8": value["after"]["arrived_ms"] += 1
                if field=="unused": value["after"]["breach_ms"] += 1
            if file.name=="09C-vectors.json":
                actions.append("C5")
                if switched:
                    if field=="scan": value["search"]["complete"]=False
                    if field=="point": value["search"]["proofs"]["E08/start"]["at_ms"] += 1
            return value
        def fence(name):
            def call(*args,**kw):
                if name in ("outcome","reuse_result","task_change") or args[0]=="result":
                    results.append(name)
                elif args[0]=="action":
                    actions.append(name)
                return owner[name](*args,**kw)
            return call
        hooks = {k:after(k) for k in ("freeze","seal_choices","finish")}
        hooks.update({k:fence(k) for k in ("signals","projection_revisions","outcome","reuse_result","task_change")})
        hooks.update(raw=raw,ask=ask,read=read)
        with patch.dict(data,deepcopy(data)),patch.dict(sessions),patch.dict(env,hooks):
            try:
                value = take()
            except ValueError as err:
                assert not wire and not control,note
                value = str(err)
            assert switched and owner["phase"].get() is None,note
            if control:
                same(value,expected,note)
                if path=="c":
                    assert not queries and "C5" not in actions,note
                    assert all(s=="c" or (s=="b" and k=="10A-action.csv") for k,s in sources),note
                if case=="withdraw":
                    assert "C5" not in actions,note
                if case=="omit5":
                    assert all(s!="f" for _,s in sources),note
                totals["isolated"]+=1
                return
            if wire:
                same([value[k] for k in ("status","snapshot","data")],[403 if deny else 409,None,None],note)
                same(list(book.items()),list(prior.items()),note)
                totals["delivery"]+=1
            elif deny:
                same(value,"DENIED",note)
            else:
                assert value in ("PREFIX_DRIFT","CHOICE_DRIFT","RESULT_DRIFT","SIMULATION_DRIFT",
                                 "VERSION_CONFLICT","CONFLICT","ORDER_BINDING"),(note,value)
            if edge=="freeze":
                assert not actions,(note,actions)
            if edge in ("finish","after_result"):
                assert results,note
                totals["last"]+=1
            else:
                assert not results,(note,results)
                totals["stop"]+=1
            totals["permission"]+=int(deny)

    for path in ("full","reuse","delta","evaluation","a","c"):
        for edge in ("freeze","seal_choices"):
            attempt(path,edge,"q1" if path=="a" else "goal")
            attempt(path,edge,"protocol",deny=True)
        if path!="a":
            for field in ("goal","prefix","protocol"):
                attempt(path,"open",field)
            for field in ("action","parent"):
                attempt(path,"seal_choices",field)
        if path!="c":
            for field in ("q1","q2","alias","scan","point"):
                attempt(path,"seal_choices",field)
            attempt(path,"after_result","q8")
    for field in ("goal","q1","directory","prefix","protocol"):
        attempt("prefix","freeze",field)
        attempt("recheck","open",field)
    for case in ("late","lateReceipt","surveyGap","once","positive","outcomeGap","whatif"):
        attempt("full","finish" if case in ("whatif","outcomeGap") else "seal_choices","variant",case)
    for field in ("goal","directory","prefix","q1","action","q2","scan","parent","result","q8"):
        attempt("full","finish",field)
    attempt("full","seal_choices","withdrawn","withdraw")
    for path,again in product(("effect","research"),(False,True)):
        for edge,field in (("freeze","q1"),("open","directory"),("seal_choices","q2"),
                           ("seal_choices","scan"),("finish","q8")):
            attempt(path,edge,field,again=again)
        attempt(path,"seal_choices","goal",deny=True,again=again)
    for path,field,case in (("c","q1","base"),("c","directory","base"),("full","unused","base"),
                            ("full","scan","late"),("full","scan","lateReceipt"),
                            ("full","point","withdraw"),("full","unused","omit5")):
        attempt(path,"seal_choices",field,case,control=True)
    same([base,A["build"]()],[original,original],"original restored and cache unmodified")
    print("stage changes",totals)


def check_effect_order(a):
    """D 从整包复核选择。在完成逐窗复核并校验封存前，模拟接收端不得读取后效。"""
    D = runpy.run_path(str(K/"10D.py"))
    chosen, reads = [], []
    allowed = False
    seen = {"arrival_ms", "on_time", "result", "result_override","result_conflict","result_revision"}
    class Guarded(dict):
        def __getitem__(self,key):
            if key in seen:
                if not allowed or len(chosen)!=7:
                    raise PermissionError(("early outcome",key,chosen))
                reads.append(key)
            return super().__getitem__(key)
        def get(self,key,default=None):
            return self[key] if key in self else default
    def choose(row, **lookup):
        out = D["choose"](row, **lookup)
        chosen.append(row["source"])
        return out
    rows = [Guarded(r,refs=Guarded(r["refs"])) for r in a["rows"]]
    run = D["tabulate"]
    run.__globals__["choose"] = choose
    try:
        run(rows, a["freeze"], "wrong")
    except ValueError as err:
        same(str(err),"choice_seal","reason")
    else:
        raise ValueError("failed to bind choice to qualification")
    same(reads,[], "rejected before first result")
    chosen.clear()
    allowed = True
    computed = run(rows, a["freeze"], a["choice_digest"])
    same([sorted(chosen),reads.count("arrival_ms"),computed["arrival"]],
         [list("abcdefg"),7,[3,6]], "read after successful verification")
    print("D rejected changed seal before outcome access, then verified all choices before seven arrivals")


def check_messages(I, T, name, a, d):
    """将检索回执带入冻结，再以冻结件本身的成员指纹取对照。各题独立开账。"""
    ctx = I["issue"](name)
    ledger = {}
    req = I["first"]
    collected = []
    while True:
        found = I["response"](req,ctx,ledger)
        same(found["status"],200,"authorized search")
        page = found["data"]
        collected.extend(r["match"] for r in page["matches"])
        if not page["next"]:
            break
        req = dict(req,key="page-"+str(len(collected)),snapshot=found["snapshot"],
                   body=dict(req["body"],cursor=page["next"]))
    same(collected,[x["match"] for x in a["intake"]],name+" pages")
    seal = dict(req,key="seal",op="freeze",snapshot=found["snapshot"],
                body=dict(selection=page["selection"],purpose="discovery"))
    locked = I["response"](seal,ctx,ledger)
    sample = locked["data"]
    for field in ("freeze","fingerprint","matches","opportunities"):
        same(sample[field],a[field],name+" "+field)
    effect = dict(seal,key="effect",op="effect",snapshot=sample["n20"],
                  body=dict(method="ferry-effect/1",view="summary",fingerprint=sample["fingerprint"]))
    role = T["reader"](a)
    unissued = T["trial_reply"](effect,a,ctx["role"],ctx["role"])
    same([unissued[k] for k in ("status","code","snapshot","data")],
         [403,"DENIED",None,None],name+" no study ticket")
    result = T["trial_reply"](effect,a,role,role)
    same(result["data"],T["D"]["summary"](d),name+" effect")
    revoked = T["trial_reply"](effect,a,role,T["A"]["wire"]["sessions"]["s2"])
    same([revoked[k] for k in ("status","code","snapshot","data")],
         [403,"DENIED",None,None],name+" revoked at send")


def cross_permissions():
    """可单独运行。验证所有当前登记对能否借用另一项研究读取权限。"""
    T = runpy.run_path(str(K / "10D-check.py"))
    all_cases = {name:T["build"](name) for name in EXPECT}
    grants = {k:T["reader"](v) for k,v in all_cases.items()}
    original = T["fixtures"]["request"]
    counts = {200:0,403:0}
    for name, ticket in product(EXPECT,repeat=2):
        src = all_cases[name]
        role = grants[ticket]
        body = dict(original["body"],fingerprint=src["fingerprint"])
        q = dict(original,key=name+"-"+ticket,snapshot=src["snapshot"],body=body)
        response = T["trial_reply"](q,src,role,role)
        # 即使指向同一父观察，也不能借另一场景的票。
        allowed = name == ticket
        same(response["status"],200 if allowed else 403,(name,ticket))
        if not allowed:
            same([response["snapshot"],response["data"]],[None,None],(name,ticket))
        counts[response["status"]] += 1
    sizes = [len({v[k] for v in all_cases.values()}) for k in ("fingerprint","observed_digest","digest")]
    same(sizes,[3,17,18],"members, observations, full packets")
    same(counts, {200:18,403:306}, "exact scenario grants")
    print("crossed tickets",counts,"distinct identities",sizes)


def check_unknown_grant(I,T,base):
    # 缺目标、错接已撤的旧快照、登记和授权冲突。错误状态不得随 active 改变。
    n = 0
    role = T["reader"](base)
    req = T["fixtures"]["request"]
    def denied(reply, label):
        nonlocal n
        same([reply[k] for k in ("status","code","snapshot","data")],
             [403,"DENIED",None,None],label)
        n += 1
    for active in (True,False):
        old = base["snapshot"]
        reduced = dict(I["issue"]("omit5"), active=active)
        ctx = dict(reduced,snapshot=old)
        denied(I["response"](dict(I["first"],snapshot=old),ctx,{}),"mixed grant")
        for target in (old,None,""):
            q = dict(I["first"],op="freeze",snapshot=target)
            denied(I["response"](q,reduced,{}),("missing or withdrawn",target))
        for key,value in (("snapshot",None),("study",""),("rev",[])):
            q = dict(req,**{key:value})
            denied(T["trial_reply"](q,base,role,role,active), key)
        for src in (dict(base,scenario="unknown"), {k:v for k,v in base.items() if k!="scenario"},
                    dict(base,epoch=True)):
            denied(T["trial_reply"](req,src,role,role,active),"unbound source")
        for extra in (role["scope"][0],"unlisted"):
            strange = dict(role,scope=role["scope"]+[extra])
            denied(T["trial_reply"](req,base,role,strange,active),extra)
    for bad in (None,1):
        denied(T["trial_reply"](req,base,role,role,bad),"valid status undefined")
    print(n,"unbound or mixed grants rejected before status")


def check_reissued(I):
    """先真实受理旧检索和冻结，再让同一读者在新授权下重用两种键。"""
    call, issue = I["response"], I["issue"]
    log = {}
    def accept(ctx, tag):
        req = dict(I["first"],key="search-"+tag)
        page = call(req,ctx,log)
        same(page["status"],200,tag+" search")
        lock = dict(req,key="freeze-"+tag,op="freeze",snapshot=page["snapshot"],
                    body=dict(selection=page["data"]["selection"],purpose="discovery"))
        answer = call(lock,ctx,log)
        same(answer["status"],200,tag+" freeze")
        return [(req,page),(lock,answer)]
    prior = accept(issue(),"old")
    count = 0
    for name in ("recover","omit5","extra","withdraw"):
        current = issue(name)
        fresh = accept(current,name)
        for (old,_),(new,receipt) in zip(prior,fresh):
            same(call(new,current,log),receipt,"same body on new grant")
            same(call(new,dict(current,active=False),log)["status"],410,"authorized retirement")
            same(call(dict(new,rev="V0"),current,log)["status"],409,"authorized conflict")
            # 请求指向新范围也不能沿用旧键。状态、修订和水位都不得提前透出。
            retarget = dict(new,key=old["key"])
            for q,alive,rev,mark in product((old,retarget,dict(retarget,body=True)),
                                          (False,True),("V0","V1"),(1,2)):
                ctx = dict(current,active=alive,watermark=mark)
                out = call(dict(q,rev=rev),ctx,log)
                same([out[k] for k in ("status","code","snapshot","data")],
                     [403,"DENIED",None,None],(name,old["op"],alive,rev,mark))
                count += 1
            same(call(new,current,log),receipt,"denials left new receipt intact")
    print(count,"prior search and freeze keys denied across new grants")


def check_upstream():
    """同一资料方，两级独立登记。先受理三种操作，再单独改一处来源许可。"""
    I = runpy.run_path(str(K / "10A-index.py"))
    R = runpy.run_path(str(K / "receipts.py"))
    T = R["D"]
    A = T["A"]
    # 两份服务入口共看同一份可撤登记。不给受托端注入检验结果。
    sessions = I["A"]["wire"]["sessions"] = A["wire"]["sessions"]
    issued = I["A"]["data"]["issued_grants"] = A["data"]["issued_grants"]
    totals = {"precedence":0, "narrow":0, "provider":0, "commit":0}

    def check(reply, label):
        same([reply[k] for k in ("status","code","data","snapshot")],
             [403,"DENIED",None,None],label)
        totals[label] += 1

    for case in ("base","withdraw","recover","omit5","extra"):
        tag = "s5" if case=="withdraw" else "s1"
        src = T["build"](case)
        old = {r["source"]:r for r in src["rows"]}
        ticket = T["reader"](src)
        ctx, book = I["issue"](case), {}
        search = I["first"]
        found = I["response"](search,ctx,book)
        freeze = dict(search,key="seal",snapshot=found["snapshot"],op="freeze",
                      body=dict(purpose="discovery",selection=found["data"]["selection"]))
        locked = I["response"](freeze,ctx,book)
        sample = locked["data"]
        effect = dict(freeze,key="effect",op="effect",snapshot=sample["n20"],
                      body=dict(method="ferry-effect/1",view="summary",fingerprint=sample["fingerprint"]))
        def call(q, ledger, active=True):
            if q["op"]=="effect":
                return R["effect"](q,src,ticket,ticket,ledger,active)
            return I["response"](q,dict(ctx,active=active),ledger)
        result = call(effect,book)
        same([found["status"],locked["status"],result["status"],len(book)], [200,200,200,3],case)
        saved = deepcopy(book)
        for register, key in ((sessions,tag),(issued,case)):
            prior = register[key]
            try:
                for replacement in (None, sessions["s2"], sessions["s6"], dict(prior,epoch=True),
                                    dict(prior,tenant="other"),dict(prior,scope=["observed-action","observed-result"])):
                    if replacement is None:
                        del register[key]
                    else:
                        register[key] = replacement
                    for q in (search,freeze,effect):
                        fresh = {}
                        check(call(q,fresh),"precedence")
                        check(call(q,book),"precedence")
                        check(call(dict(q,rev="V0"),book,False),"precedence")
                        assert not fresh and book == saved
                # 撤不相干的列后，原资格键和刚签的资格票均应可用。全复用不能越权。
                register[key] = dict(prior,scope=["observed-prefix"])
                for q,receipt in ((search,found),(freeze,locked)):
                    same(call(q,book),receipt,"qualified replay")
                    same(I["response"](q,I["issue"](case),{}),receipt,"issued for prefix")
                check(call(effect,book),"narrow")
                for thunk in (lambda:A["get_rows"]([], case, old),
                              lambda:T["evaluate"](src,issuer=A)):
                    try:
                        thunk()
                    except ValueError as e:
                        same(str(e),"DENIED","cached scope")
                    else:
                        raise AssertionError("reused an unlicensed observation")
                assert book == saved
            finally:
                register[key] = prior

        # 登记不变，09 在一次真实取数中拒绝某一投影。后续列不能再取。
        ns = A["build"].__globals__
        original = ns["transfer"]
        try:
            for part in ("prefix","action","result"):
                seen = []
                def deny(auth, req, *args):
                    seen.append(req["part"])
                    return original(sessions["s2"] if req["part"]==part else auth,req,*args)
                ns["transfer"] = deny
                check(call(effect,book),"provider")
                same(seen[-1],part,"no further reads")
                assert book == saved
        finally:
            ns["transfer"] = original
        # 内部答复已经算好，外层尚未发出或记账。连有权可见的退役和错版也须收回。
        one = T["trial_reply"]
        wrong = dict(effect,body=dict(effect["body"],method="different"))
        for register,key in ((sessions,tag),(issued,case)):
            prior = register[key]
            for query,ledger,active,expected in ((effect,{},True,200),(effect,book,True,200),
                                                  (effect,{},False,410),(wrong,{},True,409)):
                seen = []
                def revoke(*args,**kw):
                    result = one(*args,**kw)
                    seen.append(result["status"])
                    del register[key]
                    return result
                try:
                    T["trial_reply"] = revoke
                    check(call(query,ledger,active),"commit")
                    same(seen,[expected],"revocation after single read")
                    assert book == saved and (ledger is book or not ledger)
                finally:
                    register[key] = prior
                    T["trial_reply"] = one
        same(call(effect,book),result,"restored fixture")
        assert book == saved
    same(totals,{"precedence":540,"narrow":10,"provider":15,"commit":40},"upstream denials")
    print("upstream denied",totals,"unchanged ledgers")


def check_side_grants():
    """单撤空查凭据或撤证后重取的点证凭据，比较效果与研究两种对外投影。"""
    R = runpy.run_path(str(K / "receipts.py"))
    T, research = R["D"], R["R"]
    A, B = T["A"], research["get"].__globals__
    catalog = research["dat"]()
    counts = {403:0,200:0}
    for case,name in (("base","baseline"),("late","late"),("gap","gap"),("withdraw","withdraw"),
                      ("omit5","omit5"),("recover","regrant")):
        src = T["build"](case)
        ticket = T["reader"](src)
        q = T["fixtures"]["request"]
        effect = dict(q,snapshot=src["snapshot"],body=dict(q["body"],fingerprint=src["fingerprint"]))
        item = catalog["cases"][name]
        ledger = {}
        def pair():
            return (R["effect"](effect,src,ticket,ticket,ledger),
                    R["research"](item["request"],catalog["grants"][item["given"]],ledger))
        accepted = pair()
        same([r["status"] for r in accepted],[200,200],case)
        saved = deepcopy(ledger)
        for tag,needed in (("c5_grant",case not in ("late","withdraw")),("withdrawn_point",case=="withdraw")):
            originals = [svc["data"][tag] for svc in (A,B)]
            try:
                for invalid in (None,dict(originals[0],epoch=True)):
                    A["data"][tag] = B["data"][tag] = invalid
                    same(A["qualify"](case)["freeze"],src["freeze"],"no extra right for prefix")
                    for now,prior in zip(pair(),accepted):
                        if needed:
                            same([now[k] for k in ("status","code","snapshot","data")],
                                 [403,"DENIED",None,None],(tag,case))
                        else:
                            same(now,prior,"unused grant")
                        counts[now["status"]] += 1
                    assert ledger == saved
            finally:
                A["data"][tag],B["data"][tag] = originals
    same(counts,{403:20,200:28},"independent point grants")
    print("two public projections, side grants",counts,"prefix unaffected")


def check_copies():
    """从有权的同一份原件清单走四个读口，区分原件冲突、合法改件和不可见变更。"""
    I = runpy.run_path(str(K / "10A-index.py"))
    R = runpy.run_path(str(K / "receipts.py"))
    T, info = R["D"], R["R"]["dat"]()
    original = csv.DictReader
    ctx = I["issue"]()
    search = I["first"]
    item = info["cases"]["baseline"]
    query, granted = item["request"], info["grants"][item["given"]]
    clean = T["build"]()
    hidden = T["build"]("omit5")
    additions = {"item":"V05b","bytes_tag":"r5b"}
    before = False
    other = False

    class Injected(original):
        pending = None
        def __next__(self):
            if self.pending is not None:
                record,self.pending = self.pending,None
                return record
            record = super().__next__()
            if record.get("item")=="V05":
                companion = dict(record, **additions)
                record,self.pending = (companion,record) if before else (record,companion)
            elif other and record.get("item")=="V01b":
                record = dict(record,goal="no",ready_offset_s="-2",travel_s="1")
            return record

    def read_all(src,ticket,log):
        return (I["response"](search,ctx,log),I["response"](freeze,ctx,log),
                R["effect"](effect,src,ticket,ticket,log),R["research"](query,granted,log))

    def refused(answers,status):
        for reply in answers:
            same([reply[k] for k in ("status","code","snapshot","data")],
                 [status,{403:"DENIED",409:"CONFLICT",410:"RETIRED"}[status],None,None],
                 ("source validation",reply["key"]))

    with patch.object(csv,"DictReader",Injected):
        src = T["build"]()
        ticket = T["reader"](src)
        found = I["response"](search,ctx,{})
        freeze = dict(search,key="freeze",op="freeze",snapshot=found["snapshot"],
                      body=dict(purpose="discovery",selection=found["data"]["selection"]))
        q = T["fixtures"]["request"]
        effect = dict(q,body=dict(q["body"],fingerprint=src["fingerprint"]))
        book = {}
        success = read_all(src,ticket,book)
        same([r["status"] for r in success],[200]*4,"four issued receipts")
        same([src["rows"],src["opportunities"],src["fingerprint"]],
             [clean["rows"],clean["opportunities"],clean["fingerprint"]],"one weight per window")
        same([success[2]["data"]["delta"],success[3]["data"]["score"]["delta"]],[[1,6]]*2,"sample")
        saved = deepcopy(book)
        before = other = True
        same(T["build"](),src,"order and unrelated seat")
        same(read_all(src,ticket,book),success,"permutation is not a revision")
        assert book==saved
        other = False
        faults = [dict(goal="no"),dict(ready_offset_s="-48"),dict(travel_s="41"),
                  dict(item="V05"),dict(item="V05",goal="no"),dict(item="V02")]
        for before,fault in product((False,True),faults):
            additions = dict({"item":"V05b","bytes_tag":"r5b"},**fault)
            for ledger in ({},book):
                refused(read_all(src,ticket,ledger),409)
                assert ledger==saved if ledger is book else not ledger
            same(T["build"]("omit5"),hidden,"excluded game is outside authority")
        # 在同一个重号错误上叠加来源撤权，不能据冲突披露原件存在。
        authorities = [api["wire"]["sessions"] for api in (I["A"],T["A"],R["R"]["get"].__globals__)]
        prior = [s["s1"] for s in authorities]
        try:
            for sessions in authorities:
                sessions["s1"] = sessions["s2"]
            fresh = {}
            for ledger in (fresh,book):
                refused(read_all(src,ticket,ledger),403)
            assert not fresh and book==saved
        finally:
            for sessions,role in zip(authorities,prior):
                sessions["s1"] = role
        # 同一批原件合法重签，权重与公开观察值相同。原键仍不能指向新件。
        additions = dict(item="V05b",bytes_tag="r5c")
        new = T["build"]()
        same(new["rows"],src["rows"],"unchanged facts on a new source revision")
        assert new["observed_digest"] != src["observed_digest"]
        refused(read_all(new,T["reader"](new),book),410)
        assert book==saved
        additions = dict(item="V05b",bytes_tag="r5b")
        same(read_all(src,ticket,book),success,"restored exercise")
        assert book==saved

        # 单读已成功、外层尚未受理时才发生冲突或合法改版。四口不能提交此前的结果。
        service = I["response"].__globals__
        ports = ((service,"_response",lambda b:I["response"](search,ctx,b)),
                 (service,"_response",lambda b:I["response"](freeze,ctx,b)),
                 (T,"trial_reply",lambda b:R["effect"](effect,src,ticket,ticket,b)),
                 (R["R"],"read",lambda b:R["research"](query,granted,b)))
        for api,name,call in ports:
            single = api[name]
            for fault,status in ((dict(goal="no"),409),(dict(bytes_tag="r5c"),410)):
                for ledger in ({},book):
                    changed = False
                    def replace(*args,**kw):
                        nonlocal changed
                        result = single(*args,**kw)
                        if not changed:
                            same(result["status"],200,"valid when prepared")
                            changed = True
                            additions.update(fault)
                        return result
                    with patch.dict(api,{name:replace}):
                        refused([call(ledger)],status)
                        assert changed and ledger==(saved if ledger is book else {})
                    additions = dict(item="V05b",bytes_tag="r5b")
    print("same-seat witnesses: 96 conflicts, 8 denials, 4 prior keys retired, 16 changes before commit")


def revision_pairs(goals):
    """换一项已授权原料，保持可见业务内容不变。省略字段与有键 null 分开。"""
    for row in table("signals.csv"):
        s = row["source"]
        if s not in "bcdefg":
            continue
        goal = goals[s]
        for col,layer in (("receipt","prefix"),("free","prefix"),("deadline","prefix"),
                          ("travel","prefix"),("start","action"),("arrival","result")):
            if row[col]:
                yield s,layer,col,({},goal),({col:"0"+row[col]},goal)
        gap, late = dict(receipt=""),dict(deadline="")
        yield s,"goal","deadline", (late,goal), (late,dict(goal,deadline_ms=None))
        yield s,"goal","formed", (gap,goal), (gap,dict(goal,formed_ms=goal["formed_ms"]-1))
        for key in ("deadline_ms","formed_ms"):
            omitted = {k:v for k,v in goal.items() if k!=key}
            yield s,"goal",key, ({},omitted), ({},dict(omitted,**{key:None}))
        scan = "gap" if row["order_covered"]=="full" else "full"
        yield s,"action","scan", (gap,goal), (dict(gap,order_covered=scan),goal)
        if s=="c":
            unknown = dict(goal,goal="unknown")
            yield s,"goal","goal", (gap,goal), (gap,unknown)
            yield s,"goal","masked", ({},dict(goal,formed_ms=None)), ({},dict(unknown,formed_ms=None))
            yield s,"goal","masked_time", ({},unknown), ({},dict(unknown,formed_ms=None))


def check_revisions():
    """共用同一批原料建四口受理账。独立比读修订、业务值、受影响窗和旧键。"""
    I = runpy.run_path(str(K/"10A-index.py"))
    R = runpy.run_path(str(K/"receipts.py"))
    F = runpy.run_path(str(K/"10F.py"))
    T, editor = R["D"], R["R"]
    A, D = T["A"], T["D"]
    group = (I["A"],A,editor["provider"])
    original = deepcopy(A["data"]["window_goals"])
    ctx, search = I["issue"](), I["first"]
    info = editor["dat"]()
    item = info["cases"]["baseline"]
    query, grant = item["request"],info["grants"][item["given"]]
    versions = ["prefix_digest","freeze","choice_digest","observed_digest","digest"]
    layers = {"prefix":0, "goal":0, "action":2, "result":3}
    counts = dict.fromkeys(layers,0)
    patch_row = {}

    class Changed(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")==source:
                row.update({k:v for k,v in patch_row.items() if k in row})
            return row

    def install(pair):
        nonlocal patch_row
        patch_row,goal = pair
        for service in group:
            service["data"]["window_goals"] = dict(original,**{source:deepcopy(goal)})

    def read_four(src,role,log):
        return [I["response"](search,ctx,log), I["response"](lock,ctx,log),
                R["effect"](effect,src,role,role,log), R["research"](query,grant,log)]

    def statuses(replies,codes):
        same([r["status"] for r in replies],codes,note)
        for r,status in zip(replies,codes,strict=True):
            if status!=200:
                same([r["code"],r["snapshot"],r["data"]],
                     [{403:"DENIED",409:"CONFLICT",410:"RETIRED"}[status],None,None],note)

    pairs = list(revision_pairs(original))
    with patch.object(csv,"DictReader",Changed):
        for source,layer,label,old,new in pairs:
            note = [source,layer,label]
            counts[layer] += 1
            install(old)
            page = I["response"](search,ctx,{})
            lock = dict(search,key="lock",op="freeze",snapshot=page["snapshot"],
                        body=dict(selection=page["data"]["selection"],purpose="discovery"))
            first = F["incremental"](A,D,"base",None)
            prior = first["a"]
            role = T["reader"](prior)
            q = T["fixtures"]["request"]
            effect = dict(q,body=dict(q["body"],fingerprint=prior["fingerprint"]))
            log = {}
            opened = read_four(prior,role,log)
            statuses(opened,[200]*4)
            saved = deepcopy(log)
            install(new)
            packet = A["build"]()
            analysis = D["evaluate"](packet,issuer=A)
            same(prior["fingerprint"],packet["fingerprint"],note)
            same([k for k in versions if prior[k]!=packet[k]],versions[layers[layer]:],note)
            index = [[[r[k] for k in ("match","actor","slot","source","window")],
                      r["refs"]["prefix_revision"],r["refs"]["goal_revision"]] for r in packet["rows"]]
            stamp = sha256(json.dumps(index,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
            same([A["roster"]()["source_revision"],packet["source_revision"]],[stamp]*2,note)
            same(A["qualify"]()["freeze"],packet["freeze"],note)
            same(D["summary"](analysis),D["summary"](first["d"]),note)
            current = deepcopy(packet["rows"])
            index = next(i for i,x in enumerate(current) if x["source"]==source)
            key = layer+"_revision"
            before = prior["rows"][index]["refs"][key]
            assert current[index]["refs"][key]!=before,note
            current[index]["refs"][key] = before
            same(current,prior["rows"],note)

            prefix = layer in ("prefix","goal")
            if prefix:
                local = F["incremental"](A,D,"base",first)
                same(local["changed"],[source],note)
                assert F["compare"](local["a"],local["d"],packet,analysis),note
            else:
                # 后轨改件未发变更事件，不能仅凭旧订阅重用。须拦截或在全量比对时拒切。
                try:
                    cached = F["incremental"](A,D,"base",first)
                except ValueError as err:
                    assert str(err) in ("CHOICE_DRIFT","ACTION_DRIFT","RESULT_DRIFT"),(note,str(err))
                else:
                    assert not F["compare"](cached["a"],cached["d"],packet,analysis),note
                full = F["incremental"](A,D,"base",None)
                assert F["compare"](full["a"],full["d"],packet,analysis),note
            denied = [200,410 if prefix else 200,410,410]
            statuses(read_four(prior,role,log),denied)
            current_role = T["reader"](packet)
            statuses(read_four(packet,current_role,log),denied)
            assert log==saved
            issued = read_four(packet,current_role,{})
            statuses(issued,[200]*4)
            same(issued[0],opened[0],note)
            same(issued[2:],opened[2:],note)
            same(issued[1]["data"]["freeze"],packet["freeze"],note)
            assert "_revision" not in json.dumps(issued[2:]),note
            sessions = [x["wire"]["sessions"] for x in group]
            active = [x["s1"] for x in sessions]
            try:
                for x in sessions:
                    x["s1"] = x["s2"]
                statuses(read_four(prior,role,log),[403]*4)
            finally:
                for x,grant1 in zip(sessions,active):
                    x["s1"] = grant1
            install(old)
            same(read_four(prior,role,log),opened,note)
            assert log==saved
    same(counts,dict(prefix=24,goal=27,action=11,result=5),"revisions by stage")
    print("same projected values, distinct revisions",counts,"old keys and full replays checked")


def check_revision_races():
    """每个请求独立起账。改件发生在单读结束、外层尚未交付之间。"""
    I = runpy.run_path(str(K/"10A-index.py"))
    R = runpy.run_path(str(K/"receipts.py"))
    T, editor = R["D"],R["R"]
    info = editor["dat"]()
    query = info["cases"]["baseline"]["request"]
    grant = info["grants"]["research"]
    ctx, search = I["issue"](),I["first"]
    overrides = {}
    class Alter(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")=="c":
                row.update({k:v for k,v in overrides.items() if k in row})
            return row

    # 缺收报下改目标，c 的判定仍为待核。另测改变投影、来源矛盾以及同时失权。
    variants = [("goal",410),("bad",409),("denied",403),("changed",410),
                ("order_covered",410),("arrival",410)]
    checks = 0
    with patch.object(csv,"DictReader",Alter):
        for tag,expected in variants:
            overrides = {} if tag=="changed" else dict(receipt="")
            src = T["build"]()
            role = T["reader"](src)
            q = T["fixtures"]["request"]
            effect = dict(q,body=dict(q["body"],fingerprint=src["fingerprint"]))
            page = I["response"](search,ctx,{})
            lock = dict(search,key="lock",op="freeze",snapshot=page["snapshot"],
                        body=dict(selection=page["data"]["selection"],purpose="discovery"))
            ports = [(T,"trial_reply",T["A"],lambda b:R["effect"](effect,src,role,role,b)),
                     (editor,"read",editor["provider"],lambda b:R["research"](query,grant,b))]
            if tag not in ("order_covered","arrival"):
                ports.append((I["response"].__globals__,"_response",I["A"],lambda b:I["response"](lock,ctx,b)))
            for api,fn,owner,read in ports:
                record = owner["data"]["window_goals"]["c"]
                sessions = owner["wire"]["sessions"]
                single = api[fn]
                for when,replay in product((1,) if fn=="_response" else (1,2),(False,True)):
                    note = [fn,tag,when,replay]
                    log = {}
                    if replay:
                        same(read(log)["status"],200,note)
                    saved = deepcopy(log)
                    count = 0
                    def interrupt(*args,**kw):
                        nonlocal count
                        pending = single(*args,**kw)
                        count += 1
                        if count==when:
                            same(pending["status"],200,note)
                            if tag in ("bad","denied"):
                                record["deadline_ms"] += 1
                                if tag=="denied":
                                    sessions["s1"] = sessions["s2"]
                            elif tag in ("changed","goal"):
                                record["goal"] = "unknown"
                            else:
                                overrides[tag] = "gap" if tag=="order_covered" else "01803"
                        return pending
                    with patch.dict(api,{fn:interrupt}),patch.dict(record),patch.dict(sessions),patch.dict(overrides):
                        response = read(log)
                        assert count>=when,note
                        same([response[k] for k in ("status","snapshot","data")],[expected,None,None],note)
                        assert log==saved,note
                    same(read(log)["status"],200,note)
                    checks += 1
    print(checks,"source changes after first and final reads, including concurrent loss of access")


def check_registered_results():
    """任务登记属于结果核验，按实际到达点取证。没有读到的登记不应改变观察修订。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T, editor = R["D"],R["R"]
    A, D = T["A"],T["D"]
    # 只动受托服务端；独立的册内静态表留作反证，不能藉此补入已撤的记录。
    tables = [svc["data"]["task_windows"] for svc in (A,editor["provider"])]
    base = A["build"]()
    q = T["fixtures"]["request"]
    info = editor["dat"]()
    request = info["cases"]["baseline"]["request"]
    grant = info["grants"]["research"]
    for row in base["rows"]:
        source = row["source"]
        original = [tab.pop(source) for tab in tables]
        try:
            missing = A["build"]()
            if row["arrival_ms"] is None:
                same(missing,base,"no point to locate")
                continue
            assert not A["revisions_equal"](base)
            first = D["evaluate"](missing,issuer=A)
            try:
                D["tabulate"](missing["rows"],missing["freeze"],missing["choice_digest"])
            except ValueError as exc:
                same(str(exc),"result_conflict",source)
            else:
                raise ValueError("stale local task table accepted")
            role = T["reader"](missing)
            book = {}
            response = R["effect"](q,missing,role,role,book)
            editor_read = R["research"](request,grant,book)
            same([response["status"],editor_read["status"]],[200,200],source)
            saved = deepcopy(book)
            for tab in tables:
                tab[source] = None
            replacement = A["build"]()
            same([p["choice_digest"] for p in (missing,replacement)],[base["choice_digest"]]*2,source)
            assert not A["revisions_equal"](missing) and A["revisions_equal"](replacement)
            assert missing["observed_digest"]!=replacement["observed_digest"]
            reread = D["evaluate"](replacement,issuer=A)
            same(D["summary"](first),D["summary"](reread),source)
            for report in (first,reread):
                point = next(w for w in report["windows"] if w["source"]==source)
                same(point["refs"]["result_conflict"],
                     dict(reason="WINDOW_UNKNOWN",raw_ms=row["arrival_ms"]),source)
            for resp in (R["effect"](q,missing,role,role,book),R["research"](request,grant,book)):
                same([resp["status"],resp["snapshot"],resp["data"]],[410,None,None],source)
            assert book==saved
        finally:
            for tab,prior in zip(tables,original,strict=True):
                tab[source] = prior
    same(A["build"](),base,"restored task edition")
    for layer in ("prefix","goal","action","result"):
        rows = deepcopy(base["rows"])
        rows[0]["refs"][layer+"_revision"] = "0"*64
        try:
            A["compose"]("base",rows)
        except ValueError as exc:
            expected = {"action":"CHOICE_DRIFT","result":"RESULT_DRIFT"}.get(layer,"PREFIX_DRIFT")
            same(str(exc),expected,layer)
        else:
            raise ValueError("fixed edition accepted a substituted revision")
    print("six task receipts retired at both ports, missing point ignored, four substituted 09 seals rejected")


def check_assignment():
    """先把可执行的两份局部行动接到同一决定批次，监督所有读口在接结果前拒绝。"""
    R = runpy.run_path(str(K/"receipts.py"))
    F = runpy.run_path(str(K/"10F.py"))
    T, survey = R["D"],R["R"]
    A, D = T["A"],T["D"]
    catalog, q = survey["dat"](),T["fixtures"]["request"]
    item = catalog["cases"]["baseline"]
    grant = catalog["grants"][item["given"]]
    base = A["build"]()
    current = T["reader"](base)
    standard = F["incremental"](A,D,"base",None)
    changes = {}
    class Edit(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if "orders" in row:
                row.update(changes.get(row["source"],{}))
            return row

    def read(log):
        return R["effect"](q,base,current,current,log),R["research"](item["request"],grant,log)
    book = {}
    normal = read(book)
    same([x["status"] for x in normal],[200]*2,"issue both views")
    saved = deepcopy(book)

    def forbidden(*args,**kw):
        raise AssertionError(("observed before assigning roots",context))
    def restricted(api):
        def ask(auth,fact,part,*args,**kw):
            return forbidden() if part=="result" else api["ask"](auth,fact,part,*args,**kw)
        def raw(name,*args,**kw):
            return forbidden() if name=="10A-result.csv" else api["raw"](name,*args,**kw)
        return patch.dict(api["build"].__globals__,ask=ask,raw=raw,outcome=forbidden,reuse_result=forbidden)
    def reject(call,*allowed):
        try:
            call()
        except ValueError as issue:
            assert str(issue) in allowed,(context,str(issue))
        else:
            raise AssertionError(("one attempt charged twice",context))
    def replies(code):
        for ledger in (book,{}):
            for reply in read(ledger):
                same([reply[k] for k in ("status","snapshot","data")],[code,None,None],context)
            assert ledger==(saved if ledger is book else {})

    # 原令、改令和同根逆序。b 无须改变，c 保持自己的资格、路线和扫描。
    scenarios = ("goalYY","goalYN","goalNY","goalUU")
    priors = {s:A["build"](s) for s in scenarios}
    scans = ("full","gap","unscanned")
    routes = ("outer","short","unknown")
    checks = 0
    with patch.object(csv,"DictReader",Edit):
        for command,route,coverage,case in product(("m2","m2r","m2r+m2"),routes,scans,scenarios):
            context = [command,route,coverage,case]
            # 先把 b 分给另一根，单独取得真实签发的 c 行。稍后将两份自身合法的行拼到一起。
            changes = {"b":{"orders":"m9"},"c":dict(orders=command,route=route,order_covered=coverage)}
            c = A["get_row"]("c",case)
            rows = deepcopy(priors[case]["rows"])
            rows[2] = c
            freeze = priors[case]["freeze"]
            stamp = A["sha"](dict(freeze=freeze,rows=[A["project"](r,"action") for r in rows]))
            changes.pop("b")
            with restricted(A),patch.dict(D["tabulate"].__globals__,finish=forbidden):
                reject(lambda:A["build"](case),"ROOT_COLLISION")
                reject(lambda:A["get_row"]("c",case),"ROOT_COLLISION")
                reject(lambda:D["tabulate"](rows,freeze,stamp,task_at=forbidden),"root_collision")
                if case=="goalYY":
                    reject(lambda:A["get_row"]("b",case),"ROOT_COLLISION")
                    reject(lambda:F["incremental"](A,D,"base",None),"ROOT_COLLISION")
                    reject(lambda:F["incremental"](A,D,"base",standard),"ROOT_COLLISION","CHOICE_DRIFT")
                    reject(lambda:A["compose"]("base",base["rows"]),"ROOT_COLLISION","CHOICE_DRIFT")
                    keep = {r["source"]:r for r in base["rows"] if r["source"]!="c"}
                    reject(lambda:A["get_rows"](["c"],"base",keep),"ROOT_COLLISION")
            checks += 1

        # 同根在无实启、两条近路和无覆盖下仍须拒绝。有权读取前缀时资格独立。
        for b_route,c_route in product(routes,repeat=2):
            context = [b_route,c_route]
            changes = {"b":dict(route=b_route),"c":dict(orders="m2r",route=c_route,start="",order_covered="gap")}
            with restricted(A),restricted(survey["provider"]):
                same(A["qualify"]()["freeze"],base["freeze"],context)
                replies(409)
                sa,sb = [api["wire"]["sessions"] for api in (A,survey["provider"])]
                with patch.dict(sa,s1=sa["s2"]),patch.dict(sb,s1=sb["s2"]):
                    replies(403)
        changes = {"c":dict(orders="m2r",route="short")}
        for case in sorted(A["GOAL_CASES"]|A["CHANGES"]):
            context = [case]
            if case in ("partial","mixed"):
                rows = A["build"](case)["rows"]
                same(rows[2]["root"],None,context)
            else:
                with restricted(A):
                    reject(lambda:A["build"](case),"ROOT_COLLISION")
        changes = {"d":dict(orders="m2")}
        packet = A["build"]()
        report = D["evaluate"](packet,issuer=A)
        same([report[k] for k in ("execution","adoption","arrival")],[[5,5],[4,6],[3,6]],"other match")
        changes.clear()
        same(read(book),normal,"restored assignments")
        assert book==saved
    print(checks,"root collisions held before results; 28 variants, 9 pairs of routes and another match")


def check_route_evidence():
    """独立穷举时点、路线、扫描和命令。执行分母另核，不从到达推导采用。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A,D = T["A"],T["D"]
    raw = [{"orders":orders,"route":route,"start":start,"order_covered":scan}
           for orders,route,start,scan in product(("m3",""),("outer","short","unknown"),
                ("","1753","1754","1755","1758","1759"),("full","gap","unscanned"))]
    class Mutation(csv.DictReader):
        def __next__(self):
            r = super().__next__()
            if "orders" in r and r.get("source")==source:
                r.update(change)
            return r

    histogram = {"yes":0,"no":0,"unknown":0}
    baseline = A["build"]()
    source = "c"
    with patch.object(csv,"DictReader",Mutation):
        for change in raw:
            src = A["build"]()
            same(src["freeze"],baseline["freeze"],change)
            w = src["rows"][2]
            t = int(change["start"]) if change["start"] else None
            timely = t is not None and 1754<=t<=1758
            route = change["route"]
            full = change["order_covered"]=="full"
            if timely and route=="outer":
                claim = True
            elif full and not (timely and route=="unknown"):
                claim = False
            else:
                claim = None
            histogram[{True:"yes",False:"no",None:"unknown"}[claim]] += 1
            stamp = None if t is None else t*1000
            same([w["start_ms"],w["route"],w["adopt"],w["scan"]],
                 [stamp,route,claim,change["order_covered"]],change)
            report = D["tabulate"](src["rows"],src["freeze"],src["choice_digest"])
            reading = report["windows"][2]
            same(reading["adopt"],claim,change)
            if timely and route=="unknown":
                same(reading["choice_reason"],"route_unknown",change)
            executed = 4 + int(bool(change["orders"]) and route=="outer" and t is not None)
            same(report["execution"],[executed,executed],change)
            same(report["adoption"],[3+int(claim is True),5+int(claim is not None)],change)
            same(report["appearance"],[3,5],change)
            # 提前启动时，本题到场不满足同任务时界。其他情形不从路线或令根推翻实绩。
            same(reading["on_time"],None if t==1753 else False,change)
        same(histogram,dict(yes=18,no=24,unknown=66),"all route cells")

        info = V["dat"]()
        item = info["cases"]["baseline"]
        request = T["fixtures"]["request"]
        for source,expected in (("c",[[3,5],[3,5],[3,6],[1,2]]),("d",[[3,5],[2,4],[3,6],[0,1]])):
            change = {"route":"unknown"}
            packet = A["build"]()
            reader = T["reader"](packet)
            log = {}
            result = R["effect"](request,packet,reader,reader,log)
            outgoing = R["research"](item["request"],info["grants"][item["given"]],log)
            same([result["status"],outgoing["status"],len(log)],[200,200,2],source)
            for score in (result["data"],outgoing["data"]["score"]):
                same([score[k] for k in ("adoption","appearance","arrival","delta")],expected,source)
            row = next(r for r in outgoing["data"]["rows"] if r["source"]==source)
            same([row[k] for k in ("adopt","scan","start_ms","on_time")],
                 ["unknown","full",1758000 if source=="c" else 1518000,source=="d"],source)
            saved = deepcopy(log)
            change["route"] = "short"
            new = A["build"]()
            active = T["reader"](new)
            replies = [R["effect"](request,new,active,active,log),
                       R["research"](item["request"],info["grants"][item["given"]],log)]
            same([r["status"] for r in replies],[410,410],source)
            assert log==saved
    print(len(raw),"route and start cells",histogram,"c and d unknown at both ports")


def check_parent_sources():
    """只改该令用过的一条父边。比较真实名册、旧票及复用，防止只按最终根认同版。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A = T["A"]
    q,info = T["fixtures"]["request"],V["dat"]()
    item = info["cases"]["baseline"]
    parents = dict(A["data"]["order_parent"],editC="m3")
    class Edited(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")=="c" and "orders" in row:
                row["orders"] = "editC"
            return row

    def serve(a,role,ledger):
        return (R["effect"](q,a,role,role,ledger),
                R["research"](item["request"],info["grants"][item["given"]],ledger))
    def status(replies,code):
        same([r["status"] for r in replies],[code,code],"attempt evidence")
        if code!=200:
            assert all(r["data"] is r["snapshot"] is None for r in replies)
    with patch.object(csv,"DictReader",Edited),patch.dict(A["data"],order_parent=parents), \
            patch.dict(V["provider"]["data"],order_parent=parents):
        prior = A["build"]()
        ticket = T["reader"](prior)
        book = {}
        normal = serve(prior,ticket,book)
        status(normal,200)
        saved = deepcopy(book)
        parents.update(unusedA="unusedB",unusedB="unusedA")
        same(A["build"](),prior,"unused chain")
        parents.update(editC="bridgeC",bridgeC="m3")
        updated = A["build"]()
        assert prior["freeze"]==updated["freeze"]
        assert prior["choice_digest"]!=updated["choice_digest"]
        assert prior["observed_digest"]!=updated["observed_digest"]
        left,right = deepcopy(prior["rows"]),deepcopy(updated["rows"])
        assert left[2]["refs"].pop("action_revision")!=right[2]["refs"].pop("action_revision")
        same(left,right,"same effective action")
        assert updated["rows"][2]["root"]=="m3" and not A["revisions_equal"](prior)
        replacement = T["reader"](updated)
        status(serve(prior,ticket,book),410)
        status(serve(updated,replacement,book),410)
        same(serve(updated,replacement,{}),normal,"same public values")
        carried = {r["source"]:r for r in prior["rows"]}
        try:
            A["get_rows"]([],"base",carried)
        except ValueError as issue:
            same(str(issue),"CHOICE_DRIFT","no silent rebinding")
        else:
            raise AssertionError("parent change ignored")
        carried.pop("c")
        same(A["get_rows"](["c"],"base",carried),updated,"refresh c only")
        for broken in ("editC","m2r",None,True,""," m3"):
            parents["bridgeC"] = broken
            status(serve(prior,ticket,book),409)
            assert book==saved
        parents.update(editC="m3")
        same(serve(prior,ticket,book),normal,"recovered parent")
        assert book==saved
    print("same root, different parent chain retired; invalid or colliding chain rejected at both ports")


def check_action_reuse():
    """复用前缀、命令定位和启动点。禁止把另一窗的行动证据与本窗的摘要装到一起。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A,D = T["A"],T["D"]
    prior = A["build"]()
    def blocked(*args,**kw):
        raise AssertionError("result read before verifying the borrowed row")
    def raw(name,*args,**kw):
        return blocked() if name=="10A-result.csv" else A["raw"](name,*args,**kw)
    def reject(op):
        try:
            op()
        except ValueError:
            return
        raise AssertionError("mismatched evidence accepted")
    with patch.dict(A["build"].__globals__,raw=raw,outcome=blocked,reuse_result=blocked), \
            patch.dict(D["tabulate"].__globals__,finish=blocked):
        for name in ("prefix","goal","action","scan","ordered_ms","accepted_ms"):
            rows = deepcopy(prior["rows"])
            b,c = rows[1:3]
            if name.endswith("_ms"):
                c[name] = 1
            else:
                c["refs"][name] = b["refs"][name]
            reject(lambda:A["compose"]("base",rows))
            reject(lambda:D["tabulate"](rows))
    # 结果引文只在选择封存之后取。局部组装不是可签发凭据，另由点摘要与 D 挡下。
    rows = deepcopy(prior["rows"])
    rows[2]["refs"]["result"] = rows[1]["refs"]["result"]
    reject(lambda:D["tabulate"](rows))

    query = T["fixtures"]["request"]
    info = V["dat"]()
    item = info["cases"]["baseline"]
    def serve(a,role,ledger):
        return [r["status"] for r in (R["effect"](query,a,role,role,ledger),
                R["research"](item["request"],info["grants"][item["given"]],ledger))]
    ledger = {}
    role = T["reader"](prior)
    same(serve(prior,role,ledger),[200,200],"m1 alias")
    saved = deepcopy(ledger)
    parents = dict(A["data"]["order_parent"],m1="m100")
    with patch.dict(A["data"],order_parent=parents),patch.dict(V["provider"]["data"],order_parent=parents):
        actual = A["build"]()
        first = actual["rows"][0]
        same([first["orders"],first["root"],actual["freeze"]],[["m1"],"m100",prior["freeze"]],"E08")
        same(prior["rows"][1:],actual["rows"][1:],"other matches")
        for key in ("choice_digest","observed_digest","digest"):
            assert prior[key]!=actual[key]
        for field in ("prefix_revision","goal_revision","result_revision"):
            same(prior["rows"][0]["refs"][field],first["refs"][field],field)
        assert first["refs"]["action_revision"]!=prior["rows"][0]["refs"]["action_revision"]
        same(D["evaluate"](actual,issuer=A)["execution"],[5,5],"one renamed execution")
        current = T["reader"](actual)
        same(serve(prior,role,ledger),[410,410],"a replaced")
        same(serve(actual,current,ledger),[410,410],"old keys")
        same(serve(actual,current,{}),[200,200],"new keys")
        assert ledger==saved
        carried = {r["source"]:r for r in actual["rows"]}
        # 保持 m100 不变，在选择封存后或 q8 读取时只换中间令。单窗、重取与全复用都必须发现。
        for step,mode in product(("seal","q8"),("single","fresh","reused")):
            def mutate():
                parents.update(m1="bridgeA",bridgeA="m100")
            def seal(*args,**kw):
                stamp = A["seal_choices"](*args,**kw)
                if step=="seal":
                    mutate()
                return stamp
            def ask(auth,fact,part,*args,**kw):
                if part=="result":
                    assert step=="q8"
                    mutate()
                return A["ask"](auth,fact,part,*args,**kw)
            with patch.dict(parents),patch.dict(A["build"].__globals__,ask=ask,seal_choices=seal):
                calls = {"single":lambda:A["get_row"]("a"),"fresh":A["build"],
                         "reused":lambda:A["get_rows"]([],"base",carried)}
                reject(calls[mode])
                assert parents["m1"]=="bridgeA"
        parents["m1"] = "m2"
        shared = A["build"]()
        same([r["root"] for r in shared["rows"][:2]],["m2","m2"],"different matches")
        same(D["evaluate"](shared,issuer=A)["execution"],[5,5],"independent execution keys")
    same(serve(prior,role,ledger),[200,200],"restored alias")
    assert ledger==saved
    print("six borrowed fields held before results, m1 alias replaced, six same-root changes rejected")


def check_start_ownership():
    """把任务时段、及时选择和到场归属分开核算。全程保留原时点以便有权人复查。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A,D = T["A"],T["D"]
    q,info = T["fixtures"]["request"],V["dat"]()
    item = info["cases"]["baseline"]
    base = A["build"]()
    # 按题内登记独算，不从任一层读回两个任务区间表来构造期望。
    clocks = {"b":(1499,1505,1518,1555),"c":(1749,1754,1758,1803),
              "d":(1499,1510,1518,1560),"e":(1489,1500,1518,1559)}
    class Edited(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")==source:
                row.update({k:v for k,v in edit.items() if k in row})
            return row
    cells = sent = 0
    with patch.object(csv,"DictReader",Edited):
        for source,(opening,ready,latest,end) in clocks.items():
            index = "abcdefg".index(source)
            starts = [opening-1,opening,opening+1,ready-1,ready,latest,latest+1]
            starts += {"b":[1748,1749,1750],"c":[1513],"e":[1]}.get(source,[])
            for start in starts:
                outside = start<opening or source=="b" and start>=1749
                timely = not outside and ready<=start<=latest
                stamp = None
                for present in (False,True):
                    edit = dict(start=str(start),arrival=str(end) if present else "")
                    note = [source,start,present]
                    src = A["build"]()
                    same(src["freeze"],base["freeze"],note)
                    if stamp is not None:
                        same(src["choice_digest"],stamp,note)
                    stamp = src["choice_digest"]
                    report = D["evaluate"](src,issuer=A)
                    row,judged = src["rows"][index],report["windows"][index]
                    root, = [r for r in report["attempts"] if r["window"][3]==source]
                    for observation in (row,judged,root):
                        same(observation["start_ms"],start*1000,note)
                        same("start_conflict" in observation,outside,note)
                        same(observation.get("start_conflict"),"OUTSIDE_TASK" if outside else None,note)
                    same(root["started"],None if outside else True,note)
                    same(report["execution"],[4,4] if outside else [5,5],note)
                    same(report["unknown"]["execution"],[root["key"]] if outside else [],note)
                    same(judged["adopt"],timely,note)
                    if outside or start<ready:
                        same([report[k] for k in ("bounds","trials","undefined")],[None,[],0],note)
                        same(report["unavailable"]["bounds"],"unresolved_task_binding",note)
                    reason = ("START_OUTSIDE" if outside or start<ready else
                              "BEFORE_START" if start>end else None) if present else None
                    same(row["refs"].get("result_conflict"),
                         dict(reason=reason,raw_ms=end*1000) if reason else None,note)
                    same(row["arrival_ms"],end*1000 if present and not reason else None,note)
                    if outside:
                        same(A["get_row"](source),row,note)
                        same(A["compose"]("base",src["rows"]),src,note)
                        reader = T["reader"](src)
                        log = {}
                        effect = R["effect"](q,src,reader,reader,log)
                        view = R["research"](item["request"],info["grants"][item["given"]],log)
                        same([effect["status"],view["status"],len(log)],[200,200,2],note)
                        same(effect["data"]["execution"],[4,4],note)
                        public = view["data"]
                        for value in (effect["data"],public):
                            same(value["unavailable"]["bounds"],"unresolved_task_binding",note)
                        same(public["score"]["bounds"],None,note)
                        line, = [x for x in public["rows"] if x["source"]==source]
                        same([line[k] for k in ("start_ms","start_conflict","adopt")],
                             [start*1000,"OUTSIDE_TASK","no"],note)
                        same(line.get("result_conflict"),reason,note)
                        assert {"start_outside_task","execution_unconfirmed"}<=set(public["limits"])
                        assert "raw_ms" not in str(public)
                        sent += 1
                    cells += 1
        # 替换任务登记只影响已有点证的结果。无到场不能把别窗实启变成本题的确认执行。
        source = "c"
        for route,orders,coverage in product(("outer","short","unknown"),("m3",""),("full","gap","unscanned")):
            edit = dict(start="1513",route=route,orders=orders,order_covered=coverage,arrival="")
            original = A["build"]()
            with patch.dict(A["data"]["task_windows"],c=None):
                same(A["build"](),original,"no result registration needed")
            score = D["evaluate"](original,issuer=A)
            same(score["execution"],[4,4],edit)
            same(len(score["unknown"]["execution"]),int(bool(orders) and route=="outer"),edit)
            same(score["windows"][2]["adopt"],False if coverage=="full" else None,edit)
            same(score["windows"][2]["start_conflict"],"OUTSIDE_TASK",edit)
        for coverage in ("unscanned","gap"):
            edit = dict(start="1758",order_covered=coverage)
            public = R["research"](item["request"],info["grants"][item["given"]],{})["data"]
            assert "positive_without_full_scan" in public["limits"]
            same(next(r["adopt"] for r in public["rows"] if r["source"]=="c"),"yes",coverage)
    print(cells,"action boundary cells,",sent,"at both ports, 18 excluded-start cells and two positive witnesses")


def check_completion_evidence():
    """以 e、g 之外的五个已知决定作对照，逐项核每个可行补全的两臂、差和公开界。"""
    R = runpy.run_path(str(K/"receipts.py"))
    T,V = R["D"],R["R"]
    A,D = T["A"],T["D"]
    review = runpy.run_path(str(K/"backtrace.py"))["verify_bounds"]
    q,info = T["fixtures"]["request"],V["dat"]()
    item = info["cases"]["baseline"]
    grant = info["grants"][item["given"]]
    base = A["build"]()
    both = (False,True)
    lower = "unresolved_task_binding"
    class Edit(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")=="e":
                row.update({k:v for k,v in edit.items() if k in row})
            return row
    def fraction(x):
        return [x.numerator,x.denominator]
    def oracle(adopt,arrive):
        # b、c、d 及时，b 和 d 到场按期。a、f 未采用，仅 f 按期。g 已知晚到。
        expected = {}
        for e,y,g in product(adopt,arrive,both):
            used = [2+int(y and e),3+e+g]
            rest = [1+int(y and not e),4-e-g]
            expected[e,y,g] = [used,rest,fraction(Q(*used)-Q(*rest))]
        values = [Q(*answer[-1]) for answer in expected.values()]
        return expected,[fraction(min(values)),fraction(max(values))] if values else None
    def test(adopt,arrive,uses,ends,reason=None):
        sample = A["build"]()
        frozen = deepcopy(sample)
        report = D["evaluate"](sample,issuer=A)
        same(sample,frozen,edit)
        same(sample["freeze"],base["freeze"],edit)
        row = report["windows"][4]
        same([row["adopt"],row["on_time"]],[adopt,arrive],edit)
        same(row["refs"].get("result_conflict",{}).get("reason"),reason,edit)
        expected,bounds = oracle(uses,ends)
        actual = {}
        for trial in report["trials"]:
            patches = {p["key"][3]:p for p in trial["hypotheses"]}
            missing = {"g","e"} if adopt is None or arrive is None else {"g"}
            assert patches.keys()==missing and len(patches)==len(trial["hypotheses"])
            assert patches["g"]["on_time"] is False
            case = patches.get("e",row)
            key = case["adopt"],case["on_time"],patches["g"]["adopt"]
            assert key not in actual
            actual[key] = [trial[k] for k in ("use_arrival","other_arrival","delta")]
        same(sorted(actual.items()),sorted(expected.items()),edit)
        same([report["bounds"],report["undefined"]],[bounds,0],edit)
        if not expected:
            same(report["unavailable"]["bounds"],lower,edit)
        if arrive is None:
            same(report["arrival"],[3,6],edit)
            same(report["delta"],[1,6],edit)
        role = T["reader"](sample,audit=True)
        detail = dict(q,key="detail",body=dict(q["body"],view="detail"))
        log = {}
        summary = R["effect"](q,sample,role,role,log)
        audit = R["effect"](detail,sample,role,role,log)
        study = R["research"](item["request"],grant,log)
        for message in (summary,audit,study):
            same([message["status"],message["code"]],[200,"PARTIAL"],edit)
            same(message["data"].get("unavailable",{}).get("bounds"),None if expected else lower,edit)
        assert len(log)==3
        same(audit["data"],report,edit)
        same(summary["data"]["bounds"],bounds,edit)
        same(study["data"]["score"]["bounds"],bounds,edit)
        public = study["data"]
        review(public["rows"],public["score"],public.get("unavailable",{}))
        assert "raw_ms" not in str(study) and "trials" not in str(study)
        return sample,role,log
    with patch.object(csv,"DictReader",Edit):
        for start,end in product((1559,1560,1561),(None,1559,1560,1561)):
            edit = {"start":str(start),"arrival":str(end) if end else ""}
            known = end is not None and end>=start
            observed = end<=1560 if known else None
            roles = (observed,) if known else both if start<=1560 else (False,)
            test(False,observed,(False,),roles,"BEFORE_START" if end and not known else None)
        # 及时启动未知与按期未知联立。即使另有及时动作，也不能将已证的晚启动前移。
        for scan in ("gap","unscanned"):
            edit = dict(start="1561",arrival="",order_covered=scan)
            test(None,None,both,(False,))
            edit = dict(start="1500",arrival="1500",route="short",order_covered=scan)
            test(None,True,(False,),(True,))
            edit["route"] = "unknown"
            test(None,True,both,(True,))
            edit.update(route="short",arrival="1501")
            test(None,True,both,(True,))
        # 开界外、尚未就绪和任务登记失去归属。空读不打开无关的结果登记。
        edit = dict(start="1488",arrival="")
        test(False,None,(),())
        edit.update(start="1499",arrival="1")
        test(False,None,(),(),"BEFORE_WINDOW")
        edit.update(start="1561",arrival="")
        prior,role,log = test(False,None,(False,),(False,))
        saved = deepcopy(log)
        regs = [svc["data"]["task_windows"] for svc in (A,V["provider"])]
        with patch.dict(regs[0],e=None),patch.dict(regs[1],e=None):
            same(A["build"](),prior,"no point, no extra task lookup")
            edit["arrival"] = "1560"
            changed,new_role,_ = test(False,None,(),(),"WINDOW_UNKNOWN")
            def replays(code):
                messages = [R["effect"](q,prior,role,role,log),R["effect"](q,changed,new_role,new_role,log),
                            R["research"](item["request"],grant,log)]
                for m in messages:
                    same([m["status"],m["snapshot"],m["data"]],[code,None,None],edit)
                assert log==saved
            replays(410)
            rights = [owner["wire"]["sessions"] for owner in (A,V["provider"])]
            with patch.dict(rights[0],s1=rights[0]["s2"]),patch.dict(rights[1],s1=rights[1]["s2"]):
                replays(403)
        edit["arrival"] = ""
        same(A["build"](),prior,"restore the missing read")
        replay = R["research"](item["request"],grant,log)
        same([replay["status"],replay["data"]["score"]["bounds"]],[200,[[1,6],[5,12]]],edit)
        assert log==saved
    same(A["build"](),base,"restore all changes")
    print("12 deadline pairs, 8 incomplete scans, 4 assignment cases, full detail and both summaries")


def check_completion_scope():
    """区分没有合格窗、全部空臂、部分空臂及同一决定上不同的启动假设。"""
    V = runpy.run_path(str(K/"research.py"))
    A,D = V["provider"],V["analysis"]
    review = runpy.run_path(str(K/"backtrace.py"))["verify_bounds"]
    public = V["observations"]("R-FERRY","base")
    private = A["build"]()["rows"]
    for subset,bounds,reason,trials,missing in [
            ("",None,"no_eligible_window",0,0),
            ("e",None,"no_defined_completion",2,2),
            ("ag",[[0,1],[0,1]],None,2,1),
            ("be",None,"no_defined_completion",2,2),
            ("eg",[[0,1],[1,1]],None,4,2)]:
        raw = [r for r in private if r["source"] in subset]
        rows = [r for r in public["rows"] if r["source"] in subset]
        report = D["tabulate"](raw)
        same([report["bounds"],report["unavailable"].get("bounds"),len(report["trials"]),report["undefined"]],
             [bounds,reason,trials,missing],subset)
        same(V["completion_limits"](rows),[bounds,reason],subset)
        review(rows,report,report["unavailable"])
    for scenario,main in (("gap",[[-2,3],[5,12]]),("unscanned",[[-2,3],[5,12]]),("fGap",[[-1,10],[4,5]])):
        sample = A["build"](scenario)
        report = D["evaluate"](sample,issuer=A)
        before = deepcopy(report)
        same([report["bounds"],len(report["trials"])],[main,8],scenario)
        restricted,table,missing = D["scenarios"](report["windows"],single_start=True)
        same([restricted,len(table),missing],[[[-1,10],[5,12]],4,0],scenario)
        same(report,before,"sensitivity must not alter observations")
        actual = "f" if scenario=="fGap" else "a"
        def permitted(trials):
            return {h["adopt"] for x in trials for h in x["hypotheses"] if h["key"][3]==actual}
        assert permitted(report["trials"])=={False,True} and permitted(table)=={False}
        if actual=="a":
            first = report["windows"][0]
            same([first["scan"],first["start_ms"],first["adopt"],first["on_time"]],
                 [scenario,1540000,None,False],scenario)
    print("five empty-arm cases, V1 and single-start sensitivities for gap, unscanned and fGap")


def check_missing_clocks():
    """收报、可调、截止、耗时和独立登记的截止逐项缺失。用同一批原始输入检验所有读口。"""
    R = runpy.run_path(str(K / "receipts.py"))
    T, editor = R["D"], R["R"]
    A, other = T["A"], editor["get"].__globals__
    delta = runpy.run_path(str(K / "10F.py"))["incremental"]
    catalog = editor["dat"]()
    clocks = ("receipt","free","deadline","travel")
    sources = "bcdefg"
    paths = ("open","unknown","blocked")
    original = {x["source"]:x for x in table("signals.csv")}
    goals = deepcopy(A["data"]["window_goals"])
    def ms(v):
        return int(v)*1000 if v else None
    class Masked(csv.DictReader):
        def __next__(self):
            item = super().__next__()
            if "travel" in item and item.get("source") in changed:
                item.update(changed[item["source"]])
            return item

    # 一组轮换覆盖每个窗的全部 32 种缺证组合、三种通行状态。该组原值均未超时。
    previous = delta(A,T["D"],"base",None)
    for step in range(97):
        no_arm = step==96
        case = "late" if no_arm else "base"
        changed, registry, expected = {}, deepcopy(goals), {}
        for pos,source in enumerate(sources):
            mask = 31 if no_arm else (step//3 + pos*5)%32
            path = "open" if no_arm else paths[(step+pos)%3]
            diff = {k:"" for bit,k in enumerate(clocks) if mask & (1<<bit)}
            changed[source] = dict(diff,path=path)
            if mask & 16:
                registry[source]["deadline_ms"] = None
            raw = dict(original[source],**diff)
            receipt,free,deadline,travel = (ms(raw[k]) for k in clocks)
            ready = None if mask & 3 else max(receipt,free)
            latest = None if mask & 12 else deadline-travel
            slack = None if mask & 15 else latest-ready
            arrival = ms(raw["arrival"])
            lag = None if arrival is None or deadline is None else arrival-deadline
            eligible = False if path=="blocked" else True if mask==0 and path=="open" else None
            reason = "BLOCKED" if eligible is False else "ELIGIBLE" if eligible else "PREFIX_GAP"
            expected[source] = dict(receipt_ms=receipt,free_ms=free,deadline_ms=deadline,
                travel_ms=travel,ready_ms=ready,latest_ms=latest,slack_ms=slack,
                eligible=eligible,reason=reason,start_ms=ms(raw["start"]),arrival_ms=arrival,
                on_time=None if lag is None else lag<=0,arrival_lag_ms=lag)
        with patch.object(csv,"DictReader",Masked),patch.dict(A["data"],window_goals=registry), \
                patch.dict(other["data"],window_goals=registry):
            live = delta(A,T["D"],case,None if no_arm else previous)
            src = T["build"](case)
            report = T["evaluate"](src,issuer=A)
            same(live["a"],src,("local rows",step))
            same(live["d"],report,("local effect",step))
            same(A["qualify"](case)["freeze"],src["freeze"],"qualification")
            same(A["compose"](case,src["rows"]),src,"reuse")
            previous = live
            for row in report["windows"]:
                key = row["source"]
                if key=="a":
                    continue
                truth = expected[key]
                same({k:row[k] for k in truth},truth,(key,step))
                if truth["eligible"] is not True:
                    same([row["adopt"],row["scan"]],[None,"na"],"outside denominator")
            admitted = {s for s,r in expected.items() if r["eligible"] is True}
            if not no_arm:
                admitted.add("a")
            same({k[3] for k in src["opportunities"]}==admitted,True,"independent cohort")
            def rate(hits,total):
                return [len(hits),len(total)] if total else None
            # 此组每个仍有资格的窗口都保留原始选择。b、c 同局，只能计一次出现。
            yes = admitted & set("bcde")
            known = admitted & set("abcdef")
            games = lambda keys:{original[k]["match"] for k in keys}
            same(report["adoption"],rate(yes,known),("adoption",step))
            same(report["appearance"],rate(games(yes),games(known)),("appearance",step))
            same(report["arrival"],rate(admitted & set("bdf"),admitted-{"e"}),("arrival",step))
            same(report["execution"],[5,5],"attempts survive uncertainty")
            if no_arm:
                same([report[k] for k in ("eligible","adoption","appearance","arrival","delta","bounds")],
                     [0,None,None,None,None,None],"all windows excluded or pending")

            q = T["fixtures"]["request"]
            detail = dict(q,snapshot=src["snapshot"],body=dict(q["body"],view="detail",
                          fingerprint=src["fingerprint"]))
            role = T["reader"](src,audit=True)
            response = R["effect"](detail,src,role,role,{})
            same([response["status"],response["code"]],[200,"PARTIAL"],("effect",step))
            same(response["data"],report,"independent audit read")
            entry = catalog["cases"]["late" if no_arm else "baseline"]
            answer = R["research"](entry["request"],catalog["grants"][entry["given"]],{})
            same([answer["status"],answer["code"]],[200,"PARTIAL"],("editor",step))
            projection = answer["data"]
            same(projection["score"],{k:report[k] for k in projection["score"]},"authorized rates")
            for row in projection["rows"]:
                if row["source"]=="a":
                    continue
                truth = expected[row["source"]]
                for k in ("eligible","reason","start_ms","arrival_ms","on_time","travel_ms","deadline_ms"):
                    same(row[k],truth[k],("editor",step,k))
                if truth["eligible"] is not True:
                    same(row["adopt"],"na","excluded from editor adoption")
    print("missing clocks: 576 cells plus empty cohort; qualification, reuse, F, D and research agree")


def check_invalid_times():
    """内部数值校验、资料方矛盾、客户端格式和失权，分别对外核验。"""
    I = runpy.run_path(str(K / "10A-index.py"))
    R = runpy.run_path(str(K / "receipts.py"))
    T, editor = R["D"], R["R"]
    src = T["build"]()
    ctx,ticket = I["issue"](),T["reader"](src)
    log = {}
    page = I["response"](I["first"],ctx,log)
    freeze = dict(I["first"],key="seal",op="freeze",snapshot=page["snapshot"],
                  body=dict(selection=page["data"]["selection"],purpose="discovery"))
    catalog = editor["dat"]()
    case = catalog["cases"]["baseline"]
    grant = catalog["grants"][case["given"]]
    def read(book,malformed=False):
        def q(req):
            return dict(req,body=None) if malformed else req
        return (I["response"](q(freeze),ctx,book),
                R["effect"](q(T["fixtures"]["request"]),src,ticket,ticket,book),
                R["research"](q(case["request"]),grant,book))
    baseline = read(log)
    same([ans["status"] for ans in baseline],[200]*3,"valid before fault")
    saved = deepcopy(log)
    def reject(batch,status,code):
        for ans in batch:
            same([ans[k] for k in ("status","code","data","snapshot")],
                 [status,code,None,None],"public cause")
    class Invalid(csv.DictReader):
        def __next__(self):
            row = super().__next__()
            if row.get("source")==key and "travel" in row:
                row[field] = value
            return row
    providers = (I["A"],T["A"],editor["get"].__globals__)
    faults = (("travel","0"),("travel","-1"),("deadline","0"),("deadline","0.0"),
              ("receipt",False),("free","NaN"))
    for key,(field,value) in product("bcdefg",faults):
        fresh = {}
        with patch.object(csv,"DictReader",Invalid):
            try:
                T["build"]()
            except ValueError as err:
                same(str(err),"INVALID","local validation")
            else:
                raise AssertionError(("invalid clock",key,field,value))
            for book in (fresh,log):
                reject(read(book),409,"CONFLICT")
            with patch.dict(providers[0]["wire"]["sessions"],s1=None), \
                    patch.dict(providers[1]["wire"]["sessions"],s1=None), \
                    patch.dict(providers[2]["wire"]["sessions"],s1=None):
                reject(read(log),403,"DENIED")
                reject(read(fresh,True),403,"DENIED")
        assert not fresh and log==saved
    reject(read({},True),422,"INVALID")
    same(read(log),baseline,"unmodified baseline restored")
    assert log==saved
    print("36 invalid times, 216 authorized conflicts, 216 denials, three malformed requests")


def check_endpoints(D):
    """只换一个窗口的原始结果或其已知行动。逐项核隔离后仍可用的事实。"""
    # 以整数游戏秒设置分列题，a 单取 09 的毫秒投影。每项独立开账。
    trials = [
        ("base","c",1555,None,"BEFORE_WINDOW"), ("base","c",1757,None,"BEFORE_START"),
        ("base","c",1758,None,True), ("base","c",1759,None,True),
        ("base","c",1800,None,True), ("base","c",1801,None,False),
        ("base","b",1748,None,False), ("base","b",1749,None,"AFTER_WINDOW"),
        ("goalYU","b",1750,None,"AFTER_WINDOW"), ("goalYN","b",1748,None,False),
        ("base","c",1803,1753,"START_OUTSIDE"), ("base","b",1600,1749,"START_OUTSIDE"),
        ("base","g",1512,None,"BEFORE_WINDOW"), ("base","g",1513,None,True),
        ("base","f",1539,None,"BEFORE_START"), ("base","f",1541,None,True),
        ("withdraw","a",1539,None,"BEFORE_START"), ("withdraw","a",1540,None,True),
        ("base","e",1511,None,True), ("partial","c",1754,None,True),
    ]
    for name,src,seconds,start,expected in trials:
        A = runpy.run_path(str(K/"10A.py"))
        def raw(file,*args):
            rows = A["raw"](file,*args)
            for r in rows:
                if r.get("source")==src:
                    if file=="10A-action.csv" and start is not None:
                        r["start"] = str(start)
                    if file=="10A-result.csv" and modified:
                        r["arrival"] = str(seconds)
            return rows
        def ask(auth,fact,part,seen):
            item = A["ask"](auth,fact,part,seen)
            if src=="a" and part=="result" and modified:
                item["arrived_ms"] = seconds*1000
            return item
        A["build"].__globals__.update(raw=raw,ask=ask)
        modified = False
        before = A["build"](name)
        modified = True
        a = A["build"](name)
        d = D["tabulate"](a["rows"],a["freeze"],a["choice_digest"])
        note = [name,src,seconds,start]
        for k in ("fingerprint","freeze","choice_digest"):
            same(a[k],before[k],note+[k])
        for old,r in zip(before["rows"],a["rows"],strict=True):
            if r["source"]!=src:
                same(r,old,note+["other task"])
                continue
            same([D["blind"](r),r["refs"]["result"]],[D["blind"](old),old["refs"]["result"]],note)
            same(A["get_row"](src,name),r,note+["point"])
            conflict = type(expected) is str
            endpoint = [None,None] if conflict else [seconds*1000,expected]
            reason = dict(reason=expected,raw_ms=seconds*1000) if conflict else None
            result = next(v for v in d["windows"] if v["source"]==src)
            for row in (r,result):
                same([row["arrival_ms"],row["on_time"]],endpoint,note)
                same(row["refs"].get("result_conflict"),reason,note)
            if conflict:
                same(result["arrival_lag_ms"],None,note)
        if (src,seconds)==("c",1555):
            same([d[k] for k in ("adoption","appearance","arrival","delta")],
                 [[4,6],[3,5],[3,5],[1,2]],"first window reused")
            same(d["counterexamples"]["timely_but_failed"],[],"invalid counterexample")
    print(len(trials),"task and clock boundary cases; qualification and choice seals preserved")


def registration_cases(T):
    """按哪一版回答教练。档案员和分析方各自查登记，确认前不把同样的观测标成新研究。"""
    service,analysis=T['A'],T['D']
    packet=T['build']()
    viewer=T['reader'](packet)
    request=T['fixtures']['request']
    def fetch():
        return T['trial_reply'](request,packet,viewer,viewer)
    answer=fetch()
    assert answer['status']==200
    report=analysis['evaluate'](packet,issuer=service)
    assert report['arrival']==[3,6] and report['delta']==[1,6]
    subject=next(r for r in packet['rows'] if r['source']=='d')
    assert subject['adopt'] is subject['on_time'] is True
    assert subject['arrival_ms']==subject['deadline_ms']==1560000
    # 反问若只将 d 的达标定义改为严格小于。未把这种试问当成 V1 观察或批准的新方法。
    assert Q(1,3)-Q(1,2)==-Q(1,6)
    revisions=({'rev':'V2'},{'tick_ms':2},{'inclusive':False},{'outcome':'first team arrival < D'})
    for book in (service['data']['protocol'],analysis['DESIGN']['protocol']):
        for revision in revisions:
            with patch.dict(book,revision):
                assert T['reader'](packet) is None
                result=fetch()
                assert result['status']==409 and result['data'] is result['snapshot'] is None
                assert T['trial_reply'](request,packet,viewer,viewer,False)['status']==410
                try:analysis['evaluate'](packet,issuer=service)
                except ValueError:pass
                else:raise AssertionError('the old study was presented as current')
            same(fetch(),answer,'registration restored')
    # 汇总计算后收到订正，不能交出本批。恢复原定义后再读。
    env=analysis['verified_report'].__globals__
    original=env['tabulate']
    for book in (service['data']['protocol'],analysis['DESIGN']['protocol']):
        used=[]
        def amend(*a,**kw):
            outcome=original(*a,**kw)
            used.append(outcome['delta'])
            book['inclusive']=False
            return outcome
        with patch.dict(book,{}),patch.dict(env,tabulate=amend):
            stopped=fetch()
            assert used and all(delta==[1,6] for delta in used)
            assert stopped['status']==409 and stopped['snapshot'] is stopped['data'] is None
        same(fetch(),answer,'registration restored after tabulation')
    print('A → D: two editions checked, eight changes at entry and two after tabulation, recovered')


def main():
    A = runpy.run_path(str(K / "10A.py"))
    build = A["build"]
    D = runpy.run_path(str(K / "10D.py"))
    I = runpy.run_path(str(K / "10A-index.py"))
    T = runpy.run_path(str(K / "10D-check.py"))
    evaluate = lambda packet:D["evaluate"](packet,issuer=A)
    base = build()
    check_sources(base)
    registration_cases(T)
    check_boundaries(A)
    check_scan(A, D)
    check_handoff(A)
    check_blind()
    check_stage_consistency()
    check_effect_order(base)
    check_v02(D)
    check_goals(A,D)
    check_unknown_grant(I,T,base)
    check_reissued(I)
    check_upstream()
    check_side_grants()
    check_copies()
    check_revisions()
    check_revision_races()
    check_registered_results()
    check_assignment()
    check_route_evidence()
    check_parent_sources()
    check_action_reuse()
    check_start_ownership()
    check_completion_evidence()
    check_completion_scope()
    check_missing_clocks()
    check_invalid_times()
    check_endpoints(D)
    cross_permissions()
    for name in EXPECT:
        a = build(name)
        wire = json.dumps(a, allow_nan=False)
        d = evaluate(a)
        same(a, json.loads(wire), name+" immutable")
        for row in a["rows"]:
            same(A["get_row"](row["source"],name),row,name+" single point")
        same(A["compose"](name,a["rows"]),a,name+" reassembly")
        check_case(name, a, d)
        check_messages(I,T,name,a,d)
    same(A["get_row"]("f","omit5"),None,"revoked membership")
    same(evaluate(build("whatif")),evaluate(base),"simulation affected observations")
    same(build(),base,"after replay")
    if build("late")["fingerprint"] == build("omit5")["fingerprint"]:
        raise ValueError("same rates concealed different members")
    print(len(EXPECT), "registered cases plus 10 local trials verified")


if __name__ == "__main__":
    main()
