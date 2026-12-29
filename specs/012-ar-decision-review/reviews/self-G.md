# 16G 作者自查 · 012 r3 · T014、T015

[教学方案](../training.md)和[契约](../contracts/training.json)的合成验算。对照 F41、A4、F42、F43、A5 及 16G。这里只签作者检查。

## 制作前判据

先从 [T003](../proof/preflight.md) 逐项重建获准前缀，检查实际源确有差别。另写裁决算例，对照契约中的预期，不能用预期生成输入。故意放行一次丢回执揭晓和一条错误命名，须能定位首差。

|组|固定输入与单项扰动|必须看到，或立即退回|
|---|---|---|
|G01|固定席位改未来首令、未见前史、另一题结果与全图。再改可见条件|前缀和答前提示相等。T1 只有匿名作业点，T2 无地图、库存或派人结论。改换线用时须改变时间条件，Y.left 撤失视题|
|G02|开题重连、跨账号映射、先看同源、提示、历史不全、外泄|重连同次，无重复独答。先看 T2 再开 T1 只可复习。提示记辅助，泄露题解不得继续独立计分|
|G03|已提交丢确认、明确未受理、同键改文、异键并发、双房换人、超时不交与明确弃答|未确认无讲评，确认后同题次锁答恰一份。未交无 N30，弃答有 N30。现实截止等时拒新答，已锁可依法查原回执|
|G04|揭晓三条件各撤一个，伪造题次、曝光未记，分房未齐或主持无权|不签新域。全齐后仅该题、该轮、该范围，不能由收到锁答自动进入|
|G05|切题、回退、分支撤销、失联、换版与迟到交付|撤受影响项，旧请求不改新页。撤代 7 不伤代 8。回题清后效、保留曝光，失权不画旧帧|
|G06|改答、旧稿竞争、撤回、无独立依据、同局重做、异局争议、误信与未交|原答不变，批注按 B10，旧稿不可覆盖。合成与同局不进迁移，证据不足不认实操。独立完成 12 人需 11、30 人需 28|

## 退回后追加判据

G07 固定同一学习者、题版、轮、题次、操作键、理由、证据、下一步和信心，单变 YV 三种判断。相同选择应只回原卷，任何两个不同选择均冲突，首答不改。再对 T1、T2、F 的所有获准选项做同样检查，另验改格、改线、自拟文字。跨题码、无权作答、漏码、标签代替码和非法回退必须拒绝。

G08 在同一绑定逐项替换布尔、整数、浮点、空键、漏项和过期值。尤其检查绑定双方同时为空或同一旧值，任一异常均不交后验。普通过时包不得清新域，受控域不确知、撤当前代或到期立即清场。重新核权并签新域后再验证原响应不能复活。

G09 核一张旧回执能否继续使用。改题设、行、轨、证据内容、身份或授权即拒，合法的显式冻结点与省略游标应等价。只改未开放尾部不改变冻结身份。单独检查题面与可选文本字段的类型，缺证不调用讲评。

## 复跑

从项目根运行。只在核卷端执行，保持断言开启。先重建共用输入，最后核本页，真实业务不依赖这些脚本。

```sh
python3 -B - <<'PY'
from pathlib import Path
groot=Path("specs/012-ar-decision-review")
for item in ("proof/preflight.md","reviews/self-G.md"):
    source=(groot/item).read_text().split(chr(96)*3+"python\n",1)[1].split("\n"+chr(96)*3,1)[0]
    exec(compile(source,item,"exec"))
PY
```

