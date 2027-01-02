"""009 r1 · T056/057. Reread the synthetic exercises with independent expected inputs."""
import csv
from itertools import product
from pathlib import Path
import hashlib
import json
import runpy

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2] / "outputs/design-pilot/kpx-01/12/0002/out/opportunities.csv"
P, R = "Run/T106@1", "ConditionalRule/R@1"
G, RULE = "Recording/G1@1", "Ruleset/F1-G1@1"
M = "Manifest/F1@1"
V = "FeatureValue/slack@1"
F = "FeatureDefinition/decision.slack_ms@1"
ASK = "Run/time@1"
OUT = "DimensionResult/time@1"
A, RAW = "Recording/answer@1", "Recording/raw-time@1"
BOTH = {P, V, ASK, OUT, A, RAW}
GRANT = "AccessGrant/F1@3"
SCAN = "Recording/exception-list@1"
SEL = dict(workspace="W",purpose="讲解时限",generation=3,build="G1",view="U",
           cut_ms=1512000,reveal=False,question="FG-01/A/1/S")


def wire(o):
    return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)


def sha(o):
    return hashlib.sha256(wire(o).encode()).hexdigest()


def expected():
    # Independent checklist for this projection, written consumer by consumer.
    # No import of 11A1.reverse and no reading the recorded 66 rows here.
    table = {
        A:[("answer.initial",OUT,"输出")],
        OUT:[("run",ASK,"过程"),("features",V,"过程")],
        RAW:[("grant",GRANT,"权限"),("read.slack",V,"过程")],
        V:[("producer",P,"过程"),("subject","Option/outer@1"),("definition",F),
           ("method","Method/T106@1")],
        "Option/outer@1":[("opportunity","Opportunity/FG01A@1")],
        "Opportunity/FG01A@1":[("context","DecisionContext/FG01A@1")],
        "DecisionContext/FG01A@1":[("facts","FactRevision/FG01@1")],
        P:[("definition",F),("grant",GRANT,"权限"),("duration.check",G),
           ("duration.rules",RULE),("prefix","DecisionContext/FG01A@1")],
        R:[("signals",F)],
        RULE:[("source",G)],
        ASK:[("k3.margin",V,"过程"),("grant",GRANT,"权限"),("condition",R),
             ("definitions",M),("condition.at","Relation/at03@1"),
             ("node","Category/X03.a@1"),("bound-ports","Recording/catalog1@1"),
             ("veto",SCAN,"负查询")],
        "Recording/catalog1@1":[("condition.at","Relation/at07@1"),
                                ("condition.at","Relation/at03@1")]
    }
    for node in ("03","07"):
        at = f"Relation/at{node}@1"
        table[at] = [("subject",R)]
        table[f"Recording/browse{node}@1"] = [("display",at),("grant",GRANT,"权限")]
    table["Recording/browse07@1"].append(("display","Recording/ui07@1"))
    for i,address in enumerate(("P03.2","P04.1","P02.3"),1):
        table[ASK].append((f"supply.X03.a.{i}",f"Category/{address}@1"))
    for k,i,locator in (("goal",1,"E06.a"),("received",1,"E06.d/receipt"),
                        ("route",2,"E06.b"),("released",3,"E06.c")):
        e = f"Evidence/{k}@1"
        table[ASK].append((f"supply.X03.a.{i}",e))
        table[P].append(("input."+k,e))
        table[e] = [(locator,"Recording/prefix@1")]
    result = []
    for consumer,reads in table.items():
        for port,source,*role in reads:
            q = SEL | (dict(predicate="例外",claim=R) if source==SCAN else {})
            result.append(dict(consumer=consumer,port=port,input=source,selector=q,
                               role=role[0] if role else "原始",hits=int(source!=SCAN)))
    return result


def recognized(rows):
    # Exercise uses immutable in-scope aliases at fixed revisions.
    baseline = expected()
    return len(baseline)==51 and sorted(map(wire,baseline))==sorted(map(wire,rows))


def users(records, key):
    found = {key}
    while True:
        add = {r["consumer"] for r in records if r["input"] in found}-found
        if not add:
            return found-{key}
        found.update(add)