```python
import csv, itertools
from fractions import Fraction
from datetime import timezone
assert __debug__
def numG(v): return type(v) is int and 0<=v<2**53
def keyG(v): return type(v) is str and bool(v.strip())
def exactG(x,y):
    if type(x) is not type(y): return False
    if type(x) is dict: return all(keyG(f) for f in x) and x.keys()==y.keys() and all(exactG(x[f],y[f]) for f in x)
    if type(x) in (tuple,list): return len(x)==len(y) and all(exactG(a,b) for a,b in zip(x,y))
    return x==y
def readG(f):
    return json.loads((groot/"contracts"/(f+".json")).read_text())
A,B,C,D,V,E,F,G=map(readG,("decisions","overlays","opportunities","options","evaluation","branches","commentary","training"))
for k,d in zip(("A","B","C","options","evaluation","E","F","fixtures"),(A,B,C,D,V,E,F,pack)):
    assert G["uses"][k]==d.get("schema",d.get("edition"))
assert numG(D["revision"]) and exactG(D["revision"],G["uses"]["optionsRevision"])
assert F["uses"]["G"]==E["uses"]["G"]==G["schema"]
traceG=list(csv.DictReader((groot/"trace.csv").open()))
for k,name in (("专题","16G"),("设计交付","training.md"),("设计交付","contracts/training.json"),("结论入口","reviews/self-G.md")):
    assert {v["条目"] for v in traceG if name in v[k].split("|")}=={"16G","F41","A4","F42","F43","A5"}
# G01 以宿主的实际许可行和同组投影验证出题、字段及首次增量。
P=G["projections"]
gateKeys=G["binding"]["reviewRequires"]
assert gateKeys==F["gates"]["both"]==E["bench"]["E07"]["withdraw"][:4]
assert set(gateKeys)<=set(G["records"]["gate"]) & set(E["records"]["session"])
def rowsG(a): return {k:v for _,k,v in view(a)}
def prefixG(a):
    q=P[a["key"]]
    return (a["input"]["through"],q.get("title"),rowsG(a),q.get("jobLabel"),q.get("options"),q.get("hints"))
pairs=0
for v in pack["sealed"]["sameBefore"]:
    a=cases[v]
    if a["key"] in P:
        orig=base[a["key"]]
        assert not exactG(orig["rows"],a["rows"]) and exactG(prefixG(a),prefixG(orig))
        pairs+=1
assert prefixG(cases["T.switch"])!=prefixG(base["T2"])
assert not rowsG(cases["Y.left"])
for k,q in P.items():
    c=next(c for c in C["handoff"] if c["input"]==k)
    assert c["kind"]==q["kind"] and validPoint(q["at"]) and exactG(c["cut"],q["at"]) and exactG(q["at"],base[k]["input"]["through"])
    assert c["signals"]==q["signals"] and set(c["signals"])==set(rowsG(base[k]))
    if k in ("T1","T2"):
        e=E["bench"]["E01" if k=="T1" else "E02"]
        f=F["gates"][k]
        assert set(q["signals"])==set(f["prefix"])==set(e["rootRows"])==set(D["bench"][k]["read"])
        assert q["review"]==f["review"]==e["review"]
        assert q["after"]==f["later"]==e["comparison"]
        assert len(q["hints"])==2 and not any(x in str(prefixG(base[k])) for x in ["t.order","t.seen","t.hidden","95 分"])
        for card in F["cards"].values():
            if card["base"]==k:
                granted=q["signals"]+(q["after"] if card["domain"]=="review" else [])
                assert set(card["refs"]+card.get("contextRefs",[]))<=set(granted)
assert not set(P["T1"]["signals"]) & set(P["T2"]["signals"])
assert P["T1"]["jobLabel"]=="作业点" and all(t not in str(prefixG(base["T1"])) for t in ("主金","替代点","t.leave"))
assert "site" not in P["T2"]["options"] and "t.grid" not in rowsG(base["T2"])
badLabel=list(prefixG(base["T1"]))
badLabel[3]="主金"
assert next(i for i,(x,y) in enumerate(zip(prefixG(base["T1"]),badLabel)) if x!=y)==3
print("G01",pairs,"pairs, label[3]",badLabel[3],"->",P["T1"]["jobLabel"])
# G02 复用同轮，阻断同源并发。独答资格与读取许可分开。
def qualifyG(contact,source="T1",known=True,current=True):
    if current is not True: return "blocked"
    if known is not True: return "unknown"
    if contact==("open",source): return "resume"
    if contact and contact[0]=="open": return "blocked"
    return "seen" if contact else "eligible"
assert [qualifyG(c) for c in (None,("open","T1"),("open","T2"),("study","T2"),("coach","alias"))]==["eligible","resume","blocked","seen","seen"]
assert qualifyG(None,known=False)=="unknown" and qualifyG(("open","T1"),current=False)=="blocked"
def hintG(prior,ask,allow=True,locked=False):
    if allow is not True or locked is not False or not numG(prior) or not numG(ask): return prior,False
    if prior>2 or ask not in (1,2) or ask>prior+1: return prior,False
    return max(prior,ask),True
assert hintG(0,2)==hintG(0,1,False)==hintG(0,1,locked=True)==(0,False)
assert [hintG(i,j) for i,j in ((0,1),(1,1),(1,2))]==[(1,True),(1,True),(2,True)]
# G03 独立串行裁决、稳定摘要、重试及另键竞态。业务时钟与游戏毫秒独立。
g=G["bench"]
def utcG(k):
    return datetime.fromisoformat(g["round"][k]).astimezone(timezone.utc)
startG=utcG("opens")
dueG=int((utcG("due")-startG).total_seconds()*1000)
endG=int((utcG("grantEnd")-startG).total_seconds()*1000)
def canonicalG(name):
    record={**g["freeze"],**g["answers"][name]}
    for field in ("opens","due"):
        record[field]=utcG(field).isoformat(timespec="milliseconds")
    assert set(record)==set(G["binding"]["digest"])
    return record
def hashG(rec):
    return hashlib.sha256(json.dumps(rec,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
a1=canonicalG("build")
digest=hashG(a1)
lockG=g["lockedExample"]
assert set(lockG)==set(G["records"]["receipt"])
assert lockG["digest"]==digest and exactG(lockG["elapsed_ms"],8000)
assert (datetime.fromisoformat(lockG["submitted"])-startG).total_seconds()==18
assert lockG["revealed"] is False and lockG["locked"] is True
assert all(lockG[k]==a1[k] for k in ("attempt_key","learner","round","exercise"))
assert a1["principal"]==base["T1"]["input"]["identity"] and a1["exercise"]==base["T1"]["input"]["question"]
assert all(hashG({**a1,k:None})!=digest for k in a1)
assert hashG({**a1,"confidencePct":90})!=digest
# G07 单项盲题，不借用原选坐标或旧题答案。统一字段来自合成测试，F 另授作答。
assert exactG(G["revision"],2)
codesG=set(G["types"]["Choice"].split("|"))
yv=G["bench"]["choiceProbe"]["YV"]
assert P["YV"]["labels"]==["仍在原地","已离开","当前未知"]
assert P["YV"]["options"]==["stillHere","hasLeft","unknown"]
def probeG(k,code):
    src=base[k]["input"]
    if k=="YV":
        rec={**a1,**{f:yv[f] for f in ("learner","attempt_key","round","freeze","confidencePct")}}
        rec["response"]=dict(yv["responseBase"],choice=code)
    else:
        rec=dict(a1,learner="L"+k,attempt_key="a"+k,round="R"+k,freeze="N17-"+k+"@1")
        rec["response"]=dict(goal="核对题设",choice=code,signals=P[k]["signals"],reason="按题给信号判断",
                             action="复查",check="核对时限",exit="不确定时保留")
        if k=="F":
            for field in ("opens","due"):
                rec[field]=datetime.fromisoformat(src["valid"][field=="due"]).astimezone(timezone.utc).isoformat(timespec="milliseconds")
        if code=="site": rec["response"].update(cell=[4,2],path=[[1,3],[2,3],[3,3],[4,3],[4,2]])
        if code=="other": rec["response"]["otherText"]="另查人员"
        if code in ("insufficient","abstain"): rec["response"].update(gap="缺证",fallback="保留")
    return dict(rec,space=src["space"],principal=src["identity"],exercise=src["question"])
# G09 单独保管冻结凭据。只绑定题面与实际获准行，不读未开放尾部、coverage 或核卷答案。
def frozenInputG(k,a):
    if not keyG(k) or k not in P or type(a) is not dict or a.get("key")!=k or a.get("frozen") is not True or "issued" in a: return None
    try:
        t=deepcopy(a["input"])
        cursor=t.pop("at",t["through"])
        if not validPoint(cursor) or not exactG(cursor,t["through"]) or not exactG(t,a["bound"]): return None
        if not exactG(a["source"]["material"],a["material"]): return None
        if not exactG(a["current"],dict(grant=t["grant"],facts=a["material"]["facts"])): return None
        offered={f:v for f,v in P[k].items() if f not in ("review","after","lesson","derive")}
        if not exactG(cursor,offered["at"]): return None
        context=view(a)
        if not context or {n for _,n,_ in context}!=set(offered["signals"]): return None
        evidence={}
        for local,n,data in context:
            r=a["rows"][n]
            if not exactG(r,a["source"]["rows"][n]) or type(data) is not dict or not data: return None
            if not validPoint(r["at"]) or not validPoint(local) or not keyG(r["track"]): return None
            if r["track"] not in t["tracks"] or t["observer"] not in r["audience"]: return None
            if not exactG(r["data"],data): return None
            evidence[n]=dict(row=r,local=local,error=[a["error"][n]] if n in a["error"] else [])
        return deepcopy(dict(input=t,material=a["material"],at=cursor,prompt=offered,evidence=evidence))
    except (AttributeError,KeyError,IndexError,TypeError,ValueError):
        return None
# 从原件重建，持有方保存副本。后续即使调用方改了请求和本地授权镜像，也不能刷新此副本。
sealedInputsG={k:frozenInputG(k,load(k)) for k in P}
def matchesG(k):
    return keyG(k) and k in sealedInputsG and sealedInputsG[k] is not None and exactG(frozenInputG(k,base.get(k)),sealedInputsG[k])
# 下列四个摘要仅锁定合成输入。题版或冻结依据合法更新需另开题次，不补换旧回执。
digestsG={"T1":"54251ee4730b1e44a926f8c9a0e3082f259c24363f7113759c8efcb97d17533e",
          "T2":"f220bbaea68dc4153646357a133d7e24486bdf73dbd2b4e182e1c36fffc8543b",
          "YV":"f50560bcd7345f165bdc30f7a3f347eafc9d229a88a6ed4037544c2284124385",
          "F":"5d777555af8f6c37b9d98f6cbc6c5ac79989e49a66e1788ff0142416ec04d986"}
assert {k:hashG(v) for k,v in sealedInputsG.items()}==digestsG
assert all(matchesG(k) for k in P)
def validG(k,rec,answerGranted=True):
    if answerGranted is not True or not matchesG(k) or type(rec) is not dict or set(rec)!=set(G["binding"]["digest"]): return False
    if any(not keyG(rec[n]) for n in ("space","principal","learner","attempt_key","round","exercise","freeze","opens","due")): return False
    if rec["action"]!="submit" or not numG(rec["expected"]) or not numG(rec["confidencePct"]) or rec["confidencePct"]>100: return False
    if rec["space"]!=base[k]["input"]["space"] or rec["principal"]!=base[k]["input"]["identity"]: return False
    r=rec["response"]
    if type(r) is not dict or set(r)-set(G["records"]["response"]): return False
    if not all(keyG(r.get(n)) for n in ("goal","reason","action","check","exit")): return False
    if type(r.get("signals")) is not list or not r["signals"] or not all(keyG(n) and n in P[k]["signals"] for n in r["signals"]): return False
    c=r.get("choice")
    if not keyG(c) or c not in P[k]["options"]: return False
    for field in ("gap","fallback"):
        if (field in r or c in ("insufficient","abstain")) and not keyG(r.get(field)): return False
    if c=="site":
        size=sealedInputsG[k]["evidence"]["t.grid"]["row"]["data"]["size"]
        if not validPoint(size): return False
        def cellG(x): return validPoint(x) and all(i<j for i,j in zip(x,size))
        if not cellG(r.get("cell")) or type(r.get("path",[])) is not list or not all(map(cellG,r.get("path",[]))): return False
    return (rec["exercise"]==base[k]["input"]["question"]
            and (keyG(r.get("otherText")) if c=="other" else "otherText" not in r)
            and (("cell" in r) if c=="site" else "cell" not in r and "path" not in r))
def retryG(k,store,operation,rec):
    if not keyG(operation) or not validG(k,rec): return "rejected"
    key=(rec["space"],rec["principal"],rec["action"],operation)
    if key in store: return "same" if store[key]==hashG(rec) else "conflict"
    store[key]=hashG(rec)
    return "accepted"
assert hashG(probeG("YV","other"))=="b44441f9070c3fb8199b3e7d3ae698855b70cf8bd39b21fc479bcaed270d3add"
assert P["F"]["requiresAnswerGrant"] and not validG("F",probeG("F","byDue"),False)
sameG=conflictG=0
for k,q in P.items():
    codes=q["options"]
    assert len(set(q["labels"]))==len(q["labels"])==len(set(codes))==len(codes)
    assert set(codes)<=codesG
    op=yv["operationKey"] if k=="YV" else "k"+k
    for c in codes:
        rec=probeG(k,c)
        store={}
        assert retryG(k,store,op,rec)=="accepted"
        before=deepcopy(store)
        assert retryG(k,store,op,rec)=="same"
        sameG+=1
        for c2 in codes:
            if c==c2: continue
            other=probeG(k,c2)
            if k=="YV":
                assert [f for f in rec["response"] if rec["response"][f]!=other["response"][f]]==["choice"]
            assert retryG(k,store,op,other)=="conflict"
            conflictG+=1
        assert store==before
    for badCode in [None,0,*q["labels"],*(codesG-set(codes))]:
        assert retryG(k,{},op,probeG(k,badCode))=="rejected"
missingG=probeG("YV","unknown")
del missingG["response"]["choice"]
assert not validG("YV",missingG)
for k,c,f,value in (("T1","site","cell",[4,3]),("T1","site","path",[[1,3],[1,2]]),
                    ("T1","other","otherText","核对库存"),("T2","other","otherText","比较两种切换用时")):
    first=probeG(k,c)
    new=deepcopy(first)
    new["response"][f]=value
    after={}
    assert retryG(k,after,"same",first)=="accepted" and retryG(k,after,"same",new)=="conflict"
    if c=="other":
        del new["response"][f]
        assert not validG(k,new)
print("G07",sameG,"same",conflictG,"conflicts",[(c,hashG(probeG("YV",c))[:12]) for c in P["YV"]["options"]])
for name,answer in g["answers"].items():
    q=P["T2" if name=="time" else "T1"]
    r=answer["response"]
    assert type(answer["confidencePct"]) is int and 0<=answer["confidencePct"]<=100
    assert r["choice"] in q["options"] and r["signals"] and set(r["signals"])<=set(q["signals"])
    assert all(r[x].strip() for x in ("goal","reason","action","check","exit"))
    if r["choice"]=="abstain": assert r["gap"] and r["fallback"]
    assert ("cell" in r)==(r["choice"]=="site")
def runG(steps,unsafe=False):
    locked=None
    ui="open"
    valid=True
    exposed=False
    found=[]
    for idx,(event,t,key,name,expected,n) in enumerate(steps):
        if event=="revoke" or not numG(t) or t>=endG: valid=False
        if not valid: ui="unavailable"
        elif event in ("lostAck","same","conflict","taken","submit","late"):
            h=hashG(canonicalG(name))
            if locked:
                result="same" if locked[:2]==(key,h) else "conflict" if key==locked[0] else "taken"
                assert result==event
            elif g["round"]["openedAfter_ms"]<=t<dueG:
                locked=(key,h,t-g["round"]["openedAfter_ms"])
                ui="pending" if event=="lostAck" else "locked"
            else: ui="unanswered"
        elif event=="notSent": ui="pending"
        elif event=="notAccepted":
            assert locked is None
            ui="open" if t<dueG else "unanswered"
        elif event=="unknown": ui="pending"
        elif event=="lookup":
            if locked and locked[0]==key: ui="locked"
        elif event in ("ask","allow"):
            if locked and (ui=="locked" or unsafe): ui,exposed="review",True
        elif event=="back":
            assert exposed
            ui="locked"
        else: raise AssertionError(event)
        if ui!=expected or int(locked is not None)!=n:
            found.append((idx,event,ui,expected))
    return locked,exposed,found
badG=runG(g["runs"]["lost"],unsafe=True)[2][0]
assert badG==(1,"ask","review","pending")
for name,steps in g["runs"].items():
    locked,exposed,diffs=runG(steps)
    assert not diffs,(name,diffs)
    if name=="lost": assert locked==(lockG["operationKey"],digest,lockG["elapsed_ms"]) and exposed
for order in itertools.permutations([("k1","build"),("k2","skip")]):
    steps=[[action,119999,*op,"locked",1] for action,op in zip(("submit","taken"),order)]
    assert runG(steps)[0][0]==order[0][0] and not runG(steps)[2]
assert runG([["submit",dueG,"k","build","unanswered",0]])==(None,False,[])
assert runG([["submit",endG,"k","build","unavailable",0]])==(None,False,[])
print("G02/03",len(g["runs"]),"runs",digest,"bad",badG)
# G04 三份新域与课堂屏障。每个条件单独撤回及组合撤回。
# 本人已核回执的持有方副本。T1 用契约示例，另两题仅在算器中构造两份独立合成锁答。
answersG={"T1":a1,"T2":probeG("T2","check"),"YV":probeG("YV","unknown")}
bookG={"T1":deepcopy(lockG)}
for k in ("T2","YV"):
    ans=answersG[k]
    bookG[k]=dict(lockG,id="ExerciseAttempt/"+ans["attempt_key"]+"@1",operationKey="k"+k,
                  digest=hashG(ans),submission="answer-"+k,**{f:ans[f] for f in ("attempt_key","learner","round","exercise")})
assert all(validG(k,ans) for k,ans in answersG.items())
assert len({item["id"] for item in bookG.values()})==3
# receipt 是来件引用，bound 是本次授权绑定的引用，查得的整卷回执还须和持有方锁记录逐字段一致。
resolvedG=deepcopy(bookG)
# 锁答时以 N17 记录关联原题的封存前缀。讲评许可独立核对，不混入答前凭据。
freezeRefsG={ans["freeze"]:(k,digestsG[k]) for k,ans in answersG.items()}
assert len(freezeRefsG)==len(answersG)
reviewGrantsG={"T1":("siteReview",dict(base="T1",grant=3,action="reveal",through=[740000,0],lesson="sites")),
               "T2":("checkReview",dict(base="T2",grant=4,action="reveal",through=[772000,1])),
               "YV":("yReview",dict(base="YV",grant=2,action="reveal",through=[260338,0]))}
reviewRowsG={"T1":["t.order"],"T2":["t.seen"],"YV":["y.again"]}
for _,permit in reviewGrantsG.values(): permit["requires"]=["confirmed","revealAllowed","contentAllowed"]
def releaseG(k,flags,receipt=None,bound=None):
    if not keyG(k) or k not in bookG or not keyG(receipt) or not keyG(bound): return None
    if type(flags) is not dict or not all(flags.get(f) is True for f in gateKeys): return None
    r=resolvedG.get(k)
    if type(r) is not dict or not exactG(r,bookG[k]) or set(r)!=set(G["records"]["receipt"]): return None
    if not receipt==bound==r["id"] or r["locked"] is not True or r["revealed"] is not False: return None
    ans=answersG.get(k)
    if type(ans) is not dict or not keyG(ans.get("freeze")) or not matchesG(k): return None
    if freezeRefsG.get(ans["freeze"])!=(k,hashG(sealedInputsG[k])): return None
    name,permit=reviewGrantsG[k]
    if P[k].get("review")!=name or not exactG(P[k].get("after"),reviewRowsG[k]): return None
    grants=pack.get("additionalGrants")
    if type(grants) is not dict or P[k].get("lesson")!=permit.get("lesson") or not exactG(grants.get(name),permit): return None
    if not validG(k,ans) or hashG(ans)!=r["digest"] or not all(r[f]==ans[f] for f in ("attempt_key","learner","round","exercise")): return None
    if r["exercise"]!=base[k]["input"]["question"] or not exactG(P[k]["at"],base[k]["input"]["through"]): return None
    fresh=issue(base[k],name,flags)
    visible=view(fresh)
    if visible is None: return None
    names={n for _,n,_ in visible}
    if not set(P[k]["signals"])<=names<=set(P[k]["signals"]+reviewRowsG[k]): return None
    return fresh
allG=dict.fromkeys(gateKeys,True)
passed=0
for k in ("T1","T2","YV"):
    refG=bookG[k]["id"]
    for bits in itertools.product((False,True),repeat=4):
        a=releaseG(k,dict(zip(gateKeys,bits)),receipt=refG,bound=refG)
        if a is not None:
            assert all(bits) and set(rowsG(a))-set(rowsG(base[k]))==set(P[k]["after"])
            assert not ("t.hidden" in rowsG(a))
            passed+=1
    for f in gateKeys:
        assert releaseG(k,{**allG,f:1},refG,refG) is None
        assert releaseG(k,{x:True for x in gateKeys if x!=f},refG,refG) is None
    assert releaseG(k,allG,receipt="other",bound=refG) is None
assert passed==3
def classG(closed,host=True):
    r=g["rooms"]
    if host is not True or type(closed) is not list or not r["roster"] or len(set(r["roster"]))!=len(r["roster"]): return False
    if not all(type(c) is tuple and len(c)==4 and keyG(c[0]) and keyG(c[1]) and numG(c[2]) and numG(c[3]) for c in closed): return False
    return exactG(sorted(closed),sorted((x,r["session"],r["round_no"],r["rev"]) for x in r["roster"]))
east,west=("east","class1",2,3),("west","class1",2,3)
assert classG([east,west]) and not classG([east,west],False)
assert not any(classG(v) for v in ([east],[east,east],[east,("west","class1",1,3)],[east,("west","class1",2,2)]))
# G05 同版分支与题次域，撤权先于过时包。
edge=E["bench"]["E07"]
assert set(edge["branch"])==set(B["records"]["branch"])==set(F["gates"]["branch"])
boundG={**edge["branch"],"pathRev":edge["pathRev"],"stateRev":edge["stateRev"],"attempt_key":"a1","round":"R1","phase":"review","receipt":bookG["T1"]["id"],"grant":3,"epoch":1,"snapshot":"s1","request":"req","viewKey":"v1"}
# 数值撤权通知为本试验同链的代次。省略表示没有通知，显式空值表示不能确认。
newG=dict(boundG,grant=8,epoch=2,viewKey="v2",snapshot="s2",request="req2")
# 主机仅登记这两份交付绑定。此处另设重签代次及窗口序号，内容严格取 T1 同一范围。
issuedG=deepcopy([boundG,newG])
noNoticeG=object()
def receiveG(incoming,revoke=noNoticeG,*,current=True,now=18007,active=noNoticeG):
    if active is noNoticeG: active=boundG
    if current is not True or not numG(now) or not (18007<=now<endG): return "clear"
    if type(active) is not dict or set(active)!=set(boundG): return "clear"
    if not all(numG(active[f]) if f in ("grant","epoch","revision","edit") else keyG(active[f]) for f in boundG): return "clear"
    if revoke is not noNoticeG and (not numG(revoke) or revoke==active["grant"]): return "clear"
    if not any(exactG(active,signed) for signed in issuedG): return "clear"
    if active["phase"]!="review" or active["attempt_key"]!=lockG["attempt_key"] or active["round"]!=lockG["round"]: return "clear"
    if releaseG("T1",allG,active["receipt"],lockG["id"]) is None: return "clear"
    return "show" if exactG(incoming,active) else "discard"
assert receiveG(boundG)=="show" and receiveG({},3)=="clear" and receiveG(boundG,7)=="show"
assert all(receiveG({**boundG,k:None})=="discard" for k in boundG)
assert all(view(cases[k]) is None for k in ("F.expire","F.old","F.revision"))
print("G04/05",passed,"of 48",len(boundG),"stale mismatches")
# G08 故障逐一撤销。坏引用不签新域，过期回包无新图层，失权时移除旧投影。
assert not classG([east,west],1) and not classG([east,("west","class1",2.0,3)])
assert qualifyG(None,current=1)=="blocked" and qualifyG(None,known=1)=="unknown"
for prior,ask,allow,locked in ((0,True,True,False),(False,1,True,False),(0,1,1,False),(0,1,True,0)):
    assert hintG(prior,ask,allow,locked)[1] is False
assert not validG("T1",a1,1) and not validG("T1",dict(a1,confidencePct=False))
assert not validG("T1",dict(a1,response=dict(a1["response"],cell=[True,2])))
rejectedG=0
for k,r in bookG.items():
    key=r["id"]
    for badRef in (None,"","  ",False,1,{},[],key+"-old",bookG["YV" if k=="T1" else "T1"]["id"]):
        assert releaseG(k,allG,badRef,badRef) is None
        rejectedG+=1
    overrides=[{n:v for n,v in r.items() if n!=drop} for drop in r]
    overrides+=[dict(r,**{n:wrong}) for n,wrong in (("locked",1),("revealed",0),("elapsed_ms",8000.0),
                ("digest","old"),("attempt_key","other"),("round","R0"),("exercise","stale"),("learner","other"))]
    for bad in overrides:
        resolvedG[k]=bad
        assert releaseG(k,allG,key,key) is None
        if k=="T1": assert receiveG(boundG)=="clear"
        rejectedG+=1
    resolvedG[k]=deepcopy(r)
    fresh=releaseG(k,allG,key,key)
    assert set(rowsG(fresh))==set(P[k]["signals"]+P[k]["after"])
typedG=[("epoch",True),("epoch",1.0),("revision",True),("edit",False),("grant",3.0)]
for f,v in typedG:
    bad=dict(boundG,**{f:v})
    assert receiveG(bad)=="discard" and receiveG(bad,active=bad)=="clear"
for f in boundG: assert receiveG({x:v for x,v in boundG.items() if x!=f})=="discard"
assert receiveG(dict(boundG,extra=1))=="discard"
for f in ("request","snapshot","pathRev","stateRev","receipt"):
    stale=dict(boundG,**{f:"stale"})
    assert receiveG(stale)=="discard" and receiveG(stale,active=stale)=="clear"
for bad in (False,True,"3",3.0,None,-1,2**53):
    assert receiveG(boundG,bad)=="clear"
# 丢过时包保留当前合法显示。撤当前代清场，旧包重复投递不能复活。新代只取新投影。
def displayG(screen,incoming,**kwargs):
    status=receiveG(incoming,**kwargs)
    if status=="clear": return None
    if status=="discard": return screen
    return (incoming["snapshot"],rowsG(releaseG("T1",allG,incoming["receipt"],lockG["id"])))
screenG=displayG(None,boundG)
assert "t.order" in screenG[1]
assert displayG(None,dict(boundG,epoch=True)) is None
assert displayG(screenG,dict(boundG,epoch=True)) is screenG
for invalid in (dict(current=False),dict(current=1),dict(active=None),dict(now=endG),dict(revoke=3),dict(revoke=None)):
    assert displayG(screenG,boundG,**invalid) is None
    assert displayG(None,boundG,current=False) is None
# 直接切断宿主同代授权或冻结依据，不能只信仍在途的四个真值。
originalG=base["T1"]
try:
    for defect in ("grant","evidence"):
        base["T1"]=deepcopy(originalG)
        if defect=="grant": base["T1"]["current"]["grant"]=True
        else: del base["T1"]["rows"]["t.grid"]
        assert releaseG("T1",allG,lockG["id"],lockG["id"]) is None
        assert displayG(screenG,boundG) is None and displayG(None,boundG) is None
        assert displayG(screenG,dict(boundG,request="stale")) is None
finally:
    base["T1"]=originalG
assert displayG(None,boundG,active=newG) is None
screenG=displayG(None,newG,active=newG,revoke=7)
assert screenG[0]=="s2" and "t.order" in screenG[1]
assert displayG(screenG,boundG,active=newG,revoke=3) is screenG
assert displayG(screenG,boundG,active=newG,revoke=8) is None
print("G08 rejected receipts",rejectedG,"typed",len(typedG),"missing",len(boundG),"restored",screenG[0])
# G09 对任一输入只替换一项。测试后复原基准，三题各自使用本人旧回执。
from collections import Counter
trialsG=Counter()
def checkFreezeG(k,a,tag,*,samePrefix=False,review=False):
    was=base[k]
    try:
        base[k]=a
        assert matchesG(k) is samePrefix,(k,tag)
        if k in bookG:
            ref=bookG[k]["id"]
            out=releaseG(k,allG,ref,ref)
            assert (out is not None) is review,(k,tag)
            if not review:
                assert not validG(k,answersG[k]) or samePrefix
                if k=="T1": assert displayG(screenG,newG,active=newG) is None
        trialsG[tag]+=1
    finally:
        base[k]=was
for v in ("T.empty","T.unknown","T.delay","T.switch"):
    checkFreezeG(variants[v]["base"],cases[v],"changed")
for v in pack["sealed"]["sameBefore"]:
    k=variants[v]["base"]
    if k not in P: continue
    # 这里只裁决基准白名单。T.keep 仍有相同前缀，明示保留在其另授后验卷核。
    checkFreezeG(k,cases[v],"same",samePrefix=True,review=k in bookG and v!="T.keep")
assert choice(cases["T.keep"])=="explicitHold"
for k in bookG:
    explicit=deepcopy(base[k])
    explicit["input"]["at"]=deepcopy(P[k]["at"])
    checkFreezeG(k,explicit,"explicit",samePrefix=True,review=True)
    for cursor in (None,[P[k]["at"][0],bool(P[k]["at"][1])],[P[k]["at"][0]+1,0]):
        bad=deepcopy(base[k])
        bad["input"]["at"]=cursor
        checkFreezeG(k,bad,"cursor")
    for n in P[k]["signals"]:
        bad=deepcopy(base[k])
        del bad["rows"][n]["data"]
        checkFreezeG(k,bad,"data")
        for f,x in (("at",[P[k]["at"][0],bool(P[k]["at"][1])]),("data",{}),("audience",["other"])):
            bad=deepcopy(base[k])
            bad["rows"][n][f]=x
            checkFreezeG(k,bad,"evidence")
        track=next((x for x in base[k]["input"]["tracks"] if x!=base[k]["rows"][n]["track"]),None)
        if track:
            bad=deepcopy(base[k])
            bad["rows"][n]["track"]=track
            checkFreezeG(k,bad,"track")
    # 即使请求和本次重签的主机镜像一致，也不得借原卷揭晓。
    for f in ("identity","space","purpose","seat","observer","source","question","grant","epoch","tracks","from","terms","returnKey"):
        bad=deepcopy(base[k])
        t=bad["input"]
        t[f]=t[f]+1 if f in ("grant","epoch") else t[f]+["world"] if f=="tracks" else [0,0] if f=="from" else dict(t[f],scope="另题") if f=="terms" else t[f]+"-new"
        checkFreezeG(k,bind(bad,True),"binding")
    for f in ("facts","revision","map","rules","build"):
        bad=deepcopy(base[k])
        bad["source"]["material"][f]=True if f=="revision" else "other"
        checkFreezeG(k,bind(bad,True),"material")
    ref=bookG[k]["id"]
    grantName=P[k]["review"]
    grantOld=pack["additionalGrants"][grantName]
    try:
        for f,x in (("grant",True),("through",[999999,1]),("action","derive"),("requires",[]),("identity","other")):
            pack["additionalGrants"][grantName]={**grantOld,f:x}
            assert releaseG(k,allG,ref,ref) is None
            trialsG["permit"]+=1
    finally:
        pack["additionalGrants"][grantName]=grantOld
    assert releaseG(k,allG,ref,ref) is not None
for code in ("site","insufficient","abstain"):
    for field in ("gap","fallback"):
        for val in (None,False,1," ",{},[]):
            bad=probeG("T1",code)
            bad["response"][field]=val
            assert retryG("T1",{},"bad",bad)=="rejected"
            trialsG["text"]+=1
assert trialsG==Counter(changed=4,same=13,explicit=3,cursor=9,data=8,evidence=24,track=6,binding=39,material=15,permit=15,text=36)
print("G09",dict(trialsG),"restored",len(bookG))
# G06 用 B10 原步骤而非预期回推状态。按原操作键先查已裁决。
b10=B["cases"]["B10"]
historyG={}
headG=0
withdrawnG=False
for author,op,action,prev,body,allowed,result,revision in b10["steps"]:
    intent=(author,action,prev,body)
    if allowed is not True or not numG(prev) or author!=b10["author"] or withdrawnG: status="rejected"
    elif op in historyG:
        intent0,status0,rev0=historyG[op]
        status=status0 if intent==intent0 else "conflict"
    else:
        status="conflict" if prev!=headG else "accepted"
        if status=="accepted":
            headG+=1
            withdrawnG=action=="withdraw"
        historyG[op]=(intent,status,headG)
    assert (status,headG)==(result,revision)
assert withdrawnG and headG==4 and b10["current"]==[]
for total,required in g["survey"]: assert (11*total+11)//12==required
def measuresG(rows):
    yes,no,u=(rows.count(x) for x in ("pass","fail","unknown"))
    n=yes+no
    allN=n+u
    return (Fraction(yes,n) if n else None,Fraction(n,allN) if allN else None,
            (Fraction(yes,allN),Fraction(yes+u,allN)) if allN else None)
assert measuresG([])==(None,None,None)
assert measuresG(g["transfer"]["early"])==(1,1,(1,1))
assert measuresG(g["transfer"]["delayed"])==(1,Fraction(1,2),(Fraction(1,2),1))
assert measuresG(["pass","excluded"])==(1,1,(1,1))
print("G06",headG,"withdrawn",g["survey"],measuresG(g["transfer"]["delayed"]))
```

## 实值、首差和修订

项目根执行上面的命令，退出 0。T003 报 33 个非法请求、6 项额外检查、6 个控制条件与 14 对前缀。G 取有题域的 13 对，SG 隐藏移动由共用检查覆盖。以下为作者演算结果。

|组|实值及处置|
|---|---|
|G01|13 对受限字段相同。可见换线变化有差，Y.left 无题。故意把第 4 项 jobLabel 写成「主金」，首差为下标 3，恢复「作业点」后全过。核 T1 四行与 T2 两行分别和 C、D、E、F 对上|
|G02、G03|重连同一号，先开 T2 使后开的 T1 只可复习。两级顺序、重复、拒绝可区分。5 条回执路径及双序争锁通过。故障副本只要落库就揭晓，丢回执路径下标 1 的 ask 首次错入 review，预期 pending。恢复本人已核回执条件后，18 秒提交、用时 8000 ms、仅 k1 一份、摘要 841ddae5fc19d9ce0c34966a37f236ebd83f224fb310edf88a0857ed01cb30e4。119999 ms 明确弃答有卷，120000 ms 新交无卷|
|G04、G05|3 域各试 16 组，合计 48 组仅 3 组全满足。数值 1 冒充真、跨题次、漏房、重复房、串轮、错名单、无主持权均拒。删除或改坏一项绑定的 19 种迟到响应均弃。独立撤权优先，FG 过期、旧代、换版无原投影|
|G06|按 B10 依次核写入与拒绝，终止版 4，当前为空。独立完成门槛 11/12 和 28/30。延迟一过一待核，有效 1/1，覆盖 1/2，界 [1/2,1]。零分母为空|