def read_checks():
    base = json.loads((HERE/"11A1.json").read_text(encoding="utf-8"))["runtime"]["edges"]
    rows = []
    for entry in base:
        body = {k:v for k,v in entry.items() if k!="fingerprint"}
        assert sha(body)==entry["fingerprint"]
        rows.append(body)
    assert recognized(rows)
    # Explicit independent recipients. Direct edge loss can hide behind another read.
    assert users(rows,R).isdisjoint({P,V,RAW})
    assert users(rows,RULE)==BOTH and users(rows,G)==BOTH|{RULE}
    broken = [x for x in rows if (x["consumer"],x["input"])!=(P,RULE)]
    assert users(broken,G)==users(rows,G)
    assert users(rows,RULE)-users(broken,RULE)==BOTH
    assert not recognized(broken)
    # Removing one authorization read is invisible to *all* endpoint closures.
    absent = [e for e in rows if (e["consumer"],e["input"])!=(ASK,GRANT)]
    nodes = {e[f] for e in rows for f in ("consumer","input")}
    assert len(absent)==50 and not recognized(absent)
    assert all(users(absent,n)==users(rows,n) for n in nodes)
    for i in range(len(rows)):
        assert not recognized(rows[:i]+rows[i+1:])
    assert not recognized(rows+rows[:1])
    # A second fixture where T106 and time depend on the same manifest containing R.
    shared = rows+[dict(consumer=P,input=M,port="definitions",role="原始",selector=SEL,hits=1),
                   dict(consumer=M,input=R,port="knowledge",role="原始",selector=SEL,hits=1)]
    assert users(shared,R)-users(rows,R)=={M,P,V,RAW}
    assert users(shared,G)==BOTH|{RULE}
    assert users(shared,RULE)==BOTH
    # Isolate the effect of actually using the shared manifest.
    listed = rows+shared[-1:]
    assert users(shared,R)-users(listed,R)=={P,V,RAW}
    # Changing one query under an identical pair of endpoints must alter its signature.
    blank, = [e for e in rows if e["input"]==SCAN]
    def stamp(query):
        return sha(dict(read=query, version="11A1/read/2", reader="Account/auditor@1",
                        grant="AccessGrant/audit@1", generation=2, action="核查",
                        at="2026-12-20T00:00:01Z",
                        snapshot="W/catalog1/g1", manifest=M))
    q = blank["selector"]
    altered = [blank|dict(port="other"), blank|dict(input="Recording/exception-list@2"),
               blank|dict(hits=1), blank|dict(role="原始"),
               *(blank|dict(selector=q|{k:v}) for k,v in [
                   ("cut_ms",1511999),("generation",4),("purpose","研究"),("view","B"),
                   ("predicate","支持"),("reveal",True),("build","G2")])]
    for other in altered:
        assert stamp(other)!=stamp(blank) and not recognized(
            [other if e==blank else e for e in rows])
    return dict(inputs=len(rows), altered=len(altered), missed=sorted(BOTH),same_reach=len(nodes),
                shared=sorted(users(shared,R)-users(listed,R)))


ONE = "Principle/oneLate@1"
ALL = "Principle/allLate@1"
POS = "Principle/alwaysOnTime@1"
WORDS = {
    ONE:("合格窗及时外路实启中至少一窗未按期抵达",True,False),
    ALL:("合格窗及时外路实启均未按期抵达",False,True),
    POS:("合格窗及时外路实启均能按期抵达",False,False)
}


def expected_wire(ref):
    claim,outer,inner = WORDS[ref]
    return "K4Q/1 "+wire(dict(domain="R-FERRY/V1/G1",eligibility="eligibleAndTimelyOuter",
                           endpoint="onTime",exceptions=[],outerNot=outer,innerNot=inner,source=claim))


def finite():
    with ORIGINAL.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==7 and all((r["study"],r["build"])==("R-FERRY","G1") for r in rows)
    values = {r["match"]+"/"+r["opportunity"]:
              None if r["arrive_rel_s"]=="" else int(r["arrive_rel_s"])<=0
              for r in rows if r["adopt"]=="yes" and int(r["ready_rel_s"])+int(r["outer_s"])<=0}
    assert values=={"FG-02/A":True,"FG-02/B":False,"FG-03/A":True,"FG-04/A":None}
    return values