自查时补齐与 D 的修订号、E 的两项分支修订及 F 的同题次联查。明确复习重做也要另号，迁移资格另核。初次在功能子目录运行根命令找不到 preflight.md，改从项目根按上文命令执行。两项故障均为主动注入的逻辑反例。代码只验证部分字段、串行次序、静态许可与公式。课堂人员真实映射、持久事务并发、跨设备撤权、网络和媒体隔离、实装时延、恢复备份、真人操作、模型账单和学习成效均未验。浏览器路径与独审另记，不由本页签收。

## 独审退回后修订 2 · G07

退回版 training.md、contracts/training.json、self-G.md 的 SHA-256 前缀依次为 86dcd90f7392、503b291d2fea、d0b0fd29e96a。原稿把判断列在题面，却漏了 YV 选项表及原地、离开两码。按 bench.choiceProbe.YV 固定操作键 ky、信心 70%、理由和下一步，原地与离开都写 other 会交出相同载荷，摘要前缀同为 b44441f9070c，无法检出改答。首差即 response.choice，不能通过猜理由补齐。

保留 schema 012-r3/16G/1，增加 revision=2。逐题固定标签与码，补 T2、另授权 F 的时间判断，自拟方案另存原文。三项 YV 只改 choice，仍在原地 stillHere、已离开 hasLeft、当前未知 unknown 的摘要前缀依次为 bf339fd7a203、b3d5a77453a7、4469a37e256f。逐项先锁再试，同键原样重投 3 次均取原回执，双向换选 6 次均冲突且原卷不变。四题合计 22 次同文、124 次同键换选，另改落点、路线与两题自拟文字 4 次均冲突。YV 的 other、弃答、无值、丢码、题外码均拒收。F 的选项另核作答权。T1 原举例摘要未变。