def identity(ref,limits):
    """Compare with a separately approved three-sentence register, never infer from id."""
    if (type(limits) is not list or ref not in WORDS
        or limits!=["G1练习，未经留出",expected_wire(ref)]):
        raise ValueError("unbound or changed finite exercise")
    item = json.loads(expected_wire(ref)[len("K4Q/1 "):])
    del item["source"]
    return wire(item)


def verdict(rows):
    # Independent check by completing each unknown endpoint both ways.
    if (type(rows) is not dict or set(rows)!={"FG-02/A","FG-02/B","FG-03/A","FG-04/A"}
        or not all(v is None or type(v) is bool for v in rows.values())):
        raise ValueError("invalid fixed four-window input")
    worlds = []
    for w in product(*[(True,False) if x is None else (x,) for x in rows.values()]):
        worlds.append((False in w, True not in w, False not in w))
    def label(column):
        return "支持" if all(column) else "反驳" if not any(column) else "待定"
    return [label(s) for s in zip(*worlds)]


def authorized(row,*,now,epoch,claims,subject="editor",purpose="四窗复核",limits=None):
    # Trusted exercise snapshots only. Caller cannot supply claims, roster or material.
    if (type(now) is not int or not 0<=now<10 or subject!="editor" or purpose!="四窗复核"
        or type(epoch) is not int or type(claims) is not int or epoch!=claims or claims<=0):
        return {"state":"UNAVAILABLE"}
    if limits is not None and (type(limits) is not dict or set(limits)!=set(WORDS)):
        raise ValueError("invalid three-claim register")
    keys = [identity(ref,["G1练习，未经留出",expected_wire(ref)] if limits is None else limits[ref])
            for ref in WORDS]
    assert len(set(keys))==3
    return {"state":"OK","verdict":verdict(row),
            "basis":sha([keys,row,claims,subject,purpose,"four/V1"])}


def quantifiers():
    values = finite()
    tests = {"原四窗":({},["支持","反驳","反驳"]),
             "撤 B 到场":({"FG-02/B":None},["待定","反驳","待定"]),
             "撤两处已证按期":({"FG-02/A":None,"FG-03/A":None},["支持","待定","反驳"]),
             "到场均无证":({k:None for k in values},["待定"]*3),
             "另证 B、04 含等按期":({"FG-02/B":True,"FG-04/A":True},["反驳","反驳","支持"])}
    results = {}
    for title,(diff,expect) in tests.items():
        actual = authorized(values|diff,now=1,epoch=6,claims=6)
        assert actual["verdict"]==expect
        results[title]=actual["verdict"]
    stop = {"state":"UNAVAILABLE"}
    a = authorized(values,now=1,epoch=6,claims=6)
    assert authorized(values,now=2,epoch=6,claims=0)==stop
    assert authorized(values,now=3,epoch=6,claims=7)==stop
    assert authorized(values,now=4,epoch=7,claims=7,purpose="推荐")==stop
    assert authorized(values,now=10,epoch=7,claims=7)==stop
    assert authorized({},now=5,epoch=7,claims=7,subject="other",limits={})==stop
    for bad in ({}, {ONE:[]}, [], {"unknown":[]}, dict.fromkeys(WORDS)):
        try:
            authorized(values,now=5,epoch=7,claims=7,limits=bad)
        except ValueError:
            continue
        raise AssertionError("accepted malformed register")
    b = authorized(values,now=5,epoch=7,claims=7)
    assert a["basis"]!=b["basis"] and a["verdict"]==b["verdict"]
    for ref in WORDS:
        good = expected_wire(ref)
        for bad in ([],["未绑定"],[good,good],[good.replace("K4Q/1","K4Q/2")],
                    [good.replace('"outerNot":','"outerNot":1,"outerNot":')],
                    [good.replace('"innerNot":false','"innerNot":0').replace('"innerNot":true','"innerNot":1')],
                    [expected_wire(ONE if ref!=ONE else ALL)]):
            try:
                identity(ref,["G1练习，未经留出"]+bad)
            except ValueError:
                continue
            raise AssertionError((ref,bad))
    return results


def handoff():
    # Compare independent truth-table completions with actual A2 cards.
    peer = runpy.run_path(str(HERE/"11A2.py"))
    cards = peer["k4_cards"]()
    roster = finite()
    assert set(cards)==set(WORDS)
    for ref,c in cards.items():
        limits = c["attrs"]["limits"]
        assert identity(ref,limits)
        assert peer["k4_binding"](c)==json.loads(expected_wire(ref)[len("K4Q/1 "):])
    states = 0
    for truth in product((True,False,None),repeat=4):
        sample = dict(zip(roster,truth))
        expect = verdict(sample)
        readings = [(k,True,v) for k,v in sample.items()]
        for i,ref in enumerate(WORDS):
            got = peer["k4_judge"](cards[ref],readings,closed=True,authorized=True)
            assert got["verdict"]==expect[i], (ref,readings,got)
            cases = {True:["限制","反驳","支持"], False:["支持","支持","反驳"], None:["待定"]*3}
            assert got["roles"]=={k:cases[t][i] for k,t in sample.items()}
            states += 1
    # A complete positive finite slice cannot close another domain.
    closed = [(k,True,True) for k in roster]
    assert [peer["k4_judge"](cards[r],closed,closed=False)["verdict"] for r in WORDS]==[
        "待定","反驳","待定"]
    # Two independently authorized open-domain snapshots. Eligibility removed
    # without claiming the window itself was disproved or hiding the roster.
    for fourth,expected_labels in [(True,["支持","反驳","反驳"]),(None,["待定","反驳","待定"])]:
        test = [("FG-02/A",True,True), ("FG-02/B",None,False),
                ("FG-03/A",True,True), ("FG-04/A",fourth,False)]
        now = [peer["k4_judge"](cards[r],test,closed=False,authorized=True) for r in WORDS]
        assert [v["verdict"] for v in now]==expected_labels
        assert all(not v["complete"] and v["roles"]["FG-02/B"]=="待定" for v in now)
    return states