从项目根复跑本页 G01～G07 和 [E 全文命令](self-E.md)，从功能目录复跑 [F 全文命令](self-F.md)，均退出 0。E07 两份旧响应丢弃，F 两题前缀对照 6、2 组仍同，G01～G06 结果如上。gate、release、回执以及既有联查键保持原结构，H 新发题按修订 2 绑定码和标签。这里只验证合成输入与串行逻辑，不代替本版非作者重审。

## 第二轮补查 · G08

自查原页 950af8b1cba3 复现两处误放。窗口 epoch 的整数 1 被 true 或 1.0 代替、revision=1 换 true、edit=0 换 false、grant=3 换 3.0，旧 receiveG 五项均回 show。旧 releaseG 只比两个引用是否相等，同时给空值、空串、空对象、false 或相同旧键时，五次都能读到 t.order。主持值 1 和提示等级 true 也被当作有效。首差发生在类型与身份校验，早于图层渲染。

本页改为逐层核类型和值，操作前查本人锁记录、引用、整份回执、摘要、题版与当前冻结投影。G05 仅模拟同链的交付权代次，独立验证新旧窗口，取证范围沿 T1。旧包判断前先重核当前投影。补测中，题外 site 曾访问没有地图的题，原投影失效时也曾先取地形引发异常。现先验本题选项和宿主投影，失效即停。