def retry_checks():
    """A hand-run ledger for opaque, already verified envelopes in one exercise."""
    peer = runpy.run_path(str(HERE/"11A2.py"))
    judge, card = peer["k4_judge"], peer["k4_cards"]()[ONE]
    roster = finite()
    receipt = [(k,True,v,"source:"+k) for k,v in roster.items()]
    assignment = dict(space="W",actor="editor",role="审阅",purpose="四窗复核",action="交回",
                      subject="R-FERRY/V1/G1",card=ONE,endpoint="onTime",
                      sample="SampleSet/seven@1",clip="four",closed=True,edition=1,
                      stream="authorized-reader/demo",batch="V1/drill1",watermark=1,
                      grant="AccessGrant/reader@1",epoch=6)
    requests, history = {}, {}
    stop, stale = {"state":"UNAVAILABLE"},{"state":"STALE"}

    def accept(envelope,key,rows,*,now=1):
        # All checks below are illustrative equalities, no identity service.
        if (type(now) is not int or not 0<=now<10 or type(envelope) is not dict
            or any(wire(envelope.get(k))!=wire(assignment[k]) for k in (
                "space","actor","role","purpose","action","grant","epoch"))):
            return stop
        if wire(envelope)!=wire(assignment):
            return stale
        if type(key) is not str or not key or type(rows) is not list:
            raise ValueError("request")
        atoms = set()
        for row in rows:
            if (type(row) not in (tuple,list) or len(row)!=4 or type(row[0]) is not str
                or row[0] not in roster or type(row[3]) is not str or not row[3]
                or any(x is not None and type(x) is not bool and x!="冲突" for x in row[1:3])):
                raise ValueError("complete reading")
            atoms.add(wire(row))
        business = tuple(envelope[k] for k in ("space","actor","purpose","action"))+(key,)
        body = wire([envelope,sorted(atoms)])
        if business in requests and requests[business]!=body:
            return {"state":"KEY_CONFLICT"}
        # Exercise assumes each admitted batch finishes atomically.
        requests[business] = body
        ledger = history.setdefault(wire(envelope),{})
        for text in atoms:
            w,q,t,source = json.loads(text)
            ledger.setdefault(w,set()).add((q,t,source))
        # The A2 projection omits source; validate full bodies before discarding metadata.
        clean = [(w,q,t) for w,bodies in sorted(ledger.items()) if len(bodies)==1
                 for q,t,_ in bodies]
        conflicts = [w for w,bodies in ledger.items() if len(bodies)>1]
        assessed = judge(card,clean,closed=envelope["closed"],authorized=True)
        if conflicts:
            assessed.update(verdict="冲突",complete=False)
            assessed["roles"].update({w:"待定" for w in conflicts})
        return assessed

    a = dict(assignment)
    v = accept(a,"r1",receipt)
    assert v["verdict"]=="支持"
    assert accept(a,"r1",receipt[::-1]+receipt[:2])==v
    assert accept(a,"r1",[],now=10)==stop
    for k in ("actor","space","role","purpose","action","grant","epoch"):
        assert accept(a|{k:"other"},"r1",None)==stop
    for k in ("edition","watermark","batch","sample","closed","subject","endpoint","card"):
        assert accept(a|{k:"wrong"},"r1",None)==stale
    other = receipt[:-1]+[(*receipt[-1][:3],"different-proof")]
    assert accept(a,"r1",other)=={"state":"KEY_CONFLICT"}
    assert accept(a,"r2",other)["verdict"]=="冲突"
    assert accept(a,"r1",receipt)["verdict"]=="冲突"  # no stale cached answer
    assert accept(a,"r3",receipt)["roles"]["FG-04/A"]=="待定"
    assignment.update(edition=2,watermark=2,batch="V1/drill2")
    b = dict(assignment)
    assert accept(a,"r1",receipt)==stale
    assert accept(b,"r1",receipt)=={"state":"KEY_CONFLICT"}
    assert accept(b,"r4",receipt)==v
    assignment.update(edition=3,watermark=3,batch="V1/drill3",epoch=7,grant="AccessGrant/reader7@1")
    assert accept(b,"r4",receipt)==stop
    assert accept(assignment,"r5",receipt)==v
    return dict(accepted=len(requests),snapshots=len(history))

def row_checks():
    # Independent complete-row oracle before any filtering. The outer loop
    # fixes one roster entry; the other three remain attested observations.
    peer = runpy.run_path(str(HERE/"11A2.py"))
    cards, judge = peer["k4_cards"](), peer["k4_judge"]
    src = [(k,True,v) for k,v in finite().items()]
    states = list(product((True,False,None,"冲突"),repeat=2))
    same = different = 0
    for c,closed,i in product(cards.values(),(True,False),range(4)):
        key = src[i][0]
        others = src[:i]+src[i+1:]
        base = judge(c,others,closed=closed,authorized=True)
        for left,right in product(states,repeat=2):
            pair = [(key,*left),(key,*right)]
            got = judge(c,others+pair,closed=closed,authorized=True)
            assert got==judge(c,(others+pair)[::-1],closed=closed,authorized=True)
            assert judge(c,others+pair,closed=closed,authorized=False)=={"state":"UNAVAILABLE"}
            if left!=right:
                assert got["verdict"]=="冲突" and not got["complete"]
                assert got["roles"]==base["roles"]|{key:"待定"}
                different += 1
            else:
                assert got==judge(c,others+pair[:1],closed=closed,authorized=True)
                eligible,t = left
                if eligible is None or eligible is False:
                    assert got["roles"][key]==("待定" if eligible is None else "不可比")
                    assert got["verdict"]==base["verdict"]
                elif eligible=="冲突" or t=="冲突":
                    assert got["verdict"]=="冲突"
                same += 1
    assert (same,different)==(384,5760)
    return dict(same=same,different=different)

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("保留断言，使用 Python 3.12 -IBS")
    print(read_checks())
    print(quantifiers())
    print("A2 闭域结论与逐窗角色对照",handoff())
    print("重试与跨请求冲突",retry_checks())
    print("完整判读去重与异体",row_checks())