全量复跑 G01～G08，既有 48 组仍仅放行 3 组。G08 拦截 93 组异常回执，每题 9 组错误引用、14 个逐项漏字段、8 个错型或陈旧值。5 组错型绑定、19 组缺字段和 5 组旧键都不交新内容。撤当前代、到期、失联、通知代次不明、撤冻结权限或缺必要地形均清场，迟到包不能恢复旧层。重新核权后只接受 s2，撤旧代不伤新域。重新运行 E、F 自查也通过。本次仅修改自查页，正式设计和契约摘要不变。以上为读者侧合成算例，未验证真实会话、并发存储或通知投递。

## R4 退回复查 · G09

原页 0eb370e54f7b 在 releaseG 只对照行名。以旧回执分别替换 T.empty、T.unknown、T.delay、T.switch，四次都能揭晓。逐删三题八条必要行的 data，七次误放，t.grid 抛 AttributeError。换成同席其他可见轨，六次误放。普通选址答卷还接受布尔值 gap 和 fallback。

修订后把原 N17 引用绑定到本题在冻结点的独立快照。复算材料修订、题设、身份与许可、起止组、题面及全部必要行的轨、时组、可见席、误差和数据。省略 at 只在原冻结点解析，合法显式同点等价。即使请求与本次授权副本同时变更，也必须重新核对原冻结快照、本人答卷与当次另授讲评许可。缺证先停，不计算选址、返回后效或保留旧层。两个可选文本只要出现就要是非空纯文本。

G09 实测四个变题、八个缺 data、六个错轨、24 个时组或证据变更、九个错游标、39 个输入与授权变更、15 个材料变更、15 个独立讲评许可变更、36 个错型或空白文本均拒。三题显式同点全部通过，逐题恢复原始绑定后均能合法揭晓。13 组同前缀异尾保持冻结身份。按 [A 的明示决定与命令区分](../decisions.md)，基准 T1.after 的自查白名单只增 t.order。T.keep 原题前缀一致，实际是明示保留 explicitHold，需由该变体另授后验域查证，不能借基准题扩权，也不能据基准讲评未返回记录判无行动。

按本页与 E、F 的命令完整复跑。G01～G09、E、F 合成自查退出 0。只修订本页，未更改题规、正式契约或真实权限服务。
